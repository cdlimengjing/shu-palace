"""Walking carriers in the throne room and by the garden pool.
The existing board moves as one rigid object. Anchor its load-bearing finger
pads to the local underside, and let the soft parts of each wrist articulate
against the moving centre of the old elbow. Dimensions in metres."""
def carry():
 from mathutils.bvhtree import BVHTree
 ns=globals().copy()
 raw=(root/'src/paper_rain.py').read_text('utf8')
 exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world,curves=ns['at'],ns['curves']
 base=(root/'src/ceramics.py').read_text('utf8')
 exec(base[base.index('def potter_hand()'):base.index('def potter():')],ns)
 pts,fs=ns['potter_hand']()
 poses=np.load(root/'work/performance/tray.npz')
 uid=60 if key=='main8' else 62
 owner=next(o for o in S.objects if o.type=='EMPTY' and o.name.startswith(str(uid)+' · '))
 tray=next(o for o in owner.children_recursive if o.name.startswith('茶盘'))
 def parts(label):return sorted([o for o in owner.children_recursive if o.name.startswith(label)],key=lambda o:o.name)
 palms,wrists,sleeves=parts('掌'),parts('腕与里袖'),parts('通袖')
 assert len(palms)==len(wrists)==len(sleeves)==2
 group(owner.users_collection[0].name)
 first=take[3];end=first+take[2]-1
 times=range(first-3,end+4)
 def begin(o):
  k=o.shape_key_add(name='原形');o.data.shape_keys.use_relative=False;k.interpolation='KEY_LINEAR'
 def storepos(o,f,xyz):
  k=o.shape_key_add(name='承托 · %04d'%f,from_mix=False)
  k.data.foreach_set('co',np.ascontiguousarray(xyz,'f').ravel())
  k.interpolation='KEY_LINEAR';o.data.shape_keys.eval_time=k.frame
  o.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
 def smooth(t):
  t=np.clip(t,0,1);return t*t*(3.-2.*t)
 def plane(p):
  # Keep a softly bent transition as the wrist passes the board's back lip.
  y=p[:,1]-.1355;z=-p[:,2]-.0095
  rad=np.exp(-((y/.012)**2+(z/.012)**2))
  shift=np.maximum(0,(.009-y-z)*.5*rad**.65)
  shift+=np.maximum(0,.00235-np.maximum(y,z))
  shift*=np.clip((.2215-np.abs(p[:,0]))/.008,0,1)*np.clip((pts[:,1]+.044)/.025,0,1)
  p[:,1]+=shift;p[:,2]-=shift
 for sign,o,fore in zip([-1,1],palms,wrists):
  master=poses[str(sign)][0].copy()
  wrist=np.array([.181*sign,.083,-.034])
  M=Mesh();cloth=fore.data.materials[0]
  M.lathe((0,0,0),[(.038,.115),(.042,.132),(.048,.151),(.045,.167),(.043,.178),(.046,.182),(.043,.186),(.032,.186),(.031,.180),(.034,.15)],cloth,28,cap=False)
  band=M.finish('里衣 · 入袖',uv=True,parent=owner)
  fore.data=band.data;kill(band);begin(fore)
  a=np.asarray(M.v)
  proto=meshobj('托掌 · 新',master.tolist(),fs if sign>0 else [t[::-1] for t in fs],[o.data.materials[0]],smooth=True,uv=True)
  o.data=proto.data;kill(proto)
  sub=next((m for m in o.modifiers if m.type=='SUBSURF'),None) or o.modifiers.new('手骨','SUBSURF')
  sub.levels=1;sub.render_levels=1
  begin(o)
  stretch=[]
  for f in times:
   space=world(tray,f).inverted()
   H=np.asarray(space@world(o,f));A=np.asarray(space@world(fore,f))
   assert H[0,3]*sign>.147,(o.name,H[0,3])
   elbow=A[:3,3]
   axis=elbow-wrist;L=np.linalg.norm(axis);axis/=L;stretch.append(L)
   # Twist the inner shirt around this same arm and tuck it under the vermilion sleeve.
   x=np.array([1.,0.,0.]);x-=axis*axis[0];x/=np.linalg.norm(x)
   y=np.cross(-axis,x)
   fabric=a@np.stack([x,y,-axis*L/.258])+elbow
   margin=.146-fabric[:,1]
   fabric[:,1]+=.5*(margin+np.sqrt(margin**2+.000121))
   storepos(fore,f,(fabric-elbow)@np.linalg.inv(A[:3,:3]).T)
   q=master.copy()
   w=np.clip((pts[:,1]+.009)/.038,0,1)
   orig=V(q[pts[:,1]>.021].mean(0)-wrist)
   d=(q-wrist)@np.asarray(orig.rotation_difference(V(axis)).to_matrix()).T
   d=(d-(d@axis)[:,None]*axis)*(1.+.135*w[:,None])
   d+=(-.012+.137*w[:,None])*axis+wrist
   q+=(d-q)*smooth(w)[:,None]
   plane(q)
   storepos(o,f,(q-H[:3,3])@np.linalg.inv(H[:3,:3]).T)
  note('BEARER WRIST',o.name,'reach',np.round([min(stretch),max(stretch)],5))
  for ob in (o,fore):
   for c in curves(ob.data.shape_keys).values():
    for pt in c.keyframe_points:pt.interpolation='LINEAR'
 for ob in sleeves:
  count=0
  for k in ob.data.shape_keys.key_blocks:
   if not k.name[-4:].isdigit():continue
   f=int(k.name[-4:])
   if f<first-6 or f>end+6:continue
   x=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',x);a=x.reshape(-1,32,3)
   T=np.asarray(world(tray,f).inverted()@world(ob,f))
   q=a@T[:3,:3].T+T[:3,3];c=q.mean(1)
   endaxis=c[-8]-c[-1];endaxis/=max(.002,np.linalg.norm(endaxis))
   t=smooth((np.linspace(0,1,len(a))-.491)/.509)[:,None,None]
   q+=t*(.074*endaxis+[.006*np.sign(c[-1,0]),.017,.008])
   q+=t*(.131*(c[:,None,:]-a@T[:3,:3].T-T[:3,3]))
   edge=.161+.0031*np.sin(4.62*np.arange(32)[None,:]+.024*f)
   dy=edge-q[:,:,1]
   q[:,:,1]+=.5*(dy+np.sqrt(dy**2+.000144))*smooth((.303-np.abs(q[:,:,0]))/.063)
   a[:]=(q-T[:3,3])@np.linalg.inv(T[:3,:3]).T
   k.data.foreach_set('co',x);count+=1
  note('BEARER CUFF',ob.name,count)
  assert count>=take[2]//3
 if 'audit' not in args:return
 def evaluated(o,g,inv):
  ob=o.evaluated_get(g);m=ob.to_mesh()
  v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
  T=np.asarray(inv@ob.matrix_world)
  pos=v.reshape(-1,3)@T[:3,:3].T+T[:3,3]
  tree=BVHTree.FromPolygons(pos.tolist(),[q.vertices[:] for q in m.polygons])
  ob.to_mesh_clear()
  return pos,tree
 gaps=[];clashes=[];pieces=palms+wrists+sleeves
 for f in range(first,end+1):
  S.frame_set(f);g=C.evaluated_depsgraph_get();space=tray.matrix_world.inverted()
  if f==first:board=evaluated(tray,g,space)[1]
  datum=[]
  for o in pieces:
   pos,tree=evaluated(o,g,space);hits=len(board.overlap(tree))
   if hits:clashes.append([f,o.name,hits])
   if o in palms:
    z=-(pos[(np.abs(pos[:,0])<.193)&(np.abs(pos[:,1])<.109),2]+.0095)
    datum.append([round(float(z.min()*1000),4),int((z<.00155).sum())])
  gaps.append(datum)
 a=np.array(gaps)
 result=dict(actor=uid,frames=len(gaps),minimumPoints=int(a[:,:,1].min()),padGap_mm=[float(a[:,:,0].min()),float(a[:,:,0].max())],clashes=clashes)
 (out/'carry-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
 note('BEARER QA',result['frames'],result['minimumPoints'],result['padGap_mm'],len(clashes),clashes[:3])
 if 'strict' in args:assert len(clashes)==0 and a[:,:,1].min()>6
carry()
