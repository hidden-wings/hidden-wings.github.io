"""Read only pinned Git blobs. Do not import or check out source code."""
import hashlib, json, re, subprocess, os, unicodedata, datetime, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def check(ok,msg='invalid data'):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(obj):return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def pairs(seq):
    obj=dict(seq)
    check(len(seq)==len(obj),'duplicate key')
    return obj
def parse(b):return json.loads(b.decode('utf8'),object_pairs_hook=pairs)
def read(p):return parse(p.read_bytes())
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(dump(obj))
CFG=read(ROOT/'config/site.json')
SUB=read(ROOT/'config/subjects.json')

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import urllib.request, time

ID=r'HW-[0-9]{4}-[0-9]{6}'
FILE=re.compile(r'records/([0-9]{4})/([0-9]{2})/([a-z]+)/('+ID+r')/v([1-9][0-9]*)/(record\.json|letter\.txt)')
KINDS=('letter','paper','review')
PDF_LIMIT=15_000_000
REQUIRED='schema_version id version first_published version_date language title authors subject secondary_subjects kind license review_level file'.split()
OPTIONAL='summary keywords method_tags change_note translations result'.split()
ALLOWED=frozenset('hiddenwings-records-'+s for s in 'math-stat physics-astronomy chemistry materials life-sciences medicine-health environment-earth engineering computer-data social-sciences humanities interdisciplinary-other'.split())
# Free text is rendered only as text. No source-provided URLs are fetched.
def safe(s,multiline=False):
    check(type(s)==str and s.strip(),'text required')
    check(not re.search(r'[\w.+-]+@[\w.-]+\.\w+|git-lfs.github.com/spec|-----BEGIN .*KEY|gh[pousr]_[A-Za-z0-9]{15}|github_pat_|HWPRIVATE-|(?:^|[\\/])[Uu]sers[\\/]|<\s*(?:script|iframe|object)\b',s,re.I),'private or active content')
    check(all((multiline and c in '\r\n\t') or unicodedata.category(c)[0]!='C' for c in s),'control character')
def date(s):
    check(datetime.date.fromisoformat(s).isoformat()==s,'ISO date')
    return s
def artifact(a):
    tag=a['id']+'-v'+str(a['version'])
    ext='txt' if a['kind']=='letter' else 'pdf'
    return tag+'.'+ext
def release_url(a,repo):
    check(repo in ALLOWED and re.fullmatch(ID,a['id']) and type(a['version'])==int and a['version']>0)
    filename=artifact(a)
    return 'https://github.com/hidden-wings/'+repo+'/releases/download/'+filename[:-4]+'/'+filename
def fileinfo(a,b):
    return {'filename':artifact(a),'mime':'text/plain' if a['kind']=='letter' else 'application/pdf','bytes':len(b),'sha256':sha(b)}
def validate(raw,letter=None):
    check(len(raw)<=32768,'metadata exceeds 32 KiB')
    a=parse(raw)
    check(type(a)==dict and set(REQUIRED)<=a.keys()<=set(REQUIRED+OPTIONAL),'field set')
    check(type(a['schema_version'])==int and a['schema_version']==2)
    check(a['kind'] in KINDS and a['language'] in ['zh','en'] and a['subject'] in SUB)
    v=a['version']
    check(type(v)==int and v>=1 and (v==1)==('change_note' not in a),'revision note required only for revisions')
    check(date(a['version_date'])>=date(a['first_published']) and (v>1 or a['version_date']==a['first_published']))
    check(re.fullmatch(ID,a['id']) and a['id'][3:7]==a['first_published'][:4] and not a['id'].endswith('-000000'))
    check(a['license']=='CC-BY-4.0' and a['review_level']=='screened')
    for k,lo,hi in [('authors',1,999),('secondary_subjects',0,11),('keywords',0,50),('method_tags',0,50)]:
        arr=a.get(k,[])
        check(type(arr)==list and lo<=len(arr)<=hi and len(set(arr))==len(arr))
        for s in arr:safe(s)
    check(set(a['secondary_subjects'])<=SUB.keys()-{a['subject']})
    if 'result' in a:check(a['result'] in ('null_result','method_failure','replication_failure'))
    safe(a['title'])
    if v>1:safe(a['change_note'],True)
    if 'summary' in a or a['kind']!='letter':safe(a.get('summary'),True)
    if 'translations' in a:
        tr=a['translations']
        check(set(tr)=={'title','summary'})
        safe(tr['title']);safe(tr['summary'],True)
    info=a['file']
    check(set(info)=={'filename','mime','bytes','sha256'} and info['filename']==artifact(a))
    check(type(info['bytes'])==int and info['bytes']>0 and re.fullmatch(r'[0-9a-f]{64}',info['sha256']))
    if a['kind']=='letter':
        check(letter is not None and info==fileinfo(a,letter),'Letter bytes differ')
        text=letter.decode('utf-8-sig')
        check(not text.lstrip().startswith(('MZ\x90','%PDF-','PK\x03')))
        safe(text,True)
        a['_text']=letter
    else:
        check(letter is None and info['mime']=='application/pdf' and info['bytes']<=PDF_LIMIT,'PDF must not exceed 15,000,000 bytes')
    return a

