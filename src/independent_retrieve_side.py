raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
from independent_side import *
import threading
from print_film import checksum
task=(q/'job6side.txt').read_text('utf8').strip()
assert re.fullmatch('[0-9-]+',task)
info=json.loads((ledger/(task+'.json')).read_bytes())
assert info['blocks']==tasks and info['stage']==STAGE
v=modal.Volume.from_name(STAGE)
lock=threading.Lock()
def read_one(z):
 name,src,sha=z
 k,i=name
 folder=dst/'frames'/k
 folder.mkdir(exist_ok=True,parents=True)
 target=folder/f'{i:04d}.png'
 if target.exists():
  assert valid(target,1920,True) and checksum(target)==sha
  return name
 tmp=target.with_suffix('.fetch')
 for count in range(3):
  try:
   with tmp.open('wb') as fp:
    for chunk in v.read_file(src):
     fp.write(chunk)
     if fp.tell()>16*1024**2:raise ValueError('oversize')
   assert valid(tmp,1920,True) and checksum(tmp)==sha
   assert not target.exists()
   tmp.rename(target)
   with lock:
    with (q/(task+'.ndjson')).open('a')as f:f.write(json.dumps([k,i,sha])+'\n')
   return name
  except Exception as ex:
   out('Retry',name,type(ex).__name__)
   time.sleep(2)
 return None
def check():
 start=time.time()
 expected={(k,i) for k in tasks for i in range(1,INDEX[k].size+1)}
 complete=set();last=None;fail=0
 with concurrent.futures.ThreadPoolExecutor(max_workers=5)as pool:
  while time.time()-start<5500:
   try:
    wanted=[];finished=set();qa=None
    for entry in v.listdir('/'+task,recursive=True):
     path=PurePosixPath(entry.path)
     if len(path.parts)<2:continue
     k=path.parent.name
     if path.name=='done.json':finished.add(k)
     if k=='side' and path.name=='contacts.jsonl':qa='/'+entry.path.lstrip('/')
     m=re.fullmatch(r'([0-9]{4})-([a-f0-9]{64})\.png',path.name)
     if not m:continue
     name=k,int(m[1])
     assert name in expected
     if name not in complete:wanted.append((name,'/'+entry.path.lstrip('/'),m[2]))
    if qa:
     body=b''.join(v.read_file(qa))
     test=[json.loads(line)for line in body.splitlines() if line.strip()]
     assert 0<len(test)<=480 and all(1<=r['frame']<=120 for r in test)
     base=dst/'frames/side';base.mkdir(parents=True,exist_ok=True)
     mesh=b''.join(v.read_file(qa.replace("contacts.jsonl","body.jsonl")))
     tested=dict(json.loads(row) for row in mesh.splitlines() if row.strip())
     assert len(tested)==len(test)
     (base/'body.cloud').write_bytes(mesh)
     (base/'body.cloud').replace(base/'body.jsonl')
     (base/'contacts.cloud').write_bytes(body)
     (base/'contacts.cloud').replace(base/'contacts.jsonl')
    if wanted:complete.update(x for x in pool.map(read_one,wanted) if x)
    state={k:sum(a==k for a,i in complete)for k in tasks}
    if last!=state:
     last=state;out('CRC+SHA verified',len(complete),state,finished)
    if complete==expected and finished==set(tasks):break
    if not wanted and finished==set(tasks):break
    fail=0
   except Exception as e:
    out('Fetching',type(e).__name__,str(e)[:160]);fail+=1
    if fail>30:raise
   time.sleep(10)
 out('Final',len(complete),'of',len(expected))
 if complete!=expected:sys.exit(3)
check()

