"""Hand coordinates in the serving-tray frame. Solve a support pose at both ends
of the approach and a soft resting pose. Units inside the solver are mm."""
from perf_grip import palm,length,norm,rot,smooth,root
import numpy as np
def transfer(p,fs,j,wrist,dest,R,rigid=None):
 p=p*.95;j=j*.95
 q=p@R.T+wrist
 total=np.zeros(len(q));placed=np.zeros_like(p)
 for digit,(source,target) in enumerate(zip(j,dest)):
  pre=np.array([[0,0,0]]) if digit==0 else .44*source[:1]
  at=wrist[None,:] if digit==0 else wrist+.44*(target[:1]-wrist)
  M=R.copy()
  for i,(a,b,c,d) in enumerate(zip(np.vstack((pre,source)),source,np.vstack((at,target)),target)):
   M=rot(M@(b-a),d-c)@M
   s=np.clip((p-a)@(b-a)/length(b-a)**2,0.,1.)[:,None]
   dist=length(p-a-s*(b-a))
   u=(p-a-s*(b-a))@M.T+c+s*(d-c)
   radius=(12.7 if digit==0 else 9.0) if not i else (7.5 if digit==0 else 5.85)
   if i==0:dist=np.maximum(dist,length(p-b)-np.maximum(0,(p-b)@norm(a-b))*.85)
   w=np.exp(-np.minimum(60,(dist/radius)**2))
   total+=w;placed+=w[:,None]*u
 wt=smooth((-p[:,1]-12.)/58.)[:,None]
 q=q*(1-wt)+placed/(total[:,None]+1.e-40)*wt
 start=q.copy()
 edges=set()
 for face in fs:
  for i,v in enumerate(face):
   for t in face[i+1:]:edges.add((min(v,t),max(v,t)))
 a,b=np.array(sorted(edges)).T
 old=length(p[a]-p[b])
 num=np.bincount(np.r_[a,b],minlength=len(p))
 for it in range(240):
  v=q[a]-q[b]
  step=v*(1.-old/length(v))[:,None]
  diff=np.stack([(np.bincount(b,step[:,col],minlength=len(p))-np.bincount(a,step[:,col],minlength=len(p)))/num for col in range(3)],axis=1)
  q+=.89*diff+(.032 if it<112 else .011 if it<170 else .0028)*(start-q)
  if rigid is not None:rigid(q)
 ratio=length(q[a]-q[b])/old
 print('edge ratio',np.round(np.percentile(ratio,[0,1,50,99,100]),3))
 return q
def hand(delta,s,relax=False):
 p,fs,j=palm()
 # Individual fingertips are spaced across the serving board. The thumb braces the rim.
 wrist=np.array([181+11*delta,83+26*delta,-34.])
 w=wrist
 grip=np.array([[[205,78,-30],[224,61,-16],[229,39,7],[221,20,20]],
             [[183,15,-26],[174,-8,-21],[162,-25,-18],[149,-44,-16]],
             [[160,24,-29],[145,-2,-21],[132,-19,-18],[119,-35,-16]],
             [[146,38,-30],[132,14,-24],[121,-2,-21],[109,-18,-17]],
             [[135,60,-30],[123,48,-24],[114,37,-21],[107,19,-19]]],dtype=float)
 adjust=(1-delta)*np.array([[[ -6,-12,1],[-1,-13,1],[0,-14,1],[0,-13,0]]]+[[[-6,-23,0],[-4,-23,0],[-2,-21,0],[-1,-19,0]]]*4)
 grip+=adjust
 if s<0:grip[:, :, 1]+=np.array([.6,-2.5,-1.,-.9,2.1])[:,None]
 # At rest turn the thumb towards the other hand. Keep finger lengths and a slightly bent small finger.
 if relax:
  grip=w+np.array([[[7,-32,9],[9,-57,20],[8,-87,23],[.5,-108,24]],
       [[-8,-95,5],[-14,-118,6],[-20,-135,12],[-29,-152,22]],
       [[-30,-86,3],[-45,-112,7],[-55,-131,15],[-63,-148,26]],
       [[-46,-76,0],[-62,-99,5],[-72,-114,15],[-83,-130,28]],
       [[-58,-59,-2],[-72,-74,3],[-82,-87,13],[-90,-98,27]]])
 ey=norm(np.array([.43,.884,-.068]));ex=norm(np.cross(ey,[.885,-.43,.24]));ez=np.cross(ex,ey)
 R=np.array([ex,ey,ez]).T
 def limit(q):
  x,y,z=q.T
  outside=x-216.5>-9.5-z
  gap=np.maximum(0,.425-np.where(outside,x-216.5,-9.5-z))
  x+=outside*gap;z-=(~outside)*gap
  # Tangent near the bevel. Protect the fingers from the narrow feet under the board.
  rim=np.exp(-((x-216.5)/13.)**2-((z+9.5)/12.)**2)
  shift=np.maximum(0,(6.8-(x-216.5-z-9.5))*.51*rim)
  x+=shift;z-=shift
  x[:]=np.maximum(x,96.2)
 q=transfer(p,fs,j,w,grip,R,None if relax else limit)
 print('travel',delta,'side',s,'relaxed',relax,'pad support',int(((q[:,0]<205)&(q[:,2]>-10.65)).sum()),'min/max',q.min(0).round(2),q.max(0).round(2))
 return q*np.array([s,1,1])/1000.
if __name__=='__main__':
 poses={}
 for s in [-1,1]:
  poses[str(s)]=np.stack([hand(0,s),hand(1,s),hand(1,s,True)])
 np.savez(root/'work/performance/tray.npz',**poses)
