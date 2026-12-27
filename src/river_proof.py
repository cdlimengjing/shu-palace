"""An overhead field plot for the production log, not a rendered film frame."""
from river_clock import *
from PIL import Image,ImageDraw,ImageFont
F=A[6]
W=2400;H=1180
img=Image.new('RGB',(W,H),'#15232b');d=ImageDraw.Draw(img)
def font(s,b=False):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',s)
def text(x,y,s,c='#eff2e7',size=40,b=False):d.text((x,y),s,c,font(size,b))
x0,y0=13.0,-10.65
def xy(x,y):return (int(88+(x-x0)*120),int(967-(y-y0)*120))
text(88,47,'金水三桥   /   东桥下游',size=54,b=True)
text(1568,70,'水面速度推演     ·     俯视，右为东     ·     5 秒', '#bac9c8',33)
q,r=np.meshgrid(np.linspace(x0,31.53,2224),np.linspace(-4.,y0,798))
v=sample(F,q,r);m=np.clip(np.linalg.norm(v[:,:,:2],axis=-1)/.6,0,1)
rgb=(np.array((22,50,59))[None,None,:]+m[...,None]*np.array((28,96,85))[None,None,:])
img.paste(Image.fromarray(rgb.astype('uint8')),(88,170))
for y in np.arange(-10.35,-4,.41):
 for x in np.arange(13.19,31.1,.749):
  u,w=sample(F,np.array([x]),np.array([y]))[0,:2]
  if hypot(u,w)<.004:continue
  pt=xy(x,y);z=xy(x+u*1.05,y+w*1.05)
  if z[1]<172 or z[1]>963:continue
  d.line((pt,z),'#98cabc',2);alpha=atan2(-w,u)
  for s in (-1,1):d.line((z,(int(z[0]-10*cos(alpha+s*.57)),int(z[1]-10*sin(alpha+s*.57)))),'#98cabc',2)
a=json.loads((ROOT/'work/river-line.json').read_bytes())['lines']
for n,m,p in a:
 if len(p)==2 and all(14.15<x<21.8 and -229.26<y<-227.46 for x,y in p):
  d.line([xy(x,y+222) for x,y in p],'#b4ac90',3)
d.rectangle([xy(14.45,-5.55),xy(21.55,-7.15)],fill='#d2ccb5',outline='#e1dac3',width=4)
text(524,412,'桥墩','#243c41',45,True)
data=np.load(ROOT/'work/river-tracks.npz')
tr=data['data'][(data['frames']>=241)&(data['frames']<=360)]
for j,(x,y,theta) in enumerate(tr[0]):
 if not (19.5<x<28.74 and -10.43<y< -4.31):continue
 if any(px>31.28 or py> -4.02 or py< -10.55 for px,py,a in tr[:,j]):continue
 coords=[xy(px,py) for px,py,a in tr[:,j]]
 d.line(coords,'#ffdb8a',3)
 xx,yy=coords[-1]
 d.ellipse((xx-7,yy-7,xx+7,yy+7),'#ffdb8a')
text(1200,411,'背流处','#ffe9b9',32,True)
text(88,1020,'箭头表示局部流速，金线是浮物轨迹，圆点为终点。','#c7dbd6',34)
text(1291,1015,'桥孔出水区东移中位数   2.23 m','#ffdb8a',39,True)
text(1291,1075,'墩后缓流区东移中位数   0.31 m','#ffdb8a',39,True)
img.resize((1440,708),Image.Resampling.LANCZOS).save(ROOT/'test/金水河-流速和浮迹.png')
