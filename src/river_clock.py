"""Southern Jinshui, SI, auxiliary coordinates y measured from its centre line.
The field is never applied to the inner basin, lotus ponds or garden channels."""
import numpy as np, json, hashlib, random
from pathlib import Path
from math import *
ROOT=Path(__file__).resolve().parents[1]
A=np.memmap(ROOT/'work/current.f32',mode='r',dtype='<f4',shape=(17,372,961,4))
frames_per_s=24
def sample(F,x,y):
 x=np.clip((x+42.)*10,0.,959.9998);y=np.clip((y+18.55)*10,0.,370.9998)
 i=x.astype('i');j=y.astype('i');u=(x-i)[...,None];v=(y-j)[...,None]
 return (F[j,i]*(1-u)+F[j,i+1]*u)*(1-v)+(F[j+1,i]*(1-u)+F[j+1,i+1]*u)*v
def field(x,y,t):
 q=min(15.9999,16.-abs((t*2.+2.)%32.-16.));k=int(q);w=q-k
 return (1.-w)*sample(A[k],x,y)+w*sample(A[k+1],x,y)
def seed():
 # Measured existing locations at source 241, plus windrows of broken leaves
 # outside the eastern arches. Keep individual colours and orientations.
 drift=json.loads((ROOT/'work/river-line.json').read_bytes())['drift']
 P=[[n,x,y+222.,a,r*1.28 if n.startswith('水上') else r,1.,0] for n,x,y,z,a,r in drift]
 R=random.Random(3271013);U=R.uniform
 for j,(x,y,w,h,count) in enumerate([(22.01,-7.86,1.75,.413,8),(23.64,-5.16,1.52,.27,5),(26.15,-8.76,1.18,.21,5),(23.13,-6.76,.78,.21,4),(25.8,-9.52,.78,.46,4),(26.71,-10.96,1.7,.41,6),(23.14,4.69,1.69,.41,9),(23.35,7.39,1.41,.49,5),(27.24,-7.86,2.16,.42,7),(30.65,-13.78,2.91,.36,7),(35.36,-15.7,2.74,.52,8),(10.5,-4.66,5.8,2.1,21),(-31.,3.22,8,9,25),(23.27,-11.69,3.13,.48,7),(25.71,-7.64,.8,.17,3)]):
  for k in range(count):
   a=U(-pi,pi);d=sqrt(U(0,1));v=U(.43,.96) if k else U(.87,1.17)
   xx=x+cos(a)*d*w;yy=y+sin(a)*d*h
   if any(hypot(item[1]-xx,item[2]-yy)<.81*(item[4]+.103*v) for item in P):continue
   P.append(['流叶',xx,yy,U(-pi,pi),.124*v,v,R.randrange(8)])
 # Fine detached film bubbles are sparse, not a dense line of white water.
 for x,y,n in [(22.09,-7.33,20),(22.3,-5.23,17),(23.68,-7.36,22),(25.42,-7.62,11),(23.78,5.03,10),(21.34,7.85,11),(21.93,-9.74,7),(26.4,-9.29,5),(26.2,-5.16,8),(28.77,-13.73,6),(23.1,8.19,9),(27.53,-8.26,12)]:
  for k in range(n):
   v=U(.53,1.14)
   P.append(['浮沫',x+U(-1.41,1.35),y+U(-.37,.42),U(-pi,pi),.13*v,v,R.randrange(11)])
 return P
def contact(pos,r,move=True):
 # The conservative rectangular envelope covers the projecting springers.
 x,y=pos.T;err=min(18.52-abs(y)-r)
 if move: y[:]=np.clip(y,r-18.52,18.52-r)
 for cx,h in [(-18.,3.77),(0.,4.72),(18.,3.77)]:
  for cy,w in [(-6.35,.84),(6.35,.84),(-19.05,.924),(19.05,.924)]:
   a=x-cx;b=y-cy;ax=abs(a)-r-h;ay=abs(b)-r-w
   dx=np.maximum(0,abs(a)-h);dy=np.maximum(0,abs(b)-w)
   err=min(err,float(np.min(np.hypot(dx,dy)-r)))
   if move:
    oc=(ax<0)&(ay<0)
    x[:]-=np.where(oc&(ax>ay),np.sign(a)*ax,0)
    y[:]-=np.where(oc&(ax<=ay),np.sign(b)*ay,0)
 return err
