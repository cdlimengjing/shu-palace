"""Skin the pear seller's wrist through the hand opening. All deformation is
in joint space, evaluated from the original paper grip and both elbow tracks."""
from collections import Counter
def wrist_join():
 actor=D.objects['05 · 果摊主人']
 hands=[o for o in actor.children_recursive if o.name.startswith('五指 · 捧梨')]
 arms=[o for o in actor.children_recursive if o.name.startswith('腕与里袖')]
 assert len(hands)==len(arms)==2
 def curves(ob):
  a=ob.animation_data
  return {(c.data_path,c.array_index):c for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves}
 tracks={o:curves(o) for o in hands+arms}
 def local(o,t):
  def v(s):
   return [tracks[o][s,i].evaluate(t) if (s,i) in tracks[o] else x for i,x in enumerate(getattr(o,s))]
  q=Quaternion(v('rotation_quaternion')) if o.rotation_mode=='QUATERNION' else Euler(v('rotation_euler')).to_quaternion()
  return Matrix.LocRotScale(V(v('location')),q.normalized(),V(v('scale')))
 report=[]
 for hand in hands:
  def transform(arm,f):return local(hand,f).inverted()@local(arm,f)
  def error(arm,f):return (transform(arm,f)@V((0,0,.274))).length
  arm=min(arms,key=lambda a:error(a,66));arms.remove(arm)
  assert arm.parent==hand.parent and error(arm,66)<.0001
  old=hand.data;assert not old.shape_keys and old.users==1
  vertices=np.asarray([tuple(v.co) for v in old.vertices])
  faces=[tuple(f.vertices) for f in old.polygons]
  def border(fs):
   edges=[(i,j) for face in fs for i,j in zip(face,face[1:]+face[:1])]
   count=Counter(tuple(sorted(e)) for e in edges)
   assert max(count.values())==2
   return {i:j for i,j in edges if count[tuple(sorted((i,j)))]==1}
  path=border(faces);assert len(path)==20
  ring=[min(path)]
  while path[ring[-1]]!=ring[0]:ring.append(path[ring[-1]])
  assert len(ring)==len(path)
  rim=vertices[ring];pivot=(rim.min(0)+rim.max(0))*.5
  theta=np.arctan2((rim[:,2]-pivot[2])/.024,(rim[:,0]-pivot[0])/.020)
  base=[vertices];prev=ring;size=len(vertices)
  # Bare section 72 mm, the remaining 96 mm are within the open cuff.
  for y,rx,rz in [(.033,.0215,.0252),(.040,.0221,.0264),(.046,.0223,.0266),(.054,.0236,.0274),(.063,.0254,.0286),(.076,.0275,.0304),(.087,.0297,.0328),(.100,.0314,.0345),(.118,.0336,.0379),(.138,.0369,.0407),(.156,.0397,.0426),(.169,.0404,.043)]:
   fit=exp(-(y-.027)/.016)
   t=theta+.103*sin(14*y)*min(1,(y-.027)/.092)
   r=1.+.035*np.cos(3*t-.53+8*y)+.017*np.sin(6*t+.432-17*y)
   row=np.column_stack((rx*r*np.cos(t),np.full(20,y),rz*r*np.sin(t)))
   row[:,0]+=pivot[0]*fit; row[:,2]+=pivot[2]*fit
   base.append(row)
   cur=[size+i for i in range(20)]
   faces.extend([(prev[(i+1)%20],prev[i],cur[i],cur[(i+1)%20]) for i in range(20)])
   prev=cur;size+=20
  faces.append(tuple(prev[::-1]))
  assert not border(faces)
  mesh=D.meshes.new('腕掌相连 · '+hand.name)
  rest=np.concatenate(base)
  mesh.from_pydata(rest.tolist(),[],faces,shade_flat=False);mesh.update()
  assert not mesh.validate() and len(old.materials)==1
  mesh.materials.append(old.materials[0])
  for key in ('甲面','指骨','手背'):
   data=np.empty((size,3),'f');data[len(vertices):]=[4,4,-3] if key=='甲面' else [0,0,0]
   if key=='手背':data[len(vertices):]=rest[len(vertices):]
   old.attributes[key].data.foreach_get('vector',data[:len(vertices)].ravel())
   atr=mesh.attributes.new(key,'FLOAT_VECTOR','POINT')
   atr.data.foreach_set('vector',data.ravel())
  hand.data=mesh
  basis=hand.shape_key_add(name='腕掌 · 展平')
  keys=mesh.shape_keys;keys.use_relative=False
  # A quadratic centreline has the same endpoint and tangent as each bone.
  # Rotate every cross section by the shortest arc from the palm tangent.
  a=np.array([0.,1.,0.]);h=.034
  mask=rest[:,1]>-h
  p=rest[mask].copy();y=p[:,1,None].copy();p[:,1]=0.
  u=np.clip((y+h)/(2*h),0.,1.)
  angles=[];radius=[];err=[];peak=0.;before=None
  for f in range(-4,146):
   delta=transform(arm,f);err.append(error(arm,f))
   d=-np.array(delta.to_3x3().col[2].normalized())
   angles.append(degrees(acos(np.clip(d[1],-1,1))))
   centre=-h*(1-u)**2*a+(h*u**2+np.maximum(y-h,0.))*d
   axis=(1-u)*a+u*d;axis/=np.linalg.norm(axis,axis=1,keepdims=True)
   k=np.cross(a,axis)
   rad=p+np.cross(k,p)+np.cross(k,np.cross(k,p))/(1.+axis[:,1,None])
   coords=rest.copy();coords[mask]=centre+rad
   if before is not None:peak=max(peak,float(np.linalg.norm(coords-before,axis=1).max()))
   before=coords
   radius.append(float(np.min(np.linalg.norm(rad,axis=1))))
   pose=hand.shape_key_add(name='腕曲 %04d'%f,from_mix=False)
   pose.interpolation='KEY_LINEAR';pose.data.foreach_set('co',np.asarray(coords,'f').ravel())
   keys.eval_time=pose.frame;keys.keyframe_insert(data_path='eval_time',frame=f)
  assert max(err)<.00002 and max(angles)<90
  note('WRIST',hand.name,arm.name,max(err),min(angles),max(angles),peak)
  report.append(dict(hand=hand.name,forearm=arm.name,frames=len(angles),joint_error_m=max(err),angle_max=max(angles),angle_min=min(angles),peak_delta_m=peak,open_edges=0))
  # The local transform track is retained for measurements only.
  arm.hide_render=True;arm.hide_viewport=True
  arm['retired_skin']=True
 (root/'records/wrist.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
wrist_join()
