"""Sewn and weathered skirt of the projecting awning. All deformation follows the
sewn edge of the original canopy, including the moved fruit stand. Local work only."""
def new_valance():
 R.seed(633825)
 group('58｜南市 · 木招与布幌')
 ma=D.materials
 posts=sorted((o for o in S.objects if o.name.startswith('檐下布幌')),key=lambda o:o.name)
 mats={}
 def washed(i,fabric):
  n=fabric.name
  if n in mats:return mats[n]
  # Dye washed down the slopes, stronger mould at the hem, pale worn high spots.
  m=fabric.copy();m.name='旧棚 · 浸渍 '+str(i)
  s=Shader('',tree=m.node_tree)
  s.bs=next(n for n in s.nt.nodes if n.type=='BSDF_PRINCIPLED')
  s.set('Specular IOR Level',.219)
  d=s.bs.inputs['Base Color'].links[0].from_socket
  p=s.tex()
  leak=s.noise(s.vec('MULTIPLY',p,(4.4,.833,1.13)),3.77,5,.592,.43)
  mould=s.noise(p,9.32,4,.63,.44)
  broad=s.noise(p,2.84,5,.634,.238)
  fibre=s.noise(s.vec('MULTIPLY',p,(2.3,1,1)),143.7,2.9,.54,.078)
  z=s.split(p)[2]
  damp=s.remap(s.op('ADD',z,s.op('MULTIPLY',leak,.204)),2.374,2.76,1,.006,True)
  leach=s.op('MULTIPLY',damp,s.remap(mould,.377,.702,.174,.921))
  ochre=s.mix(1,d,s.remap(broad,.27,.72,.532,1.091),'MULTIPLY')
  ochre=s.mix(leach,ochre,s.mix(.42,d,'423628'),'MIX')
  drips=s.op('MULTIPLY',s.remap(leak,.507,.74,.0,.428),damp)
  dye=s.mix(drips,ochre,'352411')
  s.set('Base Color',s.mix(1,dye,s.remap(fibre,.283,.741,.58,1.189),'MULTIPLY'))
  s.set('Roughness',s.remap(leach,.0,.8,.77,.443))
  s.set('Sheen Weight',.085)
  s.bump(fibre,.287,.00103,s.bs.inputs['Normal'].links[0].from_socket)
  mats[n]=m
  return m
 for i,o in enumerate(posts):
  me=o.data
  assert len(me.polygons)==1888 and len(me.vertices)>1582
  old=me.materials[0]
  fabric=washed(i,old)
  me.materials[0]=fabric
  stack=me.shape_keys
  # Retire the original 25 notched segments. BMesh retains the two breeze targets.
  bm=bmesh.new();bm.from_mesh(me)
  ends=[v for v in bm.verts if v.index>=len(me.vertices)-375]
  assert len(ends)==375 and all(f.material_index==0 for v in ends for f in v.link_faces)
  bmesh.ops.delete(bm,geom=ends,context='VERTS')
  bm.to_mesh(me);bm.free();me.update()
  assert len(me.polygons)==1688 and len(me.shape_keys.key_blocks)==3
  knots=[np.array([block.data[k].co[:] for k in range(1136,1207)]) for block in me.shape_keys.key_blocks]
  assert 4.0<knots[0][-1,0]-knots[0][0,0]<10.
  def locate(u,k=0):
   p=u*70;a=int(np.clip(floor(p),0,69))
   return V(knots[k][a]*(1-p+a)+knots[k][a+1]*(p-a))
  phase=U(0,6.2);span=U(.121,.151)
  folds=R.randrange(4,8)
  linen=Mesh();stitch=ma['棕绳'] if i%3!=1 else ma['篷布1']
  q=[]
  def flex(u,v):
   dx=.0061*cos(u*234+phase)*v
   y=.0123*sin(133*u+3*phase)+.0115*sin(79*u+v*2.45+phase)+.00334*cos(236*u+v*2)
   dep=.006+.025*sin(v*2.41)+y*(.43+.77*v)
   h=span+.015*cos(18*u+phase)+.012*sin(85*u+v+phase)+.004*cos(u*166+phase)
   return locate(u)+V((dx,dep,-v*h+.006*sin(4.57*v)))
  steps=256;segs=9
  # Each bolt of fabric terminates at a sewn fold, with uneven spacing.
  breaks=[0]+[int(steps*(k+U(-.121,.164))/folds) for k in range(1,folds)]+[steps]
  for g,(start,end) in enumerate(zip(breaks,breaks[1:])):
   for h in range(segs+1):
    for j in range(start,end+1):
     u=j/steps;v=h/segs;z=flex(u,v)
     if j==start and start:z+=V((.002*v**2,.002*v,.005*v))
     if j==end and end!=steps:z+=V((-.0028*v**2,0.,.003*v))
     q.append(u);linen.v.append(tuple(z))
     if h and j>start:
      k=len(q)-1;w=end-start+1
      linen.poly((k-w-1,k-w,k,k-1),fabric,True)
   def sewn(us,vs,r,mat):
    start_n=len(linen.v)
    linen.tube([flex(x,y)+V((0,.002,0)) for x,y in zip(us,vs)],r,mat,5,False)
    q.extend([u for u in us for _ in range(5)])
    assert len(linen.v)-start_n==len(us)*5
   for line in (.94,1):sewn([j/steps for j in range(start,end+1)],[line]*(end-start+1),.0016 if line<1 else .0034,stitch if line<1 else fabric)
   for j in [start,end]:sewn([j/steps]*10,[i/9 for i in range(10)],.002,fabric)
  for j in range(186):
   u=U(.002,.998);v=U(1.028,1.082) if j%21 else U(1.15,1.341)
   k=len(q)
   for x,y in [(u,1),(u+.00022,1),(u+U(-.00089,.00147),v)]:q.append(x);linen.v.append(tuple(flex(x,y)))
   linen.poly((k,k+1,k+2),stitch,True)
  cur=linen.finish('檐幌 · 浸水布边',uv=True)
  cur.shape_key_add(name='底料')
  for k,fc in enumerate(me.shape_keys.animation_data.drivers,1):
   assert k<=2
   nk=cur.shape_key_add(name='连缀 %d'%k);nk.slider_min=-1
   delta=[tuple(V(co)+locate(u,k)-locate(u)) for co,u in zip(linen.v,q)]
   nk.data.foreach_set('co',np.asarray(delta,'f').ravel())
   drive(nk,'value',fc.driver.expression)
 # Infill the dark slot below the roof and behind the open shop doors.
 m=Mesh();wood=ma['雨痕老木'];beam=ma['杉木横板'];black=ma['漆木 · 烟褐']
 for i,(x,w,h) in enumerate([(25.8,7.45,3.31),(33.27,7.21,3.28),(40.117,6.32,3.04),(46.91,7.11,3.38),(54.16,7.26,3.23),(61.79,7.81,3.13),(69.58,7.48,3.61)]):
  m.box(x,-253.61,h-.19,w-.09,6.32,.083,wood)
  m.box(x,-253.39,1.563,w*.87,.132,2.779,black)
  for side in (-1,1):
   u=x+side*w*.196
   m.box(u,-252.082,1.391,.072,2.664,2.41,wood)
   m.box(u-side*.19,-252.173,U(.76,1),.41,2.421,.047,beam)
  for j in range(6):
   m.box(x+w*(j-2.5)/6,-252.09,h-.29,.082,3.221,.141,black)
  m.box(x,-253.232,1.213,w*.449,.335,.073,beam)
  for j in range(5):
   u=x+(j-2)*.327
   r=U(.075,.133);q=(u,-253.24,1.252)
   m.lathe(q,[(.7*r,.0),(.93*r,r*.94),(r,r*1.41),(.526*r,1.827*r),(.59*r,1.91*r),(.47*r,1.96*r),(.44*r,1.81*r)],pick([ma['褐釉'],ma['青瓷'],ma['泥炉']]),18)
 m.finish('沿河木铺 · 天花与后柜',uv=True,bev=.002)
 note('NEW HEMS',len(posts),len(mats))
new_valance()
