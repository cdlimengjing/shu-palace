"""Build and audit the single-file 90 second master."""
import json,subprocess,hashlib,sys,os,struct
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1];os.chdir(root)
s=root/'work/modelshow';ff=sys.argv[1]
dst=root/'阶段交付/锦城雨歇·蜀王府建模高光90秒.mp4'
tmp=s/'verified-preview.mp4'
cmd=[ff,'-nostdin','-v','error','-y','-i',s/'highlights-clean.mp4','-i',s/'brief_mix.wav','-i',s/'show.srt','-map','0:v:0','-map','1:a:0','-map','2:s:0','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=中文旁白','-disposition:s:0','0','-metadata:s:a:0','language=zho','-metadata:s:a:0','handler_name=普通话解说与环境声','-metadata','title=锦城雨歇 · 明代成都蜀王府建模与渲染精选','-metadata','comment=历史情境复原，建筑细部、题额、生活场景与水流含推演。模型来自工程，中文解说由语音模型合成。','-movflags','+faststart',tmp]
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
assert {'vide','soun','sbtl'}<=set(tracks) and tracks['vide']['movieTicks']==tracks['soun']['movieTicks']
assert tracks['vide']['mediaDuration']==90
v=cv2.VideoCapture(str(tmp))
assert (v.get(3),v.get(4),v.get(5),v.get(7))==(1920,1080,24,2160)
decoded=0;black=[];dupes=[];previous=None;delta=[];shots=[12,141,254,381,479,597,676,832,920,1030,1140,1260,1342,1480,1559,1659,1770,1891,2008,2111]
contact=np.zeros((5*270,4*480,3),'uint8')
while True:
 ok,im=v.read()
 if not ok:break
 x=cv2.resize(im,(256,144),interpolation=cv2.INTER_AREA)
 if float(x.mean())<8 or float(x.std())<3:black.append(decoded)
 if previous is not None:
  m=float(cv2.absdiff(previous,x).mean())
  if m==0:dupes.append(decoded)
  delta.append(m)
 previous=x
 if decoded in shots:
  z=shots.index(decoded);a=z//4*270;b=z%4*480
  contact[a:a+270,b:b+480]=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA)
 decoded+=1
v.release()
assert decoded==2160 and not black
cv2.imencode('.jpg',contact,[1,94])[1].tofile(str(s/'review90.jpg'))
proc=subprocess.run([ff,'-v','info','-xerror','-nostdin','-i',tmp,'-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
log=proc.stderr.decode('utf8',errors='replace')
(s/'finalQC.log').write_text(log,encoding='utf8')
extract=subprocess.check_output([ff,'-v','error','-i',tmp,'-map','0:s:0','-f','srt','-']).decode('utf8')
edit=json.loads((s/'brief_edit.json').read_bytes())
for sent in edit['lines']:assert sent['txt'].replace('四川总志','《四川总志》') in extract
assert len(edit['lines'])==20
report=dict(sha256=hashlib.sha256(data).hexdigest(),duration=movsec,tracks=tracks,bytes=len(data),width=1920,height=1080,fps=24,frames=decoded,blank=black,identicalSmall=dupes,subtitles=len(edit['lines']),loudness=log[log.rfind('Summary:'):])
print(report,flush=True)
(s/'verified90.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
tmp.replace(dst)
print('PASS',dst)
