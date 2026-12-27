"""Close range detail on the tea pavilion and market. Applied to source geometry before camera culling."""
def stone_courses():
 # Set the hard surface at the previous walking level. Discernible edge relief but no large step at a footfall.
 from mathutils.noise import noise as flow
 R.seed(201067)
 group('39｜近景修整')
 old=D.objects['回池 · 水道与桥'];me=old.data
 lookup=[m.name.startswith('榭地 · 砂斑青灰石') for m in me.materials]
 skin=[f for f in me.polygons if lookup[f.material_index] and f.normal.z>.86]
 xs=sorted(set(round(f.center.x,3) for f in skin));ys=sorted(set(round(f.center.y,3) for f in skin))
 assert len(skin)>=100
 xmin,xmax=xs[0]-.42,xs[-1]+.42
 mask={(round(f.center.x,3),round(f.center.y,3)) for f in skin}
 wx,wy=old.matrix_world.translation[:2]
 # All original paving course bottoms stay in place as the bedding. Lower the tops about 33 mm.
 used=set(idx for f in skin for idx in f.vertices)
 for i in used:me.vertices[i].co.z-=.038
 me.update()
 t=Shader('榭地 · 水磨青砂岩手凿面','736d60',.718)
 p=t.pos();x,y,z=t.split(p)
 add=lambda a,c:t.op('ADD',a,c)
 mul=lambda a,c:t.op('MULTIPLY',a,c)
 sub=lambda a,c:t.op('SUBTRACT',a,c)
 rand=t.add('NewGeometry').outputs['Random Per Island']
 w=t.noise(t.vec('MULTIPLY',p,(1.3,3.2,1.2)),1.57,6,.733,.421)
 grit=t.noise(p,64,5,.61,.1);coarse=t.noise(p,12.23,4,.69,.225)
 mineral=t.noise(t.vec('MULTIPLY',p,(.432,2.78,1.)),2.76,5,.664,.644)
 fine=t.noise(p,265,3,.67,.213)
 # Track abrasion and water brought in from the bridge. More porous on the edges of a slab.
 u,v,_=t.split(t.tex('UV'))
 rim=t.remap(t.op('MINIMUM',t.op('MINIMUM',u,v),t.op('MINIMUM',sub(1,u),sub(1,v))),.004,.047,.847,0,True)
 g=t.mix(t.remap(rand,.01,.98,.07,.9),'524e44','878674')
 g=t.mix(1.,g,t.remap(w,.268,.767,.67,1.411),'MULTIPLY')
 g=t.mix(1.,g,t.remap(grit,.218,.795,.69,1.263),'MULTIPLY')
 g=t.mix(t.remap(mineral,.544,.75,.015,.439),g,'978567')
 g=t.mix(mul(rim,t.remap(coarse,.3,.679,.22,.76)),g,'474037')
 water=t.noise(t.vec('MULTIPLY',p,(.66,1.6,1)),2.86,5,.72,.62)
 wet=t.remap(add(mul(water,.75),mul(coarse,.25)),.489,.741,.011,.661,True)
 t.set('Base Color',t.mix(wet,g,'383e39'))
 t.set('Roughness',t.mix(wet,t.remap(grit,.19,.77,.476,.865),.224))
 t.set('Specular IOR Level',.244);t.set('Coat Weight',mul(wet,.37))
 normal=t.bump(add(mul(coarse,.74),w),.51,.00802)
 t.bump(add(fine,grit),.641,.00274,normal)
 rock=t.m
 M=Mesh();uv=[]
 # Each course is split into independently cut stones. Vary bedding breaks and width while preserving boundaries.
 def stone(l,r,b,t):
  gap=U(.0036,.0078);l+=gap;r-=gap;b+=gap;t-=gap
  dx,dy=r-l,t-b
  d=[U(.007,.038) for k in range(8)]
  co=[(l+d[0],b),(r-d[1],b),(r,b+d[2]),(r,t-d[3]),(r-d[4],t),(l+d[5],t),(l,t-d[6]),(l,b+d[7])]
  pts=[];chips=[]
  for i,start in enumerate(co):
   a=V((*start,0));q=V((*co[(i+1)%8],0))
   for j in range(max(1,int((a-q).length/.051))):
    point=a.lerp(q,j/max(1,int((a-q).length/.051)))
    point.x+=U(-.0021,.0021);point.y+=U(-.0023,.0023)
    pts.append(point);chips.append(U(.005,.0096)+(U(.002,.017) if R.random()<.094 else 0.))
  mx=(l+r)/2;my=(t+b)/2;mid=V((mx,my,0))
  top=U(-.0017,.00147);sx=U(-.0017,.0017);sy=U(-.00221,.00221)
  rings=[]
  for n,scale in enumerate((1.,1.,1.,.902,.54,.17)):
   rr=[]
   for p,chip in zip(pts,chips):
    dz=(-.062,-chip*.917,0,0,0,0)[n]
    q=mid+(p-mid)*scale
    if n>=2:q+=(mid-p).normalized()*chip*1.41
    q.z=top+dz+(q.x-mx)*sx+(q.y-my)*sy+.00191*flow(q*2)+U(-.00096,.00096)-.00146*(1-scale)
    tile=(q.x-l)/dx,(q.y-b)/dy
    rr.append(len(M.v));M.v.append((q.x+wx,q.y+wy,q.z));uv.append(tile)
   if n:
    prev=rings[-1]
    for j in range(len(rr)):M.poly((prev[j-1],prev[j],rr[j],rr[j-1]),rock,n>2)
   rings.append(rr)
  M.poly(tuple(rr),rock,True)
 for row,y in enumerate(ys):
  bounds=sorted(x for x in xs if (x,y) in mask)
  if not bounds:continue
  spans=[];l=bounds[0];r=l
  for x in bounds[1:]:
   if x-r>.901:spans.append((l-.4204,r+.4204));l=x
   r=x
  spans.append((l-.4204,r+.4204))
  for a,b in spans:
   edges=[a]
   while b-edges[-1]>1.48:
    length=U(.854,1.354) if len(edges)>1 or row%2 else U(.513,.839)
    edges.append(min(b-.524,edges[-1]+length))
   edges.append(b)
   for le,ri in zip(edges,edges[1:]):stone(le,ri,y-.4163,y+.4163)
 o=M.finish('池心榭 · 手凿铺地')
 n=len(o.data.loops);ids=np.empty(n,np.int32);o.data.loops.foreach_get('vertex_index',ids)
 layer=o.data.uv_layers.new(name='石块内缘');layer.data.foreach_set('uv',np.array(uv,'f')[ids].ravel())
 # Gathered rain traces, leaf litter and a few tiny fragments at the veranda and pillar feet.
 M=Mesh();dirt=[material('榭地 · 枝叶余色 '+str(i),v,.772) for i,v in enumerate(('68562d','765b37','665128','414329','493822','83713d','474c31'))]
 for j in range(97):
  x=U(148.55,158.71);y=U(269.32,270.76) if j<66 else U(270.78,279.64)
  if j>=66:x=pick([149.,153.,157.])+U(-.516,.319);y=pick([270.5,279.5])+U(-.429,.374)
  if abs(x-152.77)<.5 and abs(y-272.03)<.75:continue
  a=U(-pi,pi);r=U(.014,.062);d=V((r*cos(a),r*sin(a),0));w=V((-d.y,d.x,0))*U(.19,.49)
  p=V((x,y,.003));curl=U(.0017,.008)
  M.grid([[p+d*u+w*max(.014,1-u*u)*v+V((0,0,curl*(u*u+.31*abs(v)))) for v in (-1.,-.018,1.)] for u in [-.99,-.77,-.45,-.13,.247,.63,.96]],pick(dirt),True)
 M.finish('榭地 · 檐外落叶')
 note('COURSES',len(skin),len(used),'floors',len(o.data.vertices),xs[:2],ys[:2])
