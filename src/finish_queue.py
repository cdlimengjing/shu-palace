"""Local sequential rendering. Wait only for the in-progress bridge render when requested.
No duplicate GPU jobs. Resumable in either phase by running the same command again."""
import os,sys,time,subprocess,hashlib,json,datetime,pathlib,argparse
from timeline import ROOT,CUT,EXTRA,INDEX
from print_film import stamp,valid,checksum
os.chdir(ROOT)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--bridge-log',default='')
 p.add_argument('--width',type=int,default=2560,choices=[2560,3840])
 p.add_argument('--bridge-wait-minutes',type=int,default=108)
 p.add_argument('--city-only',action='store_true')
 p.add_argument('--exclude',nargs='*',default=[])
 args=p.parse_args()
 if not pathlib.Path('JinCheng-150.blend').exists():raise FileNotFoundError('JinCheng-150.blend')
 if args.bridge_log:
  path=pathlib.Path(args.bridge_log)
  start=time.monotonic()
  while True:
   last=path.read_text(encoding='utf-8',errors='replace').strip().splitlines()[-1]
   if 'PRINT_DONE' in last:break
   newest=max((j for j in range(1129,1249) if valid(ROOT/'frames'/('%04d.png'%j))),default=0)
   if 'Error:' in last or time.monotonic()-start>args.bridge_wait_minutes*60:raise RuntimeError('verify bridge log '+last)
   stamp('Bridge writer active, last complete '+str(newest))
   time.sleep(45)
  if not all(valid(ROOT/'frames'/('%04d.png'%i),3840,True) for i in range(1129,1249)):
   raise RuntimeError('bridge frames missing')
 stamp('Final aerial and extra cameras. Scene '+checksum('JinCheng-150.blend'))
 # Preserve the verified primary frames. All secondary takes use local numbers.
 jobs=[('finalcity',['src/print_film.py','--shots','12','--width','3840','--samples','28','--scene','JinCheng-150.blend','--extended'])]
 if not args.city_only:
  queue=['street','bridge','stove','market','fruit','craft','east','lion','side','gate','courtyard','column','bracket','painting','throne','library','rear','park','terrace']
  assert len(queue)==len(EXTRA) and set(queue)==set(s.key for s in EXTRA)
  queue=[k for k in queue if k not in args.exclude]
  if queue:jobs.append(('second',['src/second_unit.py','--width',str(args.width),'--keys',*queue]))
 for logn,cmd in jobs:
  stamp(' '.join(cmd))
  with open('work/'+logn+'.log','a',encoding='utf8') as fp:
   result=subprocess.run([sys.executable,'-u',*cmd],env=dict(os.environ,PYTHONIOENCODING='utf-8'),stdout=fp,stderr=subprocess.STDOUT)
   if result.returncode:raise RuntimeError(logn+' exited '+str(result.returncode))
  stamp('finished '+logn)
 if not args.city_only and not args.exclude:subprocess.run([sys.executable,'src/second_unit.py','--verify'],check=True)
 stamp('ALL SEQUENCES DONE')
if __name__=='__main__':main()
