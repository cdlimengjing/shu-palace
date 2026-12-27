"""Build and audit the single-file 90 second master."""
import json,subprocess,hashlib,sys,os,struct
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1];os.chdir(root)
s=root/'work/flipbook';ff=sys.argv[1]
dst=root/'阶段交付/锦城雨歇·蜀王府翻页版90秒.mp4'
tmp=s/'verified-preview.mp4'
cmd=[ff,'-nostdin','-v','error','-y','-i',s/'book.mp4','-i',s/'score.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','volume=-2.6dB','-c:a','aac','-b:a','288k','-ar','48000','-metadata:s:a:0','handler_name=起梁 · 原创器乐','-metadata','title=锦城雨歇 · 蜀王府','-metadata','comment=明代成都蜀王府三维复原推演。工程模型分层展示，细部与生活场景含艺术推演。配乐使用 VSCO 2 CE 乐器采样，CC0。','-movflags','+faststart',tmp]
subprocess.run(cmd,check=True)
data=tmp.read_bytes()
def boxtrack(full,start=0,end=None,types=()):
 end=end or len(full)
 while start+8<=end:
  sz,t=struct.unpack_from('>I4s',full,start)
  assert sz and start+sz<=end
  if t in types:yield t,start+8,start+sz
  start+=sz
def inner(t,i=0,j=None):return next((x,y) for _,x,y in boxtrack(data,i,j,[t]))
def duration(i):
 off=20 if data[i] else 12
 rate,n=struct.unpack_from('>IQ' if data[i] else '>II',data,i+off)
 return n/rate
moov=inner(b'moov');movsec=duration(inner(b'mvhd',*moov)[0])
assert movsec==90 and moov[1]<inner(b'mdat')[0]
tracks={}
for _,x,y in boxtrack(data,*moov,[b'trak']):
 md=inner(b'mdia',x,y);hd=inner(b'hdlr',*md)[0]
 name=data[hd+8:hd+12].decode()
 t=inner(b'tkhd',x,y)[0]
 L=struct.unpack_from('>I',data,t+20)[0]
 tracks[name]=dict(mediaDuration=duration(inner(b'mdhd',*md)[0]),movieTicks=L)
print('MP4',movsec,tracks,flush=True)
assert {'vide','soun'}==set(tracks) and tracks['vide']['movieTicks']==tracks['soun']['movieTicks']
assert tracks['vide']['mediaDuration']==90
v=cv2.VideoCapture(str(tmp))
assert (v.get(3),v.get(4),v.get(5),v.get(7))==(1920,1080,24,2160)
tail=[];decoded=0;black=[];dupes=[];previous=None;delta=[];shots=[46,89,124,171,244,273,301,350,423,523,581,683,745,800,844,951,1044,1153,1197,1244,1294,1373,1490,1552,1675,1760,1871,1911,2000,2072]
contact=np.zeros((6*216,5*384,3),'uint8')
while True:
 ok,im=v.read()
 if not ok:break
 x=cv2.resize(im,(256,144),interpolation=cv2.INTER_AREA)
 if decoded>=2132:tail.append(float(x.mean()))
 if float(x.mean())<8 or float(x.std())<3:black.append(decoded)
 if previous is not None:
  m=float(cv2.absdiff(previous,x).mean())
  if m==0:dupes.append(decoded)
  delta.append(m)
 previous=x
 if decoded in shots:
  z=shots.index(decoded);a=z//5*216;b=z%5*384
  contact[a:a+216,b:b+384]=cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA)
 decoded+=1
v.release()
print('frames',decoded,'low contrast',black,'fade',tail,flush=True)
assert decoded==2160 and all(i>2154 for i in black)
assert max(np.diff(tail))<1.5 and tail[-1]<12 and tail[0]>75
cv2.imencode('.jpg',contact,[1,94])[1].tofile(str(s/'review90.jpg'))
proc=subprocess.run([ff,'-v','info','-xerror','-nostdin','-i',tmp,'-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
log=proc.stderr.decode('utf8',errors='replace')
(s/'finalQC.log').write_text(log,encoding='utf8')
assert len(dupes)<8,dupes
print('peak frame changes',sorted(enumerate(delta,1),key=lambda d:-d[1])[:20])
report=dict(sha256=hashlib.sha256(data).hexdigest(),duration=movsec,tracks=tracks,bytes=len(data),width=1920,height=1080,fps=24,frames=decoded,lowContrast=black,endingFade=tail,identicalSmall=dupes,subtitles=0,loudness=log[log.rfind('Summary:'):])
print(report,flush=True)
(s/'verified90.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
tmp.replace(dst)
print('PASS',dst)