def rubbed_posts():
 o=D.objects['池心榭 · 木柱']
 for idx,m in enumerate(list(o.data.materials)):
  if not m.name.startswith('营柱'):continue
  # Localised wear follows runoff, hand contact and the direction of the grain.
  m=m.copy();m.name='榭柱 · '+m.name.split(' · ')[-1].split('.')[0];o.data.materials[idx]=m
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  c=t.bs.inputs[0].links[0].from_socket
  p=t.pos();x,y,z=t.split(p)
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  drag=t.noise(t.vec('MULTIPLY',p,(4.07,3.63,.731)),3.746,6,.687,.363)
  g=t.noise(t.vec('MULTIPLY',p,(13.4,14.1,.842)),17.1,3,.641,.56)
  small=t.noise(p,33.6,6,.668,.427)
  age=t.noise(p,2.23,5,.721,.711)
  handle=t.remap(t.op('ABSOLUTE',t.op('SUBTRACT',z,1.272)),.05,.494,.893,.061)
  face=add(add(mul(age,.29),mul(drag,.469)),add(mul(small,.167),mul(g,.074)))
  bare=t.remap(add(face,mul(handle,.072)),.62,.683,.017,.868,True)
  wood=t.mix(t.remap(g,.226,.728),'472b1d','926949')
  c=t.mix(bare,c,wood)
  c=t.mix(1.,c,t.remap(drag,.21,.72,.593,1.264),'MULTIPLY')
  stain=t.remap(t.op('ADD',z,mul(small,.29)),.44,1.091,.72,0,True)
  t.set('Base Color',t.mix(stain,c,'392e26'))
  t.set('Roughness',t.remap(g,.117,.758,.528,.824));t.set('Specular IOR Level',.136)
  old=t.bs.inputs['Normal'].links[0].from_socket
  t.bump(t.op('SUBTRACT',1.,bare),.48,.00186,old)
 note('RUBBED',o.name)
