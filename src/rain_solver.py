"""Bake the slopes of a damped 2-D wave equation. Periodic tile, open rain forcing, 96 Hz.
Run with Python, numpy and opencv-python. The images encode normals, not scenic backdrops."""
from pathlib import Path
import cv2,numpy as np, time,json
root=Path(__file__).resolve().parents[1]
folder=root/'water';folder.mkdir(exist_ok=True)
R=np.random.default_rng(123792)
n=1344;length=10.5
dx=length/n;dt=1/96;speed=.423;courant=dt*speed/dx
A=np.zeros((n,n),np.float32);vel=A.copy();F=A.copy()
cv2.setNumThreads(3)
def impulse(size):
 xx=np.arange(-7,8,dtype=np.float32)/size
 d2=xx[None,:]**2+xx[:,None]**2
 return np.exp(-.5*d2)*(1-.285*d2)
kernel=np.array([[1,4,1],[4,-20,4],[1,4,1]],dtype='f')/6
splats=[impulse(r) for r in (1,1.36,1.62,2)]
start=time.perf_counter()
log=[]
edge=np.zeros((n+2,n+2),np.float32);tmp=edge.copy()
for step in range(-216,480*4):
 # Isotropic 9-point Laplacian and proportional velocity damping.
 cv2.copyMakeBorder(A,1,1,1,1,cv2.BORDER_WRAP,dst=edge)
 lap=cv2.filter2D(edge,-1,kernel,dst=tmp)[1:-1,1:-1]
 cv2.addWeighted(vel,.9825,lap,courant**2,0,dst=vel)
 k=int(R.poisson((51+18*np.sin(.008*step)+17*np.sin(.014*step))/96))
 for j in range(k):
  y,x=R.integers(8,n-8,2)
  a=R.exponential(.00107)+.0005
  vel[y-7:y+8,x-7:x+8]-=min(.0038,a)*splats[R.choice(4,p=(.36,.38,.22,.04))]
 # Terrace outlets drain across the sandstone edge. Their events also drive the audio.
 if step>=0 and step%11==0 and R.random()<.76:
  wx=float(R.choice([149.143,152.361,158.824,163.987]))+R.normal(0,.013);wy=161.919+R.normal(0,.027)
  x=int(wx/dx)%n;y=n-1-int(wy/dx)%n
  if min(x,y,n-x,n-y)>8:
   vel[y-7:y+8,x-7:x+8]-=.005*splats[3]
   log.append([step/4+1,wx,wy])
 A+=vel
 if step>=0 and step%4==0:
  cv2.copyMakeBorder(A,1,1,1,1,cv2.BORDER_WRAP,dst=edge)
  x=cv2.Sobel(edge,cv2.CV_32F,1,0,ksize=3,scale=-1/(dx*8))[1:-1,1:-1]
  y=cv2.Sobel(edge,cv2.CV_32F,0,1,ksize=3,scale=1/(dx*8))[1:-1,1:-1]
  # Encode signed slopes with extra precision for quiet water. Scale is undone in the material.
  f=1/np.sqrt(1+16*(x*x+y*y))
  out=np.empty((n,n,3),np.uint8)
  out[:,:,0]=np.rint(127.5+127.5*f)
  out[:,:,1]=np.rint(127.5+510*y*f)
  out[:,:,2]=np.rint(127.5+510*x*f)
  frame=step//4+1
  assert np.isfinite(A).all() and np.max(np.abs(A))<.1
  assert cv2.imwrite(str(folder/f'R{frame:04}.png'),out,[cv2.IMWRITE_PNG_COMPRESSION,1])
  if frame%20==0:print(frame,'slope',np.std(x),np.max(x),'seconds',round(time.perf_counter()-start,3),flush=True)
(root/'records'/'droplets.json').write_text(json.dumps(log))
