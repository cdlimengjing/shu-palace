"""Repair crossed collars, bind cloth to the moving shoulders, and retain
the original hand/prop timing at three south-street counters. All dimensions in m."""
def market_tailor():
 from mathutils.bvhtree import BVHTree
 rng=random.Random(13772)
 def smooth01(t):
  t=min(1.,max(0.,t))
  return t*t*(3-2*t)
 def smooth(o,n=1):
  md=next((m for m in o.modifiers if m.type=='SUBSURF'),None)
  if not md:
   md=o.modifiers.new('手缝折边','SUBSURF')
   md.levels=1
  md.render_levels=n
 def needle(owner):
  kids=list(owner.children_recursive)
  chest=next(o for o in kids if o.name.startswith('交领'))
  group(chest.users_collection[0].name)
  me=chest.data
  assert me.users==1 and me.shape_keys is None
  outer,skin,lining,edging=me.materials[:4]
  assert '里衣' in lining.name and '面色' in skin.name and '布匹' in edging.name
  # Keep the original sash, neck and undercollar. Take out the two long,
  # stiff strips, their old piping and the rolled cord behind the neck.
  bm=bmesh.new();bm.from_mesh(me)
  erase=[]
  for f in bm.faces:
   if f.material_index==3 and f.calc_center_median().z>.127:erase.append(f)
   # First 21 x 52 jacket points, then 5 x 24 at the neck and
   # 4 x 24 in the standing lining, before all separate strips.
   elif f.material_index==2 and min(v.index for v in f.verts)>=1308:erase.append(f)
  assert len(erase)>590,(owner.name,len(erase))
  bmesh.ops.delete(bm,geom=erase,context='FACES');bm.to_mesh(me);bm.free();me.update()
  smooth(chest,2)
  C.view_layer.update()
  # Fit on the subdivided chest. Project with a fan, avoiding the fold
  # popping through on the right side of a leaning or narrower torso.
  evaluated=chest.evaluated_get(C.evaluated_depsgraph_get())
  surf=evaluated.data
  tree=BVHTree.FromPolygons([v.co for v in surf.vertices],[p.vertices[:] for p in surf.polygons if p.material_index in (0,1,2)])
  w=.93 if '交领衣' in chest.name else 1.
  bond=Mesh()
  for h in (-1,1):
   count=14;end=.451 if h<0 else 1.
   band=[]
   for angle in np.linspace(pi,.826,32):
    row=[]
    for k in range(count+1):
     s=k/count
     row.append(V((h*(.081+.031*s)*sin(angle),-.004-(.081+.029*s)*cos(angle),.613-.056*s+.002*cos(angle*5.58))))
    band.append(row)
   face=[]
   for u in np.linspace(0,end,58 if h<0 else 122):
    row=[]
    for k in range(count+1):
     v=k/count
     cross=(v-.5)*(.0468+.00432*sin(3.02*u))
     theta=1-exp(-18.*u)
     cx=w*h*(.065-.193*u-.017*sin(pi*u))
     xx=cx+h*(.26+.613*theta)*cross
     zz=.585-.474*u-cross*(.99-.542*theta)
     hit=tree.ray_cast((xx,-.309,zz),(0,1,0),.369)[0]
     yy=hit.y if hit is not None else -.058
     base=.0026+.00251*sin(pi*v)**.745+.00088*sin(37.*u+3.54*v)+.00053*cos(72.*u-2.632*v)
     if h<0:
      # The under-lapel ends *under* the crossover. Never expose a cut tip.
      yy+=.062*smooth01((u-.29)/.138)
     else:
      base+=.0064*exp(-((u-.279)/.172)**2)
      yy+=.021*smooth01((u-.881)/.117)
     row.append(V((xx,yy-base,zz)))
    face.append(row)
   band.extend([[a.lerp(c,u) for a,c in zip(band[-1],face[0])] for u in (.24,.57,.81)])
   band.extend(face)
   for j in range(7):
    band=[band[0]]+[[.46*b+.27*(a+c) for a,b,c in zip(band[k-1],band[k],band[k+1])] for k in range(1,len(band)-1)]+[band[-1]]
   # Fit the shoulder and standing collar from the neck axis. Where
   # the bent shoulder pushes the lining up, camera-side projection
   # alone would leave a bright patch through the binding.
   back_tree=BVHTree.FromPolygons([v.co for v in surf.vertices],[p.vertices[:] for p in surf.polygons if p.material_index in (0,2)])
   for j,row in enumerate(band):
    for i,point in enumerate(row):
     if point.z<.536:continue
     radial=V((point.x,point.y+.005,0))
     if radial.length<.031:continue
     normal=radial.normalized()
     base=V((0,-.005,point.z))
     hit=tree.ray_cast(base+normal*.171,-normal,.151)[0]
     if hit is not None:
      need=(hit-point).dot(normal)+.0034
      if need>.0:
       amount=smooth01((point.z-.536)/.019)
       point=point+normal*min(.021,need)*amount
     reach=hypot(point.x,point.y+.005)
     hit=back_tree.ray_cast((point.x,point.y,.651),(0,0,-1),.127)[0]
     if hit:
      push=max(0.,hit.z+.0049-point.z)*smooth01((reach-.079)/.018)*smooth01((point.z-.537)/.016)
      point.z+=push
     band[j][i]=point
   for k in range(2):
    band=[band[0]]+[[.54*b+.23*(a+c) for a,b,c in zip(band[j-1],band[j],band[j+1])] for j in range(1,len(band)-1)]+[band[-1]]
   bond.grid(band,edging,True,False,h>0)
   for i in (0,count):bond.tube([row[i] for row in band],.00183,edging,7,False)
   bond.tube([row[1]+V((0,-.00119,0)) for row in band],.00167,lining,6,False)
   bond.tube([row[-2]+V((0,-.00052,0)) for row in band],.000652,outer,5,False)
   # Intermittent running stitch, a little darker than the binding.
   for i in range(30,len(band)-2,2):
    p,q=band[i][3],band[i+1][3]
    bond.tube([p+V((0,-.00046,0)),p.lerp(q,rng.uniform(.57,.92))+V((0,-.00051,0))],.00029,lining,4,False)
  lap=bond.finish('市衣 · 交领右衽 '+owner.name[:2],parent=chest)
  smooth(lap,1)
  for o in kids:
   if o.name.startswith(('衣裾','掌','腕与里袖')):smooth(o,1)
   if not o.name.startswith('通袖') or not o.data.shape_keys:continue
   me=o.data;assert me.users==1 and len(me.vertices)==47*32
   smooth(o,2)
   # Keep the open cuff by marking its centre with a genuinely transparent
   # surface. Crease only the last ring of the cuffs. Keep the animated
   # bulk at the elbow but reduce the jagged ridges at the supporting wrist.
   if not D.materials.get('夹袖 · 内空'):
    t=Shader('夹袖 · 内空','292623',1.)
    trans=t.add('BsdfTransparent')
    t.connect(t.out.inputs[0],trans.outputs[0])
   me.materials.append(D.materials['夹袖 · 内空'])
   for f in me.polygons:
    if len(f.vertices)==32:f.material_index=len(me.materials)-1
   crease=me.attributes.get('crease_edge') or me.attributes.new('crease_edge','FLOAT','EDGE')
   for e in me.edges:
    if min(e.vertices)>=len(me.vertices)-32:crease.data[e.index].value=.847
   # Relax in local ring coordinates, not in camera space. Maintaining
   # centres keeps the cuff registered with each animated wrist.
   wt=np.linspace(.0,1,47)[:,None,None]
   opacity=.102+.388*np.exp(-((wt-.99)/.158)**2)
   for key in me.shape_keys.key_blocks:
    c=np.empty(3*len(me.vertices),'f');key.data.foreach_get('co',c)
    a=c.reshape(-1,32,3)
    b=(np.roll(a,1,axis=1)+np.roll(a,-1,axis=1))*.5
    a[:]=a*(1-opacity)+b*opacity
    key.data.foreach_set('co',c)
  note('BINDING',owner.name,len(bond.f),len(erase))
 for name in globals().get('fitting_roles',('03 · 蒸饼摊主','05 · 果摊主人','06 · 问价','11 · 陶肆伙计')):
  if D.objects.get(name):needle(D.objects[name])
market_tailor()
