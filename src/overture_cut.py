"""30-second prologue, 24 fps. All number ranges are half-open."""
from pathlib import Path
import sys,functools,subprocess as sp,math,time
sys.path.append('work/triposr/modules')
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
from timeline import INDEX
import book_edit as b
b.cap.release()
cv.setNumThreads(3)
tmp=Path('work/overture');root=Path('D:/ShuPalace/JinCheng/六代正片')
feat=next(root.glob('*六代群像·1080P.mp4'));pre=Path('阶段交付/人物试镜·梨摊')
W,H=1920,1080
lru=functools.lru_cache
gold=(240,204,141);snow=(255,248,225);ink=(31,53,49)
def font(n,brush=False):return b.font(n,brush)
@lru(None)
def label(words,sub,dark,sz):
 layer=Image.new('RGBA',(955,152));d=ImageDraw.Draw(layer)
 col=ink if dark else snow;accent=(151,51,32) if dark else gold
 d.rectangle((3,22,6,123),fill=accent)
 for j,(s,size,co,y) in enumerate([(words,sz,col,45),(sub,30,accent,104)]):
  d.text((34,y),s,font=font(size),anchor='lm',fill=co,stroke_width=0 if dark else 1,stroke_fill=(3,8,7,160))
 return layer
def tag(im,k,words,sub,y=842,dark=False,x=113,sz=48,shade=False):
 if shade:
  m=np.linspace(1,.23,315,dtype='f')[:,None,None]
  im[-315:]=(im[-315:]*m).astype('u1')
 b.overlay(im,label(words,sub,dark,sz),x-round(18*(1-b.f(k,0,6))),y,.8+.2*b.f(k,0,4))
 return im
@lru(None)
def cap(file):
 c=cv.VideoCapture(str(file),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3]);assert c.isOpened(),file
 return c
def read(file,n):
 c=cap(file)
 if round(c.get(1))!=n:c.set(1,n)
 ok,img=c.read();assert ok,(file,n)
 return img
def live(key,n):
 assert 0<=n<INDEX[key].size
 return read(feat,INDEX[key].start-1+n)
def wipe(left,right,k,start,end):
 x=round(W*b.f(k,start,end))
 a=left.copy();a[:,:x]=right[:,:x]
 if x>0 and x<W:cv.line(a,(x,0),(x,H),(155,213,250),4)
 return a
def obj(idx,t):
 a,c=(90,157) if idx==0 else (56,113) if idx==5 else (45,90)
 j=0 if t<a else 1 if t<c else 2
 return b.compose(b.sheet(0),b.load(b.out/f'{idx}_{t}_{j}.png',True))
def model(k):
 if k<72:
  n=round(13+k*2.96)
  im=obj(0,n)
  if k<54:b.overlay(im,b.heading(),115,148,b.f(k,54,39))
  if k>=60:im=b.turn(im,live('main6',15+k-60),k-60,12)
  return im
 if k<96:return live('main6',k-45)
 if k<120:return obj(1,8+5*(k-96))
 if k<144:return obj(2,7+5*(k-120))
 if k<168:
  n=25+k-144
  return wipe(b.clay('bracket',n),live('bracket',n),k,145,160)
 if k<192:
  n=k-168
  p=obj(5,6+7*n)
  v=wipe(b.clay('park',30+n),live('park',30+n),n,3,18)
  return np.hstack((p[:,512:1242],v[:,300:1490]))
@lru(None)
def raw():
 return b.load('阶段交付/六代群像/Tripo六人·原始预览.png')
@lru(None)
def pictured(key):
 return b.load('work/triposr/'+key+'.jpg')
