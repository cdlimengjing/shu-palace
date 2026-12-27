"""Playback QA and remux. One real decoder pass of each audio/video track with -xerror.
Compare all adjacent frames on downsampled luma, separately from editorial cuts."""
from pathlib import Path
import cv2,numpy as np,sys,json,subprocess,hashlib,os,struct,re,mmap
from timeline import ROOT,CUT
os.chdir(ROOT)
folder=ROOT/'work/performance'
def boxes(blob,lo=0,hi=None):
 hi=len(blob) if hi is None else hi
 while lo+8<=hi:
  size,tag=struct.unpack_from('>I4s',blob,lo)
  off=8
  if size==1:size=struct.unpack_from('>Q',blob,lo+8)[0];off=16
  if size==0:size=hi-lo
  assert size>=off and lo+size<=hi
  yield tag,lo+off,lo+size
  lo+=size
def container(path):
 with open(path,'rb') as src, mmap.mmap(src.fileno(),0,access=mmap.ACCESS_READ) as b:
  def inner(key,rg=(0,None)):return next((i,j) for n,i,j in boxes(b,*rg) if n==key)
  def dur(i):
   a=i+(20 if b[i] else 12)
   scale,t=struct.unpack_from('>IQ' if b[i] else '>II',b,a);return scale,t
  moov=inner(b'moov');mhz,len0=dur(inner(b'mvhd',moov)[0])
  assert moov[1]<inner(b'mdat')[0] and len0==150*mhz
  tracks={}
  for n,start,end in boxes(b,*moov):
   if n!=b'trak':continue
   md=inner(b'mdia',(start,end));hd=inner(b'hdlr',md)[0];typeid=b[hd+8:hd+12].decode()
   s,units=dur(inner(b'mdhd',md)[0]);t=inner(b'tkhd',(start,end))[0]
   ticks=struct.unpack_from('>Q' if b[t] else '>I',b,t+(28 if b[t] else 20))[0]
   tracks[typeid]=dict(duration=ticks/mhz,rate=s,mediaDuration=units/s)
  assert sorted(tracks)==['soun','vide'] and all(t['duration']==150 for t in tracks.values())
  assert tracks['vide']['mediaDuration']==150 and tracks['soun']['rate']==48000
  assert b'10.6084/m9.figshare.5722711.v6' in b[moov[0]:moov[1]]
  return tracks
def mux(ff,src,dst):
 attribution='约1600年成都蜀王府历史情境推演。街巷、人物及建筑细部含艺术推测。步态经相位对齐及角色适配。Adapted walking data from Claudiane Fukuchi, Reginaldo Fukuchi and Marcos Duarte, A public data set of overground and treadmill walking kinematics and kinetics of healthy individuals, https://doi.org/10.6084/m9.figshare.5722711.v6 · CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . No endorsement implied.'
 cmd=[ff,'-nostdin','-hide_banner','-y','-v','error','-xerror','-i',str(src),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-c','copy','-metadata','title=锦城雨歇 · 明代成都蜀王府','-metadata','comment='+attribution,'-metadata:s:a:0','handler_name=雨巷与庭深 · 现场环境声','-metadata:s:v:0','handler_name=锦城雨歇 · 影像','-movflags','+faststart',str(dst)]
 subprocess.run(cmd,check=True)
def qa(ff,path,edl,report):
 path=Path(path)
 tracks=container(path)
 v=cv2.VideoCapture(str(path))
 w,h,fps,n=[int(v.get(c)) for c in (3,4,5,7)]
 assert (w,h) in [(2560,1440),(1920,1080)] and fps==24 and n==3600
 v.release()
 inserts=json.loads(Path(edl).read_bytes());cuts=sorted({s.start for s in CUT}|{s.start+lo-1 for s in CUT for lo,hi,rel in inserts.get(s.key,[])})
 cmd=[ff,'-hide_banner','-nostats','-loglevel','info','-nostdin','-xerror','-threads','6','-i',str(path),'-map','0:v:0','-vf','scale=384:216:flags=area,format=gray','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','pipe:1','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
 logfile=folder/(report+'-decode.log')
 with logfile.open('wb') as stream:
  proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=stream)
  rows=[];prev=None;length=384*216
  while True:
   data=proc.stdout.read(length)
   if not data:break
   assert len(data)==length
   cur=np.frombuffer(data,'u1').reshape(216,384)
   lum=cv2.meanStdDev(cur);mean=float(lum[0][0,0]);std=float(lum[1][0,0])
   diff=0. if prev is None else float(cv2.mean(cv2.absdiff(cur,prev))[0])
   rows.append([len(rows)+1,round(mean,4),round(std,4),round(diff,6)]);prev=cur
  assert proc.wait()==0,logfile
 log=logfile.read_text('utf8',errors='replace')
 def val(pattern):return float(re.findall(pattern,log)[-1])
 meter={'LUFS':val(r'I:\s+(-?[0-9.]+) LUFS'),'truePeakDbfs':val(r'Peak:\s+(-?[0-9.]+) dBFS'),'LRA':val(r'LRA:\s+([0-9.]+) LU')}
 assert '48000 Hz, stereo' in log and 'h264' in log and 'aac' in log and 'bt709' in log
 black=[i for i,y,s,d in rows if y<3. or s<1.6]
 duplicate=[i for i,y,s,d in rows if d==0 and i>1]
 movement=[(d,i) for i,y,s,d in rows if i not in cuts]
 outliers=[]
 for i,y,s,d in rows:
  if i in cuts:continue
  vicinity=[u for j,_,_,u in rows[max(0,i-8):i+8] if j not in cuts]
  if d>max(6.,4.7*np.median(vicinity)):outliers.append([i,d])
 with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 info=dict(filename=path.name,bytes=path.stat().st_size,sha256=sha,width=w,height=h,fps=fps,frames=len(rows),tracks=tracks,meter=meter,shots=len(cuts),black=black,identical=duplicate,outliers=outliers,fastest=sorted(movement,reverse=True)[:6],quietest=sorted(movement)[:4])
 print(json.dumps(info,ensure_ascii=False),flush=True)
 (folder/(report+'-check.json')).write_text(json.dumps(dict(**info,edits=cuts,scores=rows),ensure_ascii=False,indent=1),encoding='utf8')
 assert not black and not duplicate and len(rows)==3600 and meter['truePeakDbfs']<-.45
 return info
if __name__=='__main__':
 ff,src,dst,edl,label=sys.argv[1:6]
 if src!='-':mux(ff,Path(src),Path(dst))
 qa(ff,Path(dst),edl,label)
