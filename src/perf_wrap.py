"""Hand-folded paper, one overlap, windfall leaves attached to the fruit stalk.
The paper is shaped in the parcel's own coordinates. It shares the clock of the wrists."""
def wrap():
 from mathutils.bvhtree import BVHTree
 ob=D.objects['梨三枚 · 包纸'];me=ob.data
 raw=np.asarray([v.co[:] for v in me.vertices])
 paper=np.array(sorted({j for p in me.polygons if p.material_index==0 for j in p.vertices}))
 stem=np.array(sorted({j for p in me.polygons if p.material_index==2 for j in p.vertices}))
 assert len(raw)==7088 and np.array_equal(paper,np.arange(len(paper)))
 assert len(paper)==143*32+8*14*4+149*6,len(paper)
 A=raw[paper].copy()
 # Flatten the old rolled hem to a paper edge. Old decorative ribs stay inside.
 edge=A[-149*6:].reshape(-1,6,3);edge[:]=.136*edge+.864*edge.mean(1,keepdims=True)
 bars=A[143*32:-149*6].reshape(-1,4,3)
 bars[:]=bars.mean(1,keepdims=True)+.11*(bars-bars.mean(1,keepdims=True))
 bars[:,:,:2]*=.982
 def ease(x):
  x=np.clip(x,0,1);return x*x*(3-2*x)
 def bend(p):
  x,y,z=p.T
  t=np.arctan2(y/.087,x/.109)
  c=np.cos(t);s=np.sin(t)
  r=np.sqrt((x/.109)**2+(y/.087)**2)
  u=ease((z-.071)/.071)
  base=1.-ease((z-.008)/.039)
  front=ease((-s-.1)/.69)
  mid=ease((.068-np.abs(x))/.041)*front
  # The grip is unchanged inside the pads. Above the index fingers a
  # folded sheet opens on the side the seller has just tucked under.
  tilt=front*(-.022+.005*c+.0091*np.sin(3*t-.41))+.018*s-.0085*np.sin(t+1.6)+.0074*np.sin(5*t-.84)
  r0=ease((z-.091)/.065)*(.0043-.012*s+.0051*np.cos(5*t+.12)+.0055*np.sin(7*t+1.21)+.014*np.cos(t*3.+.61))
  r0+=base*.0047*np.cos(4*t+1.62)
  def pleat(a):
   return np.exp(-np.abs(a)/.0027)-.38*np.exp(-np.abs(a-.0036)/.0052)
  # Several shallow score lines fan outward from the bottom corners.
  creases=pleat(z-.039+.47*x)+.67*pleat(z-.055-.56*x)-.74*pleat(z-.069-.49*x)
  creases+=.46*pleat(z-.024-.18*x)-.63*pleat(z-.078+.83*x)
  creases+=.63*pleat(x-.032+.17*z)-.89*pleat(x+.026-.51*z)
  r0+=.00294*creases*(.084+.84*mid)
  p0=p.copy()
  p0[:,0]+=r0*c*.93+u*.0021*np.sin(15*t+.84)
  p0[:,1]+=r0*s+.0027*mid*np.sin(z*61.+x*14.)
  p0[:,2]+=u*tilt+.0015*base*np.sin(7*t-.338)
  # No central crease or gap where the original periodic surface closes.
  return p0
 B=bend(A)
 # Keep the paper away from the moist skins of all three fruit.
 allfruit=sorted({j for p in me.polygons if p.material_index in (1,3,4) for j in p.vertices})
 for loc,r in [((-.043,.006,.048),.045),((.042,.003,.048),.044),((.001,-.012,.122),.0465)]:
  v=B-np.array(loc);dist=np.linalg.norm(v,axis=1)
  B+=v*(np.maximum(0,(r+.0014)/np.maximum(.00001,dist)-1.0))[:,None]
 # Sample the actual finger pads from both directions in parcel space.
 # The hands and contents share a transform, so the pad envelope can be
 # computed at rest. The two forearms have independent dynamic wrists.
 S.frame_set(85)
 deps=C.evaluated_depsgraph_get()
 hands=sorted([p for p in ob.parent.children_recursive if p.name.startswith('五指 · 捧梨')],key=lambda o:o.name)
 assert len(hands)==2
 facets=[a.vertices[:] for a in me.polygons if a.material_index==0]
 def pads(hand):
  h=hand.evaluated_get(deps);g=h.to_mesh();world=ob.matrix_world.inverted()@h.matrix_world
  v=[world@z.co for z in g.vertices];q=[f.vertices[:] for f in g.polygons]
  h.to_mesh_clear()
  return BVHTree.FromPolygons(v,q)
 guards=[pads(o) for o in hands]
 def collisions():
  surf=BVHTree.FromPolygons(B.tolist(),facets)
  return [len(surf.overlap(b0)) for b0 in guards]
 before=collisions()
 def improve(p):
  x,y,z=p
  d=V((x,y,0.));length=d.length
  if length<.038:return p
  d.normalize();start=V((0.,0.,z))
  stop=length
  for tree in guards:
   for zz in [-.0023,0,.0023]:
    pt,n,index,t0=tree.ray_cast(start+V((0.,0.,zz)),d,length+.004)
    if pt is not None:stop=min(stop,t0-.00104)
  return (x*stop/length,y*stop/length,z)
 B=np.array([improve(q0) for q0 in B])
 # At a fold by a fingertip, relax just the neighbouring contact elements.
 # Re-test the actual faces and fix the rare long diagonal between samples.
 for it in range(10):
  surf=BVHTree.FromPolygons(B.tolist(),facets)
  hits={j for b0 in guards for i,k in surf.overlap(b0) for j in facets[i]}
  if not hits:break
  j=list(hits);B[j,:2]*=.9921
 after=collisions()
 note('GRIP WRAP',before,'after',after,'max fold',np.round(np.max(np.linalg.norm(B-A,axis=1)),4))
 assert sum(after)==0,(before,after)
 raw[paper]=B
 me.vertices.foreach_set('co',np.ascontiguousarray(raw,dtype='f').ravel());me.update()
 t=Shader('',tree=me.materials[0].node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 pt=t.tex();x,y,z=t.split(pt)
 v=t.noise(t.vec('MULTIPLY',pt,(1.13,.91,.69)),137.,4.7,.72,.26)
 silk=t.noise(t.vec('MULTIPLY',pt,(.32,1.3,1.54)),810.,2.81,.648,.35)
 damp=t.noise(pt,24.3,5.7,.66,.8)
 grain=t.mix(t.remap(v,.18,.773,.217,.872),'84542e','e0b875')
 crease=t.add('TexVoronoi');crease.feature='DISTANCE_TO_EDGE'
 t.connect(crease.inputs['Vector'],t.vec('ADD',pt,t.combine(t.op('MULTIPLY',.0021,v),.0,t.op('MULTIPLY',.00128,silk))))
 crease.inputs['Scale'].default_value=34.
 rub=t.remap(crease.outputs[0],.014,.077,.59,0.)
 grain=t.mix(rub,grain,'977b52')
 grain=t.mix(t.remap(damp,.16,.769,.49,.0),grain,'6e4a31')
 t.set('Base Color',t.mix(1.,grain,t.remap(silk,.26,.703,.794,1.156),'MULTIPLY'))
 t.bump(t.op('SUBTRACT',silk,rub),.414,.000741)
 t.set('Roughness',.819);t.set('Sheen Weight',.13)
 grid=B[:143*31].reshape(31,143,3)
 # The visible outside flap lies on top of the original sheet and curls
 # toward the other hand. Sample the already-deformed skin for its base.
 shell=BVHTree.FromPolygons(B.tolist(),[f.vertices[:] for f in me.polygons[:143*30]])
 group(ob.users_collection[0].name)
 M=Mesh();rows=[]
 def on(x,z,d):
  q=shell.ray_cast(V((x,-.205,z)),V((0,1,0)),.19)[0]
  if q is None:return None
  return q+V((0,-d,0))
 for j in range(35):
  a=j/34
  xmin=-.036+.052*a+.004*sin(a*3.1)
  xmax=.0235+.0017*a
  row=[]
  for k in range(28):
   u=k/27
   x0=xmin+(xmax-xmin)*u
   z0=.015+.068*a+.016*u+.001*sin(4.1*u+2.01*a)
   d=(.00086+.00191*exp(-u*17)+.00031*cos(9*u+3*a))*(.64+.45*a)
   q=on(x0,z0,d)
   if q is None:break
   row.append(q)
  if len(row)<28:break
  rows.append(row)
 if len(rows)>7:
  M.grid(rows,me.materials[0],True,False)
  M.tube([r[0] for r in rows],.00032,me.materials[0],5)
  M.tube(rows[-1],.000246,me.materials[0],5)
  M.finish('包纸 · 下角翻折',parent=ob)
 # One small, twisted leaf with a central rib and radiating secondaries.
 leaf=Shader('秋梨 · 叶背','5a6020',.658)
 point=leaf.tex()
 shade=leaf.noise(point,107.,4.2,.72,.57)
 freckle=leaf.noise(point,337.,3.,.713,.51)
 leaf.set('Base Color',leaf.mix(leaf.remap(freckle,.638,.745),leaf.mix(leaf.remap(shade,.21,.681),'1d2c10','596328'),'5d3415'))
 leaf.bump(freckle,.34,.00025)
 rib=material('秋梨 · 细脉','7f7641',.683)
 stalk=raw[stem]
 fruit=stalk[stalk[:,2]>.14]
 top=fruit[np.argsort(fruit[:,2])[-14:]].mean(0)
 M=Mesh()
 def pos(a,c):
  width=.0168*max(0.,sin(pi*a))**.728*(.86+.25*a+.049*sin(91.*a))
  p=top+np.array([.007+.066*a,.001+.006*sin(a*4.68)-.017*a,.001+.009*sin(pi*a*1.35)-.016*a*a])
  p+=np.array([.21,.39+.132*sin(7.*a),.93-.54*a+.101*sin(5.8*a)])*c*width
  p[2]+=(.0028*c*c-.0016*abs(c))*sin(pi*a)+.0016*c*sin(6.7*a)
  return V(p)
 M.tube([V(top),pos(0,0),pos(.051,0)],(.00083,.00062,.00052),rib,6)
 M.grid([[pos(a,c) for c in np.linspace(-1.,1.,11)] for a in np.linspace(.002,.998,68)],leaf.m,True,False)
 M.tube([pos(a,0)+V((0,0,.000136)) for a in np.linspace(0,1,42)],np.linspace(.00043,.000031,42),rib,5)
 for s in (-1,1):
  for j in range(1,9):
   t0=.078*j+.042*s
   M.tube([pos(t0+.189*a,s*a)+V((0,0,.000057)) for a in np.linspace(0,.962,8)],np.linspace(.000116,.000022,8),rib,4)
 M.finish('梨叶 · 附蒂',parent=ob)
 note('FOLD',len(rows),'stem',np.round(top,4).tolist(),'height',round(float(B[:,2].max()),5))
 (out/'fold.json').write_text(json.dumps(dict(intersections=[before,after],overlapRows=len(rows),stem_m=top.tolist(),maxHeight=float(B[:,2].max()))))
wrap()
