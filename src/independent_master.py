"""Independent cast, single local GPU. Run check, sample or render with the bundled Python."""
from pathlib import Path
import os,sys,shutil,time,subprocess as sp,msvcrt,json,hashlib,traceback,html
from types import SimpleNamespace
from timeline import ROOT,CUT,INDEX,tc
from print_film import valid,checksum
os.chdir(ROOT)
sys.path.append(str(ROOT/'work/triposr/modules'))
os.environ.update(PYTHONIOENCODING='utf8',OPENBLAS_NUM_THREADS='2')
for stream in (sys.stdout,sys.stderr):
 if stream:stream.reconfigure(encoding='utf8')
work=Path('D:/ShuPalace/JinCheng/六代正片')
logs=work/'queue'
frames=work/'frames'
blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
ff=shutil.which('ffmpeg')
probe=shutil.which('ffprobe')
sound=ROOT/'work/performance/soundC.wav'
units=set('market bridge fruit side column library main8 main7 courtyard terrace servants park pool craft'.split())
contact='craft fruit courtyard column library main8 terrace side servants lion'.split()
aerial={'main2','street','east','main12','rear'}
order='market fruit craft street bridge courtyard servants lion main8 column library terrace park pool main7 side stove main3 main4 gate main5 main6 bracket painting throne main9 main2 east rear main12'.split()
priority={'street':[97,121,109,1,66,132,103,115],'market':[63,1,132,34,98],'craft':[48,68,94],'fruit':[81,42,43,73,72],'courtyard':[64,25],'terrace':[52,80,98],'lion':[120,66,1],'main8':[15,13,16,18,47,63],'servants':[43,88],'pool':[22,65,112]}
def jobs():
 for k in order:
  n=INDEX[k].size
  for a,b in ([(1,44),(45,n)] if k=='pool' else [(1,n)]):
   yield k,list(dict.fromkeys(i for i in [*priority.get(k,[n//2]),a,b,*range(a,b+1)] if a<=i<=b))
def folder(k):return frames/k
def frame(k,i):return folder(k)/f'{i:04d}.png'
def log(*a):
 line=time.strftime('%Y-%m-%d %H:%M:%S')+' '+' '.join(str(v) for v in a)
 with (logs/'runs.txt').open('a',encoding='utf8') as fp:fp.write(line+'\n')
 if sys.stdout:print(line,flush=True)
def write(path,data):
 tmp=path.with_suffix(path.suffix+'.tmp')
 tmp.write_text(data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 for i in range(10):
  try:tmp.replace(path);return
  except PermissionError:time.sleep(.2)
 tmp.replace(path)
def command(k,ids,level=0):
 sel=','.join(map(str,ids))
 extra=['independent']
 if level:extra+=['tight','flush']
 if level>=2:extra+=['cpu']
 spp=18 if k in aerial else 24 if k in ('fruit','column','main7','terrace','library','pool','main8') else 20
 if k in units:
  scene='work/performance/'+{'craft':'market','fruit':'fruitwide'}.get(k,k)+'.blend'
  script='shot'
  if k=='market' and not level:extra+=['tight']
  if k=='pool':extra+=['fishtake' if ids[0]<=44 else 'ducktake']
  if k in contact:extra+=['auditbody']
  opts=[k,sel,'1920',str(spp),str(frames),*extra]
 else:
  scene='锦城雨歇·第五版群像·分色.blend';script='city'
  opts=[str(frames),'1920',str(spp),'texlim','economy','skip',*extra]
  if k in aerial:
   opts+=['tight','clip']
   if k!='street':opts+=['static','flush']
  elif k!='lion':opts+=['blur']
  opts+=[k+':'+sel]
 return [str(blender),'-b','-t','10','--factory-startup','--python-exit-code','1',scene,'-P','src/cast6_'+script+'.py','--',*opts]
def check():
 import cv2,grade,cut_print
 grade.grading('rain',1920,1080)
 assert blender.is_file() and ff and probe and sound.exists()
 assert (ROOT/'work/cast6/ind/actors.blend').is_file()
 assert set(order)==set(INDEX) and len(order)==len(CUT)==30
 seq=[(k,i) for k,ids in jobs() for i in ids]
 assert len(seq)==len(set(seq))==3600
 for k,ids in jobs():
  cmd=command(k,ids)
  assert Path(cmd[7]).is_file() and Path(cmd[9]).is_file() and 'independent' in cmd,cmd
 print('Ready',len(seq),len(order),cv2.__version__,ff)
def install_column():
 d=folder('column');d.mkdir(exist_ok=True,parents=True)
 src=ROOT/'work/repair5/tripo6fit/column'
 for i in range(1,97):
  p=frame('column',i)
  if valid(p,1920,True):continue
  assert valid(src/p.name,1920,True)
  shutil.copy2(src/p.name,p)
 for name in ('actors.json','contacts.jsonl','body.jsonl'):
  if not (d/name).exists():shutil.copy2(src/name,d/name)
 assert dict(map(json.loads,(d/'body.jsonl').read_text('utf8').splitlines()))=={i:{} for i in range(1,97)}
 assert len((d/'contacts.jsonl').read_text('utf8').splitlines())==192
def encode(out,start,end):
 import cut_print as cp
 cp.CUT=[SimpleNamespace(key=s.key,start=s.start,end=s.end,width=1920,path=lambda i,k=s.key:frame(k,i))for s in CUT]
 old=sys.argv
 try:
  sys.argv=['cut_print.py','--out',str(out),'--width','1920','--ffmpeg',ff,'--speed','medium','--crf','15','--sound',str(sound),'--grade','rain','--threads','7','--start',str(start),'--end',str(end)]
  cp.main()
 finally:sys.argv=old
 md=json.loads(sp.check_output([probe,'-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size','-of','json',str(out)]))
 v,a=md['streams']
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'24/1',end-start+1)
 assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(v['duration'])-(end-start+1)/24)<.001 and abs(float(a['duration'])-float(v['duration']))<.03
 sp.run([ff,'-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
 md['sha256']=checksum(out)
 write(out.with_suffix('.json'),md)
 return md
def preview(k):
 shot=INDEX[k]
 out=work/'审片'/f'{shot.seq:02d}·{shot.label}.mp4'
 encode(out,shot.start,shot.end)
 log('PREVIEW',k,out)

cached={}
def complete(p,full=False):
 try:
  st=p.stat()
  key=st.st_size,st.st_mtime_ns
  if cached.get(p)==key:return True
  if valid(p,1920,full):
   if full:cached[p]=key
   return True
 except OSError:pass
 return False
def scan(k):
 return sorted(int(p.stem) for p in folder(k).glob('????.png') if p.stem.isdigit() and 1<=int(p.stem)<=INDEX[k].size and complete(p,True))
def status(label):
 data={s.key:scan(s.key) for s in CUT}
 n=sum(map(len,data.values()))
 stamp=time.strftime('%Y-%m-%d %H:%M:%S')
 write(logs/'status.json',dict(pid=os.getpid(),time=stamp,status=label,total=n,expected=3600,shots={k:len(v) for k,v in data.items()}))
 cards=[]
 for s in CUT:
  ids=data[s.key]
  image='<div class="blank">待渲染</div>'
  if ids:
   i=min(ids,key=lambda x:abs(x-s.size//2))
   path=frame(s.key,i).relative_to(work).as_posix()
   thumb=logs/f'{s.key}-{i}.jpg'
   if not thumb.exists() or thumb.stat().st_mtime < (work/path).stat().st_mtime:
    from PIL import Image
    with Image.open(work/path) as pic:
     pic.thumbnail((640,360));pic.save(thumb,quality=90)
   image=f'<a target="_blank" href="{path}"><img src="queue/{thumb.name}" alt="{s.label}"></a>'
  movie=work/'审片'/f'{s.seq:02d}·{s.label}.mp4'
  link=f'<a target="_blank" href="审片/{movie.name}">播放分镜</a>' if movie.is_file() and movie.with_suffix('.json').is_file() else ''
  cards.append(f'<section class="{"live" if label==s.key else ""}">{image}<p>{s.seq:02d}　{s.label} <small>{len(ids)} / {s.size}</small></p><progress value="{len(ids)}" max="{s.size}"></progress><p class="tc">{tc(s.start)}　{link}</p></section>')
 stage={'complete':'已通过输出检查','review':'检查动作及画面','conform':'合成正片','incomplete':'缺帧，待续拍','check':'检查素材','error':'检查未通过，请查看日志','starting':'载入素材'}
 name='正在渲染 · '+INDEX[label].label if label in INDEX else stage.get(label,label)
 movie=work/'锦城雨歇·明代成都蜀王府·六代群像·1080P.mp4'
 link=f'<a href="{movie.name}">观看正片</a>' if label=='complete' and movie.is_file() else ''
 write(work/'进度.html','''<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="30"><title>锦城雨歇 · 六代群像</title><style>
 body{background:#101918;color:#eee6d4;margin:4vw auto;max-width:1440px;width:92vw;font:16px/1.6 "Microsoft YaHei",sans-serif}h1{font:500 36px SimSun;letter-spacing:.1em}h2{font-weight:500;font-size:22px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr));gap:18px;margin:25px auto}section{background:#1b2826;overflow:hidden;border:1px solid #293734}.live{border-color:#d6b77c}a{color:#e6c997;text-decoration:none}img,.blank{aspect-ratio:16/9;width:100%;display:block;object-fit:cover}.blank{display:grid;place-items:center;color:#68837b;background:#141e1d}p{margin:10px 16px}small{float:right}small,.tc,footer{font-size:13px;font-variant-numeric:tabular-nums;color:#a6bbb4}progress{accent-color:#c8a667;display:block;width:calc(100% - 32px);margin:0 auto;height:6px}body>progress{width:100%;height:13px}
 </style>'''+f'<body><h1>锦城雨歇</h1><footer>明代成都蜀王府　/　六代群像　·　1920 × 1080　·　24 帧/秒　·　150 秒</footer><h2>{name}　 {n:,} / 3,600 帧　 {n/36:.1f}%　{link}</h2><progress value="{n}" max="3600"></progress><footer>记录时间 {stamp}　·　每 30 秒刷新　·　点击分镜查看原图　·　含沿用的 16 镜 2,004 帧及已核对的 96 帧捧卷素材</footer><main>'+''.join(cards)+'</main></body></html>')
 return n
def await_market():
 path=logs/'market-first.log'
 while path.exists():
  status('market')
  tail=path.read_bytes()[-4096:].replace(b'\0',b'')
  if any(k in tail for k in (b'Blender quit',b'Traceback (most recent call last)',b' DONE',b'Error: Python')):break
  if time.time()-path.stat().st_mtime>900:
   log('FIRST STALE',len(scan('market')));break
  if len(scan('market'))==INDEX['market'].size:time.sleep(8);break
  time.sleep(15)
def run(k,ids,level):
 done=set(scan(k))
 todo=[i for i in ids if i not in done]
 if not todo:return
 assert shutil.disk_usage(work).free>4*1024**3
 for i in todo:
  p=frame(k,i)
  if p.exists():p.replace(p.with_suffix(f'.incomplete-{time.time_ns()}'))
 path=logs/f'{k}-{todo[0]}-{level}-{int(time.time())}.log'
 log('START',k,len(todo),'level',level,path.name)
 cmd=command(k,todo,level)
 write(path.with_suffix('.json'),cmd)
 status(k)
 with path.open('wb') as fp:
  proc=sp.Popen(cmd,stdout=fp,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
  t=last=time.monotonic();count=0
  try:
   while proc.poll() is None:
    try:proc.wait(timeout=15)
    except sp.TimeoutExpired:pass
    now=time.monotonic()
    n=len(set(scan(k))-done)
    if n>count:last=now;count=n
    status(k)
    if now-last>(3600 if level==2 else 2400 if k=='street' else 1200):
     log('STALLED',k,proc.pid);break
    if shutil.disk_usage(work).free<3*1024**3:raise RuntimeError('disk reserve')
  finally:
   if proc.poll() is None:proc.terminate();proc.wait()
 count=len(set(scan(k))-done)
 log('END',k,proc.returncode,count,'of',len(todo),'total',status(k),'seconds',round(time.monotonic()-t,1))
 if count!=len(todo):
  log('INCOMPLETE',path.name,path.read_text('utf8',errors='replace')[-600:])
def jsonlines(path):
 for line in path.read_text('utf8').splitlines():
  if line.strip():yield json.loads(line)
def verify():
 errors=[]; counts={};bodies={}
 for k in contact:
  rows={(r['frame'],r['hand']):r for r in jsonlines(folder(k)/'contacts.jsonl')}
  nh={'side':1,'lion':4}.get(k,2)
  assert len(rows)==INDEX[k].size*nh and all(sum(f==i for f,h in rows)==nh for i in range(1,INDEX[k].size+1)),k
  counts[k]=len(rows)
  for r in rows.values():
   held=(k!='craft' or r['frame']<=68) and (k!='terrace' or r['frame']<=80)
   if r['crossings'] or r['sleeve_center_mm']>3 or (held and r['nearest_mm']>3):errors.append([k,r])
  if k!='lion':
   b=dict(jsonlines(folder(k)/'body.jsonl'))
   assert set(b)==set(range(1,INDEX[k].size+1)),k
   bodies[k]={i:v for i,v in b.items() if v}
   if bodies[k]:errors.append([k,'inspect garment',len(bodies[k])])
 extra={r['frame']:r for r in jsonlines(folder('servants')/'umbrella.jsonl')}
 assert set(extra)==set(range(1,121))
 counts['servants_lead']=len(extra)
 for r in extra.values():
  if r['crossings'] or r['sleeve_center_mm']>3 or r['nearest_mm']>3:errors.append(['servants_lead',r])
 plan=json.loads((frames/'plan.json').read_bytes())
 poses={r['frame']:r['people'] for r in jsonlines(frames/'poses.jsonl')}
 assert set(poses)==set(range(1,133))
 assert all(set(v)==set(plan['actors']) for v in poses.values()) and len(plan['actors'])>0
 import math
 travel={k:round(math.dist(poses[97][k][:3],poses[121][k][:3]),4) for k in plan['actors']}
 if min(travel.values())<.43:errors.append(['street','insufficient travel'])
 write(work/'动作检查.json',dict(contact=counts,total=sum(counts.values()),exceptions=errors,garments=bodies,street_4s_5s=travel))
 log('MEASURE',counts,'exceptions',len(errors))
 if errors:raise ValueError('Refit before delivery: '+str(errors[:3]))

def conform():
 status('conform')
 stage=work/'审片'/'六代群像·全片校验.mp4'
 md=encode(stage,1,3600)
 filt='+'.join(f'eq(n\\,{(s.start+s.end)//2-1})'for s in CUT)
 sp.run([ff,'-y','-v','error','-i',str(stage),'-vf','select='+filt+',scale=480:270,tile=5x6','-frames:v','1','-q:v','2',str(work/'六代群像·三十镜.jpg')],check=True)
 out=work/'锦城雨歇·明代成都蜀王府·六代群像·1080P.mp4'
 write(work/'步态来源.txt','步态参考数据　C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, https://doi.org/10.6084/m9.figshare.5722711.v6 ，CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ 。根据角色身高、步长、路面和布鞋轮廓重算骨盆与落脚曲线。')
 stage.replace(out)
 stage.with_suffix('.json').replace(out.with_suffix('.json'))
 status('complete');log('DELIVERED',out,md['sha256'])
def main():
 check()
 if 'check' in sys.argv:return
 assert 'render' in sys.argv
 lock=(logs/'run.lock').open('a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 try:
  install_column()
  log('V6 LOCAL',os.getpid(),status('starting'))
  await_market()
  for level in range(3):
   for k,ids in jobs():
    if k in ('stove','main5','main6','side') and not level:
     meta=logs/('job6side.txt' if k=='side' else 'job6cuda.txt')
     if meta.exists():
      stamp=meta.stat().st_mtime
      deadline=stamp+(4660 if k!='side' else 2740)
      while len(scan(k))<INDEX[k].size and time.time()<deadline:
       status('等待云端回传 · '+INDEX[k].label);time.sleep(20)
    run(k,ids,level)
    if k in ('street','fruit','craft','market','servants','lion','courtyard','bridge','side','main8','library','terrace','stove') and len(scan(k))==INDEX[k].size:
     s=INDEX[k];movie=work/'审片'/f'{s.seq:02d}·{s.label}.mp4'
     if not movie.exists() or not movie.with_suffix('.json').exists() or max(p.stat().st_mtime for p in folder(k).glob('*.png'))>movie.stat().st_mtime:
      try:preview(k)
      except Exception:log('PREVIEW ERROR',traceback.format_exc())
   if status('review')==3600:break
  if status('review')!=3600:
   status('incomplete');log('INCOMPLETE');return
  verify()
  conform()
 except BaseException:
  log('ERROR',traceback.format_exc());status('error');raise
if __name__=='__main__':main()

