"""Full HD book cut. All times are integer 24 fps frames. The score bar is 45 frames."""
import cv2 as cv, numpy as np,sys,subprocess,functools,math,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
cv.setNumThreads(3)
W,H=1920,1080
out=Path('work/flipbook');film=Path('work/modelshow/part-film.mp4')
ink=(32,53,49);red=(147,54,35);cream=(251,242,215)
cache=functools.lru_cache
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def f(t,x,y):return ease((t-x)/(y-x))
def fade(a,b,p):
 if p<=0:return a
 if p>=1:return b
 return cv.addWeighted(a,1-p,b,p,0)
def load(path,alpha=False):
 im=cv.imdecode(np.fromfile(path,'u1'),cv.IMREAD_UNCHANGED if alpha else cv.IMREAD_COLOR)
 assert im is not None,path
 return im
@cache(None)
def font(size,brush=False):
 if brush:return ImageFont.truetype('assets/lettering/MaShanZheng-Regular.ttf',size)
 t=ImageFont.truetype('C:/Windows/Fonts/NotoSerifSC-VF.ttf',size)
 t.set_variation_by_axes([670]);return t
def label(d,x,y,s,size,col=ink,gap=5,brush=False,vertical=False):
 for i,c in enumerate(s):
  a=(size+gap)*i;d.text((x+(0 if vertical else a),y+(a if vertical else 0)),c,font=font(size,brush),fill=col,anchor='mm')
