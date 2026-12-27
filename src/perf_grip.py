"""Refit the existing MPFB hand to three bound volumes in carrier coordinates.
Run once in CPython before the Blender pass. Millimetres in solver; metres in asset.
No vertex order or topology changes. Finger pads carry the board, thumbs brace sides."""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
def palm():
 a=(root/'src/ceramics.py').read_text('utf8')
 ns={'root':root}
 exec(a[a.index('def potter_hand()'):a.index('def potter():')].replace('copy(),faces','copy(),faces,joints'),ns)
 p,fs,joints=ns['potter_hand']()
 return p*1000,fs,joints*1000
def length(p):
 return np.maximum(1e-8,np.sqrt((p*p).sum(-1)))
def norm(x):return x/length(x)[...,None]
def rot(a,b):
 u,v=norm(a),norm(b)
 x,y,z=np.cross(u,v)
 s=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+s+s@s/(1+u@v)
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2*t)
def lift(sign):
 p,fs,j=palm()
 joints=np.array([[[176,22,-54],[168,8,-31],[155,-13,-18],[150,-37,-9]],
 [[138,-37,-84],[121,-56,-78],[107,-71,-76],[90,-91,-73]],
 [[116,-20,-88],[94,-43,-78],[76,-60,-76],[57,-78,-73]],
 [[103,-6,-91],[81,-25,-81],[64,-40,-77],[45,-56,-73]],
 [[96,15,-97],[79,7,-90],[67,-1,-83],[52,-12,-77]]],float)
 delta=np.array([[-2.,-3.,-4.],[-5,6,0],[-2,5,0],[2,3,0],[4,2,1.]])
 joints+=(delta[:,None]*np.linspace(0,1,4)[None,:,None])*(sign==1)
 ey=norm(np.array([.614,.758,.218]));ex=norm(np.cross(ey,[.739,-.614,.272]));ez=np.cross(ex,ey)
 R=np.array([ex,ey,ez]).T
 q=p@R.T+[172.,61.,-59.]
 # Use segment frames with Gaussian weights. No independent per-coordinate clamps
 # on finger positions at the underside edge.
 total=np.zeros(len(p));placed=np.zeros_like(p)
 for digit,(source,dest) in enumerate(zip(j,joints)):
  pre=np.array([[0,0,0]]) if digit==0 else .44*source[:1]
  at=np.array([[172,61,-59]]) if digit==0 else np.array([[172,61,-59]])+.44*(dest[:1]-[172,61,-59])
  M=R.copy()
  for i,(a,b,c,d) in enumerate(zip(np.vstack((pre,source)),source,np.vstack((at,dest)),dest)):
   M=rot(M@(b-a),d-c)@M
   s=np.clip((p-a)@(b-a)/length(b-a)**2,0.,1.)[:,None]
   dist=length(p-a-s*(b-a))
   u=(p-a-s*(b-a))@M.T+c+s*(d-c)
   radius=(12.5 if digit==0 else 9.0) if not i else (7.5 if digit==0 else 5.85)
   # Shorten range at palm web to avoid a remote segment influencing a fingertip.
   if i==0:dist=np.maximum(dist,length(p-b)-np.maximum(0,(p-b)@norm(a-b))*.85)
   w=np.exp(-np.minimum(60,(dist/radius)**2))
   total+=w;placed+=w[:,None]*u
 wt=smooth((-p[:,1]-12.)/58.)[:,None]
 q=q*(1-wt)+placed/(total[:,None]+1.e-40)*wt
 start=q.copy()
 edges=set()
 for face in fs:
  for i,v in enumerate(face):
   for b in face[i+1:]:edges.add((min(v,b),max(v,b)))
 a,b=np.array(sorted(edges)).T
 old=length(p[a]-p[b])
 num=np.bincount(np.r_[a,b],minlength=len(p))
 thumb=(p[:,2]>.5*(-p[:,1])+11.)&(p[:,1]>-99.)
 # Rigid anti-penetration constraints for stiff rectangular stack and circular rolls.
 def constrain(q):
  x,y,z=q.T
  go=thumb|(x>143.)
  down=(~go)&(z<-48.)
  outer=(~down)&((x-141)>(-65.5-z))
  gap=np.maximum(0, .47-np.where(outer,x-141,-65.5-z))
  x+=gap*outer;z-=gap*(~outer)
  # Maintain a tangent at the corner across coarse web facets after Catmull-Clark.
  rad=np.exp(-((x-141)/17.)**2-((z+65.5)/15.4)**2)
  carry=np.maximum(0,(8.7-(x-141-z-65.5))*.54*rad**2)*smooth((x-111)/15.)*smooth((z+92)/14.)
  x+=carry;z-=carry
  for yc,rr,end in [(-45,38.3,146+5*sign),(34.5,33.74,153.5-13*sign)]:
   r=np.hypot(z-rr-.54,y-yc)
   x+=np.maximum(0,end+1.25-x)*smooth((rr+3.1-r)/2.6)
  return q
 for it in range(168):
  v=q[a]-q[b]
  step=v*(1.-old/length(v))[:,None]
  diff=np.stack([(np.bincount(b,step[:,col],minlength=len(p))-np.bincount(a,step[:,col],minlength=len(p)))/num for col in range(3)],axis=1)
  q+=.91*diff+(.019 if it<114 else .0021)*(start-q)
  constrain(q)
 ratio=length(q[a]-q[b])/old
 print(sign,'min/median/max edge ratio',np.round(np.percentile(ratio,[0,1,50,99,100]),3))
 print('limits',q.min(0).round(2),q.max(0).round(2),'support',np.sum((q[:,0]<130)&(q[:,2]>-66.5)))
 return q*np.array([sign,1,1])/1000.
if __name__=='__main__':
 folder=root/'work/performance'
 np.savez(folder/'grip.npz',left=lift(1),right=lift(-1))
