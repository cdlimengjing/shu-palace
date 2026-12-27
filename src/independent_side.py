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
worker=worker[:worker.index(' cmd=')]+""" cmd=['/opt/bl/blender','-b','-noaudio','--factory-startup','--disable-autoexec','-t','5','side.blend','--python-exit-code','1','-P','src/linux6_side.py','--',key,','.join(map(str,ids)),'1920',str(samples),'/tmp/prints','independent','auditbody']
"""+worker[worker.index(' log=[];'):]
worker=worker.replace("' TAKE '+key+' '","(' PRINT ' if key=='side' else ' FRAME ')+key+' '")
exec(compile(worker,'worker6.py','exec'),globals())
st=(ROOT/'src/cloud_stage.py').read_text('utf8')
st=st[st.index('def spool('):st.index('def main(')]
st=st.replace('   n+=1;buf.clear()',"""   if k=='side':
    contacts=Path('/tmp/prints/side/contacts.jsonl')
    (folder/'contacts.jsonl').write_bytes(contacts.read_bytes())
    (folder/'body.jsonl').write_bytes(contacts.with_name('body.jsonl').read_bytes())
   n+=1;buf.clear()""")
exec(compile(st,'spool6.py','exec'),globals())
tasks={'side':2170}
def mount():
 image=runtime()
 scripts='linux6_side cast6_shot contact5_render contact5_block contact5_poses contact5_body cast6_city pear5_city cast6_mount cast6_stride pear2_trace core expose indirect budget contact5_lion contact5_lion_hands contact5_lion_cast contact5_probe contact5_join perf_hands ceramics paper_rain'.split()
 files=['records/takes.json','work/triposr/v5Final/track.json','work/cast6/ind/actors.blend','work/performance/phase.json']
 image=image.add_local_file(ROOT/'work/performance/side.blend','/job/side.blend')
 files.extend(['assets/mpfb/base.obj','assets/mpfb/asian-male-young.target.gz','work/cast5/roles.json','work/cast5/removed.json','work/repair5/grounded/side/moves.json'])
 phase=json.loads((ROOT/files[3]).read_bytes())
 files+=['work/performance/'+phase[k]['source']for k in ('31C','31S')]
 files+=['src/'+k+'.py'for k in scripts]
 for path in files:
  assert (ROOT/path).is_file(),path
  image=image.add_local_file(ROOT/path,'/job/'+path)
 return image.add_local_file(ROOT/'锦城雨歇·第五版群像·分色.blend','/job/city.blend').add_local_file(DEST/'ripples.zip','/job/ripples.zip')
def previous():
 raise RuntimeError("Historical reconciliation removed. Rebuild budget checks for the current month.")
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
 app=modal.App('jincheng-six-side',include_source=False)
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
   (q/'job6side.txt').write_text(runid)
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

