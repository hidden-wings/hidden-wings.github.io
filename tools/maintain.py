"""Plan catalog changes against an exact local commit or issue an all-version notice."""
from catalog import *
import argparse,shutil

def tempcatalog(cat,parent):
    for f in cat.rglob('*'):
        check(not f.is_symlink() and f.resolve()==f.absolute())
    return shutil.copytree(cat,Path(parent)/'catalog')
def notice(cat,id,status,reason,when):
    check(re.fullmatch(ID,id,re.ASCII) and status in ['hold','withdrawn'] and reason in ['review','request','rights'])
    when=date(when)
    prior=notices(cat)
    if id in prior:
        check(prior[id]['status']=='hold' and status=='withdrawn')
        versions=prior[id]['versions']
        old=cat/'notices'/prior[id]['date'][:4]/(id+'.json')
    else:
        paths=list((cat/'records').glob('*/*/'+id+'.json'))
        check(len(paths)==1,'unknown or ambiguous ID')
        old=paths[0]
        versions=sorted(map(int,read(old)['versions']))
        check(versions==list(range(1,len(versions)+1)))
    dest=cat/'notices'/when[:4]/(id+'.json')
    save(dest,dict(id=id,versions=versions,status=status,reason=reason,date=when))
    if old!=dest:old.unlink()
    print(status,id,'versions',versions)
def pin(cat,sources,repo,commit):
    check(re.fullmatch('[0-9a-f]{40}',commit) and repo in CFG['sources'])
    locks=read(cat/'sources.lock.json')
    matched=[s for s in locks if s['repo']==repo]
    check(len(matched)==1)
    print('pin',repo,matched[0]['commit'],'->',commit)
    matched[0]['commit']=commit
    save(cat/'sources.lock.json',locks)
    scan(cat,sources,refresh='apply')
    scan(cat,sources)
def transaction(cat,sources,args):
    with tempfile.TemporaryDirectory(dir=cat.parent,prefix='.tmp-') as temp:
        trial=tempcatalog(cat,temp)
        if args.notice:notice(trial,args.notice,args.status,args.reason,args.date)
        else:pin(trial,sources,args.repo,args.commit)
        notices(trial)
        if args.apply:
            old=Path(temp)/'before'
            cat.rename(old)
            try:trial.rename(cat)
            except Exception:
                old.rename(cat)
                raise
        else:print('Preview only. Inspect Git diff after --apply. No push performed.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--repo')
    group.add_argument('--notice')
    p.add_argument('--status',choices=['hold','withdrawn'])
    p.add_argument('--reason',choices=['review','request','rights'])
    p.add_argument('--date')
    p.add_argument('--commit')
    p.add_argument('--apply',action='store_true')
    transaction(ROOT/'catalog',ROOT.parent,p.parse_args())
