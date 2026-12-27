"""Real glTF surface passes. Render in object space, rasterise at 1080p."""
import ctypes as C,sys,json,struct,math,time
from pathlib import Path
sys.path.append('work/triposr/modules')
import cv2 as cv,numpy as np
cv.setNumThreads(3)
out=Path('work/overture')
model=next(Path('阶段交付/人物试镜·梨摊/Tripo-H3.5').glob('*.glb'))
f=model.open('rb');f.seek(12);size,=struct.unpack('<I',f.read(4));f.read(4);j=json.loads(f.read(size));f.read(8);raw=f.read()
def view(k,dtype='f'):
 b=j['bufferViews'][k]
 return np.frombuffer(raw,dtype=dtype,offset=b['byteOffset'],count=b['byteLength']//np.dtype(dtype).itemsize)
tex=cv.imdecode(view(0,'u1'),1)
pos,norm,uv,tri=view(1),view(2),view(3),view(4,'i')
assert len(tri)==14900550 and tri.max()<len(pos)//3
scan=C.CDLL(str((out/'scan.dll').resolve())).scan
scan.argtypes=[C.c_int]*4+[C.c_void_p]*6+[C.c_float]*5
scan.restype=None
H,W=1080,1920
buf=np.empty((H,W,6),'f');proj=np.empty_like(pos)
Y,X=np.indices((H,W),'f')
rad=np.exp(-((X-1000)/734)**2-((Y-530)/630)**2)
def rgb(a):return np.clip(a,0,255).astype('u1')
def blur(a,r):return cv.GaussianBlur(a,(0,0),r)
def ease(a,b,x):
 q=min(1,max(0,(x-a)/(b-a)));return q*q*(3-2*q)
def render(t,mode=None):
 a=math.radians(-38+t*.79+279*ease(90,143,t))
 k=ease(78,128,t)
 scale=3700-560*ease(0,70,t)-2190*k
 cy=1-466/scale-9*k/scale
 dx=1120-k*160
 buf[:,:,0]=-3
 scan(W,H,len(pos)//3,len(tri),*[i.ctypes.data for i in (pos,norm,uv,tri,proj,buf)],math.cos(a),math.sin(a),scale,cy,dx)
 d,nx,ny,nz,u,v=cv.split(buf)
 mask=d>-1; z=np.maximum(nz,0);d[~mask]=0
 light=np.clip(-nx*.54+ny*.62+z*.55,0,1)
 rim=(1-np.minimum(z,1))**2
 occ=np.clip(1+(d-blur(d,6))*57,.41,1)
 sh=(.5+.54*light+.21*rim)*occ
 mode=mode or ('white' if t<18 else 'paint' if t<36 else 'pen' if t<54 else 'holo')
 if mode=='holo':
  # Volumetric isolines over the face, narrow luminous contour, travelling light plane.
  y3=(Y-540)/scale-cy
  phase=2*np.pi*(y3*168+d*12+.45*np.sin(21*d)+t*.034)
  line=np.power(.5+.5*np.cos(phase),6)
  x3=(X-dx)/scale
  grid=np.power(.5+.5*np.cos(2*np.pi*(x3*124+d*30)),12)
  sweep=(Y-((t-54)%48)*29+145+d*360)
  glint=np.exp(-(sweep/6)**2)+.55*np.exp(-(sweep/44)**2)
  hi=blur(z,2)-z
  edge=np.clip(hi*1.6,0,1)
  lum=(.08+light*.23+rim*.59+edge*.94+(.32+rim*.34)*line+.1*grid+glint*.78)*mask
  # project actual surface points out of the silhouette, returning at the transition
  part=np.zeros_like(d)
  idx=proj.reshape(-1,3)[::3]
  seed=idx[::11]; t0=np.arange(len(seed),dtype='f')
  dy=np.sin(t0*7.731-t*.063);rx=np.sin(t0*.731+t*.037)
  dis=(.5+.5*np.sin(t0*2.176+t*.046))**6*(200+210*ease(100,136,t))
  xx=(seed[:,0]+rx*dis).astype('i');yy=(seed[:,1]+dy*dis).astype('i')
  good=(xx>=0)&(xx<W)&(yy>=0)&(yy<H)
  part[yy[good],xx[good]]=.53
  lum+=part*(1-mask*.82)
  bloom=blur(lum,3)*.28+cv.resize(blur(cv.resize(lum,(480,270)),10),(W,H))*.32
  gold=np.exp(-(sweep/3)**2)*mask
  img=cv.merge((12+rad*22+lum*252+bloom*184,7+rad*16+lum*230+bloom*173,4+rad*3+lum**2*142+bloom*27+gold*75))
  return rgb(img)
 if mode=='white':
  val=(38+rad*48)*(~mask)+mask*(sh*214+14)
  return rgb(cv.merge((val*1.025,val*1.016,val)))
 col=cv.remap(tex,u*(tex.shape[1]-1),v*(tex.shape[0]-1),cv.INTER_LINEAR)
 if mode=='paint':
  bg=12+rad*64
  im=rgb(col.astype('f')*(sh[:,:,None]*1.12)+rim[:,:,None]*22)
  im[~mask]=rgb(bg[~mask,None]*np.array([.94,1,1.04]))
  return im
 lum=cv.cvtColor(col,cv.COLOR_BGR2GRAY).astype('f')*sh*mask
 edge=np.maximum(blur(lum,2)-lum,0)*2.8+np.maximum(blur(z,3)-z,0)*95
 hatch=((X+Y*.71+d*250)%6<1.6)*.25+((X-Y*.88+d*160)%8<1.6)*.26
 pen=(1-np.clip(lum/213,0,1))
 shade=mask*(edge+pen*(76+hatch*240)+np.maximum(0,.62-sh)*92)
 shade+=cv.dilate(mask.astype('f'),np.ones((4,4),'u1'))*(~mask)*129
 paper=235+rad*12-shade+np.random.default_rng(42).standard_normal(z.shape,dtype='f')*3.1
 return rgb(cv.merge((paper*.895,paper*.975,paper)))
if __name__=='__main__':
 start=time.time()
 for t in (range(144) if 'all' in sys.argv else [7,26,44,65,95,124,141]):
  img=render(t)
  cv.imwrite(str(out/f'mesh{t:03}.jpg'),img,[1,98])
  if t%12==0:print(t,round(time.time()-start,1),flush=True)
  if 'all' not in sys.argv:cv.imwrite(str(out/f'look{t}.jpg'),cv.resize(img,(720,405),interpolation=3))
