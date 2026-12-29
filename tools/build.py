"""Build the pinned, bilingual open archive without local inputs or PDF copies."""
import argparse
import html
import time
import shutil
import uuid
from urllib.parse import urlsplit
from pathlib import PurePosixPath
from views import Site,short
from catalog import *

ASSETS=('app.js','site.css','mark.svg','icon.svg','wing.svg','search.svg')
def basepath(base):
    check(re.fullmatch(r'/(?:[A-Za-z0-9_-]+/)*',base),'invalid base path')
    return base

def index(rows,put):
    parts=[]
    group=[]
    size=3
    def flush():
        data=b'['+b','.join(item for _,item in group)+b']\n'
        digest=sha(data)
        name=digest+'.json'
        parts.append(dict(file=name,sha256=digest,count=len(group),bytes=len(data),months=sorted({m for m,b in group})))
        put('index/'+name,data)
    for r in rows:
        item=dump(short(r)).rstrip()
        check(len(item)<512*1024-4)
        if size+len(item)+1>512*1024:
            flush()
            group=[]
            size=3
        group.append((r['first_published'][:7],item))
        size+=len(item)+1
    if group:flush()
    put('index/manifest.json',dump(dict(build=sha(dump(parts)),count=len(rows),parts=parts)))
    return parts

