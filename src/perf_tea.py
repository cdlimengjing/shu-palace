"""Loaded finger poses, release, warm water response and the reverse angle on the tea table."""
def tea_scene():
 from mathutils.bvhtree import BVHTree
 raw=(root/'src/paper_rain.py').read_text('utf8')
 ns=globals().copy()
 exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world,curves=ns['at'],ns['curves']
 owner=D.objects['63 · 榭下奉茶']
 collection=owner.users_collection[0]
 group(collection.name)
 tray=next(o for o in owner.children if o.name.startswith('茶盘'))
 table=next(o for o in owner.children if o.name.startswith('水榭 · 置茶小案'))
 ware=next(o for o in tray.children if o.name.startswith('榭下 · 沏茶'))
 legs=next(o for o in tray.children if o.name.startswith('茶盘 · 矮足'))
 palms=sorted([p for p in owner.children if p.name.startswith('掌')],key=lambda o:o.name)
 wrists=sorted([p for p in owner.children if p.name.startswith('腕与里袖')],key=lambda o:o.name)
 sleeves=sorted([p for p in owner.children if p.name.startswith('通袖')],key=lambda o:o.name)
 assert len(palms)==len(wrists)==len(sleeves)==2
 def sm(a,b,f):
  u=min(1.,max(0.,(f-a)/(b-a)));return u*u*(3-2*u)
 def hill(q,w,f):return exp(-((f-q)/w)**2)
 def keyblock(o,f,q):
  k=o.shape_key_add(name='动 · %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
  o.data.shape_keys.eval_time=k.frame;o.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
 def begin(o):
  k=o.shape_key_add(name='本形');o.data.shape_keys.use_relative=False;k.interpolation='KEY_LINEAR'
 def skin(source):
  m=source.copy()
  t=Shader('',tree=m.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  sl=t.bs.inputs['Base Color']
  old=sl.links[0].from_socket if sl.links else sl.default_value[:]
  xyz=t.tex('Generated')
  fine=t.noise(xyz,145.,3.2,.662,.18);wash=t.noise(xyz,9.,3.9,.61,.41)
  t.set('Base Color',t.mix(t.remap(wash,.266,.688,.18,.45),old,'be8065'))
  t.set('Subsurface Weight',.199);t.set('Subsurface Scale',.00185)
  t.set('Roughness',t.remap(wash,.266,.698,.421,.591));t.bump(fine,.324,.00022)
  return m
 def adjust(s,f):
  lag=np.zeros(3)
  if 'settle' in args and 1088<=f<=1113:
   # The near hand carries a little longer. Keep the two elbows and cupped sleeves
   # on the very same offset clock as the hand pads.
   unseat=sm(1088,1103,f)
   hold=sm(1091,1104,f) if s>0 else sm(1088,1102,f)
   lag=(hold-unseat)*(1.-sm(1099,1126,f))*np.array([.119*s,.034,.005])
   lag+=hill(1106 if s>0 else 1104,4.35,f)*sm(1096,1101,f)*(1.-sm(1108,1113,f))*np.array([.031*s,.063,.021])
  if 'withdraw' in args:
   phase=2 if s>0 else 0
   lag+=hill(1106+phase,4.7,f)*sm(1096,1101,f)*(1.-sm(1108,1116,f))*np.array([-.023*s,.003,-.014])
  return lag+np.array([s*.006*hill(1103,4,f),.0341*hill(1107 if s>0 else 1105,5,f),-.0142*sm(1088,1097,f)*hill(1096,5.5,f)])+np.array([.007*s,-.040 if s>0 else .024,.004*s])*sm(1104,1119,f)
 def refit():
  base=(root/'src/ceramics.py').read_text('utf8')
  ns=globals().copy();exec(base[base.index('def potter_hand()'):base.index('def potter():')],ns)
  pts,fs=ns['potter_hand']()
  src=np.load(root/'work/performance/tray.npz')
  actor=(root/'src/actors.py').read_text('utf8')
  exec(actor[actor.index('def twojoint'):actor.index('def action')],ns)
  prev={}
  for s,o,fore in zip([-1,1],palms,wrists):
   c=fore.data.materials[0]
   m=Mesh()
   m.lathe((0,0,0),[(.034,.137),(.041,.15),(.046,.179),(.0485,.193),(.044,.211),(.04,.216),(.042,.219),(.0398,.222),(.034,.222),(.032,.219),(.032,.193)],c,28,cap=False)
   temp=m.finish('里衣 · 退腕',uv=True,parent=owner)
   fore.data=temp.data;kill(temp)
   arm={f:world(tray,f).inverted()@world(fore,f) for f in range(1001,1142)}
   hand={f:world(tray,f).inverted()@world(o,f) for f in range(1001,1142)}
   wcheck=arm[1088]@V((0,0,.274))
   assert (wcheck-hand[1088].translation).length<.015,(fore.name,wcheck,hand[1088].translation)
   begin(fore)
   template=np.asarray(m.v);template[:,2]*=.954
   for f in range(1002,1141):
    tr=world(owner,f).inverted()@world(tray,f)
    elbow=tr@arm[f].translation
    target=tr@(hand[f].translation+V(adjust(s,f)))
    ns['alignbone'](fore,f,elbow,target,.274,prev)
    # Fold the linen behind the back rail as the bearer adjusts her grip.
    affine=np.asarray(tr.inverted()@fore.matrix_basis)
    fabric=template@affine[:3,:3].T+affine[:3,3]
    barrier=.143-fabric[:,1]
    fabric[:,1]+=.5*(barrier+np.sqrt(barrier**2+.000204))
    keyblock(fore,f,(fabric-affine[:3,3])@np.linalg.inv(affine[:3,:3]).T)
   low,high,loose=src[str(s)]
   assert len(low)==len(pts)
   if 'withdraw' in args:repose=np.load(root/'work/performance/repose.npz')[str(s)]
   dorsum=np.array([.907*s,-.421,0.])
   q=loose-[s*.192,.109,-.034]
   cupping=np.clip((-pts[:,1]-.041)/.102,0,1)**1.39
   loose-=((q@dorsum)*cupping*.169)[:,None]*dorsum
   loose+=cupping[:,None]*np.array([.0021*s,.0046,.0057])
   proto=meshobj('侍茶 · 掌',low.tolist(),fs if s>0 else [t[::-1] for t in fs],[skin(o.data.materials[0])],smooth=True,uv=True,col=collection)
   o.data=proto.data;kill(proto)
   mod=next((m for m in o.modifiers if m.type=='SUBSURF'),None) or o.modifiers.new('手骨','SUBSURF')
   mod.levels=1;mod.render_levels=2
   begin(o)
   for f in range(1005,1133):
    offset=sm(1048,1088,f)
    Q=hand[f]
    W=np.asarray(Q.translation);T=np.asarray(Q.to_3x3())
    if f<1088:
     q=low*(1-offset)+high*offset
    else:
     ease=sm(1099,1112,f)
     unload=sm(1088,1097,f)
     relax=sm(1098,1112,f)
     q=high*(1-relax)+loose*relax
     local=q-[s*.192,.109,-.034]
     angle=.349*sm(1090,1101,f)-1.447*sm(1103 if s>0 else 1102,1123 if s>0 else 1120,f)
     roll=(-1.864 if s>0 else -.987)*sm(1100 if s>0 else 1098,1117 if s>0 else 1111,f)
     wrist_turn=-.186*ease
     if 'settle' in args:
      pause=3 if s>0 else 0
      angle=.249*sm(1090+pause,1101+pause,f)-1.347*sm(1102+pause*.51,1120+pause,f)
      relax=sm(1099+pause*.62,1111+pause*.66,f)
      q=high*(1-relax)+loose*relax
      local=q-[s*.192,.109,-.034]
      roll=(-1.864 if s>0 else -.987)*sm(1106 if s>0 else 1104,1119 if s>0 else 1115,f)
      wrist_turn-=.511*sm(1099+pause*.48,1106+pause*.46,f)*(1.-sm(1107+pause*.33,1116+pause*.44,f))
     if 'withdraw' in args:
      phase=1.94 if s>0 else 0
      # Keep the grip while the fingertips are beneath the board. The thumb and
      # little finger release at different times and settle before the arm folds.
      bend=sm(1095.7+phase,1106.1+phase,f)*(1.-sm(1106.1+phase,1118+phase,f))
      curl=bend*(.926-.124*np.tanh(pts[:,2]/.042))
      local+=curl[:,None]*(repose-q)
      roll-=.461*sm(1095.1+phase,1104.7+phase,f)*(1.-sm(1105+phase,1116+phase,f))
      wrist_turn+=.133*bend
      angle-=.168*bend
      if 'gather' in args:
       # The fingers move together slowly after withdrawal. The upper hand
       # settles over the lower, with a gentler arc over the little finger.
       settle=sm(1108+phase,1121+phase,f)
       tip=np.clip((-pts[:,1]-.062)/.096,0.,1.)
       tip=tip*tip*(3.-2.*tip)
       across=(q-[s*.192,.109,-.034])@dorsum
       local-=((across+.010)*(tip**.693)*.188*settle)[:,None]*dorsum
       local+=tip[:,None]*settle*np.asarray([.0036*s,.0059,.0067 if s>0 else .0041])
       roll+=settle*(.04 if s>0 else .008)
     turn=Euler((roll+.045*unload,s*wrist_turn,s*angle),'ZYX')
     q=local@np.asarray(turn.to_matrix()).T+W+adjust(s,f)
    # Continue the proximal rings of the hand to the elbow, under the new inner sleeve.
    wt=np.clip((pts[:,1]+.009)/.038,0,1)
    centre=W+adjust(s,f)
    axis=V(arm[f].translation[:])-V(centre);axis.normalize()
    basev=V(q[pts[:,1]>.021].mean(0)-centre)
    M0=np.asarray(basev.rotation_difference(axis).to_matrix())
    vv=(q-centre)@M0.T
    end=(vv-(vv@np.array(axis))[:,None]*np.array(axis))*(1.+.118*wt[:,None])
    end+=(-.012+.123*wt[:,None])*np.array(axis)+centre
    g=wt*wt*(3.-2*wt)
    q=q*(1-g[:,None])+end*g[:,None]
    if f<=1098:
     # Preserve a smooth tangent under the back corner of the board while withdrawing.
     d=q[:,1]-.1355;h=-.0095-q[:,2]
     support=np.clip((.2215-np.abs(q[:,0]))/.008,0,1)*np.clip((pts[:,1]+.044)/.025,0,1)
     corner=np.exp(-((q[:,1]-.136)/.014)**2-((q[:,2]+.01)/.012)**2)
     fac=np.maximum(0,(.0095-d-h)*.51*corner**.72)
     fac+=np.maximum(0,.0029-np.maximum(d,h))
     q[:,1]+=fac*support;q[:,2]-=fac*support
    local=(q-W)@np.linalg.inv(T).T
    keyblock(o,f,local)
   for ch in curves(o.data.shape_keys).values():
    for pt in ch.keyframe_points:pt.interpolation='LINEAR'
  for ob in sleeves:
   for k in ob.data.shape_keys.key_blocks:
    if not k.name[-4:].isdigit():continue
    f=int(k.name[-4:])
    if f<1001 or f>1140:continue
    x=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',x);a=x.reshape(-1,32,3)
    s=1 if a[-1,:,0].mean()>0 else -1
    T=np.asarray(world(tray,f).inverted()@world(ob,f))
    q=a@T[:3,:3].T+T[:3,3]
    centre=q.mean(1)
    d=centre[-8]-centre[-1];d/=max(.002,np.linalg.norm(d))
    u=np.linspace(0,1,len(a));u=np.clip((u-.532)/.468,0.,1.);u=u*u*(3-2*u)
    # Lead the outer sleeve up the forearm. Bunch the folds behind the wrist.
    q+=u[:,None,None]*(adjust(s,f)+.079*d+[s*.007,.013,.012])
    q+=(centre[:,None,:]-a@T[:3,:3].T-T[:3,3])*(.124*u[:,None,None])
    front=.159+.005*np.sin(7.43*np.arange(32)[None,:]+.024*f)
    dist=front-q[:,:,1]
    ease=np.clip((.31-np.abs(q[:,:,0]))/.071,0.,1.)
    q[:,:,1]+=.5*(dist+np.sqrt(dist**2+.00016))*ease
    a[:]=(q-T[:3,3])@np.linalg.inv(T[:3,:3]).T
    k.data.foreach_set('co',x)
   note('CUFF',ob.name,len(ob.data.shape_keys.key_blocks))
  note('NEW SERVICE HANDS',len(pts),len(fs))
 def collision_test():
  def geometry(o,ob,trans):
   m=ob.to_mesh()
   a=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',a);a=a.reshape(-1,3)
   M=np.asarray(trans@ob.matrix_world)
   p=a@M[:3,:3].T+M[:3,3]
   tree=BVHTree.FromPolygons(p.tolist(),[q.vertices[:] for q in m.polygons])
   ob.to_mesh_clear()
   return p,tree
  history=[];rest=[];problems=[];inside=[]
  rate=2 if 'halfstep' in args else 1
  for tick in range(1009*rate,1128*rate+1):
   f=tick/rate;S.frame_set(int(f),subframe=f-int(f));g=C.evaluated_depsgraph_get();space=tray.matrix_world.inverted()
   if f==1009:static=[geometry(o,o.evaluated_get(g),space)[1] for o in [tray,legs,ware]+vessels]
   board=geometry(table,table.evaluated_get(g),space)[1]
   probes=[];info=[]
   for sign,o in zip([-1,1],palms):
    p,tree=geometry(o,o.evaluated_get(g),space)
    hit=[len(tree.overlap(q)) for q in static+[board]]
    if any(hit):problems.append((f,sign,hit))
    if f<=1088:
     pads=-(p[(np.abs(p[:,0])<.193)&(np.abs(p[:,1])<.109),2]+.0095)
     info.append([round(float(1000*pads.min()),4),int((pads<.00155).sum())])
    probes.append(tree)
   inner=[]
   for oo in wrists+sleeves:
    _,tree=geometry(oo,oo.evaluated_get(g),space)
    if oo in wrists:inner.append(tree)
    elif 'pavilion' in args:
     ob=oo.evaluated_get(g);mm=ob.to_mesh()
     p0=np.asarray([v.co[:] for v in mm.vertices]);T=np.asarray(space@ob.matrix_world)
     p0=p0@T[:3,:3].T+T[:3,3]
     stock=[p.vertices[:] for p in mm.polygons if not mm.materials[p.material_index].name.startswith('袖里 · ')]
     outer=BVHTree.FromPolygons(p0.tolist(),stock)
     cross=[]
     for surface in inner+probes:
      hits=outer.overlap(surface)
      if len(hits):
       pts=p0[[stock[d][0] for d,_ in hits]]
       cross.append([len(hits),np.round((pts.min(0),pts.mean(0),pts.max(0)),4).tolist()])
      else:cross.append([0])
     inside.append([f,cross]);ob.to_mesh_clear()
    hit=[len(tree.overlap(q)) for q in static+[board]]
    if any(hit):problems.append((f,oo.name,hit))
   clash=len(probes[0].overlap(probes[1]))
   if clash:problems.append((f,0,clash))
   if info:history.append(info)
   if f>=1088:rest.append(tuple(tray.matrix_world.translation))
  a=np.array(history)
  delta=np.linalg.norm(np.array(rest)-rest[0],axis=1).max()*1000
  if inside:
   (out/'wrist-check.json').write_text(json.dumps(inside))
   lengths=np.array([[d[0] for d in c] for f,c in inside])
   note('CUFF CONTACTS',np.sum(lengths>0,axis=0).tolist(),lengths.max(axis=0).tolist())
   if 'sealed' in args:assert lengths.max()==0
  result=dict(contact=1088,padGap_mm=[float(a[:,:,0].min()),float(a[:,:,0].max())],minimumPoints=int(a[:,:,1].min()),motionAfterRelease_mm=float(delta),clashes=problems,frames=120,measurements=119*rate+1)
  (out/'tray-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
  note('CARRY QA',list(result.items())[:4],len(problems),problems[:12])
  if 'strict' in args:assert len(problems)==0 and a[:,:,1].min()>6 and delta<.03
 refit()
 if 'pavilion' in args:
  # Resample the two-frame sleeve keys after grip fitting. Collision tests
  # below see the newly cut continuous robe, including the returned cuffs.
  run('perf_shoulders')
  sleeves=[D.objects['通裁 · '+owner.name]]
 vessels=[]
 if 'glaze' in args:
  scope=globals().copy()
  exec((root/'src/perf_kiln.py').read_text('utf8'),scope)
  vessels=scope['fired'](locals())
 if 'audit' in args:collision_test()
 if 'tea' in args:
  space=globals().copy()
  exec((root/'src/perf_teawater.py').read_text('utf8'),space)
  space['infused'](locals())
tea_scene()
