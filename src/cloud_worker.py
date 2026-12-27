raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Modal Function. Only data explicitly mounted in /job can be rendered. Linux Blender 5.3."""
def print_unit(request):
 import os,sys,subprocess,time,json,zipfile,threading,queue
 from pathlib import Path
 import hashlib
 key,ids,samples,deadline,seconds=request
 start=time.time()
 deadline=min(start+seconds-13,deadline)
 if deadline-start<50:yield ('expired',key,0);return
 os.chdir('/job')
 print('GPU preflight',key,ids[0],ids[-1],flush=True)
 info=subprocess.run(['nvidia-smi','--query-gpu=name,memory.total,driver_version','--format=csv,noheader'],capture_output=True,text=True,timeout=14)
 yield ('hardware',key,info.stdout.strip())
 with zipfile.ZipFile('ripples.zip') as z:
  for i in range(1,481):
   name='water/R%04d.png'%i
   z.extract(name,'/job')
 p=Path('/tmp/prints')/key
 cmd=['/opt/bl/blender','-b','-noaudio','--factory-startup','--disable-autoexec','-t','5','JinCheng-150.blend','--python-exit-code','1','-P','src/linux_take.py','--','/tmp/prints','2560',str(samples),key,'slice',','.join(map(str,ids))]
 log=[]; events=queue.Queue()
 proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace',bufsize=1)
 def collect():
  for line in proc.stdout:
   line=line.strip()
   if not line:continue
   log.append(line)
   if len(log)>42:log.pop(0)
   if 'SHU' in line or 'Error' in line or 'No such' in line or 'not found' in line or 'Linux53' in line:
    print(line,flush=True)
    events.put(line)
  events.put(None)
 thread=threading.Thread(target=collect,daemon=True);thread.start()
 seen=[]
 try:
  while time.time()<deadline-3:
   try:msg=events.get(timeout=1)
   except queue.Empty:continue
   if msg is None:break
   if 'Linux53' in msg:yield ('device',key,msg)
   if ' TAKE '+key+' ' in msg:
    i=int(msg.split(' TAKE '+key+' ')[1].split()[0])
    assert i in ids and i not in seen
    raw=(p/('%04d.png'%i)).read_bytes()
    assert 20_000<len(raw)<15*1024*1024
    seen.append(i)
    part=1024*1024
    for off in range(0,len(raw),part):
     yield ('packet',key,i,off,raw[off:off+part])
    yield ('frame',key,i,len(raw),hashlib.sha256(raw).hexdigest(),msg,round(time.time()-start,3))
   if len(seen)>0 and len(seen)<len(ids):
    avg=(time.time()-start)/len(seen)
    if time.time()+min(30,avg*.95)>deadline-6:break
 finally:
  if proc.poll() is None:
   proc.terminate()
   try:proc.wait(timeout=4)
   except subprocess.TimeoutExpired:proc.kill()
  thread.join(timeout=2)
 yield ('end',key,len(seen),proc.returncode,round(time.time()-start,3),log[-24:] if len(ids)!=len(seen) else [])
