"""Promote verified full takes into the edit. Preserve the previous edition; never merge directories.
After the renderer and downloader have exited: python src/accept_take.py terrace stove fruit --apply
"""
from pathlib import Path
import sys,os,json,hashlib,argparse,datetime,time
from timeline import ROOT,INDEX
from print_film import valid,checksum
os.chdir(ROOT)
cloud=ROOT/'work/cloud'
variants={'terrace':'handfinish','stove':'handfinish','fruit':'refined','gate':'threshold','column':'threshold'}
def cloud_status(key,variant):
    result={}
    for f in (cloud/'bounds').glob('*-'+variant+'-download.log'):
        for row in f.read_text(encoding='utf-8').splitlines():
            if not row:continue
            a=json.loads(row)
            if a['key']!=key: continue
            assert f.name==a['job']+'-'+variant+'-download.log'
            ledger=json.loads((cloud/'bounds'/(a['job']+'.json')).read_bytes())
            assert ledger['args']['variant']==variant and key in ledger['calls']
            i=a['frame']
            if i in result and result[i]!=a:raise ValueError(('inconsistent record',i))
            result[i]=a
    return result

def inspect(key,origin,require_all=True,match=False,local=()):
    seq=INDEX[key];variant=variants[key]
    stamps=cloud_status(key,variant) if match else {}
    report=[];missing=[]
    for j in range(1,seq.size+1):
        f=origin/f'{j:04d}.png'
        if not f.is_file():
            missing.append(j)
            continue
        if f.is_symlink() or f.resolve().parent!=origin or not valid(f,2560,True):
            raise ValueError(('invalid frame',f))
        sha=checksum(f)
        if match:
            if j in local:
                if j in stamps:raise ValueError(('was received from cloud',j))
            elif j not in stamps or sha!=stamps[j]['sha256']:
                raise ValueError(('no matching verified cloud receipt',f))
        report.append(dict(frame=j,sha256=sha,bytes=f.stat().st_size,source=stamps.get(j,{}).get('job','local')))
    if len({d['sha256'] for d in report})!=len(report):raise ValueError('duplicate frame')
    print(key,origin,len(report),'of',seq.size,'missing',missing[:8],flush=True)
    if require_all:
        if missing:raise ValueError('incomplete')
        if {f.name for f in origin.iterdir()}!={f'{i:04d}.png' for i in range(1,seq.size+1)}:raise ValueError('unexpected files in '+str(origin))
    return report

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='+',choices=variants)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--onsite',action='store_true',help='Re-rendered on local workstation into work/refined')
    parser.add_argument('--local',type=int,nargs='*',default=[],help='only for explicitly re-rendered missing cloud frames')
    opt=parser.parse_args()
    if opt.local and len(opt.keys)!=1:raise ValueError('one shot only for fallback')
    for key in opt.keys:
        variant='refined' if opt.onsite else variants[key]
        iscloud=variant!='refined'
        src=(cloud/variant if iscloud else ROOT/'work'/variant)/key
        dest=ROOT/'extra'/key
        backup=ROOT/'work/previous'/key
        rec=ROOT/'records'/('edition-'+key+'.json')
        assert all(x.resolve()==x and ROOT in x.parents for x in (src,dest,backup,rec))
        if not src.exists() and dest.exists() and rec.exists():
            values=json.loads(rec.read_bytes())
            found=inspect(key,dest,True,iscloud,values['local'])
            if values['selected']!=found:raise ValueError('accepted files changed')
            continue
        choices=inspect(key,src,opt.apply,iscloud,opt.local)
        if not opt.apply:continue
        if backup.exists() or rec.exists():raise ValueError('edition already exists')
        if (key=='terrace')==dest.exists():raise ValueError('unexpected destination state')
        if src.stat().st_dev!=dest.parent.stat().st_dev:raise ValueError('needs same filesystem')
        previous=[]
        if dest.exists():
            previous=inspect(key,dest)
            backup.parent.mkdir(exist_ok=True)
            dest.rename(backup)
        try:
            src.rename(dest)
        except BaseException:
            if previous and not dest.exists():backup.rename(dest)
            raise
        out=dict(key=key,variant=variant,local=opt.local,selected=choices,previous=previous,
                 acceptedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
        with rec.open('x',encoding='utf-8') as fp:json.dump(out,fp,ensure_ascii=False,indent=1)
        print('ACCEPTED',key,len(choices),'prior take preserved',len(previous),flush=True)
if __name__=='__main__':main()
