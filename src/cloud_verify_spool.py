raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Offline hashes plus read-only Modal spool inventory by default. No GPU calls.
A second, explicit --release repeats the complete audit and requires the same inventory as before.
It can only release the temporary private JinCheng spool. It never accepts a volume name as input."""
import sys,os,json,hashlib,re,datetime,subprocess,shutil
from pathlib import Path,PurePosixPath
import modal
from print_film import valid,checksum
root=Path(__file__).resolve().parents[1]
STAGE='ARCHIVED_NO_VOLUME'
cloud=root/'work/cloud'
ledger=cloud/'bounds'
outdir=cloud/'conform'
outdir.mkdir(exist_ok=True)
infofile=outdir/'inventory.json'
def collect():
 jobs={};receipts={};files={}
 for f in sorted(ledger.glob('*.json')):
  d=json.loads(f.read_bytes())
  if d.get('stage')!=STAGE:continue
  job=f.stem
  assert job==d['id'] and re.fullmatch(r'\d{8}-\d{6}-\d+',job)
  jobs[job]=d
  permitted={}
  for desc in d['args']['blocks']:
   key,n,limit=desc.split(':')
   assert key in d['calls']
   start,end=map(int,n.split('-'));permitted[key]=range(start,end+1)
  p=next(ledger.glob(job+'*download.*'))
  for ln in p.read_text(encoding='utf8').splitlines():
   a=json.loads(ln)
   k,i=a['key'],a['frame']
   assert a['job']==job and i in permitted[k] and re.fullmatch('[a-f0-9]{64}',a['sha256'])
   path=f"{job}/{k}/{i:04d}-{a['sha256']}.png"
   assert path not in receipts or a==receipts[path]
   receipts[path]=a
 assert len(jobs)>0
 print(len(jobs),'jobs;',len(receipts),'receipts',flush=True)
 client=modal.Volume.from_name(STAGE)
 entries=client.listdir('/',recursive=True)
 markers={};unknown=[];missing=[];used=0;checkedtheirs=0
 for e in sorted(entries,key=lambda p:p.path):
  p=PurePosixPath(e.path.lstrip('/'))
  if not p.parts:continue
  if len(p.parts)==1 and p.name in jobs:continue
  if len(p.parts)==2 and p.parts[0] in jobs and p.name in jobs[p.parts[0]]['calls']:continue
  if len(p.parts)!=3 or p.parts[0] not in jobs or p.parts[1] not in jobs[p.parts[0]]['calls']:
   unknown.append('foreign entry');continue
  j,k,fn=p.parts
  if fn=='done.json':
   body=b''.join(client.read_file('/'+p.as_posix()))
   r=json.loads(body)
   assert isinstance(r['saved'],int)
   marker=outdir/f'{j}-{k}-done.json'
   if not marker.exists():marker.write_bytes(body)
   assert marker.read_bytes()==body
   markers[(j,k)]=r['saved']
   continue
  if p.as_posix() not in receipts:
   unknown.append('entry without receipt');continue
  rc=receipts[p.as_posix()]
  i=rc['frame']
  name=f'{i:04d}.png'
  paths=[root/'extra'/k/name,root/'work/previous'/k/name,cloud/k/name,cloud/jobs[j]['args']['variant']/k/name]
  ours=next((f for f in paths if f.exists() and f.resolve()==f and root in f.parents and f.stat().st_size==e.size and checksum(f)==rc['sha256'] and valid(f,2560,True)),None)
  if not ours:missing.append((k,i));continue
  used+=e.size;checkedtheirs+=1
  files[p.as_posix()]=[ours.relative_to(root).as_posix(),e.size]
 print(len(entries),'entries, verified locally',checkedtheirs,'PNGs',used,'bytes,',len(markers),'completion records',flush=True)
 print('unrecognised',len(unknown),'missing',len(missing),missing[:4],flush=True)
 assert not unknown and not missing and set(files)==set(receipts)
 for job,d in jobs.items():
  for k in d['calls']:
   n=sum(1 for p in files if p.startswith(job+'/'+k+'/'))
   if (job,k) in markers:assert markers[job,k]==n,(k,n,markers[job,k])
   elif n:raise RuntimeError('missing completion marker for '+k)
 # Confirm the project GPU calls are stopped and no running project app will use the spool.
 exe=shutil.which('modal')
 ls=json.loads(subprocess.check_output([exe,'app','list','--json']))
 for row in ls:
  if row.get('app_id') in [a.get('app') for a in jobs.values()] or row.get('description','').startswith('jincheng'):
   assert row['state'].lower() in ('stopped','disabled') and int(row.get('tasks') or 0)==0
 inv={'spool':STAGE,'projects':len(jobs),'count':len(files),'storageBytes':used,'markers':len(markers),'paths':files}
 releases={'audit_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'jobs':len(jobs),'pngs':len(files),'storage_bytes':used,'done_files':len(markers),'crc_sha256':True,'project_gpu_active':False}
 if '--release' in sys.argv:
  if not infofile.exists() or json.loads(infofile.read_bytes())!=inv:raise RuntimeError('run the read-only audit first')
  if len(client.listdir('/',recursive=True))!=len(entries):raise RuntimeError('remote list changed')
  modal.Volume.objects.delete(STAGE)
  try:
   modal.Volume.from_name(STAGE).listdir('/')
  except modal.exception.NotFoundError:
   releases['temp_volume_removed']=True
  else:raise RuntimeError('unable to verify removal')
 else:
  infofile.write_text(json.dumps(inv,ensure_ascii=False,indent=1),encoding='utf8')
  releases['temp_volume_removed']=False
 (root/'records/spool.json').write_text(json.dumps(releases,ensure_ascii=False,indent=1),encoding='utf8')
 print(releases,flush=True)
if __name__=='__main__':collect()
