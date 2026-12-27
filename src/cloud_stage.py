raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Short-lived GPU calls and a named private spool on Modal. Downloading is independent from rendering.
Start only after a live ledger check. No unbounded resubmission, no persistent app or service.
"""
from cloud_print import *
exec(compile((ROOT/'src/cloud_worker.py').read_text(encoding='utf8'),'cloud_worker.py','exec'),globals())
STAGE='ARCHIVED_NO_VOLUME'
def spool(request,volume):
 import time,os,json,hashlib
 from pathlib import Path
 task,take,spec=request
 # Store verified PNGs in a unique spool under the temporary job id.
 folder=Path('/print')/task/take
 folder.mkdir(parents=True,exist_ok=True)
 def commit():
  volume.commit()
 buf=bytearray();n=0;messages=[]
 for m in print_unit(spec):
  if m[0]=='packet':
   assert m[1]==take and len(buf)==m[3]
   buf.extend(m[4])
  elif m[0]=='frame':
   _,k,i,length,sha,log,elapsed=m
   assert k==take and len(buf)==length and hashlib.sha256(buf).hexdigest()==sha
   f=folder/f'{i:04d}-{sha}.png'
   if not f.exists():
    tmp=folder/f'{i:04d}.part'
    tmp.write_bytes(buf);os.replace(tmp,f)
   n+=1;buf.clear()
   if n==1 or n%5==0:commit()
   print('STAGED',k,i,round(elapsed,2),flush=True)
  else:messages.append(m)
 info={'saved':n,'events':messages}
 (folder/'done.json').write_text(json.dumps(info))
 commit()
 return info

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--blocks',nargs='+',required=True,help='shot:first-last:seconds each')
 ap.add_argument('--check',action='store_true')
 ap.add_argument('--variant',default='')
 a=ap.parse_args()
 blocks=[(*shots(spec.rsplit(':',1)[0]),int(spec.rsplit(':',1)[1])) for spec in a.blocks]
 ids=[(k,i) for k,r,spp,sec in blocks for i in r]
 if len(ids)!=len(set(ids)) or len({k for k,*_ in blocks})!=len(blocks) or not 1<=len(blocks)<=6:raise ValueError('overlap')
 if any(not 140<=sec<=4150 for _,_,_,sec in blocks):raise ValueError('duration')
 runid=time.strftime('%Y%m%d-%H%M%S')+'-'+str(os.getpid())
 ledger=DEST/'bounds';ledger.mkdir(parents=True,exist_ok=True)
 limit=ledger/(runid+'.json')
 if a.variant and not a.variant.isalnum():raise ValueError('variant')
 for k,i in ids:
  if not a.variant and ((DEST/k/f'{i:04d}.png').exists() or INDEX[k].path(i).exists()):raise ValueError((k,i,'already local'))
 def past():
  return sum(r.get('expiredCeiling',r['reserve']) for r in (json.loads(f.read_bytes()) for f in ledger.glob('*.json')) if r['month']==MONTH)
 if a.check:out(runid,[(k,len(r),spp,sec) for k,r,spp,sec in blocks],past());return
 billing=modal.Workspace.from_context().billing
 cost=charge()
 rates=billing.rates()
 hourly=float(rates['gpu_hour_cost_l40s']+5*rates['cpu_hour_cost']+26*rates['mem_gib_hour_cost'])*1.01
 # A day of spool cost even though the buffer will be released as soon as the download is checked.
 nbytes=len(ids)*18/1024
 variable=nbytes*(1.8*float(rates['egress_gib_cost'])+float(rates['volume_storage_gib_month_cost'])/25)
 bound=math.ceil((hourly*sum(sec+185 for k,r,spp,sec in blocks)/3600+variable+.05)*100)/100
 def check():
  if max(cost,past())+bound>CEILING-HEADROOM:raise RuntimeError('Budget guard')
 check()
 out('preflight L40S',runid,'hourly',round(hourly,4),'prior bounds',past(),'proposed maximum',bound,'blocks',a.blocks)
 image=runtime()
 names=['JinCheng-150.blend','records/takes.json']+['src/'+x+'.py' for x in ('core','puddles','budget','streetlife','expose','linux_take')]
 if a.variant:names+=['src/'+a.variant+'.py']
 for f in names:image=image.add_local_file(ROOT/f,'/job/'+f)
 image=image.add_local_file(DEST/'ripples.zip','/job/ripples.zip')
 vol=modal.Volume.from_name(STAGE,create_if_missing=True)
 app=modal.App('jincheng-spool',include_source=False)
 functions={}
 for k,seq,spp,sec in blocks:
  functions[k]=app.function(name='render_'+k,image=image,gpu='L40S',cpu=(3,5),memory=(12288,24576),min_containers=0,max_containers=1,buffer_containers=0,startup_timeout=110,scaledown_window=2,timeout=sec,retries=0,single_use_containers=True,block_network=True,serialized=True,volumes={'/print':vol},env={'SHU_VARIANT':a.variant})(spool)
 with modal.enable_output():
  with app.run(detach=True):
   cost=charge();check()
   info=dict(month=MONTH,id=runid,started=now(),args=vars(a),meteredBefore=cost,hourly=hourly,reserve=bound,stage=STAGE,calls={},app=app.app_id)
   with limit.open('x') as f:json.dump(info,f,indent=2)
   calls={}
   for k,seq,spp,sec in blocks:
    ticket=(runid,k,(k,seq,spp,time.time()+sec-10,sec))
    call=functions[k].spawn(ticket,vol)
    info['calls'][k]=call.object_id;calls[k]=call
    limit.write_text(json.dumps(info,indent=2))
    out('launched',k,len(seq),'max seconds',sec)
   for k,call in calls.items():
    try:out('completed',k,call.get(timeout=4410))
    except Exception as e:out('Check spool',k,type(e).__name__,str(e)[:200])
 out('end',runid);charge()
if __name__=='__main__':main()
