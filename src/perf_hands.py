"""Pose CC0 MPFB hand topology on the extant wrist keys.
Small wrist rotations accompany arm swing. The closed hand wraps a moving handle in its own coordinates."""
def hands():
 raw=(root/'src/ceramics.py').read_text('utf8')
 ns=globals().copy()
 exec(raw[raw.index('def potter_hand()'):raw.index('def potter():')],ns)
 raw=(root/'src/paper_rain.py').read_text('utf8')
 exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world,curves=ns['at'],ns['curves']
 p0,faces=ns['potter_hand']()
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2*t)
 def free(sg,flex):
  x,y,z=p0.T
  # Palm faces the body. Tip of thumb leads. Relax the ring and little fingers slightly more.
  bend=smooth((-.071-y)/.072)*(.54-.27*np.tanh(z/.042))
  dd=bend*flex
  v=np.stack([sg*(x-.024*dd),-z-.0021+.0046*np.sin(23*z)*dd,y+.016*dd],axis=1)
  v[:,0]+=sg*(.006*smooth((-y-.014)/.058))
  v[:,2]+=smooth((-y-.06)/.077)*.012
  return v*.958
 def curved():
  x,y,z=p0.T;u=-y
  thumb=smooth((z-.029)/.023)*smooth((.106-u)/.017)*smooth((-.002-x)/.015)
  thumb=np.maximum(thumb,smooth((z-.048)/.013)*smooth((.112-u)/.012))
  back=x-np.interp(u,[0.,.04,.066,.094,.125,.15,.18],[-.001,-.003,-.002,.0008,-.006,-.016,-.032])
  theta=np.clip((u-.078)/.028,.0,3.54)
  rx=-.023+(.029+back)*np.cos(theta)
  rz=-.083-(.029+back)*np.sin(theta)+np.maximum(.078-u,0.)
  ry=-.92*(z-.004)
  rx=rx*(1.-thumb)+(x-.008)*thumb
  rz=rz*(1.-thumb)+(-.027-u*.5-.026*smooth((z-.045)/.033))*thumb
  ry=ry*(1.-thumb)+(-.034-.004*smooth((.044+x)/.032)+.023*smooth((z-.056)/.024))*thumb
  q=np.stack([rx,ry,rz],axis=1)
  adj=smooth((u-.009)/.052)[:,None]
  q=free(1.,.04)*(1.-adj)+q*adj
  # Relax locally at the base of the thumb.
  edges=np.array(sorted({(min(i,j),max(i,j)) for f in faces for i,j in zip(f,f[1:]+f[:1])}))
  a,b=edges.T;ll=np.linalg.norm(p0[a]-p0[b],axis=1)
  count=np.bincount(np.r_[a,b]);orig=q.copy()
  for k in range(84):
   d=q[a]-q[b];d*=1.-(ll/np.maximum(np.linalg.norm(d,axis=1),.00001))[:,None]
   delta=np.stack([(np.bincount(b,d[:,i],len(q))-np.bincount(a,d[:,i],len(q)))/count for i in range(3)],axis=1)
   q+=delta*.75+(orig-q)*.032
   r=np.hypot(q[:,0]+.023,q[:,2]+.083)
   fac=np.maximum(1.,.017/np.maximum(.0001,r))
   q[:,0]=(q[:,0]+.023)*fac-.023;q[:,2]=(q[:,2]+.083)*fac-.083
  return q
 def solve(o,grip,sg,uid):
  if not o.data.name.startswith('掌'):note('EXISTING HAND',o.name,o.data.name);return
  skin=o.data.materials[0]
  q=curved() if grip else free(sg,.53)
  if grip and sg<0:q[:,0]*=-1.
  m=meshobj('改 · 掌',q.tolist(),faces if sg>0 else [f[::-1] for f in faces],[skin],uv=True,smooth=True,col=o.users_collection[0])
  o.data=m.data;kill(m)
  sub=next((mi for mi in o.modifiers if mi.type=='SUBSURF'),None) or o.modifiers.new('手骨 · 分节','SUBSURF')
  sub.render_levels=2;sub.levels=1
  first=take[3];end=first+take[2]-1
  if grip:
   cane=next(k for k in o.parent.children if k.name.startswith('竹帚' if key=='courtyard' else '油伞'))
   # Target the true local shaft including forward tilt. Preserve contact while the hand rolls.
   k0=o.shape_key_add(name='握 · 伞骨');o.data.shape_keys.use_relative=False
   for f in range(first-3,end+4,2):
    Q=world(cane,f).inverted()@world(o,f);T=np.asarray(Q.to_3x3(),float)
    v=q@T.T+np.asarray(Q.translation)
    radius=np.linalg.norm(v[:,:2],axis=1)
    near=np.interp(v[:,2],[-.06,-.01,.047,.07],[.0166,.0164,.01555,.01156])
    if key=='courtyard':
     near=np.full(len(v),.01524)
     for h in [.478,.839,1.204,1.436]:near=np.maximum(near,.01723-.0019*np.clip((abs(v[:,2]-h-.007)-.009)/.008,0,1))
    fac=np.maximum(1.,near/np.maximum(.00001,radius))
    v[:,:2]*=fac[:,None]
    posed=(v-np.asarray(Q.translation))@np.linalg.inv(T).T
    k=o.shape_key_add(name='握 · %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
    k.data.foreach_set('co',np.asarray(posed,'f').ravel())
    o.data.shape_keys.eval_time=k.frame;o.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
  else:
   k0=o.shape_key_add(name='指骨 · 自然');k=o.shape_key_add(name='指骨 · 微收',from_mix=False)
   k.data.foreach_set('co',np.ascontiguousarray(free(sg,1.43),dtype='f').ravel())
   for f in range(first-4,end+6,3):
    k.value=.51+.261*sin(f*.214+sg)+.159*cos(f*.123+uid)
    k.keyframe_insert(data_path='value',frame=f)
   # Turn about the wrist to reveal the uneven silhouette of the relaxed fingers.
   o.delta_rotation_euler.z=sg*(.31+.048*cos(3.1*uid))
  note('NEW HAND',uid,o.name,len(q),'fixed' if grip else 'free')
 roles={'lion':{j:(0,2) for j in (17,22,23,27)},'market':{1:(0,1),2:(1,2),7:(1,1),8:(1,1)},'bridge':{1:(0,1),2:(1,2),7:(1,1),8:(1,1)},'side':{36:(1,2)},'servants':{61:(1,2)},'courtyard':{100:(2,2)}}
 for uid,parts in roles.get(key,{}).items():
  root0=next((a for a in S.objects if a.name.startswith('%02d · '%uid) and a.type=='EMPTY'),None)
  if not root0:continue
  palms=sorted([p for p in root0.children_recursive if p.name.startswith('掌')],key=lambda o:o.name)
  if len(palms)!=2:note('hand retained',uid);continue
  for s,(o,k) in enumerate(zip(palms,parts)):
   if k:solve(o,k==2,s*2-1,uid)
hands()
