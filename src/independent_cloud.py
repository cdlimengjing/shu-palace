raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""V6 local+remote, short-lived L40S workers with a confirmed previous billing cycle snapshot."""
from cloud_print import *
from cloud_stage import STAGE
from pathlib import PurePosixPath
import re,subprocess as sp
dst=Path('D:/ShuPalace/JinCheng/六代正片')
ledger=DEST/'bounds'
q=dst/'queue'
# Reuse the production streaming protocol. The local filenames remain one-based.
worker=(ROOT/'src/cloud_worker.py').read_text('utf8')
worker=worker[:worker.index(' cmd=')]+""" cmd=['/opt/bl/blender','-b','-noaudio','--factory-startup','--disable-autoexec','-t','5','city.blend','--python-exit-code','1','-P','src/linux6.py','--','/tmp/prints','1920',str(samples),'texlim','economy','skip','independent',*(['blur'] if key!='lion' else []),key+':'+','.join(map(str,ids))]
"""+worker[worker.index(' log=[];'):]
worker=worker.replace("' TAKE '+key+' '","(' PRINT ' if key=='lion' else ' FRAME ')+key+' '")
exec(compile(worker,'worker6.py','exec'),globals())
st=(ROOT/'src/cloud_stage.py').read_text('utf8')
st=st[st.index('def spool('):st.index('def main(')]
st=st.replace('   n+=1;buf.clear()',"""   if k=='lion':
    contacts=Path('/tmp/prints/lion/contacts.jsonl')
    (folder/'contacts.jsonl').write_bytes(contacts.read_bytes())
   n+=1;buf.clear()""")
exec(compile(st,'spool6.py','exec'),globals())
tasks={'stove':3900,'main5':3350,'main6':3150,'lion':3000}
def mount():
 image=runtime()
 scripts='linux6 cast6_city pear5_city cast6_mount cast6_stride pear2_trace core expose indirect budget contact5_lion contact5_lion_hands contact5_lion_cast contact5_probe contact5_join perf_hands ceramics paper_rain'.split()
 files=['records/takes.json','work/triposr/v5Final/track.json','work/cast6/ind/actors.blend','work/performance/phase.json']
 phase=json.loads((ROOT/files[-1]).read_bytes())
 files+=['work/performance/'+phase[k]['source']for k in ('31C','31S')]
 files+=['src/'+k+'.py'for k in scripts]
 for path in files:
  assert (ROOT/path).is_file(),path
  image=image.add_local_file(ROOT/path,'/job/'+path)
 return image.add_local_file(ROOT/'锦城雨歇·第五版群像·分色.blend','/job/city.blend').add_local_file(DEST/'ripples.zip','/job/ripples.zip')
def previous():
 # Only replace expired Dec 13 bounds with the verified complete report for that day.
 # Any later (including concurrent) reservations keep their maximum. Never change old ledgers.
 bill=modal.Workspace.from_context().billing
 summary=bill.summary()
 cost=charge()
 rows=bill.report(start=summary.start)
 day=[r for r in rows if r.interval_start.strftime('%Y-%m-%d')=='2026-12-13']
 assert datetime.datetime.now(datetime.timezone.utc).date()>datetime.date(2026,12,16)
 files=[json.loads(f.read_bytes())for f in ledger.glob('*.json')]
 old=[r for r in files if r['started'].startswith('2026-12-13')]
 assert len(old)==9 and len(day)>=10 and all(r['app'] in {v.object_id for v in day} for r in old if 'app' in r)
 assert all(r.description.startswith('jincheng-') for r in day)
 spent=sum(float(r.cost) for r in day)
 assert abs(spent-12.44857224)<.01 and spent<=cost
 evidence=dict(day='2026-12-13',reported=spent,checked=now(),items={r.object_id:float(r.cost)for r in day},reconciled=[r['id'] for r in old])
 (q/'settled13.json').write_text(json.dumps(evidence,indent=2),'utf8')
 return max(cost,math.ceil((spent+.30)*100)/100+sum(r.get('expiredCeiling',r['reserve']) for r in files if r['month']==MONTH and r not in old))
def run6():
 runid=time.strftime('%Y%m%d-%H%M%S')+'-'+str(os.getpid())
 r=modal.Workspace.from_context().billing.rates()
 hourly=float(r['gpu_hour_cost_l40s']+5*r['cpu_hour_cost']+26*r['mem_gib_hour_cost'])*1.01
 n=sum(INDEX[k].size for k in tasks)
 bound=math.ceil((hourly*sum(sec+185 for sec in tasks.values())/3600+n*18/1024*(1.8*float(r['egress_gib_cost'])+float(r['volume_storage_gib_month_cost'])/25)+.10)*100)/100
 def preflight():
  prior=previous()
  out('6 PRECHECK',prior,hourly,bound,prior+bound,n)
  if prior+bound>CEILING-HEADROOM:raise RuntimeError('Budget guard')
  for k in tasks:assert not list((dst/'frames'/k).glob('*.png')),k
  return prior
 preflight()
 image=mount()
 if '--launch' not in sys.argv:return
 vol=modal.Volume.from_name(STAGE,create_if_missing=True)
 app=modal.App('jincheng-six-city',include_source=False)
 functions={}
 for k,sec in tasks.items():
  functions[k]=app.function(name='render_'+k,image=image,gpu='L40S',cpu=(3,5),memory=(12288,24576),min_containers=0,max_containers=1,buffer_containers=0,startup_timeout=110,scaledown_window=2,timeout=sec,retries=0,single_use_containers=True,block_network=True,serialized=True,volumes={'/print':vol})(spool)
 with modal.enable_output():
  with app.run(detach=True):
   prior=preflight()
   data=dict(month=MONTH,id=runid,started=now(),hourly=hourly,reserve=bound,stage=STAGE,app=app.app_id,prior=prior,blocks=tasks,calls={})
   path=ledger/(runid+'.json')
   with path.open('x')as fp:json.dump(data,fp,indent=2)
   calls={}
   (q/'job6.txt').write_text(runid)
   for k,sec in tasks.items():
    ids=list(range(1,INDEX[k].size+1))
    call=functions[k].spawn((runid,k,(k,ids,20,time.time()+sec-10,sec)),vol)
    data['calls'][k]=call.object_id;calls[k]=call
    path.write_text(json.dumps(data,indent=2),'utf8')
    out('launched',k,len(ids),sec,runid)
   for k,call in calls.items():
    try:out('completed',k,call.get(timeout=4160))
    except Exception as e:out('Check spool',k,str(e)[:600])
 out('end',runid);charge()
if __name__=='__main__':run6()