def integrate(P):
 xy=np.array([p[1:3] for p in P],float)
 r=np.array([p[4] for p in P],float)
 angle=np.array([p[3] for p in P]);phase=np.arange(len(r))*.618*2*pi
 contact(xy,r+.026)
 def vel(arr,t):return field(arr[:,0],arr[:,1],t)[:,:2]
 def phase_speed(arr,t,angle):
  # A narrow object turns in response to the difference in velocity
  # between its two ends. The blades are under the same wind as the rain.
  h=np.stack((np.cos(angle),np.sin(angle)),axis=-1)
  shear=vel(arr+.097*h,t)-vel(arr-.097*h,t)
  return np.clip((shear[:,1]*h[:,0]-shear[:,0]*h[:,1])/.194,-1.49,1.49)+.091*np.sin(phase+t*1.571)
 pts={241:np.c_[xy,angle]};dist=99.
 for dir,n in [(-1,246),(1,1206)]:
  F=241;arr=xy.copy();theta=angle.copy()
  # Fourth-order integration in 1/24 s steps through the photographed reach.
  for i in range(n):
   t=(F-241)/24;dt=dir/24
   k1=vel(arr,t);k2=vel(arr+k1*(dt*.5),t+dt*.5);k3=vel(arr+k2*(dt*.5),t+dt*.5)
   k4=vel(arr+k3*dt,t+dt)
   arr+=dt/6*(k1+2*k2+2*k3+k4)
   contact(arr,r+.021)
   theta+=dt*phase_speed(arr,t,theta)
   F+=dir;pts[F]=np.c_[arr,theta];dist=min(dist,contact(arr,r,False))
 return pts,dist
def camera(t):
 # Start with a leaf just downstream of the eastern springer. The dolly
 # climbs diagonally, showing the split current before revealing the whole.
 def ease(v):
  v=min(1.,max(0.,v));return v*v*(3.-2.*v)
 a=t*24/119;e=ease((a-.051)/.995);u=ease((a-.244)/.713);h=ease((a-.172)/.603)
 x=27.92+2.36*a+4.76*e+.0053*sin(t*3.7)
 y=-232.62-.92*a-3.47*e+.0036*cos(t*3.4)
 z=-1.62+.21*a+.801*e+.0035*sin(t*7.5)
 dx=-.755-.015*a;dy=.656+.009*a
 g=-.192+.035*a+.289*u
 l=sqrt(dx*dx+dy*dy+g*g)
 return (x,y,z,dx/l,dy/l,g/l,37.4-10.8*h,4.89+1.21*a+17.36*u)
def generate():
 P=seed();pts,clear=integrate(P)
 times=sorted([n for n in pts if (n-241)%(3 if -3<=n<=481 else 12)==0]+[360,1443])
 runs=np.stack([pts[n] for n in times]).astype('<f4')
 np.savez(ROOT/'work/river-tracks.npz',frames=times,data=runs)
 dx=pts[360][:,0]-pts[241][:,0];dy=pts[360][:,1]-pts[241][:,1]
 x,y=pts[241][:,:2].T
 mask=(x>21.85)&(x<28.)&(y< -7.52)&(y>-11.)
 near=(x>21.85)&(x<23.54)&(abs(y+6.35)<.52)
 def group(m):return dict(n=int(m.sum()),dx=float(np.median(dx[m])),dy=float(np.median(dy[m])),range=[float(dx[m].min()),float(dx[m].max())])
 metrics=dict(number=len(P),existing=len([p for p in P if p[0] not in ('流叶','浮沫')]),leaves=sum(p[0]=='流叶' for p in P),foam=sum(p[0]=='浮沫' for p in P),new_nominal_speed_m_s=.418,
              pathClearance_m=clear,first=241,last=360,main=group(mask),lee=group(near),derivation='interpretation, not period hydrometry',
              CXX=hashlib.sha256((ROOT/'src/throughflow.cpp').read_bytes()).hexdigest(),clock=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
 print(json.dumps(metrics,ensure_ascii=False,indent=1))
 assert len(times)==len(set(times)) and clear>.016 and metrics['main']['dx']>1.75 and metrics['lee']['dx']<1.24
 (ROOT/'work/river-receipt.json').write_text(json.dumps(dict(metrics=metrics,points=P),ensure_ascii=False),encoding='utf8')
if __name__=='__main__':generate()