def render(records,notices,base='/',state='paused',emit=None):
    base=basepath(base)
    check(state in ('open','closed','paused'))
    check(not records.keys()&notices.keys())
    check(all(re.fullmatch(ID,k) for k in [*records,*notices]))
    rows=sorted((vs[len(vs)] for vs in records.values()),key=lambda a:(a['first_published'],a['id']),reverse=True)
    paths={}
    sitemap=[]
    def put(name,data,listed=False):
        check(name not in paths and '..' not in name and not name.startswith('/') and '\\' not in name,name)
        data=data.encode('utf8') if isinstance(data,str) else data
        if listed:sitemap.append(CFG['origin']+base+name.removesuffix('index.html'))
        if emit:
            emit(name,data)
            paths[name]=len(data)
        else:paths[name]=data
    for filename in ASSETS:put('assets/'+filename,(ROOT/'assets'/filename).read_bytes())
    parts=index(rows,put)
    for language in ('zh','en'):
        site=Site(put,base,language,rows,state)
        site.common()
        for id,vs in sorted(records.items()):
            site.detail(vs,len(vs),True)
            for v in sorted(vs):site.detail(vs,v)
        for n in notices.values():site.notice(n)
    put('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+html.escape(url)+'</loc></url>\n' for url in sorted(sitemap))+'</urlset>\n')
    put('.nojekyll',b'')
    return paths

def maintenance():
    notice='<!doctype html><html lang="zh"><meta charset="UTF-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HiddenWings</title><h1>目录维护中</h1><p lang="en">Archive under maintenance</p></html>'
    return {k:notice.encode() for k in ('index.html','404.html','en/index.html','en/404.html')}

def release_state():
    check(CFG['owner']=='hidden-wings' and CFG['site']=='hidden-wings.github.io' and CFG['origin']=='https://hidden-wings.github.io')
    check(CFG['contact']=='jiakangji2@gmail.com' and CFG['homepage']=='https://augustusji.github.io/')
    state=CFG['submissions']
    if state=='open':
        policy=read(ROOT/'config/operations.json')
        check(set(policy)=={'effective','mail','rights','privacy','operations','hosting','security','recovery'})
        check(date(policy['effective'])<=CFG['updated'] and all(v is True for k,v in policy.items() if k!='effective'),'operational review pending')
    check(state in ('paused','open','closed'))
    return state

REF=re.compile(r'\b(?:href|src)="([^"]+)"')
def verify(files,base='/',state='closed'):
    check(sum(map(len,files.values()))<1000000000,'site exceeds limit')
    for name,data in files.items():
        check(not re.search(rb'(?:gh[pousr]_[a-zA-Z0-9]{20,}|github_pat_|[A-Z]:\\Users\\|-----BEGIN [^-\r\n]*PRIVATE KEY|HWPRIVATE-)',data),'sensitive field')
        if not name.endswith('.html'):continue
        s=data.decode()
        check(s.count('<h1')==1,name+' must have one h1')
        check(not re.search(r'<(?:form|iframe|object|embed)\b',s,re.I),'unexpected active content')
        for href in REF.findall(s):
            raw=html.unescape(href)
            url=urlsplit(raw)
            if url.scheme=='mailto':
                approved=['contact','correction']+(['Letter','Paper'] if state=='open' else [])
                check(raw in ['mailto:'+CFG['contact']+'?subject=HiddenWings%20'+s for s in approved],'unexpected mail link')
                continue
            if url.scheme or url.netloc:
                check(url.scheme=='https' and url.netloc in ['github.com','creativecommons.org','docs.github.com','augustusji.github.io','policies.google.com',urlsplit(CFG['origin']).netloc],raw)
                if url.netloc!=urlsplit(CFG['origin']).netloc:continue
            if not url.path:dest=name
            else:
                check(url.path.startswith(base),'foreign route '+raw)
                dest=url.path[len(base):]+('index.html' if url.path.endswith('/') else '')
            check(dest in files, name+' -> '+dest)
            if url.fragment:check(('id="'+url.fragment+'"').encode() in files[dest],raw)
        check(not re.search(r'[\w.+-]+@[\w.-]+\.\w+',s.replace(CFG['contact'],'')),'unexpected email')
    check(not any(name.lower().endswith('.pdf') for name in files),'PDF must stay in source release')
    return sha(dump({k:sha(v) for k,v in files.items()}))

def install(files,out):
    out=Path(out).absolute()
    check(not out.is_symlink() and out.resolve()==out)
    if out.exists():
        check((out==ROOT/'dist' or out.parent.parent==ROOT.parent/'qa') and (out/'index.html').is_file() and b'HiddenWings' in (out/'index.html').read_bytes(),'unknown output directory')
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(dir=out.parent,prefix='.tmp-'))
    for path,data in files.items():
        p=temp/path
        check(temp in p.resolve().parents)
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
    prev=temp.with_name('.tmp-previous-'+uuid.uuid4().hex)
    if out.exists():out.rename(prev)
    try:temp.rename(out)
    except Exception:
        if prev.exists():prev.rename(out)
        raise
    if prev.exists():
        check(prev.resolve().parent==out.parent and prev.name.startswith('.tmp-previous-'))
        shutil.rmtree(prev)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',default=CFG['base'])
    parser.add_argument('--remote',action='store_true')
    parser.add_argument('--release',action='store_true')
    parser.add_argument('--maintenance',action='store_true')
    parser.add_argument('--visits',type=int,default=0,help='Optional projected monthly full-index downloads')
    parser.add_argument('--out',type=Path,default=ROOT/'dist')
    args=parser.parse_args()
    start=time.perf_counter()
    state='closed' if args.maintenance else release_state()
    if args.release:check(args.base==CFG['base'] and args.out==ROOT/'dist','release path')
    if args.maintenance:files=maintenance()
    else:
        with tempfile.TemporaryDirectory() as tmp:
            rec,notes=scan(ROOT/'catalog',Path(tmp) if args.remote else ROOT.parent,args.remote)
        files=render(rec,notes,args.base,state)
        print('active',len(rec),'notices',len(notes))
    digest=verify(files,args.base,state)
    install(files,args.out)
    elapsed=time.perf_counter()-start
    index_bytes=sum(len(v) for k,v in files.items() if k.startswith('index/'))
    mib=sum(map(len,files.values()))/1024**2
    gb=index_bytes*args.visits/1e9
    if index_bytes>2*1024**2:print('Review mobile index',index_bytes)
    print('Projected monthly full-index traffic GB',round(gb,3) if args.visits else 'unknown')
    if mib>=650 or elapsed>=480 or gb>=80:print('::warning::Pause expansion and review capacity')
    elif mib>=400 or elapsed>=360 or gb>=50:print('::warning::Review site, build time and traffic')
    print('files',len(files),'bytes',sum(map(len,files.values())),'seconds',round(time.perf_counter()-start,3),'tree',digest)
if __name__=='__main__':main()