@cache(None)
def sheet(k):
 y,x=np.indices((H,W),'f');rng=np.random.default_rng(140+k)
 m=rng.normal(0,2.05,(H,W)).astype('f')
 for l,a in [(8,1.1),(3,.84),(88,1.55),(402,2.1)]:
  m+=cv.resize(rng.normal(size=(H//l,W//l)).astype('f')*a,(W,H),interpolation=cv.INTER_CUBIC)
 m+=6-((x-906)/1050)**2*13-((y-406)/770)**2*15
 m-=15*np.exp(-x/31)+5*np.exp(-(1919-x)/14)
 bg=np.stack([np.clip(c+m,0,255).astype('u1') for c in [(212,228,236),(205,220,229),(211,227,236)][k]],axis=-1)
 tmp=bg.copy()
 for xx in range(100,W,86):cv.line(tmp,(xx,0),(xx,H),(87,113,119),1)
 for yy in range(67,H,86):cv.line(tmp,(0,yy),(W,yy),(87,113,119),1)
 bg=fade(bg,tmp,[.112,.048,.024][k])
 for xx in [100,1820]:
  for yy in [67,1013]:
   cv.line(bg,(xx-11,yy),(xx+11,yy),(130,151,160),1)
   cv.line(bg,(xx,yy-11),(xx,yy+11),(130,151,160),1)
 return bg
def compose(bg,rgba):
 mask=cv.cvtColor(rgba[:,:,3],cv.COLOR_GRAY2BGR)
 return cv.add(cv.multiply(cv.cvtColor(rgba,cv.COLOR_BGRA2BGR),mask,scale=1/255),cv.multiply(bg,cv.bitwise_not(mask),scale=1/255))
def overlay(im,layer,px,py,a=1):
 v=np.asarray(layer)[:,:,[2,1,0,3]].copy()
 if a!=1:v[:,:,3]=np.rint(v[:,:,3]*a).astype('u1')
 roi=im[py:py+layer.height,px:px+layer.width]
 roi[:]=compose(roi,v)
@cache(None)
def tag(idx,k):
 obj,stages={
  0:('承运殿',['构件线框','白模装配','构件分色']),
  1:('檐瓦',['网格','勾头与滴水','釉色']),
  2:('题额',['字形轮廓','浮雕','贴金']),
  3:('石狮',['网格','雕纹','石色']),
  5:('庭树',['C++ 分枝','叶簇生成','冠层分色']),
  6:('游鸭',['网格','羽片','羽色'])}[idx]
 layer=Image.new('RGBA',(660,98));d=ImageDraw.Draw(layer)
 label(d,33,43,obj,47,ink,4,True)
 dx=len(obj)*51+40
 d.line((dx,26,dx,62),fill=red,width=3)
 word=stages[k]
 if word.startswith('C++'):
  d.text((dx+27,43),'C++',anchor='lm',fill=ink,font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',29))
  label(d,dx+129,42,'分枝',31)
 else:label(d,dx+39,43,word,31)
 return layer
@cache(None)
def heading():
 layer=Image.new('RGBA',(238,780));d=ImageDraw.Draw(layer)
 label(d,145,89,'锦城雨歇',122,ink,6,True,True)
 label(d,42,64,'蜀王府建模',37,ink,13,False,True)
 d.rounded_rectangle((14,311,70,409),5,fill=red)
 d.rounded_rectangle((17,314,67,406),4,outline=cream,width=1)
 label(d,42,337,'成都',37,cream,6,True,True)
 return layer
@cache(None)
def corner(s):
 layer=Image.new('RGBA',(170,80));d=ImageDraw.Draw(layer)
 for j,ch in enumerate(s):d.text((60+j*42,40),ch,font=font(35),anchor='mm',fill=cream,stroke_width=2,stroke_fill=(15,21,22,148))
 return layer
def division(a,b,t,dur,before,curve):
 # old image left, revised image right. Travel returns across the subject.
 x=1.
 for (u,p),(v,q) in zip(curve,curve[1:]):
  if t>=u:x=p+(q-p)*f(t,u,v)
 pos=round(x*W)
 if pos<2:return b
 if pos>=W-1:return a
 im=b.copy();im[:,:pos]=a[:,:pos]
 col=(176,222,246)
 cv.line(im,(pos-2,0),(pos-2,H),(35,41,51),2)
 cv.line(im,(pos,0),(pos,H),col,3)
 for sign in [-1,1]:
  p=(pos+sign*17,905)
  cv.polylines(im,[np.array([[p[0]-sign*8,p[1]-9],p,[p[0]-sign*8,p[1]+9]],np.int32)],False,col,3,cv.LINE_AA)
 alpha=f(t,1,11)*f(t,dur,dur-13)
 if pos>143:overlay(im,corner(before),67,862,alpha*f(pos,143,281))
 if pos<W-143:overlay(im,corner('成品'),W-235,862,alpha*f(pos,W-143,W-281))
 return im
# Unit normal to a moving diagonal cylinder. Backside is sampled from
# reflected page coordinates, then attenuated for ink transmission.
yy,xx=np.indices((H//3,W//3),'f');yy=yy*3+1;xx=xx*3+1
@cache(48)
def curlmap(step,steps,variant):
 t=step/steps;p=.65*ease(t)+.35*t
 slope=(.14+.145*math.sin(math.pi*p))*(1 if variant==0 else -.74)
 nx=(1+slope*slope)**-.5;ny=slope*nx
 R=30+114*math.sin(math.pi*p)
 bound=W*nx+H/2*abs(ny)
 apex=bound*(1-p)-H/2*abs(ny)*p+R*(1-p)
 d=apex-xx*nx-(yy-H*.5)*ny
 u=np.clip(1-d/R,0,1)
 arc=R*np.arcsin(u)
 delta=np.where(d<R,d-R+np.pi*R-arc,2*(d-R)+np.pi*R)
 sx=xx+delta*nx;sy=yy+delta*ny
 valid=(d>=0)&(sx<W)&(sy<H)&(sy>=0)
 front=np.where(d>R,0,d-R+arc)
 dr=np.where(valid,delta,front)
 light=np.where(d<0,1-.36*np.exp(np.clip(d/(R*.82),-20,0)),np.where(valid,.84-.36*u**4+.12*np.exp(-((u-.69)*6)**2),1-.40*u**5))
 light-=.13*np.exp(-np.abs(d)/3)
 light-=np.where((~valid)&(d>=0),.19*np.exp(-np.maximum.reduce([sx-W,sy-H,-sy,np.zeros_like(d)])/44),0)
 def resize(a,typ=cv.INTER_LINEAR):return cv.resize(a,(W,H),interpolation=typ)
 coord=cv.merge((resize(xx+dr*nx),resize(yy+dr*ny)))
 return (*cv.convertMaps(coord,None,cv.CV_16SC2),resize(valid.astype('u1')*255),resize((d<0).astype('u1')*255),resize(np.clip(light*244,0,255).astype('u1')))
def turn(a,b,step,steps=18,variant=0):
 if step<=0:return a
 if step>=steps:return b
 u,v,back,reveal,gain=curlmap(step,steps,variant)
 z=cv.remap(a,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 verso=fade(sheet(0),z,.23)
 cv.copyTo(verso,cv.threshold(back,127,255,cv.THRESH_BINARY)[1],z)
 cv.copyTo(b,cv.threshold(reveal,127,255,cv.THRESH_BINARY)[1],z)
 return cv.multiply(z,cv.cvtColor(gain,cv.COLOR_GRAY2BGR),scale=1/244)
def model(idx,t,k):
 a=load(out/f'{idx}_{t}_{k}.png',True)
 im=compose(sheet(k),a)
 if idx==0 and t<80:overlay(im,heading(),116,158,f(t,-10,10)*f(t,79,64))
 if idx!=0 or t>36:overlay(im,tag(idx,k),101,914,1 if idx!=0 else f(t,36,47))
 return im
def drawing(idx,t):
 a,c=(90,157) if idx==0 else (56,113) if idx==5 else (45,90)
 for k,cut in enumerate([a,c]):
  if t<cut-10:return model(idx,t,k)
  if t<cut+7:
   prev=model(idx,t,k);nxt=model(idx,t,k+1)
   if idx==5 or idx==6 and k==0 or idx==3 and k==1:
    return fade(prev,nxt,f(t,cut-10,cut+6))
   return turn(prev,nxt,t-cut+10,17,k)
 return model(idx,t,2)
cap=cv.VideoCapture(str(film))
assert int(cap.get(7))==3600 and int(cap.get(3))==W
@cache(12)
def get(n):
 if int(cap.get(1))!=n-1:cap.set(1,n-1)
 ok,v=cap.read();assert ok,n
 return v
def old(path):
 return cv.resize(load(path),(W,H),interpolation=cv.INTER_AREA)
def clay(name,n):
 return load(out/f'pass_{name}_{n}.jpg')
# Four split-screen moves, with different left and right travel to suit each subject.
curves={
 'hall':[(7,1),(24,.5),(34,.5),(47,.14),(51,.14),(76,.837),(82,.837),(110,0)],
 'column':[(2,1),(15,.5),(21,.5),(35,.105),(51,.73),(70,0)],
 'park':[(8,1),(25,.5),(36,.5),(52,.123),(73,.85),(78,.85),(104,0)],
 'sign':[(7,1),(20,.5),(25,.5),(36,.14),(51,.795),(70,0)]}
def scene(key,t):
 if type(key)==int:return drawing(key,t)
 if key=='hall':
  b=get(1805+t)
  if t>=110:return b
  a=old('frames/%04d.png'%(629+t))
  return division(a,b,t,110,'初稿',curves[key])
 if key=='column':
  b=get(1947+t)
  if t>=70:return b
  return division(old('extra/column/%04d.png'%(3+t)),b,t,70,'初稿',curves[key])
 if key=='park':
  b=get(2908+t)
  if t>=104:return b
  return division(clay('park',3+t),b,t,104,'白模',curves[key])
 if key=='sign':
  b=get(2147+t)
  if t>=70:return b
  return division(clay('bracket',10+t),b,t,70,'白模',curves[key])
 if key=='tiles':
  b=get(2043+t)
  if t>=39:return b
  return turn(clay('main7',t+2),b,t-16,23)
 if key=='market':
  return old('work/cityHQ/'+('stove/%04d.png'%(26+t) if t<45 else 'fruit/%04d.png'%(t-27)))
 return get({'study':2640,'pond':3079,'water':1075,'lion':949,'court':1591,'city':3466}[key]+t)
edit=[(0,0),(5,'hall'),(8,1),(11,'tiles'),(13,2),(16,'sign'),(18,'column'),(20,'study'),(22,5),(26,'park'),(29,6),(32,'pond'),(34,'water'),(36,3),(39,'lion'),(41,'market'),(43,'court'),(45,'city')]
def frame(i):
 k=max(j for j,e in enumerate(edit) if i>=e[0]*45)
 bar,key=edit[k];t=i-bar*45
 im=scene(key,t)
 # reveal full-frame photography on the first downbeat of each section
 if type(key)==int:
  nextbar,live=edit[k+1];left=nextbar*45-i
  if left<=8:im=turn(im,scene(live,0),9-left,17)
 elif key in ['hall','tiles','sign','park','pond','lion'] and t<8:
  prev=edit[k-1];m=(bar-prev[0])*45
  im=turn(drawing(prev[1],m-1),im,t+9,17)
 if i>2132:im=cv.convertScaleAbs(im,alpha=f(i,2166,2132))
 return im
def preview(ids,cols=3,width=480,name='proof'):
 height=width*9//16
 screen=np.zeros((height*math.ceil(len(ids)/cols),cols*width,3),'u1')
 for j,n in enumerate(ids):
  img=frame(n);x=j%cols*width;y=j//cols*height
  screen[y:y+height,x:x+width]=cv.resize(img,(width,height),interpolation=cv.INTER_AREA)
 cv.imwrite(str(out/(name+'.jpg')),screen,[1,95])
def export(ff):
 start=time.time()
 cmd=[ff,'-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','16.8','-maxrate','13400k','-bufsize','19500k','-g','48',str(out/'book.mp4')]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for i in range(2160):
   im=frame(i)
   if i%90==0:print('frame',i,'sec',round(time.time()-start,1),flush=True)
   p.stdin.write(memoryview(im))
 finally:p.stdin.close()
 assert p.wait()==0
 print('done',time.time()-start)
if __name__=='__main__':
 if len(sys.argv)>1:export(sys.argv[1])
 else:preview([16,54,89,120,155,201,232,249,273,302,350,389,433,471,573,633,704,746,798,853,946,1037,1122,1242],4,408)
