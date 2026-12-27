raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Read the render spool independently of GPU calls. Verify the remote digest and every PNG chunk."""
import sys,os,argparse,time,json,re,hashlib,concurrent.futures,threading
from pathlib import Path,PurePosixPath
import modal
from cloud_stage import STAGE,DEST,ROOT,shots,out,charge,valid
from print_film import checksum
os.chdir(ROOT)
ap=argparse.ArgumentParser()
ap.add_argument('job')
ap.add_argument('--workers',type=int,choices=range(1,7),default=4)
ap.add_argument('--wait',type=int,default=0)
a=ap.parse_args()
if not re.fullmatch('[0-9-]+',a.job):raise ValueError('job')
ledger=DEST/'bounds'
info=json.loads((ledger/(a.job+'.json')).read_bytes())
assert info['stage']==STAGE
wants={(k,i) for spec in info['args']['blocks'] for k,seq,_ in [shots(spec.rsplit(':',1)[0])] for i in seq}
variant=info['args']['variant']
stage=DEST if not variant else DEST/variant
def dest(k,i):return stage/k/f'{i:04d}.png'
client=modal.Volume.from_name(STAGE)
mutex=threading.Lock()
record=ledger/(a.job+('-'+variant+'-download.log' if variant else '-download.ndjson'))
def fetch(job):
 (k,i),(path,sha)=job
 target=dest(k,i)
 target.parent.mkdir(parents=True,exist_ok=True)
 part=target.with_suffix('.'+a.job+'.fetch')
 if target.exists():
  if valid(target,2560,True) and checksum(target)==sha:return True
  raise ValueError('existing file disagrees with hash, refusing to overwrite')
 for attempt in range(3):
  try:
   with part.open('wb') as fp:
    for buf in client.read_file(path):
     fp.write(buf)
     if fp.tell()>16*1024*1024:raise ValueError('unexpected file size')
   if checksum(part)!=sha or not valid(part,2560,True):raise ValueError('invalid stream')
   with mutex:
    if target.exists():raise ValueError('destination conflict')
    d=dict(key=k,frame=i,sha256=sha,job=a.job)
    with record.open('a',encoding='utf8') as f:f.write(json.dumps(d)+'\n')
    part.rename(target)
    print('CRC+SHA',k,i,target.stat().st_size,flush=True)
   return True
  except Exception as e:
   out('Retry download',k,i,type(e).__name__,attempt)
   if attempt<2:time.sleep(1.4*(attempt+1))
 return False
def scan():
 available={}
 finished=set()
 entries=client.listdir('/'+a.job,recursive=True)
 for entry in entries:
  name=PurePosixPath(entry.path)
  if len(name.parts)<2:continue
  key=name.parent.name
  if name.name=='done.json':finished.add(key)
  match=re.fullmatch(r'([0-9]{4})-([a-f0-9]{64})\.png',name.name)
  if not match:continue
  i=int(match.group(1))
  if (key,i) not in wants:raise ValueError(('wrong frame',key,i))
  available[(key,i)]=('/'+entry.path.lstrip('/'),match.group(2))
 return available,finished
def missing():return sorted(x for x in wants if not valid(dest(*x),2560))
start=time.monotonic()
errors=0;failed={};last=None;jobs=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
 while True:
  try:
   todo=missing()
   if not todo:break
   available,finished=scan()
   jobs=[(x,available[x]) for x in todo if x in available and failed.get(x,0)<2]
   status=(len(wants)-len(todo),len(wants),len(available),sorted(finished))
   if status!=last:out('downloaded/needed/available/completed',status);last=status
   if jobs:
    for job,ok in zip(jobs,pool.map(fetch,jobs)):
     if not ok:failed[job[0]]=1+failed.get(job[0],0)
   if not missing():break
   if not jobs and all(k in finished for k,i in todo):break
   errors=0
  except Exception as e:
   errors+=1
   out('list error',type(e).__name__)
   if errors>=5:raise
  if time.monotonic()-start>a.wait:break
  if not jobs or errors:time.sleep(15)
todo=missing()
out('verified locally',len(wants)-len(todo),'of',len(wants),'pending',todo[:15],'elapsed',round(time.monotonic()-start,2))
if todo:sys.exit(3)
