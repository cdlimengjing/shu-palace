"""Bind one quadrilateral skin across an animated chest, the neck and the four
limbs. Store absolute frame keys, so neither the Python nor C++ runtime is
needed to open the model. The source surfaces are disposable fitting guides."""
def seamless(ox,track,spine,chest,neck,legs,frames,bind=0):
 import ctypes as ct
 dll=ct.CDLL(str(root/'work'/('skin_field.dll' if os.name=='nt' else 'skin_field.so')))
 sew=dll.sew;motion=dll.motion;I=ct.c_int;P=ct.c_void_p
 sew.argtypes=[P,I,P,I,P,P,I,ct.POINTER(I)];sew.restype=I
 motion.argtypes=[I,I,I,P,I,P];motion.restype=I
 def vertices(data):
  a=np.empty((len(data),3),np.float32);data.foreach_get('co',a.ravel());return a
 def part(ob):
  me=ob.data
  if me.shape_keys:
   ks=me.shape_keys.key_blocks
   a=np.stack([vertices(k.data) for k in ks])
   if len(a)!=len(frames):
    ii=np.linspace(0,len(a)-1,len(frames));frac=ii%1
    a=a[ii.astype(int)]*(1-frac[:,None,None])+a[np.ceil(ii).astype(int)]*frac[:,None,None]
  else:a=vertices(me.vertices)[None,:,:].repeat(len(frames),axis=0)
  if ob in (chest,neck):
   for j,f in enumerate(frames):
    p,r=spine(f);a[j]=a[j]@np.asarray(r).T+np.asarray(p)
  me.calc_loop_triangles()
  return a,np.asarray([q.vertices[:] for q in me.loop_triangles],np.int32)
 anatomical=[chest,neck,*legs]
 control=[];tri=[];n=0
 for ob in anatomical:
  a,t=part(ob)
  control.append(a);tri.append(t+n);n+=a.shape[1]
 anatomies=control
 control=np.ascontiguousarray(np.concatenate(control,axis=1),'f')
 tri=np.ascontiguousarray(np.concatenate(tri),'i')
 maxout=85000;nf=I(0);out=np.empty((maxout,3),'f');quads=np.empty((maxout,4),'i')
 count=sew(control[bind].ctypes.data,n,tri.ctypes.data,len(tri),out.ctypes.data,quads.ctypes.data,maxout,ct.byref(nf))
 note('CONTINUOUS SKIN',ox,n,count,nf.value)
 assert 2000<count<maxout and 1000<nf.value<maxout
 v=out[:count];q=quads[:nf.value].copy()
 # Splinters smaller than one voxel are not connected to the shoulder.
 ids=np.arange(count)
 for _ in range(140):
  last=ids.copy();mins=ids[q].min(axis=1)
  for j in range(4):np.minimum.at(ids,q[:,j],mins)
  ids=ids[ids]
  if np.array_equal(last,ids):break
 keep=ids==np.bincount(ids).argmax();q=np.asarray((np.cumsum(keep)-1)[q[keep[q[:,0]]]],'i')
 v=v[keep].copy()
 assert len(v)>.972*count and len(v)>2000,(len(v),count)
 # Surface nets provide a stable vertex layout independent of the animal's stride.
 # A few passes on the rest surface smooth the tangent plane, not the entire gait.
 ii=q.ravel();jj=np.roll(q,-1,1).ravel()
 nbd=np.bincount(ii)
 def lap(a):return np.stack([np.bincount(ii,coord[jj])/nbd for coord in a.T],1)-a
 for k in (.58,.55,.32,-.31,.47,-.27):v+=k*lap(v)
 assert np.isfinite(v).all()
 poses=np.empty((len(frames),len(v),3),'f');poses[0]=v
 result=motion(len(v),len(frames),n,control.ctypes.data,bind,poses.ctypes.data)
 assert result==0,result
 # Local deformations around joints stay on the same connected surface.
 # Blend neighbour displacement on the broadest muscles and preserve the fetlocks.
 factor=np.clip(.27+(v[:,2]-.33)*1.23,.27,.79)[:,None]
 for a in poses:
  delta=a-v
  for i in range(4):delta+=factor*lap(delta)
  a[:]=v+delta
 # Articulate the lower leg on the anatomical centres of the cannon, hock
 # and pastern. A closest point on an axis segment avoids creasing between
 # neighbouring radially weighted skin samples when the joint bends sharply.
 if not ox:
  alllegs=[];binders=[]
  for ctr in anatomies[2:]:
   a=ctr[:,:-2,:].reshape((len(frames),-1,16,3)).mean(axis=2)
   alllegs.append(a)
   mid=a[bind];back=mid[:-1];seg=mid[1:]-back
   # Limit the search to the neighbouring hind/fore quarter.
   A=back.astype('f');S0=seg.astype('f')
   t=((v[:,None,:]-A[None,:,:])*S0[None,:,:]).sum(2)/np.maximum((S0**2).sum(1),.000001)
   t=np.clip(t,0,1)
   nearest=A[None,:,:]+S0[None,:,:]*t[:,:,None]
   d2=((v[:,None,:]-nearest)**2).sum(2);idx=d2.argmin(1)
   j=np.arange(len(v));u=t[j,idx]
   binders.append([d2[j,idx],idx,u,v-nearest[j,idx]])
  closest=np.argmin(np.stack([a[0] for a in binders]),axis=0)
  def tangents(p,idx,u):
   d=p[1:]-p[:-1]
   theta=np.unwrap(np.arctan2(-d[:,2],d[:,0]))
   theta=np.r_[theta[0],(theta[1:]+theta[:-1])*.5,theta[-1]]
   return theta[idx]*(1-u)+theta[idx+1]*u
  for k,(j,idx,u,off) in enumerate(binders):
   hit=np.where((closest==k)&(v[:,2]<.693))[0]
   j=idx[hit];r=u[hit];d=off[hit].copy()
   axis0=tangents(alllegs[k][bind],j,r)
   k0=np.clip((.693-v[hit,2])/.189,0.,1.)
   k0=(k0*k0*(3-2*k0))[:,None]
   for sample,path in enumerate(alllegs[k]):
    pitch=tangents(path,j,r)-axis0
    cx=np.cos(pitch);sx=np.sin(pitch)
    shift=np.stack([cx*d[:,0]+sx*d[:,2],d[:,1],-sx*d[:,0]+cx*d[:,2]],1)
    target=path[j]+(path[j+1]-path[j])*r[:,None]+shift
    poses[sample,hit]+=(target-poses[sample,hit])*k0
  for pp in poses:
   pp+=lap(pp)*np.clip(.573*(.71-pp[:,2])/.19,0.,.57)[:,None]
 # Skin tone gradients follow bind coordinates, with no texture swimming.
 name='耕牛 · 整皮' if ox else '骝马 · 整皮'
 s=Shader(name,'73503a',.537)
 node=s.add('Attribute');node.attribute_name='原皮';p=node.outputs['Vector']
 x,y,z=s.split(p);w=s.noise(p,3.88,4.57,.61,.39)
 ax=s.op('ABSOLUTE',x);ay=s.op('ABSOLUTE',y)
 vig=s.noise(s.vec('MULTIPLY',p,(6.3,14.3,21.61)),24.,3.1,.53,.031)
 vein=s.noise(s.vec('MULTIPLY',p,(1.991,3.32,2.98)),6.74,3.4,.57,.212)
 colour=s.mix(s.remap(w,.273,.79),'604125' if ox else '42251a','af8457' if ox else '845032')
 belly=s.op('MULTIPLY',s.remap(ax,.201,.414,.72,0.,True),s.remap(z,.637,.86,.61,0.,True))
 colour=s.mix(belly,colour,'a17a49' if ox else '8c6040')
 socks=s.op('ADD',z,s.op('MULTIPLY',s.op('SUBTRACT',vein,.5),.073))
 colour=s.mix(s.remap(socks,.236,.706,1,0,True),colour,'473322' if ox else '211814')
 if not ox:
  leg=s.remap(s.op('MULTIPLY',x,y),.006,.063,0,1,True)
  white=s.op('MULTIPLY',s.remap(socks,.139,.242,.847,.0,True),leg)
  colour=s.mix(white,colour,'c3ae89')
 colour=s.mix(1,colour,s.remap(vig,.266,.723,.469,1.61),'MULTIPLY')
 colour=s.mix(1,colour,s.remap(vein,.23,.761,.743,1.25),'MULTIPLY')
 s.set('Base Color',colour)
 s.set('Sheen Weight',.116 if ox else .192);s.set('Sheen Tint',col('946645'))
 s.set('Specular IOR Level',.19 if ox else .252)
 s.set('Roughness',s.remap(w,.216,.703,.411,.676))
 s.bump(vig,.293,.00093,s.bump(vein,.131,.00219))
 o=meshobj(name,poses[0],q,[s.m],smooth=True,parent=track)
 me=o.data;attr=me.attributes.new('原皮','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',v.ravel())
 k=o.shape_key_add(name='形态');sk=o.data.shape_keys;sk.use_relative=False;k.interpolation='KEY_LINEAR'
 for j,f in enumerate(frames):
  if j:
   k=o.shape_key_add(name='行步 %03d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
   k.data.foreach_set('co',poses[j].ravel())
  if j in (0,len(frames)-1) or f-frames[j-1]!=frames[1]-frames[0] or frames[j+1]-f!=frames[1]-frames[0]:
   sk.eval_time=k.frame;sk.keyframe_insert(data_path='eval_time',frame=f)
 for lay in sk.animation_data.action.layers:
  for st in lay.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 sub=o.modifiers.new('皮下筋络','SUBSURF');sub.render_levels=1;sub.levels=0
 def volume(a):return np.sum(np.cross(a[q[:,1]]-a[q[:,0]],a[q[:,3]]-a[q[:,0]])*a[q[:,0]])/3
 vols=np.array([volume(a) for a in poses[::3]])
 assert np.isfinite(poses).all() and vols.min()>.129
 note('ANIMAL BODY',len(v),len(q),len(poses),np.round([vols.min(),vols.max()],4))
 herd_log['motion']['cowmesh' if ox else 'horsemesh']=dict(v=len(v),quads=len(q),volume_m3=[float(vols.min()),float(vols.max())])
 for ob in anatomical:
  me=ob.data;kill(ob)
  if not me.users:D.meshes.remove(me)
 return o
