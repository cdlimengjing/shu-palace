"""Transitional flexion for the serving woman's fingers, between lowering
and folding at the waist. Restraint and gravity return little finger first."""
from perf_tea_pose import transfer,palm,norm,root
import numpy as np
x={}
for s in [-1,1]:
 p,fs,j=palm()
 w=np.array([192.,109.,-34.])
 ey=norm(np.array([.43,.884,-.068]));ex=norm(np.cross(ey,[.885,-.43,.24]));ez=np.cross(ex,ey)
 R=np.array([ex,ey,ez]).T
 q=np.array([
 [[16,-36,3],[21,-62,21],[14,-87,38],[-1,-108,38]],
 [[-10,-93,4],[-20,-113,13],[-29,-129,26],[-38,-141,44]],
 [[-30,-86,4],[-45,-107,17],[-53,-121,35],[-59,-124,57]],
 [[-48,-77,1],[-60,-97,16],[-68,-109,34],[-71,-109,55]],
 [[-62,-65,-2],[-72,-76,11],[-77,-82,25],[-78,-82,41]]],float)
 if s>0:
  q[:,:,2]+=(np.arange(4)[None,:]*.96)
 else:
  q[2:,:,1]-=np.arange(4)[None,:]*.66
 f=transfer(p,fs,j,w,w+q,R)
 x[str(s)]=f*np.array([s,1,1])*.001
np.savez(root/'work/performance/repose.npz',**x)
