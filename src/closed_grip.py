"""Bind a five-digit hand to a round bamboo shaft. Internal coordinates in mm.
The thumb opposes the index. The other four fingers follow different arcs.
The last rows of the wrist are left free to follow a second rigid body."""
import numpy as np
def knit_hand(rest,bones):
 def ease(x):
  a=np.clip(x,0,1)
  return a*a*(3-2*a)
 def unit(x):return x/np.maximum(1.e-9,np.linalg.norm(x,axis=-1,keepdims=True))
 p=np.asarray(rest)*1000.
 b=np.asarray(bones)*1000.
 out=p.copy()
 x,y,z=p.T;s=-y
 palm=ease((s-7)/82)
 # The wrist approaches obliquely, the metacarpals flatten on the shaft.
 out[:,0]=18.7+11.8*palm+x*(1-.058*palm)
 out[:,1]=83.8+y*.946+2.*palm
 out[:,2]=-3.17*(1-palm)+z*(1.-.061*palm)
 def closest(j):
  a=b[j,:-1,:];d=np.diff(b[j],axis=0)
  u=np.clip(np.sum((p[:,None,:]-a)*d,axis=2)/np.sum(d*d,axis=1),0,1)
  pts=a[None,:,:]+d[None,:,:]*u[:,:,None]
  return np.linalg.norm(p[:,None,:]-pts,axis=-1).min(axis=-1)
 who=np.stack([closest(i) for i in range(5)],axis=1)
 idx=who.argmin(axis=1)
 # Flexion centres and the places where digits meet the web. Use a
 # continuous arc-length map in each sector to avoid box-shaped knuckles.
 for i in (1,2,3,4):
  j=b[i];q=-j[:,1]
  seg=np.diff(j,axis=0)
  tang=unit(np.vstack((seg[0],seg[1:]+seg[:-1],seg[-1])))
  xx=np.interp(s,q,j[:,0]);zz=np.interp(s,q,j[:,2])
  tangent=np.column_stack([np.interp(s,q,v) for v in tang.T])
  tangent=unit(tangent)
  radial=unit(np.cross(tangent,[0.,0.,-1.]))
  axial=unit(np.cross(tangent,radial))
  delta=p-np.column_stack((xx,y,zz))
  t=np.interp(s,q,np.r_[0,np.linalg.norm(seg,axis=1).cumsum()])
  t+=np.sum(delta*tangent,axis=1)+np.minimum(0,s-q[0])+np.maximum(0,s-q[-1])
  frac=ease(t/(np.linalg.norm(seg,axis=1).sum()+1))
  dr=np.sum(delta*radial,axis=1)
  dh=np.sum(delta*axial,axis=1)
  r=(27.11,27.55,26.53,25.83)[i-1]-2.75*frac
  angle=(-.453,-.466,-.354,-.118)[i-1]-t/(27.52 if i!=4 else 25.65)
  span=(.94,.886,.897,.9)[i-1]
  zz=(28.62,8.17,-10.87,-28.45)[i-1]+dh*span-2.381*frac+.331*np.cos(2.44*angle)
  dest=np.column_stack(((r+.964*dr)*np.cos(angle),(r+.964*dr)*np.sin(angle),zz))
  u=ease((t+22.)/30.)*(idx==i)
  out+=(dest-out)*u[:,None]
 # Opposed thumb. Transport each ring from the original thumb axis to
 # the new one. Do not roll the nail down into the opposing fingertips.
 thumb=b[0]
 goals=np.array([[13.,51.,23.],[-7.,37.6,37.4],[-36.,16.,33.],[-37.35,-13.4,22.64]])
 d=np.diff(thumb,axis=0)
 frac=np.sum((p[:,None,:]-thumb[None,:-1,:])*d,axis=2)/np.sum(d*d,axis=1)
 u=np.clip(frac,0,1);u[:,0]=np.minimum(frac[:,0],1);u[:,-1]=np.maximum(frac[:,-1],0)
 ref=thumb[None,:-1]+u[:,:,None]*d
 k=np.linalg.norm(p[:,None,:]-ref,axis=2).argmin(axis=1)
 f=np.arange(len(p));u=u[f,k]
 def tangents(d):
  a=unit(d)
  b=unit(np.vstack((a[0],a[1:]+a[:-1],a[-1])))
  w=np.clip(u,0,1)[:,None]
  return unit(b[k]*(1-w)+b[k+1]*w)
 h=np.diff(goals,axis=0)
 a=tangents(d);c=tangents(h);v=np.cross(a,c)
 old=p-ref[f,k]
 new=old+np.cross(v,old)+np.cross(v,np.cross(v,old))/(1+np.sum(a*c,axis=1,keepdims=True))
 target=goals[k]+h[k]*u[:,None]+new
 mask=ease((k+u+.117)/1.36)*ease((who[:,1:].min(axis=1)-who[:,0]+16)/32)
 out+=(target-out)*mask[:,None]
 # A very shallow impression in the soft pads. Subdivision is verified on
 # the final mesh separately. The shaft tapers upwards between 16 and 15 mm.
 # A narrow web should slide up the shaft without the leading knuckle
 # pinching the middle digit. Correct the base mesh *before* subdivision.
 out[:,2]+=2.54*(idx==1)*np.clip((s-62.)/42.,0,1)
 out[:,0]-=2.14*(idx==0)*np.clip((-x-17.)/33.,0,1)**1.4
 r=np.linalg.norm(out[:,:2],axis=-1)
 demand=np.interp(out[:,2],[-102,47],[16.,15.])+np.interp(out[:,2],[-30.,-11.,8.,29.],[.437,.547,.604,.582])+1.177*ease((out[:,1]+4)/11.)*ease((out[:,2]-11)/15)
 out[:,:2]*=np.maximum(1,demand/np.maximum(.001,r))[:,None]
 return out*.001,ease((32-s)/44),idx
