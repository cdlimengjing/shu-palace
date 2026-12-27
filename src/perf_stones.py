"""Water brought under the eaves on footwear. Anchor pigment to the original ground,
not a floating plane. Locate the support on the evaluated sole after each contact."""
def weathered():
 from mathutils.bvhtree import BVHTree
 objm=D.objects['承运殿 · 前廊石']
 model=objm.data
 track=[]
 actor=D.objects['58 · 捧卷过廊']
 shoes=sorted([o for o in actor.children if o.name.startswith('履')],key=lambda o:o.name)
 steps=[r[1] for r in json.loads((root/'records/steps.json').read_bytes()) if r[-1]==58]
 for i,f in enumerate(steps):
  S.frame_set(round(f+5.25));g=C.evaluated_depsgraph_get()
  ob=shoes[i%2].evaluated_get(g);me=ob.to_mesh()
  v=np.array([tuple(ob.matrix_world@p.co) for p in me.vertices])
  ob.to_mesh_clear()
  v=v[v[:,2]<v[:,2].min()+.008]
  center=(v.min(0)+v.max(0))/2;d=v.max(0)-v.min(0)
  note('CONTACT2',i,f,center.round(4),d.round(4))
  track.append([float(f),*map(float,center[:2])])
 (out/'contacts.json').write_text(json.dumps(track))
 m=next(m for m in model.materials if '旧条石' in m.name)
 t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 old=t.bs.inputs['Base Color'].links[0].from_socket
 rough=t.bs.inputs['Roughness'];orig=rough.links[0].from_socket if rough.is_linked else rough.default_value
 p=t.pos();x,y,z=t.split(p)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 sq=lambda a:mul(a,a)
 mx=lambda a,b:t.op('MAXIMUM',a,b)
 mn=lambda a,b:t.op('MINIMUM',a,b)
 diff=t.noise(t.vec('MULTIPLY',p,(1.,1.61,.8)),3.3,5.6,.72,.45)
 pit=t.noise(p,56.,4.,.68,.56);dust=t.noise(p,206.,3.72,.651,.233)
 edge=t.remap(y,-14.47,-16.2,.117,.962,True)
 wall=t.remap(y,-13.68,-12.49,.0,.751,True)
 path=t.remap(t.op('ABSOLUTE',add(y,14.23)),.26,1.08,.454,.0,True)
 surface=t.remap(add(mul(diff,.762),mul(pit,.238)),.338,.641,.0,.87,True)
 water=mul(mx(wall,mx(path,edge)),surface)
 mask=0.
 for j,(f,sx,sy) in enumerate(track):
  t0=t.add('Value');op=t0.outputs[0]
  for frame,val in [(f-1,0.),(f+1.4,.217),(f+5.6,.32),(f+10.66,.34),(f+89,.23)]:
   op.default_value=val*(1.-j*.067);op.keyframe_insert('default_value',frame=frame)
  sign=1 if j%2 else -1
  dx=add(sub(x,sx),mul(.022,sub(pit,.5)))
  dy=add(add(sub(y,sy),mul(sign*.047,dx)),mul(.013,sub(dust,.5)))
  a=add(sq(mul(sub(dx,.038),12.8)),sq(mul(dy,19.8)))
  b=add(sq(mul(add(dx,.064),18.6)),sq(mul(dy,23.3)))
  pad=t.remap(mn(a,b),.21,1.12,1.,0.,True)
  mask=add(mask,mul(pad,op))
 mark=mul(mask,t.remap(add(mul(pit,.42),mul(dust,.58)),.367,.672,.173,1.0,True))
 wet=mn(1.,add(water,mark))
 base=t.mix(mul(wet,.785),old,'393827')
 base=t.mix(1.,base,t.remap(add(mul(pit,.61),mul(diff,.39)),.251,.748,.738,1.089),'MULTIPLY')
 t.set('Base Color',base)
 t.set('Roughness',t.mix(wet,orig,.217));t.set('Coat Weight',mul(wet,.338));t.set('Coat Roughness',.153)
 # The blocked set omits the broader garden. Re-dress small debris here on the actual triangles.
 tree=BVHTree.FromPolygons([objm.matrix_world@v.co for v in model.vertices],[f.vertices[:] for f in model.polygons if f.normal.z>.321])
 rng=random.Random(8261);uniform=rng.uniform;choice=rng.choice
 dyes=['654528','886335','55361c','6e5e2a','945d27','644428','756c43','4b3b21']
 mats=[]
 for i,h in enumerate(dyes):
  mat=Shader('殿廊 · 叶脉 '+str(i),h,.634)
  mat.set('Base Color',mat.mix(mat.remap(mat.noise(mat.pos(),96,4.6,.693,.23),.24,.81,.19,.934),h,'4d301b'))
  mats.append(mat.m)
 M=Mesh();count=0
 for i in range(318):
  j=i%8
  if j<3:
   x=uniform(-18.,-7.);y=rng.gauss(-12.844,.231)
  elif j<7:
   pole=choice([-15.,-9.]);angle=uniform(0,tau);r=.517+abs(rng.gauss(.096,.235))
   x=pole+r*cos(angle);y=-15.+r*sin(angle)
  else:x=uniform(-17.,-9.);y=uniform(-16.71,-12.51)
  if abs(y+14.224)<.406 or y>-12.428:continue
  p=tree.ray_cast((x,y,3.54),(0,0,-1),.213)[0]
  if p is None or p.z<3.356:continue
  p.z+=.0006
  ang=uniform(-pi,pi);d=V((cos(ang),sin(ang),0));w=V((-d.y,d.x,0))
  if rng.random()<.673:
   M.ball(p,(uniform(.0011,.0059),uniform(.00073,.004),uniform(.0006,.00246)),choice(mats),6,4,Matrix.Rotation(ang,3,'Z'));continue
  length=uniform(.012,.054);width=uniform(.185,.493);rise=uniform(.00074,.00971)
  def path(t,u):
   return p+d*(length*t)+w*(length*width*(.021+max(0.,1-t*t)**.77)*u)+V((0,0,rise*(t*t+.371*u*u)+.00031*cos(t*9.)))
  M.grid([[path(t,u) for u in (-1,0,1)] for t in np.linspace(-1.,1.,11)],choice(mats),True)
  M.tube([path(t,0)+V((0,0,.00024)) for t in (-1.36,-1.,-.51,.0,.56,.9)],(.00039,.00041,.00036,.00027,.00021,.000101),mats[4],4)
  count+=1
 M.finish('背风处 · 廊下叶屑',col=objm.users_collection[0]);note('LEAVES',count)
weathered()