class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        p=urlsplit(newurl)
        check(p.scheme=='https' and p.netloc in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'),'untrusted download redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def verify_pdf(a,repo,cache=None):
    info=a['file']
    if cache is None:
        with urllib.request.build_opener(Redirect).open(release_url(a,repo),timeout=35) as resp:
            check(resp.status==200,'release unavailable')
            b=resp.read(PDF_LIMIT+1)
    else:
        p=cache/repo/artifact(a)
        check(p.resolve()==p.absolute() and p.is_file() and p.stat().st_size<=PDF_LIMIT,'missing PDF in release archive')
        b=p.read_bytes()
    check(b.startswith(b'%PDF-') and b.rstrip().endswith(b'%%EOF') and fileinfo(a,b)==info,'PDF type, size or digest differs')
    return b
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])
def notices(cat):
    out={}
    for p in (cat/'notices').glob('**/*.json'):
        n=read(p)
        check(n.keys()=={'id','versions','date','reason','status'} and p.stem==n['id'] and re.fullmatch(ID,p.stem))
        check(n['status'] in ['hold','withdrawn'] and n['reason'] in ['rights','request','review'])
        check(p.parent.name==date(n['date'])[:4] and p.stem not in out)
        check(n['versions'] and all(type(x)==int for x in n['versions']) and n['versions']==list(range(1,len(n['versions'])+1)))
        out[p.stem]=n
    return out
def sources(cat,root,remote=False):
    srcs=read(cat/'sources.lock.json')
    check(CFG['owner']=='hidden-wings' and set(CFG['fields'])==set(SUB) and set(CFG['fields'].values())==set(CFG['sources'])==ALLOWED)
    check(len(srcs)==len(ALLOWED) and {s['repo'] for s in srcs}==ALLOWED,'one pinned source per discipline')
    def resolve(src):
        repo,rev=src['repo'],src['commit']
        check(set(src)=={'repo','owner','commit','accepting'} and type(src['accepting'])==bool)
        check(src['owner']==CFG['owner'] and re.fullmatch('[a-f0-9]{40}',rev))
        path=root/repo
        if remote:
            path.mkdir(parents=True,exist_ok=False)
            git(path,'init','--bare','--quiet')
            for attempt in range(3):
                try:
                    git(path,'fetch','--quiet','--depth=1','--no-tags','https://github.com/hidden-wings/'+repo+'.git',rev)
                    break
                except subprocess.CalledProcessError:
                    if attempt==2:raise
                    time.sleep(1+attempt)
        check(git(path,'rev-parse',rev+'^{commit}').decode().strip()==rev)
        return src,path
    with ThreadPoolExecutor(max_workers=4) as pool:
        yield from pool.map(resolve,srcs)
