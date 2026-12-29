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
SPECIAL=dict(null_result='comparison',replication_failure='replication_mode target_reference differences',method_failure='failed_step diagnostics')
REQUIRED='schema_version id version first_published version_date language title summary authors subject secondary_subjects keywords method_tags kind question expectation criterion criterion_timing conditions method sample observation uncertainty deviations limitations availability ethics_statement conflicts references license review_level'.split()
OPTIONAL='explanation change_note translations supplement'.split()
ID=r'(?:DEMO-\d{3,6}|HW-[0-9]{4}-[0-9]{6})'
FILE=re.compile(r'records/([0-9]{4})/([0-9]{2})/([a-z]+)/('+ID+r')/v([1-9][0-9]*)/(record\.json|supplement\.txt)')
def safe(s):
    check(type(s)==str and s.strip(),'text required')
    check(not re.search(r'[<>@]|(?:https?|javascript|data|file):|git-lfs|^PK\x03|^%PDF|^MZ|-----BEGIN .*KEY|gh[pousr]_',s,re.I),'unsafe text')
    check(all(c=='\n' or unicodedata.category(c)[0]!='C' for c in s),'control character')
def date(s):
    check(datetime.date.fromisoformat(s).isoformat()==s,'ISO date')
    return s
def validate(raw,sup=None,mode='demo'):
    check(len(raw)<=32768,'record size')
    a=parse(raw)
    fields=set(REQUIRED+SPECIAL[a['kind']].split())
    check(fields<=a.keys()<=fields.union(OPTIONAL),'field set')
    check(type(a['schema_version'])==int and a['schema_version']==1)
    v=a['version']
    check(type(v)==int and v>=1 and (v==1 or 'change_note' in a))
    check(date(a['version_date'])>=date(a['first_published']) and (v>1 or a['version_date']==a['first_published']))
    check(re.fullmatch(ID,a['id'],re.ASCII) and mode in ('demo','production'))
    check(a['id'].startswith('DEMO-' if mode=='demo' else 'HW-'+a['first_published'][:4]+'-'),'wrong release mode')
    check(not a['id'].endswith('-000000'))
    if mode=='production':check(not re.search(r'DEMO-|fictional|虚构|示例',raw.decode(),re.I),'demo in production')
    check(a['language'] in ['zh','en'] and a['subject'] in SUB)
    check(a['license']=='CC-BY-4.0' and a['review_level']=='screened')
    check(a['criterion_timing'] in ['prespecified','post_hoc','none'])
    arrays=dict(authors=(1,999),secondary_subjects=(0,2),keywords=(2,6),method_tags=(0,4),references=(0,999))
    for k,(lo,hi) in arrays.items():
        arr=a[k]
        check(type(arr)==list and lo<=len(arr)<=hi and len(set(arr))==len(arr))
        for s in arr:safe(s)
    check(set(a['secondary_subjects'])<=SUB.keys()-{a['subject']})
    for k in a.keys()-arrays.keys()-{'version','schema_version','translations','supplement'}:safe(a[k])
    for b in [a]+([a['translations']] if 'translations' in a else []):
        if b is not a:check(set(b)=={'title','summary'})
        for k,l in [('title',200),('summary',300)]:safe(b[k]);check(len(b[k])<=l)
    check(('supplement' in a)==(sup is not None))
    if sup is not None:
        check(0<len(sup)<=65536,'supplement size')
        safe(sup.decode('utf8'))
        if mode=='production':check(not re.search(r'DEMO-|fictional|虚构|示例',sup.decode(),re.I))
        check(a['supplement']==dict(filename='supplement.txt',mime='text/plain',bytes=len(sup),sha256=sha(sup),license=a['license']) and type(a['supplement']['bytes'])==int)
    return a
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
    seen=set()
    for src in read(cat/'sources.lock.json'):
        repo=src['repo']
        rev=src['commit']
        check(repo not in seen,'duplicate repository')
        seen.add(repo)
        check(set(src)=={'repo','owner','commit','accepting'} and type(src['accepting'])==bool)
        check(src['owner']==CFG['owner'] and re.fullmatch('[a-z0-9-]+',src['owner']))
        check(repo in CFG['sources'] and re.fullmatch(r'hiddenwings-records-[0-9]{3}',repo))
        check(re.fullmatch('[a-f0-9]{40}',rev))
        path=root/repo[12:]
        if remote:
            path.mkdir(parents=True,exist_ok=False)
            git(path,'init','--bare','--quiet')
            git(path,'fetch','--quiet','--depth=1','--no-tags','https://github.com/'+src['owner']+'/'+repo+'.git',rev)
        check(git(path,'rev-parse',rev+'^{commit}').decode().strip()==rev)
        yield src,path
def scan(cat,root,remote=False,mode='demo',refresh=False):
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
    if mode=='production':check(not any(k.startswith('DEMO-') for k in skip),'demo notice')
    for src,repo in sources(cat,root,remote):
        blobs={}
        for entry in git(repo,'ls-tree','-rz','-l',src['commit']).split(b'\0'):
            if not entry:continue
            meta,name=entry.decode('utf8').split('\t',1)
            perm,typ,oid,size=meta.split()
            check(perm=='100644' and typ=='blob','non-regular file')
            if name in ['README.md','RIGHTS.md','.gitattributes']:continue
            m=FILE.fullmatch(name)
            check(m,'unknown source path')
            y,mo,sub,id,v,fn=m.groups()
            if id in skip:
                check(int(v) in skip[id]['versions'])
                continue
            check(int(size)<=(32768 if fn=='record.json' else 65536))
            blobs[name]=oid
        for path in sorted(blobs):
            if path.endswith('.txt'):
                check(path[:-14]+'record.json' in blobs,'orphan supplement')
                continue
            y,mo,sub,id,v,_=FILE.fullmatch(path).groups()
            v=int(v)
            other=path[:-11]+'supplement.txt'
            raw=git(repo,'cat-file','blob',blobs[path])
            sup=git(repo,'cat-file','blob',blobs[other]) if other in blobs else None
            a=validate(raw,sup,mode)
            check(id==a['id'] and v==a['version'] and y+'-'+mo==a['first_published'][:7] and (v>1 or a['subject']==sub))
            check(v not in records.setdefault(id,{}),'duplicate ID/version')
            row=new.setdefault(id,dict(repo=src['repo'],versions={}))
            check(row['repo']==src['repo'] and (not refresh or src['accepting'] or id in mapped))
            row['versions'][str(v)]=dict(path=path,sha256=sha(raw),supplement=sha(sup) if sup else None)
            a['_source']='https://github.com/'+src['owner']+'/'+src['repo']+'/blob/'+src['commit']+'/'+other
            records[id][v]=a
    for id,vs in records.items():
        check(sorted(vs)==list(range(1,len(vs)+1)),'version gap')
        for v,a in vs.items():
            check(a['first_published']==vs[1]['first_published'] and a['version_date']>=vs[max(1,v-1)]['version_date'])
            check(new[id]['versions'][str(v)]['path'].split('/')[3]==vs[1]['subject'])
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
