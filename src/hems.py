def hem_origin(o):
 o.shape_key_clear()
 basis=o.shape_key_add(name='垂褶')
 o.data.shape_keys.use_relative=False
 basis.interpolation='KEY_LINEAR'
 p=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',p)
 return p.reshape(-1,3)
def hem_pose(o,prep,f,t,br,step,paths):
 # The drape is an envelope outside both shins and thighs. Its lower folds trail the legs
 # with a smaller crosswind term. Do all vertices of one frame together.
 data=o.data.shape_keys
 q=prep.copy();x,y,z=q.T
 length=-z.min()
 u=np.arctan2(x,-y)
 front=-np.cos(u);v=np.clip((.09-z)/(.09+length),0,1)**1.3
 x+=v*.0096*np.cos(3*u+br)
 y+=v*(np.tanh(x*8)*step*.078+.016*br+.023)
 z+=v*(.011*np.cos(2*u+t*4.76)+.015*np.sin(u+step*2.4))
 # Use smooth extrema to avoid faceting where the flared cloth leaves the knee.
 def low(a,b):return .5*(a+b-np.sqrt((a-b)**2+.00065))
 def high(a,b):return .5*(a+b+np.sqrt((a-b)**2+.00067))
 far=y.copy();near=y.copy()
 for side,points in paths.items():
  h,k,a=points
  h1=np.clip((h.z-z)/max(.01,h.z-k.z),0,1);h2=np.clip((k.z-z)/max(.01,k.z-a.z),0,1)
  xx=h.x+h1*(k.x-h.x)+h2*(a.x-k.x);yy=h.y+h1*(k.y-h.y)+h2*(a.y-k.y)
  r=.098-.012*h2+.027*np.sin(h1*pi)**2
  span=np.abs(x-xx)
  dist=r*np.exp(-.5*(span/.104)**2)
  weight=np.clip((.282-span)/.131,0,1)*np.clip((.036-z)/.189,0,1)*np.minimum(1,abs(front)*2.8)
  weight=weight**2*(3-2*weight)
  near+=(low(near,yy-dist-.033)-near)*weight
  far+=(high(far,yy+dist+.028)-far)*weight
 y[:]=np.where(front<0,near,far)
 # A cloth panel bridges the two knees and sags only gradually back below the leading shin.
 folds=y.reshape(25,-1)
 for _ in range(6):
  folds[1:-1]=.26*folds[2:]+.48*folds[1:-1]+.26*folds[:-2]
  folds[:]=folds*.66+.17*(np.roll(folds,-1,axis=1)+np.roll(folds,1,axis=1))
 y+=.0131*v*np.cos(u*14+.376*t)+.0048*np.sin(20*u+.64*t-4*v)
 x+=.0088*v*np.sin(u*14+.43*t)
 key=o.shape_key_add(name='步态 %04d'%f,from_mix=False)
 key.interpolation='KEY_LINEAR';key.data.foreach_set('co',q.ravel())
 data.eval_time=key.frame;data.keyframe_insert(data_path='eval_time',frame=f)