def people(i):
 if i<36:
  t=i%12
  p=pictured(['wraw','wtop','wplay'][i//12])
  # Clean crop of the original project viewport, with the original side panel.
  im=cv.resize(p[23:726],(W,H),interpolation=cv.INTER_CUBIC)
  im[701:,:441]=(im[701:,:441]*(1-np.clip((np.arange(379)[:,None,None])/86,0,1))+np.array([17,21,21])*np.clip((np.arange(379)[:,None,None])/86,0,1)).astype('u1')
  return tag(im,i,'本机试模','开源 TripoSR 单图重建',x=47,y=812)
 if i<96:
  n=i-36;j=n//12
  path=next(pre.rglob('梨摊主人·'+['街前行走·TripoSR','第二版','第三版','第四版','第五版'][j]+'.mp4'))
  im=read(path,14+n)
  return tag(im,n,'五轮试走','Blender  ·  脸型、衣褶与落脚',shade=True,sz=47)
 if i<240:
  n=i-96;im=b.load(tmp/f'mesh{n:03}.jpg')
  if n<54:
   return tag(im,n,'定稿选用 Tripo Studio','付费建模   /   '+['白模','彩模','素描'][n//18],210,n>=36,119,49)
  return tag(im,n-54,'全息视图','梨摊主   /   4,966,850 个三角面',210,False,119,52)
 if i<288:
  n=i-240
  im=np.zeros((H,W,3),'u1')
  for j in range(6):
   q=b.f(n,j*3-5,j*3+6)
   if q==0:continue
   x,y=j%3*480,j//3*622
   a=cv.resize(raw()[y:y+622,x:x+480],(361,468),interpolation=3)
   xx=608+410*(j%3);yy=57+492*(j//3)+int((1-q)*45)
   im[yy:yy+468,xx:xx+361]=cv.convertScaleAbs(a,alpha=q)
  return tag(im,n,'六个独立原型','Tripo Studio',449,x=77,sz=53)
 if i<324:
  n=i-288;im=b.load(f'work/walk6/test2/{52+n:04d}.jpg')
  for x,s in [(100,'第五版'),(1060,'Tripo  H3.5')]:
   lay=Image.new('RGBA',(358,80));d=ImageDraw.Draw(lay);d.text((0,35),s,font=font(35),fill=gold,anchor='lm')
   b.overlay(im,lay,x,37)
  return im
 if i<372:
  n=i-324
  im=b.load(f'work/cast6/ind/reel/{(16 if n<24 else 136)+n%24:04d}.jpg')
  lay=Image.new('RGBA',(580,68));d=ImageDraw.Draw(lay)
  d.text((0,35),'骨骼绑定   /   分组试走',font=font(34),fill=gold,anchor='lm')
  b.overlay(im,lay,95,24)
  return im
 if i<396:return live('column',39+i-372)
 if i<420:return live('fruit',25+i-396)
 return live('terrace',53+i-420)
@lru(None)
def endcard():
 layer=Image.new('RGBA',(1540,506));d=ImageDraw.Draw(layer)
 b.label(d,770-3*61,68,'明代成都蜀王府',40,gold,21)
 b.label(d,770-1.5*204,227,'锦城雨歇',187,snow,17,True)
 for x in (357,1005):d.line((x,414,x+178,414),fill=gold,width=2)
 b.label(d,770-1.5*81,410,'正片开始',58,gold,23)
 return layer
@lru(12)
def stripcap(key):
 return cv.VideoCapture(str(feat),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
def finish(i):
 if i<48:
  bg=np.zeros((H,W,3),'u1')
  for j,key in enumerate(['stove','library','craft','servants','east','main8','main4','pool','market']):
   c=stripcap(key);start=INDEX[key].start-1+10
   if round(c.get(1))!=start+i:c.set(1,start+i)
   ok,v=c.read();assert ok
   q=b.f(i,[6,3,9,0,0,0,9,3,6][j]-3,[6,3,9,0,0,0,9,3,6][j]+4)
   y=j//3*360;x=j%3*640
   bg[y:y+360,x:x+640]=cv.convertScaleAbs(cv.resize(v,(640,360),interpolation=3),alpha=q)
   if j==4:full=v
  z=b.f(i,26,45)
  if z>0:
   # Project every tile at its actual scale. The centre tile hits 1:1
   # at the end of the move without blending two different perspectives.
   scale=(1+2*z)/3
   h=round(H*scale);w=round(W*scale)
   sh=(H-h)//2;sw=(W-w)//2
   bg=cv.resize(bg,(3*w,3*h),interpolation=2)[h-sh:h-sh+H,w-sw:w-sw+W].copy()
   bg[sh:sh+h,sw:sw+w]=cv.resize(full,(w,h),interpolation=3)
  return bg
 im=live('east',10+i)
 a=b.f(i,45,57)
 im=b.fade(im,cv.addWeighted(im,.204,np.full_like(im,(12,15,12)),.86,0),a)
 b.overlay(im,endcard(),190,285-round(16*b.f(i,48,70)),b.f(i,47,56))
 return cv.convertScaleAbs(im,alpha=b.f(i,96,90))
def frame(i):
 if i<192:return model(i)
 if i<624:return people(i-192)
 return finish(i-624)
def proof():
 ids=[14,38,57,79,106,135,155,185,195,210,226,240,270,285,295,312,331,356,385,421,455,489,524,546,577,602,640,658,680,704]
 a=np.vstack([np.hstack([cv.resize(frame(n),(400,225),interpolation=3) for n in ids[j:j+5]]) for j in range(0,len(ids),5)])
 cv.imwrite(str(tmp/'proof.jpg'),a,[1,95])
def export():
 c=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-an','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-c:v','libx264','-preset','medium','-crf','15.5','-g','72','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-x264-params','aq-mode=3:aq-strength=0.79:deblock=-1,-1',str(tmp/'intro.mp4')],stdin=sp.PIPE)
 try:
  for i in range(720):
   a=frame(i);assert a.shape==(1080,1920,3) and a.dtype==np.uint8
   c.stdin.write(np.ascontiguousarray(a))
   if i%96==0:print(i,flush=True)
 finally:c.stdin.close()
 assert c.wait()==0
if __name__=='__main__':export() if 'all' in sys.argv else proof()
