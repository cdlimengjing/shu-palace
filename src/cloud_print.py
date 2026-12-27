raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Budgeted second unit. Temporary app, one generator per assigned block, no retry on input failure.
python src/cloud_print.py --gpu L40S --seconds 300 --blocks terrace:1,2,3
Never schedules an unbounded queue, changes workspace settings or writes the local production sequence.
"""
from pathlib import Path
from decimal import Decimal
import argparse,os,time,sys,json,hashlib,datetime,concurrent.futures,math,threading
from timeline import ROOT,INDEX
from print_film import valid
import modal
from cloud_image import runtime
exec(compile((ROOT/'src/cloud_worker.py').read_text(encoding='utf8'),'cloud_worker.py','exec'),globals())
os.chdir(ROOT)
DEST=ROOT/'work/cloud'
MONTH='2026-12'
CEILING=28.0
HEADROOM=2.5
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def out(*x):print(now(),*x,flush=True)
def shots(block):
 k,expr=block.split(':')
 s=INDEX[k]
 if s.base:raise ValueError('primary excluded')
 ids=[]
 for bit in expr.split(','):
  pair=list(map(int,bit.split('-')))
  if len(pair)>2 or not 1<=pair[0]<=pair[-1]<=s.size:raise ValueError(block)
  ids.extend(range(pair[0],pair[-1]+1))
 if len(ids)!=len(set(ids)):raise ValueError('duplicates')
 return k,ids,{'food':32,'bank':26,'interior':34,'col':28,'park':28,'sky':24,'street':24}.get(s.setup,26)
def charge():
 b=modal.Workspace.from_context().billing.summary()
 if b.start.strftime('%Y-%m')!=MONTH or b.billed_cost>0:raise RuntimeError('wrong cycle or positive bill')
 out('metered',b.metered_cost,'billed',b.billed_cost)
 return float(b.metered_cost)
def run():
 ap=argparse.ArgumentParser()
 ap.add_argument('--gpu',choices=['L4','A10','L40S','RTX-PRO-6000'],default='L40S')
 ap.add_argument('--seconds',type=int,required=True)
 ap.add_argument('--blocks',nargs='+',required=True)
 ap.add_argument('--check',action='store_true')
 args=ap.parse_args()
 blocks=[shots(b) for b in args.blocks]
 ids=[(k,i) for k,r,_ in blocks for i in r]
 if len(set(ids))!=len(ids):raise ValueError('double assignment')
 if not 1<=len(blocks)<=6 or not 90<=args.seconds<=5400:raise ValueError('bound')
 for k,i in ids:
  if (DEST/k/f'{i:04d}.png').exists() or INDEX[k].path(i).exists():raise ValueError(('existing',k,i))
 label={'A10':'a10g','RTX-PRO-6000':'rtx6000'}.get(args.gpu,args.gpu.lower())
 runid=time.strftime('%Y%m%d-%H%M%S')+'-'+str(os.getpid())
 ledger=DEST/'bounds';ledger.mkdir(parents=True,exist_ok=True)
 limit=ledger/(runid+'.json')
 def past():
  return sum(r['reserve'] for r in (json.loads(f.read_bytes()) for f in ledger.glob('*.json')) if r['month']==MONTH)
 if args.check:out(len(blocks),args.gpu,len(ids),'frames reserved',past());return
 cost=charge()
 rates=modal.Workspace.from_context().billing.rates()
 hourly=1.01*float(rates['gpu_hour_cost_'+label]+5*rates['cpu_hour_cost']+26*rates['mem_gib_hour_cost'])
 bound=math.ceil((hourly*len(blocks)*(args.seconds+170)/3600+float(rates['egress_gib_cost'])*len(ids)*18/1024+.035)*100)/100
 def budget():
  if max(cost,past())+bound>CEILING-HEADROOM:raise RuntimeError('Not enough headroom for the WHOLE batch')
 budget()
 out('per hour max',round(hourly,4),'reserve',bound,'past reserved',past(),'new',args.blocks)
 img=runtime()
 names=['JinCheng-150.blend','records/takes.json']+['src/'+x+'.py' for x in ('core','puddles','budget','streetlife','expose','linux_take')]
 for f in names:img=img.add_local_file(ROOT/f,'/job/'+f)
 img=img.add_local_file(DEST/'ripples.zip','/job/ripples.zip')
 app=modal.App('jincheng-second-unit',include_source=False)
 gpu=app.function(image=img,gpu=args.gpu,cpu=(3,5),memory=(12288,24576),min_containers=0,max_containers=len(blocks),buffer_containers=0,
  startup_timeout=100,scaledown_window=2,timeout=args.seconds,single_use_containers=True,block_network=True,
  is_generator=True,serialized=True)(print_unit)
 def collect(job):
  key,seq,spp=job;count=0;buf=bytearray()
  for res in gpu.remote_gen((key,seq,spp,deadline,args.seconds)):
   if res[0]=='packet':
    if res[1]!=key or res[2] not in seq or len(buf)!=res[3] or len(buf)>15*1024**2:raise ValueError('bad packet')
    buf.extend(res[4]);continue
   if res[0]!='frame':out(*res);continue
   _,k,i,length,sha,log,elapsed=res
   raw=bytes(buf);buf.clear()
   if len(raw)!=length:raise ValueError('truncated')
   if k!=key or i not in seq or hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('bad return')
   folder=DEST/k;folder.mkdir(exist_ok=True)
   tmp=folder/f'{i:04d}.{runid}.tmp';final=folder/f'{i:04d}.png'
   tmp.write_bytes(raw)
   if not valid(tmp,2560,True):raise ValueError('bad PNG')
   if final.exists():raise ValueError('unexpected existing render')
   tmp.rename(final);count+=1
   with (ledger/(runid+'-'+key+'-'+str(seq[0])+'.ndjson')).open('a',encoding='utf8') as f:
    f.write(json.dumps(dict(key=k,frame=i,sha256=sha,time=elapsed,log=log),ensure_ascii=False)+'\n')
   out('ok',k,i,len(raw),elapsed,log)
  return count
 with modal.enable_output():
  with app.run():
   cost=charge();budget()
   t0=time.time()
   deadline=t0+args.seconds-7
   info=dict(month=MONTH,id=runid,started=now(),args=vars(args),meteredBefore=cost,hourly=hourly,reserve=bound,expires=deadline)
   with limit.open('x') as f:json.dump(info,f,indent=2)
   out('bounded launch',len(blocks),'blocks',len(ids),'frames max',args.seconds,'seconds')
   with concurrent.futures.ThreadPoolExecutor(max_workers=len(blocks)) as pool:
    results=list(pool.map(collect,blocks))
   out('recorded',sum(results),'of',len(ids),'elapsed',round(time.time()-t0,2))
 charge()
 if len(ids)!=sum(results):sys.exit(3)
if __name__=='__main__':run()
