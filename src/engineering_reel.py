"""Create a model breakdown reel from recorded Three.js mesh exposures,
original render passes, the C++ trajectory field and the six real sound stems.
Independent ninety-second highlights cut. Captured stages interleave with renders."""
from pathlib import Path
import os,sys,math,wave,functools,subprocess,json,hashlib
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];os.chdir(root)
stage=root/'work/modelshow';rel=root/'阶段交付'
source=rel/'锦城雨歇·150秒阶段版.mp4'
W,H,F=1920,1080,24
C=(31,58,52);R=(143,61,40);L=(242,238,223);S=(84,103,95);G=(237,196,127);Iv=(255,250,232)
primary=cv.VideoCapture(str(source));cv.setNumThreads(2)
assert int(primary.get(7))==3600 and primary.get(5)==24
cur=-8
def get(n,wh=(W,H)):
 global cur
 if cur+1!=n:primary.set(1,n-1)
 ok,v=primary.read();cur=n
 if not ok:raise IOError(str(n))
 return Image.fromarray(cv.cvtColor(cv.resize(v,wh,interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB))
def tile(path,wh=(W,H)):
 im=cv.imdecode(np.fromfile(path,'uint8'),cv.IMREAD_COLOR)
 return Image.fromarray(cv.cvtColor(cv.resize(im,wh,interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB))
@functools.lru_cache(None)
def ft(sz,t):
 name={'h':'Source Han Serif SC Heavy (TrueType).ttf','s':'NotoSerifSC-VF.ttf','b':'msyhbd.ttc','u':'msyh.ttc','n':'georgia.ttf','m':'consola.ttf','f':'simfang.ttf'}[t]
 f=ImageFont.truetype('C:/Windows/Fonts/'+name,sz)
 if t=='s':f.set_variation_by_axes([620])
 return f
def txt(d,x,y,s,z,c=C,f='u',a='lm'):
 d.text((int(x),int(y)),s,fill=c,font=ft(z,f),anchor=a)
def sm(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def fade(t,a,b):return sm((t-a)/(b-a))
def blend(im,lay,amount):
 if amount>=.999:return lay
 if amount<=.001:return im
 return Image.blend(im,lay,amount)
def track(d,cx,y,s,size,color,space,f='s'):
 pos=cx-(len(s)-1)*(size+space)*.5
 for i,c in enumerate(s):txt(d,pos+i*(size+space),y,c,size,color,f,'mm')
@functools.lru_cache(None)
def paper(dark=False):
 y,x=np.indices((H,W),dtype='f')
 f=(1-((x-961)/1245)**2-((y-413)/923)**2)*11+np.random.default_rng(2009).normal(0,.78,x.shape)
 col=(14,35,34) if dark else (237,234,222)
 return Image.fromarray(np.clip(f[:,:,None]+np.array(col),0,255).astype('u1'))
def line(d,coords,c,w=2):d.line(coords,c,width=w)
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def meta(d,top,bot,inv=False):
 a,b=(G,Iv) if inv else (R,C)
 txt(d,92,78,top,21,a,'b');txt(d,1826,78,'锦城雨歇　／　建模手记',21,b,'u','rm')
 txt(d,92,155,bot,48,b,'h')
def veil(im,direction='bottom',amount=.82):
 a=np.linspace(1.,0.,H if direction=='bottom' else W)
 if direction=='bottom':mask=(np.clip(1-a/.42,0,1)**1.12*255*amount).astype('u1')[:,None]
 else:mask=(np.clip(1-(1-a)/.79,0,1)**.8*255*amount).astype('u1')[None,:]
 im.paste((8,22,22),(0,0,W,H),Image.fromarray(mask).resize((W,H)))
def over(im,header,note,t,dur=4,sub=''):
 prog=fade(t,.025,.33)*fade(t,dur-.01,dur-.23)
 a=im.copy();veil(a);d=ImageDraw.Draw(a)
 y=int(935+13*(1-prog))
 line(d,(94,y-34,94,y+66),G,5)
 txt(d,126,y-16,header,28,G,'s')
 txt(d,126,y+42,note,35,Iv,'s')
 if sub:txt(d,1828,y+43,sub,21,L,'u','rm')
 return blend(im,a,prog)
def intro(i):
 t=i/F;im=get(811+i);a=im.copy();veil(a,'left',.88);d=ImageDraw.Draw(a)
 motion=1-fade(t,.02,2.25);xx=129+round(24*motion)
 txt(d,xx,292,'明代成都　／　万历年间',28,G,'s')
 line(d,(xx,345,xx+int(680*fade(t,.02,1.9)),345),G,2)
 track(d,xx+337,491,'锦城雨歇',138,Iv,33+4*motion,'h')
 txt(d,xx,649,'蜀王府三维复原',58,Iv,'s')
 txt(d,xx+2,749,'建模与渲染精选',32,G,'u')
 txt(d,xx,953,'历史情境推演　　约公元 1600 年',24,Iv,'u')
 return blend(im,a,fade(t,-.18,.65)*fade(t,4,3.6))
@functools.lru_cache(None)
def baseMap():
 a=paper().copy();d=ImageDraw.Draw(a)
 meta(d,'空间复原　·　明代成都','从金水河走向承运殿')
 txt(d,94,259,'“南临金水河”',49,R,'s')
 txt(d,94,340,'“中设甬道，旁列民居”',45,R,'s')
 txt(d,98,414,'万历《四川总志》卷二',25,S)
 line(d,(98,474,760,474),(187,178,155))
 txt(d,96,908,'模型总图　／　上北下南',25,C,'b')
 txt(d,96,959,'铺面位置、园林细节与桥梁形制含推演。',24,S)
 m=Image.open('蜀王府·北向总图.png').convert('RGB').crop((150,274,2600,2724)).resize((980,980),Image.Resampling.LANCZOS)
 a.paste(m,(873,50))
 return a
def route(i):
 t=i/F*2;im=baseMap().copy();d=ImageDraw.Draw(im)
 pts=[(0,-378),(0,-222),(0,-175),(0,-91),(0,0)]
 def px(v):x,y=v;return round(1363+980*x/1324),round(540+(112-y)*980/1324)
 labs=[('01','桥南街市','甬道居中，民居和铺面分列两边。',0,.2),('02','金水河与端礼门','过桥后，依次穿过棂星门、端礼门。',1,2.2),('03','承运门与承运殿','沿中轴北行，进入正殿前的庭院。',3,5.8)]
 et=[.35,2.64,4.28,6.22,8.44]
 for j,(num,title,desc,k,start) in enumerate(labs):
  y=536+j*115;on=fade(t,start*.52,start*.52+.52)
  a=im.copy();b=ImageDraw.Draw(a)
  txt(b,98,y,num,29,R,'n');txt(b,176,y,title,32,C,'b')
  txt(b,176,y+48,desc,25,S)
  im=blend(im,a,on)
 d=ImageDraw.Draw(im)
 pos=px(pts[0])
 for j in range(4):
  if t<et[j]:break
  a=px(pts[j]);b=px(pts[j+1]);p=fade(t,et[j],et[j+1]);pos=[round(x+(y-x)*p) for x,y in zip(a,b)]
  line(d,(*a,*pos),(80,52,33),9);line(d,(*a,*pos),(255,214,138),5)
 for j,pt in enumerate(pts):
  if t>=et[j]:
   x,y=px(pt);dot(d,x,y,7,Iv);dot(d,x,y,5,R)
 x,y=pos
 r=round(16+2.3*math.sin(t*4))
 d.ellipse((x-r,y-r,x+r,y+r),outline=G,width=3)
 dot(d,x,y,9,Iv);dot(d,x,y,6,R)
 return im
def passclip(key,i):
 starts={'main6':1825,'column':1945,'park':2929}
 labels={'main6':('正殿前庭','中轴留出通道，花台和往来的侍从分布在两侧。'),'column':('廊柱与衣袖','柱脚留出退漆和水渍，捧卷时双臂随重心轻摆。'),'park':('水榭与林带','树冠高低错落，垂柳靠水，岸边留出浅滩和莲叶。')}
 j=starts[key]+i
 n=j-{'main6':1801,'column':1945,'park':2905}[key]+1
 old=tile('frames/%04d.png'%(624+n) if key=='main6' else 'extra/%s/%04d.png'%(key,n))
 new=get(j)
 k=1-fade(i,6,81);bx=round(k*W)
 comp=new.copy()
 if bx>0:comp.paste(old.crop((0,0,bx,H)))
 dr=ImageDraw.Draw(comp)
 if 1<bx<W-1:
  line(dr,(bx-2,0,bx-2,H),(53,52,39),4);line(dr,(bx,0,bx,H),G,3)
 for x,tx,active in [(90,'调整前',bx>275),(1666,'调整后',bx<1630)]:
  if active:
   dr.rectangle((x,76,x+164,133),fill=(27,53,47))
   txt(dr,x+82,104,tx,24,Iv,'u','mm')
 return over(comp,*labels[key],i/F)
def closeup(k,i):
 start,title,desc={
  'eave':(2041,'檐雨','雨水从瓦沟汇向低处，在滴水尖端坠落。'),
  'tablet':(2150,'题额与彩画','金字高出木底，斜看能看见笔画的厚度。'),
  'lion':(948,'桥南街口','石狮、行人和驮马同框，交代桥头的尺度。'),
  'craft':(589,'陶肆','碗底落案后静止，双手继续向两旁撤开。'),
  'duck':(3061,'东府回池','池水没有贯通的主流，水纹跟着游鸭和鱼群展开。'),
  'river':(1057,'金水河','落叶穿过桥孔，贴近桥墩的浮沫走得更慢。')}[k]
 return over(get(start+i),title,desc,i/F,5 if k=='river' else 4)
@functools.lru_cache(None)
def water_data():
 from river_clock import sample,A
 with np.load(root/'work/river-tracks.npz') as f:
  k=(f['frames']>=241)&(f['frames']<=360);rows=f['data'][k,:,:2];fr=f['frames'][k]
 assert fr[0]==241 and fr[-1]==360
 x,y=rows[0].T
 fast=(x>21.85)&(x<28.)&(y< -7.52)&(y>-11.)
 slow=(x>21.85)&(x<23.54)&(abs(y+6.35)<.52)
 dists=rows[-1,:,0]-x
 report=json.loads((root/'records/river.json').read_bytes())
 for a,m in [('main',fast),('lee',slow)]:
  assert m.sum()==report[a]['n'] and abs(float(np.median(dists[m]))-report[a]['dx'])<.00003
 base=paper(True).copy();dd=ImageDraw.Draw(base);meta(dd,'水体模拟　·　金水河','桥墩如何改变水流',True)
 txt(dd,1825,162,'俯视　　西  →  东　　　5 秒模拟',26,Iv,'u','rm')
 x0,x1,y0,y1=12.82,31.97,-11.28,-4
 wi,hi=1736,660;left,top=92,225
 def mapXY(x,y):return (round(left+wi*(x-x0)/(x1-x0)),round(top+hi*(y1-y)/(y1-y0)))
 mx,my=np.meshgrid(np.linspace(x0,x1,wi,dtype='f'),np.linspace(y1,y0,hi,dtype='f'))
 flow=sample(A[6],mx,my);v=np.clip(np.linalg.norm(flow[:,:,:2],axis=-1)/.62,0,1)
 field=np.array([10,40,46])+v[:,:,None]*np.array([26,84,76])
 bg=Image.fromarray(field.astype('u1'));base.paste(bg,(left,top))
 qx,qy=np.meshgrid(np.arange(x0+.13,x1,.715),np.arange(y0+.25,y1,.44))
 uv=sample(A[6],qx,qy)
 for (x,y),(u,w) in zip(np.stack([qx,qy],-1).reshape(-1,2),uv[:,:,:2].reshape(-1,2)):
  if math.hypot(u,w)<.014:continue
  a=mapXY(x,y);b=mapXY(x+u*.87,y+w*.87)
  if not(left+3<b[0]<left+wi-4 and top+4<b[1]<top+hi-4):continue
  angle=math.atan2(-w,u);col=(125,177,159)
  line(dd,(*a,*b),col,2)
  for h in (-1,1):line(dd,(*b,b[0]-8*math.cos(angle+h*.59),b[1]-8*math.sin(angle+h*.59)),col,2)
 dd.rectangle((*mapXY(14.45,-5.55),*mapXY(21.55,-7.15)),fill=(213,204,178),outline=Iv,width=2)
 txt(dd,*mapXY(18,-6.35),'桥　墩',33,C,'s','mm')
 txt(dd,*mapXY(17.9,-9.29),'桥孔出水区',27,Iv,'b','mm')
 txt(dd,*mapXY(25.4,-6.32),'墩后缓流区',24,Iv,'b','mm')
 txt(dd,94,950,'浮物东移距离中位数',29,Iv,'s')
 txt(dd,95,1005,'按工程流场推演，非历史实测。',23,(180,201,187))
 txt(dd,684,948,'桥孔出水区　51 个样本',24,Iv)
 txt(dd,1135,948,'墩后缓流区　3 个样本',24,Iv)
 return base,rows,fr,fast,slow,mapXY
def river(i):
 base,rows,fr,fast,slow,xy=water_data();im=base.copy();d=ImageDraw.Draw(im)
 j=min(len(fr)-2,max(0,np.searchsorted(fr,241+i)-1))
 q=(i+241-fr[j])/(fr[j+1]-fr[j]);now=rows[j]*(1-q)+rows[j+1]*q
 for key,mask,col,start in [('main',fast,(255,219,141),684),('lee',slow,(255,150,92),1135)]:
  for m in np.flatnonzero(mask):
   p=[xy(*s) for s in rows[:j+1,m]]+[xy(*now[m])]
   line(d,p,col,3);dot(d,*p[-1],5 if key=='main' else 7,col)
  val=np.median(now[mask,0]-rows[0,mask,0])
  txt(d,start,1007,'%4.2f m'%val,40,col,'n')
 txt(d,1824,988,'%05.2f s'%(i/24),27,L,'m','rm')
 return im
def audiofile(path,start=0,length=150):
 with wave.open(str(path),'rb') as fp:
  assert fp.getsampwidth()==3 and fp.getnchannels()==2 and fp.getframerate()==48000
  fp.setpos(round(start*48000));data=np.frombuffer(fp.readframes(round(length*48000)),np.uint8).reshape((-1,3)).astype('i4')
 v=(data[:,0]+(data[:,1]<<8)+(data[:,2]<<16))<<8
 return (v.astype('f')/np.float32(2147483648)).reshape(-1,2)
def ending(i):
 t=i/24
 im=get(3505+i);a=im.copy();veil(a,'bottom',.93);d=ImageDraw.Draw(a)
 track(d,235,850,'锦城雨歇',54,Iv,18,'h')
 txt(d,101,939,'Blender  ·  Three.js  ·  C++',27,G,'n')
 txt(d,1824,871,'参考《明史》卷六十八、万历《四川总志》卷二及东华门遗址相关研究',25,Iv,'u','rm')
 txt(d,1824,939,'明代成都蜀王府　／　历史情境复原，建筑细部与生活场景含推演',23,G,'u','rm')
 return blend(im,a,fade(t,0,.39))
def frame(id):
 sec=id//24
 if sec<4:return intro(id)
 if sec<9:return route(id-4*24)
 if sec<76:
  sched=[(9,'main6'),(18,'eave'),(27,'tablet'),(36,'lion'),(45,'craft'),(58,'park'),(67,'duck')]
  if 54<=sec<58:return passclip('column',id-54*24)
  k=max(j for j,(time,_) in enumerate(sched) if sec>=time);start,key=sched[k];j=id-start*24
  if j<120:
   p=stage/('film%d_%03d.jpg'%(k,j+12))
   v=Image.open(p).convert('RGB');assert v.size==(1920,1080)
   return v
  if k in [0,5]:return passclip(key,j-120)
  return closeup(key,j-120)
 if sec<81:return river(id-76*24)
 if sec<86:return closeup('river',id-81*24)
 if sec<90:return ending(id-86*24)
 raise ValueError(id)
def render(ff,args,tag,start,end):
 opts=[ff,'-nostdin','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1']+args.split()+['-force_key_frames',','.join(str(n-start) for n in [0,4,9,14,18,23,27,32,36,41,45,50,54,58,63,67,72,76,81,86] if start<=n<end),str(stage/('part-'+tag+'.mp4'))]
 c=subprocess.Popen(opts,stdin=subprocess.PIPE,bufsize=1<<24)
 try:
  for n in range(start*24,end*24):
   fr=frame(n);assert fr.size==(1920,1080)
   c.stdin.write(fr.tobytes())
   if n%48==0:print('FRAME',n,'TIME',n//24,flush=True)
 finally:
  c.stdin.close();rc=c.wait()
 if rc:raise RuntimeError(rc)
 print('DONE',tag,(end-start)*24,flush=True)
if __name__=='__main__':
 a=sys.argv
 if a[1]=='sample':
  for t in a[2:]:
   frame(round(float(t)*24)).resize((960,540),Image.Resampling.LANCZOS).save(stage/('sample'+t+'.jpg'),quality=96)
   print(t,flush=True)
 else:render(a[1],a[2],a[3],int(a[4]),int(a[5]))
