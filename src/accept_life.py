"""Confirm each replacement as a complete local take. Nothing overwrites a prior edition.
python src/accept_life.py lifeHQ main5 main6 gate --apply
python src/accept_life.py lastHQ courtyard terrace park rear east main2 main12 --apply
"""
from pathlib import Path
import argparse,os,sys,json,datetime
from print_film import valid,checksum
from timeline import ROOT,RECORD,REPLACED,INDEX
os.chdir(ROOT)
def confined(path):
 if path.is_symlink() or path.resolve()!=path or ROOT not in path.parents:raise ValueError(path)
 return path
def atomic(path,data):
 part=path.with_suffix('.json.new')
 with part.open('x',encoding='utf8') as fp:
  json.dump(data,fp,ensure_ascii=False,indent=1)
  fp.flush();os.fsync(fp.fileno())
 part.replace(path)
def read_take(folder,key):
 s=INDEX[key]
 expected={f'{i:04d}.png' for i in range(1,s.size+1)}
 if {p.name for p in folder.iterdir()}!=expected:raise ValueError(('incomplete take or unexpected files',key))
 checks=[]
 for name in sorted(expected):
  p=confined(folder/name)
  if not valid(p,2560,True):raise ValueError(('invalid png',key,name))
  checks.append(dict(name=name,sha256=checksum(p),bytes=p.stat().st_size))
 if len({a['sha256'] for a in checks})!=len(checks):raise ValueError(('duplicate frame',key))
 return checks
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('variant',choices=['lifeHQ','lastHQ','selectHQ','heroHQ','refineHQ','finalHQ','skyHQ','stormHQ','storyHQ','gardenHQ','cityHQ','coverHQ','masterHQ'])
 ap.add_argument('keys',nargs='+',choices=list(INDEX))
 ap.add_argument('--version',type=int,choices=range(1,10),default=1,help='A fresh namespace for retakes of earlier replacements')
 ap.add_argument('--apply',action='store_true')
 args=ap.parse_args()
 if len(set(args.keys))!=len(args.keys):raise ValueError('duplicate selection')
 save=REPLACED.copy()
 jobs=[]
 edition='v'+str(args.version) if args.version>1 else ''
 for key in args.keys:
  old=confined(ROOT/'work'/args.variant/key)
  new=confined(ROOT/'retakes'/edition/key)
  rec=confined(ROOT/'records'/('retake-'+key+('-'+edition if edition else '')+'.json'))
  selected=REPLACED.get(key)
  same=selected==new.relative_to(ROOT).as_posix()
  if edition and not selected:raise ValueError(('missing previous take',key))
  if selected and not same:
   active=selected.split('/')
   prior=1 if len(active)==2 else int(active[1][1:])
   if args.version!=prior+1:raise ValueError(('expected next revision',key,prior+1))
  if new.exists() and old.exists():raise ValueError(('ambiguous retake',key))
  source=old if old.exists() else new
  checks=read_take(source,key)
  row=dict(key=key,source=args.variant,selected=checks,acceptedUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
  if selected and not same:row['previous']=selected
  if rec.exists():
   known=json.loads(rec.read_bytes())
   if any(known[k]!=row[k] for k in ('key','source','selected')):raise ValueError(('different take',key))
  elif new.exists() or same:raise ValueError(('no receipt for existing promotion',key))
  print('verified',key,len(checks),checks[0]['sha256'][:12],checks[-1]['sha256'][:12],flush=True)
  if new.exists() and same:continue
  jobs.append((old,new,rec,row))
 if not args.apply or not jobs:return
 confined(ROOT/'retakes'/edition).mkdir(parents=True,exist_ok=True)
 for old,new,rec,row in jobs:
  if not rec.exists():atomic(rec,row)
  if old.exists():
   if old.stat().st_dev!=new.parent.stat().st_dev:raise ValueError('must be on same disk')
   old.rename(new)
  save[row['key']]=new.relative_to(ROOT).as_posix()
  print('preserved first edition, promoted',new.name,flush=True)
 original=json.loads(RECORD.read_bytes()) if RECORD.exists() else {}
 if original!=REPLACED:raise RuntimeError('edit changed during verification')
 atomic(RECORD,save)
 import subprocess
 subprocess.run([sys.executable,str(ROOT/'src/timeline.py')],check=True)
if __name__=='__main__':main()
