"""Only the ten corrected shots. Local Blender Cycles, with V5 original frames preserved."""
from pathlib import Path
import os,json,sys,time,subprocess as sp,shutil,hashlib,msvcrt
from timeline import ROOT,CUT,INDEX
from print_film import valid
os.chdir(ROOT)
work=ROOT/'work/cast5'; changed=ROOT/'work/repair5';logs=changed/'queue';logs.mkdir(parents=True,exist_ok=True)
target=ROOT/'阶段交付/锦城雨歇·完整版';target.mkdir(parents=True,exist_ok=True)
blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
ff=shutil.which('ffmpeg');probe=shutil.which('ffprobe')
assert blender.is_file() and ff and probe
lock=(logs/'run.lock').open('a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
os.environ.update(PYTHONIOENCODING='utf8',OPENBLAS_NUM_THREADS='2')
aerial={'main2','street','east','main12','rear'}
units='craft fruit courtyard column library main8 terrace side servants lion'.split()
expected=sum(INDEX[k].size for k in units)
def folder(k):return changed/'print'/k if k in units else work/('wide' if k in aerial else 'film')/k
def frame(k,i):return folder(k)/f'{i:04d}.png'
def log(*a):
 line=time.strftime('%Y-%m-%d %H:%M:%S')+' '+' '.join(str(v) for v in a)
 print(line,flush=True)
 with (logs/'runs.txt').open('a',encoding='utf8') as fp:fp.write(line+'\n')
def status(label):
 data={s.key:sum(valid(frame(s.key,i),1920) for i in range(1,s.size+1)) for s in CUT}
 n=sum(data.values())
 rec=dict(changed=n-(3600-expected),to_render=expected,time=time.strftime('%Y-%m-%d %H:%M:%S'),status=label,total=n,expected=3600,shots=data)
 temp=logs/'status.tmp';temp.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8');temp.replace(logs/'status.json')
 return n
def command(k,ids,level):
 sel=','.join(map(str,ids))
 extra=[] if not level else ['flush'] if level==1 else ['cpu','flush']
 if k=='lion':
  lens=['tight','flush'] if level==1 else ['cpu','tight','flush'] if level==2 else []
  return [str(blender),'-b','-noaudio','--factory-startup','--disable-autoexec','锦城雨歇·第五版群像·分色.blend','--python-exit-code','1','-P','src/contact5_lion.py','--','work/repair5/print','1920','20','texlim','economy','skip',*lens,'lion:'+sel]
 spp=24 if k in ('fruit','column','terrace','library','main8') else 20
 scene='work/performance/'+{'craft':'market','fruit':'fruitwide'}.get(k,k)+'.blend'
 return [str(blender),'-b','-noaudio','--factory-startup','--disable-autoexec',scene,'--python-exit-code','1','-P','src/contact5_render.py','--',k,sel,'1920',str(spp),'print',*extra]
def run(k,ids,level):
 todo=[i for i in ids if not valid(frame(k,i),1920)]
 if not todo:return True
 assert shutil.disk_usage(work).free>4*1024**3
 path=logs/(k+'-'+str(todo[0])+'-'+str(level)+'-'+str(int(time.time()))+'.log')
 log('START',k,len(todo),'level',level,path.name)
 cmd=command(k,todo,level)
 with path.open('wb') as fp:
  proc=sp.Popen(cmd,stdout=fp,stderr=sp.STDOUT,stdin=sp.DEVNULL)
  t=time.monotonic();last=t;done=0
  while proc.poll() is None:
   try:proc.wait(timeout=15)
   except sp.TimeoutExpired:pass
   now=time.monotonic()
   n=sum(valid(frame(k,i),1920) for i in todo)
   if n>done:last=now;done=n
   total=status(k)
   if now-last>max(900,2000 if level==2 else 0):
    log('STALLED',k,proc.pid);proc.terminate();proc.wait();break
   if shutil.disk_usage(work).free<3*1024**3:
    proc.terminate();proc.wait();raise RuntimeError('disk reserve')
 log('END',k,proc.returncode,done,'of',len(todo),'total',total,'seconds',round(time.monotonic()-t,1))
 if done!=len(todo):
  log('INCOMPLETE',path.name,path.read_text('utf8',errors='replace')[-550:]);return False
 return True
def conform():
 import cut_print as cp
 from types import SimpleNamespace
 cp.CUT=[SimpleNamespace(key=s.key,start=s.start,end=s.end,width=1920,path=lambda i,k=s.key:frame(k,i))for s in CUT]
 out=target/'锦城雨歇·明代成都蜀王府·第五版·动作修订·1080P.mp4'
 sys.argv=['cut_print.py','--out',str(out),'--width','1920','--ffmpeg',ff,'--speed','medium','--crf','15','--sound','work/performance/soundC.wav','--grade','rain','--threads','7']
 cp.main()
 md=json.loads(sp.check_output([probe,'-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size','-of','json',str(out)]))
 v,a=md['streams']
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'24/1',3600)
 assert a['channels']==2 and float(v['duration'])==150 and abs(float(a['duration'])-150)<.03
 sp.run([ff,'-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
 filt='+'.join(f'eq(n\\,{(s.start+s.end)//2-1})'for s in CUT)
 sp.run([ff,'-y','-v','error','-i',str(out),'-vf','select='+filt+',scale=384:216,tile=5x6','-frames:v','1','-q:v','2',str(target/'第五版·动作修订·三十镜.jpg')],check=True)
 with out.open('rb') as f:md['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
 (target/'第五版·动作修订·检查.json').write_text(json.dumps(md,indent=2),encoding='utf8')
 status('complete');log('DELIVERED',out,md['sha256'])
def verify():
 errors=[]; counts={}
 for k in units:
  path=folder(k)/'contacts.jsonl'
  rows={}
  for line in path.read_text('utf8').splitlines():
   r=json.loads(line);rows[(r['frame'],r['hand'])]=r
  nhands={'side':1,'lion':4}.get(k,2)
  assert len(rows)==INDEX[k].size*nhands,k
  assert all(len([1 for f,h in rows if f==n])==nhands for n in range(1,INDEX[k].size+1)),k
  counts[k]=len(rows)
  for r in rows.values():
   held=(k!='craft' or r['frame']<=68) and (k!='terrace' or r['frame']<=80)
   if r['crossings'] or r['sleeve_center_mm']>3 or (held and r['nearest_mm']>3):
    errors.append([k,r])
 extra={r['frame']:r for r in map(json.loads,(folder('servants')/'umbrella.jsonl').read_text('utf8').splitlines())}
 assert set(extra)==set(range(1,121))
 counts['servants_lead']=len(extra)
 for r in extra.values():
  if r['crossings'] or r['sleeve_center_mm']>3 or r['nearest_mm']>3:errors.append(['servants_lead',r])
 for k,m in (('servants',480),('side',720)):
  fit=json.loads((changed/'grounded'/k/'after.json').read_bytes())
  assert len(fit['measured'])*2==m and not fit['bad'],k
  assert all(0.<min(r[2:])<.002 for r in fit['measured']),k
 assert not json.loads((changed/'stairs/main8/steps.json').read_bytes())
 crowd=json.loads((changed/'lion-qa/crowd.json').read_bytes())
 assert crowd['tested']>=1920 and not crowd['hits']
 audit=dict(checked=counts,total=sum(counts.values()),exceptions=errors,bridge_foot_poses=1200,lion_umbrella_checks=crowd['tested'])
 (changed/'validation.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
 log('MEASURE',counts,'exceptions',len(errors))
 if errors:raise ValueError('Refit before delivery: '+str(errors[:4]))
def main():
 log('V5 CONTACTS LOCAL',status('starting'),'repair',expected)
 if 'check' in sys.argv:
  import cv2,grade,cut_print
  grade.grading('rain',1920,1080)
  assert (ROOT/'work/performance/soundC.wav').exists()
  for k in units:
   cmd=command(k,[1],0);assert Path(cmd[5]).is_file() and Path(cmd[9]).is_file()
  assert all(valid(frame(s.key,i),1920) for s in CUT if s.key not in units for i in range(1,s.size+1))
  log('CHECKED',len(units));return
 for level in range(3):
  for k in units:
   n=INDEX[k].size
   priority={'craft':[48,68,94],'fruit':[81,42,43],'courtyard':[64,25],'terrace':[52,80,98],'lion':[120,66,1]}.get(k,[n//2])
   ids=list(dict.fromkeys([*priority,*range(1,n+1)]))
   run(k,ids,level)
  if status('review')==3600:break
 if status('conform')!=3600:
  status('incomplete');raise RuntimeError('incomplete, no substitution')
 verify()
 conform()
if __name__=='__main__':main()