def scan(cat,root,remote=False,refresh=False):
    check(all(p.name in ('notices','records','sources.lock.json') for p in cat.iterdir()),'unexpected catalog file')
    for path in cat.rglob('*'):
        check(path.resolve()==path.absolute() and (path.is_dir() or path.suffix=='.json'),'invalid catalog path')
    skip=notices(cat)
    mapped={}
    for p in (cat/'records').glob('**/*.json'):
        row=read(p)
        check(p.stem not in mapped and p.stem not in skip and set(row)=={'repo','versions'})
        check(row['versions'] and '1' in row['versions'])
        initial=FILE.fullmatch(row['versions']['1']['path'])
        check(initial and p.relative_to(cat/'records').as_posix()=='/'.join([initial[1],initial[2],p.stem+'.json']),'catalog path')
        mapped[p.stem]=row
    records={}
    new={}
    check(all(re.fullmatch(ID,k,re.ASCII) for k in skip))
    sizes={}
    for src,repo in sources(cat,root,remote):
        blobs={}
        sizes[src['repo']]=0
        for entry in git(repo,'ls-tree','-rz','-l',src['commit']).split(b'\0'):
            if not entry:continue
            meta,name=entry.decode('utf8').split('\t',1)
            perm,typ,oid,size=meta.split()
            check(perm=='100644' and typ=='blob','non-regular file')
            sizes[src['repo']]+=int(size)
            if name in ['README.md','RIGHTS.md','.gitattributes']:continue
            m=FILE.fullmatch(name)
            check(m,'unknown source path')
            y,mo,sub,id,v,fn=m.groups()
            check(CFG['fields'].get(sub)==src['repo'],'wrong primary subject repository')
            if id in skip:
                check(int(v) in skip[id]['versions'])
                continue
            check(int(size)<=(32768 if fn=='record.json' else 100_000_000),'source size')
            blobs[name]=oid
        for path in sorted(blobs):
            if path.endswith('.txt'):
                check(path[:-10]+'record.json' in blobs,'orphan Letter')
                continue
            y,mo,sub,id,v,_=FILE.fullmatch(path).groups()
            v=int(v)
            other=path[:-11]+'letter.txt'
            raw=git(repo,'cat-file','blob',blobs[path])
            txt=git(repo,'cat-file','blob',blobs[other]) if other in blobs else None
            a=validate(raw,txt)
            check(id==a['id'] and v==a['version'] and y+'-'+mo==a['first_published'][:7] and a['subject']==sub)
            check(v not in records.setdefault(id,{}),'duplicate ID/version')
            row=new.setdefault(id,dict(repo=src['repo'],versions={}))
            check(row['repo']==src['repo'] and (not refresh or src['accepting'] or id in mapped))
            row['versions'][str(v)]=dict(path=path,sha256=sha(raw),file=a['file']['sha256'])
            a['_source']='https://github.com/hidden-wings/'+src['repo']+'/blob/'+src['commit']+'/'+path
            if a['kind']!='letter':
                verify_pdf(a,src['repo'],None if remote else root/'release-assets')
                a['_pdf']=release_url(a,src['repo'])
            records[id][v]=a
    for key,size in sizes.items():
        if size>=250*1024**2:print('Capacity warning: review source and history',key,size)
    for id,vs in records.items():
        check(sorted(vs)==list(range(1,len(vs)+1)),'version gap')
        for v,a in vs.items():
            check(a['first_published']==vs[1]['first_published'] and a['version_date']>=vs[max(1,v-1)]['version_date'])
            check(new[id]['versions'][str(v)]['path'].split('/')[3]==vs[1]['subject'] and a['kind']==vs[1]['kind'])
    if refresh:
        for id,row in mapped.items():
            check(new[id]['repo']==row['repo'] and all(new[id]['versions'].get(k)==v for k,v in row['versions'].items()),'immutable snapshot')
        for id,row in new.items():
            if row!=mapped.get(id):
                print('version' if id in mapped else 'new',id,len(row['versions']))
                if refresh=='apply':
                    save(cat/'records'/records[id][1]['first_published'][:7].replace('-','/')/(id+'.json'),row)
    else:check(mapped==new,'manifest mismatch')
    return records,skip
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser()
    args.add_argument('--apply',action='store_true')
    a=args.parse_args()
    scan(ROOT/'catalog',ROOT.parent,refresh='apply' if a.apply else 'preview')
