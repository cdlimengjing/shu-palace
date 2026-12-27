"""Queue 30 V5 exposures on a single local GPU. No online submission."""
from pathlib import Path
import os,json,sys,time,subprocess as sp,shutil,hashlib,msvcrt
from timeline import ROOT,CUT,INDEX
from print_film import valid
os.chdir(ROOT)
work=ROOT/'work/cast5'; logs=work/'queue';logs.mkdir(exist_ok=True)
target=ROOT/'阶段交付/锦城雨歇·完整版';target.mkdir(parents=True,exist_ok=True)
blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
ff=shutil.which('ffmpeg');probe=shutil.which('ffprobe')
assert blender.is_file() and ff and probe
lock=(logs/'run.lock').open('a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
os.environ.update(PYTHONIOENCODING='utf8',OPENBLAS_NUM_THREADS='2')
aerial={'main2','street','east','main12','rear'}
units=set('market bridge fruit side column library main8 main7 courtyard terrace servants park pool'.split())
def folder(k):return work/('wide' if k in aerial else 'film')/k
def frame(k,i):return folder(k)/f'{i:04d}.png'
def log(*a):
 line=time.strftime('%Y-%m-%d %H:%M:%S')+' '+' '.join(str(v) for v in a)
 print(line,flush=True)
 with (logs/'runs.txt').open('a',encoding='utf8') as fp:fp.write(line+'\n')
def status(label):
 data={s.key:sum(valid(frame(s.key,i),1920) for i in range(1,s.size+1)) for s in CUT}
 n=sum(data.values())
 rec=dict(time=time.strftime('%Y-%m-%d %H:%M:%S'),status=label,total=n,expected=3600,shots=data)
 temp=logs/'status.tmp';temp.write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8');temp.replace(logs/'status.json')
 return n
def command(k,ids,level):
 sel=','.join(map(str,ids))
 extra=[] if not level else ['tight','flush'] if level==1 else ['tight','cpu','flush']
 spp=18 if k in aerial else 24 if k in ('fruit','column','main7','terrace','library','pool','main8') else 20
 if k in units:
  scene='work/performance/'+('fruitwide' if k=='fruit' and ids[0]<=42 else k)+'.blend'
  script='feature'
  if k=='pool':extra+=['fishtake' if ids[0]<=44 else 'ducktake']
  opts=[k,sel,'1920',str(spp),*extra]
 else:
  scene='锦城雨歇·第五版群像·分色.blend';script='city'
  opts=[str(folder(k).parent.relative_to(ROOT).as_posix()),'1920',str(spp),'texlim','economy','skip',*extra]
  if k in aerial:opts+=['tight','clip','static','flush']
  else:opts+=['blur']
  opts+=[k+':'+sel]
 return [str(blender),'-b','-noaudio','--factory-startup','--disable-autoexec',scene,'--python-exit-code','1','-P','src/pear5_'+script+'.py','--',*opts]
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
 out=target/'锦城雨歇·明代成都蜀王府·第五版·1080P.mp4'
 sys.argv=['cut_print.py','--out',str(out),'--width','1920','--ffmpeg',ff,'--speed','medium','--crf','15','--sound','work/performance/soundC.wav','--grade','rain','--threads','7']
 cp.main()
 md=json.loads(sp.check_output([probe,'-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size','-of','json',str(out)]))
 v,a=md['streams']
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'24/1',3600)
 assert a['channels']==2 and float(v['duration'])==150 and abs(float(a['duration'])-150)<.03
 sp.run([ff,'-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
 filt='+'.join(f'eq(n\\,{(s.start+s.end)//2-1})'for s in CUT)
 sp.run([ff,'-y','-v','error','-i',str(out),'-vf','select='+filt+',scale=384:216,tile=5x6','-frames:v','1','-q:v','2',str(target/'第五版·三十镜.jpg')],check=True)
 with out.open('rb') as f:md['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
 (target/'第五版·检查.json').write_text(json.dumps(md,indent=2),encoding='utf8')
 status('complete');log('DELIVERED',out,md['sha256'])
def main():
 log('V5 LOCAL 1920x1080',status('starting'))
 jobs=[]
 order=['market','courtyard','library','column','bridge','fruit','side','main8','main7','servants','pool','terrace','park']
 order+= [s.key for s in CUT if s.key not in units and s.key not in aerial]+['street','main2','east','rear','main12']
 assert len(order)==len(set(order))==30 and set(order)==set(INDEX)
 for k in order:
  stop=INDEX[k].size+1
  split={'fruit':43,'pool':45}.get(k,stop)
  jobs.append((k,list(range(1,split))))
  if split<stop:jobs.append((k,list(range(split,stop))))
 if 'check' in sys.argv:
  import cv2,grade
  grade.grading('rain',1920,1080)
  assert sum(len(ids)for k,ids in jobs)==3600
  for k,ids in jobs:
   cmd=command(k,ids,0);assert Path(cmd[5]).is_file() and Path(cmd[9]).is_file()
  log('CHECKED',len(jobs));return
 if 'bench' in sys.argv:run('main2',[54,55,56],0)
 for level in range(3):
  for k,ids in jobs:
   run(k,ids,level)
  if status('review')==3600:break
 if status('conform')!=3600:
  status('incomplete');raise RuntimeError('incomplete, no substitution')
 conform()
if __name__=='__main__':main()