def lapels(owner):
 # Fit both sides of the crossed collar against the actual cloth, under the sash.
 from mathutils.bvhtree import BVHTree
 torso=next(o for o in owner.children if o.name.startswith('交领'))
 head=next(o for o in owner.children if o.name.startswith('面 ·'))
 me=torso.data
 skin=next(m for m in me.materials if m.name.startswith('面色'))
 body=me.materials[0];under=D.materials['里衣'];edge=me.materials[3]
 bm=bmesh.new();bm.from_mesh(me)
 toss=[f for f in bm.faces if me.materials[f.material_index] in (under,edge) and f.calc_center_median().z>.14]
 bmesh.ops.delete(bm,geom=toss,context='FACES')
 bm.to_mesh(me);bm.free();me.update()
 bodytree=BVHTree.FromPolygons([v.co for v in me.vertices],[f.vertices[:] for f in me.polygons if me.materials[f.material_index] in (body,skin)])
 # The strip starts behind each ear, turns down the neck then is bound at the natural waist.
 group(owner.users_collection[0].name)
 M=Mesh()
 rows=[]
 for j in range(7):
  u=j/6;rows.append([(.068*sin(a)*(1.04-.03*u),-.008-.067*cos(a),.532+.081*u-.049*u*(.5+.5*cos(a))**2) for a in arange(46)])
 M.grid(rows,under,True,True)
 for s in (-1,1):
  start=[]
  for a in np.linspace(pi,1.19,24):
   start.append([V((s*(.072+.006*t)*sin(a),-.004-(.068+.008*t)*cos(a),.615-.061*t+.0021*sin(a*5))) for t in np.linspace(0,1,13)])
  end=[]
  for u in np.linspace(0,.372 if s<0 else 1,69):
   # Wearer's left lapel across the right side. Avoid a second loose strip hanging in midair.
   cx=s*(.064-.129*u-.059*sin(u*2.12)) if s<0 else .064-.192*u-.034*sin(2.81*u)
   zz=.588-(.174 if s<0 else .477)*u
   row=[]
   for t in np.linspace(0,1,13):
    w=(t-.5)*(.052+.0062*sin(pi*u))
    x=cx+(w*s)*(.26+.734*min(1,u*7.1));z=zz-w*(.91-.56*min(1,u*6.7))
    hit=bodytree.ray_cast((x,-.38,z),(0,1,0),.497)[0]
    y=hit.y if hit is not None else -.0397
    y-=.0042+.0111*(s==1)*min(1,4*u)+.0022*sin(pi*t)+.00081*cos(u*24+t*2.1)
    if u>.863 and s>0:y+=(u-.863)*.157
    if s<0 and u>.272:y+=(u-.272)*.214
    row.append(V((x,y,z)))
   end.append(row)
  rows=start+[[(a.lerp(b,alpha)) for a,b in zip(start[-1],end[0])] for alpha in [.29,.65]]+end
  for k in range(3):
   rows=[rows[0]]+[[rows[j][i]*.44+(rows[j-1][i]+rows[j+1][i])*.28 for i in range(13)] for j in range(1,len(rows)-1)]+[rows[-1]]
  M.grid(rows,edge,True)
  for i in (0,12):M.tube([row[i] for row in rows],.0021,edge,6)
  M.tube([row[1]+V((0,-.0013,0)) for row in rows],.00166,under,6)
  M.tube([row[-2]+V((0,-.00071,0)) for row in rows],.00081,body,5)
 detail=M.finish('交领 · 随胸叠襟');detail.parent=torso
 md=detail.modifiers.new('缉边','SUBSURF');md.render_levels=1
 # Smooth the elbows on all shape-key poses. Retain the weight of a wide falling cuff.
 for it in owner.children:
  if it.name.startswith('通袖') and it.data.shape_keys:
   # A sleeve is a tube. Retain a rim but expose the darker folded return at the wrist.
   cap=Shader('袖中 · 空处','442b1c',.94)
   invis=cap.add('BsdfTransparent')
   cap.connect(cap.out.inputs[0],invis.outputs[0])
   it.data.materials.append(cap.m)
   for face in it.data.polygons:
    if len(face.vertices)==32:face.material_index=len(it.data.materials)-1
   ret=Shader('袂内 · 折回','44211d',.878)
   g=ret.add('NewGeometry')
   ret.set('Base Color',ret.mix(g.outputs['Backfacing'],'74443c','4b2821'))
   it.data.materials[1]=ret.m
   crease=it.data.attributes.get('crease_edge') or it.data.attributes.new('crease_edge','FLOAT','EDGE')
   for e in it.data.edges:
    if min(e.vertices)>=len(it.data.vertices)-32:crease.data[e.index].value=.967
   nverts=len(it.data.vertices)
   if nverts%32==0:
    u=np.linspace(0,1,nverts//32);w=(1-.143*np.exp(-((u-.265)/.163)**2)-.077*np.exp(-((u-.96)/.092)**2))[:,None,None]
    for key in it.data.shape_keys.key_blocks:
     v=np.empty(nverts*3,'f');key.data.foreach_get('co',v)
     p=v.reshape(-1,32,3)
     p[:]=p*w+(1-w)*p.mean(axis=1,keepdims=True)
     key.data.foreach_set('co',v)
  if it.name.startswith(('交领','通袖','衣裾','掌')):
   smile=it.modifiers.new('软折','SUBSURF');smile.levels=1;smile.render_levels=1
 note('lapel faces removed',len(toss))
 return head
def complexion(person):
 # Slightly softer skin, arched lids, individual hair at the temples and a few strands crossing a cheek.
 from mathutils.bvhtree import BVHTree
 src=person.data
 R.seed(107622)
 for idx,m in enumerate(list(src.materials)):
  if not m.name.startswith(('面色','眉睫','瞳','唇色','白睛')):continue
  cp=m.copy();cp.name='近景 · '+m.name
  src.materials[idx]=cp
  t=Shader('',tree=cp.node_tree)
  t.bs=next((n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not t.bs:continue
  inp=t.bs.inputs['Base Color'];raw=inp.links[0].from_socket if inp.links else inp.default_value[:]
  if m.name.startswith('面色'):
   t.set('Base Color',t.mix(.181,raw,'c78f73'))
   t.set('Subsurface Weight',.236);t.set('Subsurface Scale',.0031)
   t.set('Specular IOR Level',.291)
  if m.name.startswith('眉睫'):t.set('Base Color',t.mix(.482,raw,'5a3827'))
  if m.name.startswith('瞳'):
   t.set('Base Color',t.mix(.34,raw,'442b1e'));t.set('Coat Roughness',.056);t.set('Coat Weight',.748)
  if m.name.startswith('白睛'):t.set('Base Color',t.mix(.41,raw,'d6c7af'))
  if m.name.startswith('唇色'):t.set('Base Color',t.mix(.274,raw,'9f584b'))
 points=[v.co.copy() for v in src.vertices]
 tree=BVHTree.FromPolygons(points,[f.vertices[:] for f in src.polygons if any(p in src.materials[f.material_index].name for p in ['面色','鬓发'])])
 M=Mesh();hair=[D.materials['鬓发 · '+str(i)] for i in (0,1,2,3,4)]
 for s in [-1,1]:
  for j in range(83):
   a=U(.55,1.463);z=U(.005,.066)
   def strand(u):
    az=a+.105*u
    ray=V((s*sin(az),-cos(az),0))
    orig=V((0,.01,z+.032*u+.0051*sin(pi*u)))
    hit=tree.ray_cast(orig+ray*.239,-ray,.23)[0]
    return hit+ray*(.00064+.00251*sin(u*pi)) if hit is not None else None
   line=[strand(u) for u in np.linspace(0,1,9)]
   if all(v is not None for v in line) and (line[0]-line[-1]).length<.051:
    M.tube(line,[.00002+.00022*sin(pi*u)**.76 for u in np.linspace(0,1,9)],pick(hair),4,False)
  for j in range(11):
   shift=U(-.003,.003);h=U(.05,.108)
   M.tube([(s*(.075+shift+.004*sin(u*pi)-.0058*u),-.018-.0127*u+.0047*cos(6*u)+shift,.028-u*h) for u in np.linspace(0,1,14)],[float(U(.00023,.00044)*(1-.92*t)) for t in np.linspace(0,1,14)],pick(hair),4,False)
 ob=M.finish('鬓边散发');ob.parent=person
 # A close lid crease and a few tapered lashes, seated on the MPFB eye margin.
 eyeidx=set(i for face in src.polygons if ' · 瞳' in src.materials[face.material_index].name for i in face.vertices)
 M=Mesh()
 for s in (-1,1):
  inds=[idx for idx in eyeidx if points[idx].x*s>0]
  if not inds:continue
  eye=sum((points[i] for i in inds),V())/len(inds)
  line=[]
  for j in range(31):
   u=j/30;x=eye.x+s*(u-.5)*.027;z=eye.z+.00084+.00332*sin(u*pi)+.00042*u
   h=tree.ray_cast((x,-.19,z),(0,1,0),.171)[0]
   if h is not None and h.y<eye.y+.0041:
    q=h+V((0,-.00052,0));line.append(q)
    if j>5:M.tube([q,q+V((s*.0007,-.00131,.00065)),q+V((s*U(.0007,.00239),-.00275,U(.00095,.00233)))],[.00016,.000124,.00002],pick(hair),4,False)
  if len(line)>7:M.tube(line,[.000089+.000319*sin(j*pi/(len(line)-1)) for j in range(len(line))],hair[2],5,False)
 if M.v:
  lashes=M.finish('睑缘 · 绒睫');lashes.parent=person
  blink=person.data.shape_keys.key_blocks.get('眨眼')
  if blink:
   for f in range(1005,1133):
    S.frame_set(f);lashes.location.z=-.00466*blink.value;lashes.keyframe_insert(data_path='location',frame=f)
 # For a carrier the eyes check the cups first and lead a gentle turn to the person being served.
 look=person.data.shape_keys.key_blocks.get('视线跟随')
 if look:
  for f,v in [(1005,.2),(1020,.412),(1024,-.46),(1057,-.61),(1061,-.06),(1076,.1),(1082,.76),(1115,.66),(1122,-.144),(1141,-.22)]:
   look.value=v;look.keyframe_insert(data_path='value',frame=f)
 for f in range(1006,1133,2):
  x=(f-1008)/24
  c=.5-.5*cos(min(1,max(0,(x-.719)/.991))*pi)
  w=.5-.5*cos(min(1,max(0,(x-3.89)/.57))*pi)
  put(person,f,rot=(.237-.189*c+.102*w+.024*sin(x*4.1),.022*sin(x*2.813),.078-.197*c+.034*cos(x*2.22)+.15*w))
def teahouse():
 if D.collections.get('39｜近景修整'):return
 stone_courses();rubbed_posts()
 owner=D.objects['63 · 榭下奉茶']
 person=lapels(owner);complexion(person)
 # Light scattered from the side of the open pavilion. Emphasise the soft shaded cheek.
 light('榭下 · 雨天窗光',(151.74,271.05,1.903),(152.743,271.977,1.47),2.96,.487,(.937,.955,1))
 light('榭下 · 檐外散射',(154.01,272.25,2.5),(152.74,271.97,1.5),6.41,1.19,(.984,.899,.804))
if 'terrace' in args or 'edition' in args:teahouse()
def hot_baskets():
 if D.materials.get('饭甑 · 檐风 0'):return
 # The warm core ascends faster than the cool edges. Condensation at the rim is broken by the side draught.
 # Density is evaluated inside each old closed volume, so rain occludes it and the stall can be seen through.
 for j in range(2):
  steam=D.objects['蒸气 · '+str(j)];t=Shader('饭甑 · 檐风 '+str(j),'b9b5ad')
  t.nt.links.remove(t.out.inputs[0].links[0])
  vol=t.add('VolumeScatter');vol.inputs['Color'].default_value=(.96,.936,.914,1);vol.inputs['Anisotropy'].default_value=.29
  glow=t.add('Emission');glow.inputs[0].default_value=(.87,.837,.776,1)
  def op(k,a,b):return t.op(k,a,b)
  def add(a,b):return op('ADD',a,b)
  def sub(a,b):return op('SUBTRACT',a,b)
  def mul(a,b):return op('MULTIPLY',a,b)
  def sine(a):return t.op('SINE',a)
  x,y,z=t.split(t.tex('Generated'))
  x=sub(x,.694);y=sub(y,.507);z=mul(z,1.68 if j==0 else 1.146)
  # Differential advection bends the filament toward the open end of the shop.
  age=t.value('frame*0.041666667+'+str(j*.621))
  height=add(.009,z)
  rise=mul(age,.467+.056*j)
  pulse=sub(mul(z,10.5),mul(age,3.817))
  p=t.combine(mul(x,1.03),y,sub(mul(z,.809),rise))
  n=t.noise(p,4.59,3.8,.651,.347)
  side=t.noise(t.vec('ADD',p,(1.1,.386,1.63)),4.83,3.66,.628,.314)
  shear=mul(height,add(.39,mul(.179,sine(pulse))))
  swirl=mul(sub(n,.5),add(.208,mul(height,1.57)))
  u=add(add(x,shear),swirl)
  v=add(add(y,mul(z,.19)),mul(sub(side,.5),add(.173,mul(z,.961))))
  q=t.combine(add(mul(x,1.23),mul(side,.136)),add(y,mul(n,.184)),sub(mul(z,1.12),mul(rise,1.27)))
  eddy=t.noise(q,9.37,3.66,.613,.433)
  white=t.remap(add(add(mul(n,.49),mul(side,.153)),mul(eddy,.357)),.351,.711,0,1,True)
  width=add(add(.249 if j==0 else .316,mul(z,.14)),mul(sine(pulse),.042))
  rad=op('DIVIDE',add(mul(u,u),mul(v,v)),mul(width,width))
  body=t.remap(rad,.007,.961,1,0,True)
  # Sheet-like escape at the rim, spilling out in several short, irregular curls.
  dist=add(mul(x,x),mul(y,y))
  veil=t.remap(dist,.011,.099 if j==0 else .158,.93,0,True)
  halo=mul(mul(veil,t.remap(z,.034,.191,1,0,True)),mul(eddy,.579))
  aux=mul(add(halo,mul(body,white)),t.remap(z,.006,.078,0,1,True))
  bounds=t.remap(t.op('MAXIMUM',t.op('ABSOLUTE',add(x,.194)),t.op('ABSOLUTE',add(y,.007))),.419,.498,1,0,True)
  power=mul(mul(aux,bounds),mul(t.remap(z,.033,.73 if j==0 else .627,1,0,True),3.45 if j==0 else 4.35))
  t.connect(vol.inputs['Density'],power);t.connect(glow.inputs[1],mul(power,.137))
  mix=t.add('AddShader');t.connect(mix.inputs[0],vol.outputs[0]);t.connect(mix.inputs[1],glow.outputs[0]);t.connect(t.out.inputs[1],mix.outputs[0])
  steam.data.materials[0]=t.m
 # Wet the bamboo at the lapped joints, not the whole basket.
 ob=D.objects['摊头 · 早食']
 for i,mat in enumerate(list(ob.data.materials)):
  if not mat.name.startswith(('篾条','棕绳','青篾')):continue
  cp=mat.copy();ob.data.materials[i]=cp;cp.name='蒸笼 · '+mat.name
  t=Shader('',tree=cp.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  inp=t.bs.inputs[0];raw=inp.links[0].from_socket if inp.links else inp.default_value[:]
  pos=t.pos();q=t.noise(pos,11,5,.64,.11)
  f=t.noise(t.vec('MULTIPLY',pos,(.23,.29,3.21)),173,4,.62,.31)
  old=t.remap(q,.411,.742,.09,.627,True)
  c=t.mix(old,raw,'482a10')
  t.set('Base Color',t.mix(1.,c,t.remap(f,.185,.721,.666,1.116),'MULTIPLY'))
  t.set('Roughness',t.remap(q,.2,.768,.748,.412))
  t.bump(f,.244,.00056)
 # Ease faceting on the folds of the near vendor's sleeves.
 for it in D.objects['03 · 蒸饼摊主'].children:
  if it.name.startswith(('交领','通袖','衣裾')):
   soft=it.modifiers.new('近处布匹','SUBSURF');soft.render_levels=1
 note('VAPOUR',2)
def glance():
 # The buyer weighs the loose pear, looks up as the parcel rises and acknowledges the seller.
 def smooth(x):
  x=max(0.,min(1.,x));return x*x*(3.-2.*x)
 for name in ('问价','果摊主人'):
  face=D.objects['面 · '+name]
  actor=face.parent
  for it in actor.children:
   if it.name.startswith(('交领','通袖','衣裾')) and not it.modifiers.get('近处布匹'):
    soft=it.modifiers.new('近处布匹','SUBSURF');soft.render_levels=1
  for f in range(-3,143):
   t=f/24
   def go(a,b):return smooth((f-a)/(b-a))
   if name=='问价':
    follow=go(18,39)-go(66,88)
    nod=go(89,96)-go(99,109)
    glance=go(51,63)-go(75,96)
    heading=(-.053+.397*follow+.136*nod+.017*cos(t*2.57),-.014-.026*sin(2.43*t),-.106+.204*follow-.051*glance+.038*sin(3.6*t))
   else:
    focus=go(11,41)-go(59,82)
    nod=go(84,93)-go(95,103)
    heading=(.066+.544*focus+.058*nod+.017*cos(t*2.28),-.026*cos(t*2.43),-.113+.177*focus+.036*sin(t*2.13))
   put(face,f,rot=heading)
  gaze=face.data.shape_keys.key_blocks.get('视线跟随')
  if gaze:
   for f,x in ([(14,-.39),(23,.67),(51,.61),(62,-.17),(71,.29),(81,-.66),(97,-.578),(119,-.32)] if name=='问价' else [(18,-.29),(22,.51),(42,.68),(51,.52),(65,.12),(68,-.5),(85,-.53),(98,-.36),(119,-.26)]):
    gaze.value=x;gaze.keyframe_insert(data_path='value',frame=f)
 note('PEAR',2)
if any(k in args for k in ('stove','fruit','edition')):hot_baskets()
if 'fruit' in args or 'edition' in args:glance()
