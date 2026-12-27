"""Age and hair detail travels with the skin. Stubble and flyaway hair are 3-D."""
def age():
 from mathutils.bvhtree import BVHTree
 from mathutils.kdtree import KDTree
 pref='西次间 · ' if key=='library' else ''
 vendor=key=='fruit'
 maid=key=='terrace'
 h=D.objects[pref+'面 · '+('榭下奉茶' if maid else '果摊主人' if vendor else '捧卷过廊')]
 me=h.data
 def read(d):
  p=np.empty(len(d)*3,'f');d.foreach_get('co',p);return p.reshape(-1,3)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 keys=me.shape_keys.key_blocks
 base=read(keys[0].data)
 rest=me.attributes.get('肌理平展') or me.attributes.new('肌理平展','FLOAT_VECTOR','POINT')
 rest.data.foreach_set('vector',base.ravel())
 m=next(m for m in me.materials if '面色' in m.name)
 data=np.fromfile(root/'work/performance'/('maid.bin' if maid else 'seller.bin' if vendor else 'attendant.bin'),'u1')
 assert data.size==1792*2048*4
 image=D.images.new('皮理 · 眼与颊',width=1792,height=2048,alpha=True,float_buffer=False)
 image.colorspace_settings.name='Non-Color';image.alpha_mode='CHANNEL_PACKED'
 image.pixels.foreach_set(data.astype('f')*(1/255.));image.update();image.pack()
 t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 old=t.bs.inputs['Base Color'].links[0].from_socket
 normal=t.bs.inputs['Normal'].links[0].from_socket
 at=t.add('Attribute');at.attribute_name='肌理平展'
 rest=at.outputs['Vector'];x,y,z=t.split(rest)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 uv=t.combine(add(mul(x,1./.1792),.5),add(mul(z,1./.2048),.1256/.2048),0.)
 tx=t.add('TexImage');tx.image=image;tx.interpolation='Linear';tx.extension='EXTEND';t.connect(tx.inputs['Vector'],uv)
 fold,tan,grain=t.split(tx.outputs['Color']);blood=tx.outputs['Alpha']
 front=mul(t.remap(y,-.015,-.054,0.,1.,True),t.remap(z,-.127,-.099))
 fine=t.noise(rest,218.,3.05,.63,.417)
 light=t.noise(rest,52.4,4.,.68,.37)
 rgb=t.mix(mul(mul(front,tan),.52 if vendor else .43),old,'512e20' if vendor else '75402e')
 rgb=t.mix(mul(mul(front,blood),.263 if vendor else .206),rgb,'ad503a')
 rgb=t.mix(mul(mul(front,fold),.60 if vendor else .46),rgb,'452218')
 # Roughness and subsurface vary independently of the pore colour.
 t.set('Base Color',t.mix(1.,rgb,t.remap(fine,.23,.772,.828,1.129),'MULTIPLY'))
 t.set('Specular IOR Level',.285)
 t.set('Subsurface Weight',.105 if vendor else .122);t.set('Subsurface Scale',.00156)
 t.set('Roughness',t.remap(add(mul(fine,.60),mul(light,.40)),.25,.78,.397,.719))
 t.bump(mul(front,t.op('SUBTRACT',grain,.53)),.71 if vendor else .54,.000745,normal)
 if maid:return
 if not vendor:
  # Recover the curved surface under each of the six seams of the cap.
  # The old tacking guides were circular arcs, up to 5 mm above the cloth.
  black=next(i for i,m in enumerate(me.materials) if m.name.startswith('乌纱'))
  cloth=next(i for i,m in enumerate(me.materials) if m.name.startswith('布匹'))
  sewidx=sorted({i for face in me.polygons if face.material_index==black for i in face.vertices})
  assert len(sewidx)==408
  guides=sewidx[:264];trim=sewidx[264:]
  hub=np.array([0.,.017,.073])
  guide=base[guides].reshape(6,11,4,3).mean(axis=2)
  # Recess guide tubes, then seat the replacement seams on the actual
  # limit surface rather than a larger ellipsoid around the forehead.
  for data0 in [me.vertices]+[k.data for k in keys]:
   q=read(data0);q[guides]=hub+(q[guides]-hub)*.732
   angle=np.arctan2(q[trim,0],.017-q[trim,1])
   ht=np.tile(np.zeros(36),4)+np.repeat([.0,.2,.77,1.],36)
   q[trim,2]+=.00094*np.sin(3*angle+.63)+.00069*np.cos(8*angle+1.6*ht)+.00066*np.cos(5*angle-ht)
   send(data0,q)
  me.update();C.view_layer.update()
  ev=h.evaluated_get(C.evaluated_depsgraph_get());real=ev.to_mesh()
  shell=BVHTree.FromPolygons([v.co[:] for v in real.vertices],[f.vertices[:] for f in real.polygons if f.material_index==cloth])
  ev.to_mesh_clear()
  M=Mesh();group(h.users_collection[0].name)
  grain=material('巾沿 · 旧丝线','615442',.78)
  gaps=[]
  for j,arc in enumerate(guide):
   path=[];nor=[]
   for a in np.linspace(0.,10.,71):
    k=min(9,int(a));p=arc[k]+(a-k)*(arc[k+1]-arc[k])
    d=V(p-hub).normalized()
    pt,n,index,d0=shell.ray_cast(V(hub)+d*.18,-d,.178)
    if pt is None:continue
    pt+=n*.00029
    path.append(pt);nor.append(n)
    gaps.append((V(p)-pt).length)
   if len(path)>4:
    M.tube(path,[.00118+.00012*sin(k*.67+j*2) for k in range(len(path))],me.materials[black],7)
    for k in range(3,len(path)-4,3):
     if (k+j)%13==0:continue
     tangent=(path[k+1]-path[k]).normalized()
     dx=tangent.cross(nor[k]).normalized()
     start=path[k]+nor[k]*.00113+dx*.00037
     M.rod(start,start+tangent*.00147,.000146,grain,4)
  note('CAP FIT mm',len(gaps),np.round(np.percentile(gaps,[50,90,100])*1000,3))
  assert len(gaps)>380
  M.finish('巾缝 · 细线',parent=h)
  return
 # Add individually rooted hairs off the main mustache and along the
 # cheek. A local deformation from the lip, jaw and cheek keeps the
 # roots on their original support as the vendor answers his customer.
 group(h.users_collection[0].name)
 rand=random.Random(310736)
 R=rand.random;u=rand.uniform
 fs=[q.vertices[:] for q in me.polygons if '面色' in me.materials[q.material_index].name]
 sculpt=BVHTree.FromPolygons(base.tolist(),fs)
 tree=KDTree(len(base))
 for j in sorted({i for f in fs for i in f}):tree.insert(base[j],j)
 tree.balance()
 threads=[D.materials.get('发丝 · 束 '+str(i)) for i in range(5)]
 threads=[q for q in threads if q]
 if len(threads)<3:threads=[material('须 · 乌黑','211914',.51),material('须 · 杂褐','453229',.54),material('须 · 霜白','766959',.47)]
 M=Mesh();count=0
 def plant(x,z,w,l,r=0.,white=False):
  nonlocal count
  p,n,idx,dist=sculpt.ray_cast(V((x,-.15,z)),V((0,1,0)),.128)
  if p is None or p.y>-.041:return
  q=p+V((w,.0005,-l))
  h1=V((rand.gauss(0,w*.13),-.00172-.00237*R(),.0016*R()))
  thickness=u(.000047,.000133)*(1.08 if l>.007 else .88)
  strand=[]
  a=u(0,tau)
  for t0 in [0.,.21,.51,.77,1.]:
   tip=p.lerp(q,t0)+sin(pi*t0)*h1+V((.00081*t0*sin(6.1*t0+a),.00039-.00129*t0+r*t0,-.00075*t0*sin(t0*7.7+a)))
   # Keep the tip clear of the cheek even when the jaw rises.
   pt=sculpt.ray_cast(V((tip.x,-.15,tip.z)),V((0,1,0)),.132)[0]
   if pt and t0>0:tip.y=min(pt.y-.00051,tip.y)
   strand.append(tip)
  shade=rand.choice(threads[-2:]) if white else rand.choice(threads[:-1])
  M.tube(strand,[thickness*factor for factor in (.54,1.,.945,.61,.077)],shade,4,cap=False)
  count+=1
 for side in (-1,1):
  for i in range(185):
   x=u(.001,.0257);z=-.0583-.0094*x/.024+rand.gauss(0,.00321)
   plant(side*x,z,side*u(.0011,.011),u(.0057,.019),u(-.0014,.001),R()<.158)
  for i in range(219):
   x=u(.008,.04)
   plant(side*x,u(-.104,-.086)-.006*R(),side*u(-.004,.011),u(.007,.036)*(1.-.484*(x/.04)**2),u(-.0013,.005),R()<.181)
  for i in range(338):
   x=u(.027,.058)
   plant(side*x,u(-.097,-.069+.75*(x-.027)),side*u(-.001,.002),u(.00074,.0043),white=R()<.05)
 def bind(obj):
  # Match offset differences for a few thousand lower-face roots only.
  pts=read(obj.data.vertices)
  assert len(pts)%4==0
  strips=pts.reshape(-1,4,3);q=strips.mean(1)
  mask=(q[:,1]<-.034)&(np.abs(q[:,0])<.064)&(q[:,2]<-.04)
  brow=(q[:,1]<-.068)&(np.abs(q[:,0])<.056)&(q[:,2]>.005)&(q[:,2]<.026)
  weight=np.where(brow,.68+.13*np.sin(3410*q[:,0]),np.where(mask,.832,1.))
  strips[:]=q[:,None,:]+(strips-q[:,None,:])*weight[:,None,None]
  # Disrupt the straight parting in the old moustache.
  a=q[:,0];fuzz=mask&(q[:,2]>-.086)
  strips[fuzz,:,0]-=(.00143*np.sign(a[fuzz])*np.exp(-(a[fuzz]/.013)**2))[:,None]
  strips[fuzz,:,2]+=(.00121*np.sin(317*a[fuzz]+.56))[:,None]
  send(obj.data.vertices,pts);obj.data.update()
  idx=np.flatnonzero(mask)
  support=np.array([tree.find(V(q[i]))[1] for i in idx])
  obj.shape_key_add(name='驻根')
  ad=me.shape_keys.animation_data
  paths={fc.data_path:fc for l in ad.action.layers for st in l.strips for ch in st.channelbags if ch.slot_handle==ad.action_slot_handle for fc in ch.fcurves}
  for name in ('颊肌 · 回应','颊角 · 舒开','唇颌 · 呼息','聚焦 · 眼下含笑'):
   fc=paths.get('key_blocks["'+name+'"].value')
   if not fc:continue
   deformed=pts.copy()
   delta=read(keys[name].data)-base
   deformed.reshape(-1,4,3)[idx]+=.92*delta[support,None,:]
   k=obj.shape_key_add(name='随面 · '+name,from_mix=False)
   send(k.data,deformed)
   for f in range(take[3]-1,take[3]+take[2]+2):
    k.value=fc.evaluate(f);k.keyframe_insert(data_path='value',frame=f)
  note('ROOTS',obj.name,len(support))
 bind(next(o for o in h.children if o.name.startswith('梳发')))
 bind(M.finish('唇角碎髭与鬓霜',parent=h))
 note('NEW BEARD',count)
age()
