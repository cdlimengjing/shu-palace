"""Re-cut the two guardians mentioned south of the water in the gazetteer.
The pattern, neckbands and stone colours are an interpretive design. The
recorded plinths, route and two sculpted memorial columns stay in position.
"""
def guardian_stonework():
 group('61｜金水桥南 · 石作')
 from mathutils.bvhtree import BVHTree
 rng=random.Random(908711);ud=rng.uniform;pick0=rng.choice;ma=D.materials
 study=[]
 def stone(key,base,ridge):
  m=ma[base].copy();m.name='石作 · '+key
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def old(key):
   v=t.bs.inputs[key]
   return v.links[0].from_socket if v.is_linked else v.default_value[:]
  base=old('Base Color')
  add=lambda a,b:t.op('ADD',a,b);mul=lambda a,b:t.op('MULTIPLY',a,b)
  p=t.pos();x,y,z=t.split(p);geo=t.add('NewGeometry');nx,ny,nz=t.split(geo.outputs['True Normal'])
  a=t.noise(t.vec('MULTIPLY',p,(2.1,1.82,.24)),5.92,4.21,.642,.38)
  b0=t.noise(p,3.01,5.536,.681,.642)
  close=t.noise(p,92.66,3.12,.703,.49)
  salt=t.noise(t.vec('MULTIPLY',p,(1.1,.77,2.81)),26.03,4.41,.677,.91)
  top=t.remap(nz,.0,.91,.02,.918,True)
  if ridge:
   occ=t.add('Attribute');occ.attribute_name='阴刻';cut=occ.outputs['Fac']
  else:cut=0.
  run=t.remap(add(mul(a,.718),mul(salt,.282)),.368,.663,.0,.87,True)
  base=t.mix(1,base,t.remap(b0,.242,.74,.527,1.119,True),'MULTIPLY')
  cold=t.mix(t.remap(close,.36,.631),'2d2d21','70714a')
  fade=t.remap(add(z,mul(.61,b0)),.478,1.02,.792,.0,True)
  pits=t.remap(add(mul(salt,.47),mul(close,.53)),.312,.418,.957,.0,True)
  base=t.mix(mul(.473,run),base,'3a382e')
  base=t.mix(mul(.587,pits),base,'312c1e')
  base=t.mix(add(mul(fade,.682),mul(.494,cut)),base,cold)
  base=t.mix(1.,base,t.remap(cut,.0,.891,1.0,.266),'MULTIPLY')
  t.set('Base Color',base);t.set('Specular IOR Level',.189)
  t.set('Roughness',t.remap(salt,.25,.712,.417,.761))
  t.set('Coat Weight',mul(top,add(.133,mul(.563,run))))
  t.set('Coat IOR',1.333);t.set('Coat Roughness',t.remap(close,.32,.692,.122,.263))
  t.bump(t.op('SUBTRACT',1,pits),.547,.0053,old('Normal'))
  return m
 body=stone('青灰石肌','狮身青石 · 风化',True)
 dark=stone('水沁','石刻 · 背阴',False)
 high=stone('高浮雕','青白石 · 凿',False)
 mid=stone('石纹','狮身青石 · 风化',False)
 def fuse(m,name):
  # Convert all overlapping clay strokes to a single skin in the local frame.
  o=m.finish(name);b.context.view_layer.update()
  for ob in list(C.selected_objects):ob.select_set(False)
  b.context.view_layer.objects.active=o;o.select_set(True)
  assert list(C.selected_objects)==[o] and o.name.startswith('桥南 · 青石狮 ')
  o.data.remesh_voxel_size=.01238
  o.data.remesh_voxel_adaptivity=0.
  o.data.use_remesh_preserve_volume=True
  with b.context.temp_override(active_object=o,object=o,selected_objects=[o],selected_editable_objects=[o]):
   ok=b.ops.object.voxel_remesh()
  if 'FINISHED' not in ok:raise RuntimeError(ok)
  o.select_set(False)
  me=o.data
  verts=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',verts);p=verts.reshape(-1,3).astype(float)
  e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);i=np.r_[e[:,0],e[:,1]];j=np.r_[e[:,1],e[:,0]]
  # Delete offcuts below the carver's tolerance. There must be a single mesh.
  lab=np.arange(len(p))
  for _ in range(256):
   copy=lab.copy()
   np.minimum.at(lab,i,lab[j])
   lab=lab[lab]
   if (lab==copy).all():break
  keep=lab==np.bincount(lab).argmax()
  assert keep.mean()>.93,keep.mean()
  den=np.maximum(1,np.bincount(i,minlength=len(p)))
  def average(a):return np.stack([np.bincount(i,c[j],minlength=len(p))/den for c in a.T],axis=1)
  for strength in (.63,.61,.536,.33):p+=(average(p)-p)*strength
  # Shape the cheeks, with an unequal set to the two lions and asymmetric cutting.
  x,y,z=p.T
  side=.057 if name.endswith('东') else -.043
  turn=side*np.clip((z-2.481)/.613,0,1);dd=y+.34
  xx=x*np.cos(turn)-dd*np.sin(turn);yy=x*np.sin(turn)+dd*np.cos(turn)
  p[:,0]=xx;p[:,1]=yy-.34
  p[:,2]+=.0063*np.sin(4.7*x-1.077*z)*np.cos(4.7*y+side*35)
  def update():
   me.vertices.foreach_set('co',np.asarray(p,'f').ravel());me.update()
   n=np.empty_like(verts);me.vertices.foreach_get('normal',n)
   return n.reshape(-1,3).astype(float)
  normal=update()
  # A broader measure over neighbouring rings separates runnels from tool marks.
  h=p.copy()
  for _ in range(19):h=average(h)
  cut=np.clip(((h-p)*normal).sum(axis=1)/.0134,0,1)
  q=np.sin(19*x-4*z)*np.sin(23*y+side*61)*.00191+.001023*np.sin(41*x+22*z+34*y)
  q+=.00127*np.cos(65.6*z-18.1*x)*np.sin(124*y+88*x)
  # Small lost flakes on the exposed side, never a symmetric set.
  for _ in range(62):
   a=p[rng.randrange(len(p))];k=ud(.014,.057);u=((p-a)**2).sum(axis=1)/(k*k)
   q-=np.maximum(0,1-u)**1.573*min(k*.32,ud(.003,.016))
  # Re-cut recessed marks where the stonecutter's claw chisel has left
  # a dark line. The eyes and nostril openings are carved out of this stone.
  # Work in the same skewed coordinates as the head above.
  x1=p[:,0]*np.cos(turn)+(p[:,1]+.34)*np.sin(turn)
  y1=-p[:,0]*np.sin(turn)+(p[:,1]+.34)*np.cos(turn)-.34
  x2=np.abs(x1)
  def ring(field,c,r):return np.exp(-((field-c)/r)**2)
  eye=np.hypot((x2-.205)*.949,z-3.256)
  front=np.clip((-y1-1.054)*26,0,1)
  g0=ring(eye,.0,.037)*front
  g1=ring(eye,.058,.0147)*front
  g2=ring(eye,.102,.017)*np.clip((-y1-.976)*23,0,1)
  nx=(x2-.111);nz=z-3.108
  nost=np.hypot(nx+.637*nz,nz*1.346)
  g3=ring(nost,.012,.028)*np.clip((-y1-1.13)*19,0,1)
  ridge=ring(z-.037*x2,3.159,.009)*np.clip((-y1-1.124)*18,0,1)*np.clip((.21-x2)/.059,0,1)
  mouth=ring(z,2.923-.038*np.cos(x2*13.3),.01492)*np.clip((-y1-1.01)*13.7,0,1)*np.clip((.352-x2)*18,0,1)
  q-=.0287*g0+.01321*g1+.00971*g2+.0316*g3+.009*ridge+.012*mouth
  cut=np.maximum(cut,np.clip(1.51*g0+.783*g1+.574*g2+g3+.39*ridge+.769*mouth,0,1))
  # Curls project radially out of the original clay locks. Sharpen just
  # one incised line inside each curl without pasting dark geometry onto it.
  for p0 in range(56):
   a=tau*(p0%16)/16+.112*(p0//16);bb=-.371+(p0//16)*.367
   if sin(a)<-.713 and bb<.59:continue
   xx=x1-.668*cos(a)*cos(bb);yy=y1+.384-.615*sin(a)*cos(bb);zz=z-3.043-.757*sin(bb)
   mask=(zz**2+xx**2+yy**2<.21**2)&(cos(a)*xx+sin(a)*yy>.049)
   aa=xx[mask]*-sin(a)+yy[mask]*cos(a);dd=zz[mask]
   u=np.hypot(aa,dd)
   ph=9.78*(u/.114)-np.arctan2(dd,aa)
   mark=np.clip(1-u**4/.127**4,0,1)*np.exp(-((np.cos(ph*.5)*4.271)**2))
   q[mask]-=mark*.0159
   cut[mask]=np.maximum(cut[mask],mark*.976)
  chisel=ring(z,2.469+.105*(y1+.203)/.649,.016)*np.clip((-y1-.117)*4.3,0,1)
  q-=chisel*.017;cut=np.maximum(cut,chisel*.691)
  p+=normal*q[:,None];update()
  me.materials.clear();me.materials.append(body)
  me.polygons.foreach_set('material_index',np.zeros(len(me.polygons),np.int32))
  me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),np.bool_))
  attr=me.attributes.new('阴刻','FLOAT','POINT');attr.data.foreach_set('value',np.asarray(cut,'f'))
  if not keep.all():
   bm=bmesh.new();bm.from_mesh(me)
   bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS')
   bm.to_mesh(me);bm.free();me.update()
  mn=p[keep].min(0);mx=p[keep].max(0)
  assert mn[1]>-1.37 and mx[1]<1.45 and mx[2]<3.89,(mn,mx)
  study.append(dict(label=name,vertices=len(me.vertices),faces=len(me.polygons),low=mn.tolist(),high=mx.tolist(),debris=int((~keep).sum()),sample_mm=12.38))
  return o
 def emblem(m,c,n,x,z,size,loops):
  for row in range(loops):
   for j,a in enumerate(arange(8)):
    t=a+row*pi/8.;T=x*cos(t)+z*sin(t);V1=z*cos(t)-x*sin(t)
    base=c+n*size*(.12+.077*row)
    for side in (-1,1):
     m.tube([base+size*(T*(.25+u*.702)*(1-.32*row)+V1*side*.176*sin(pi*u)+n*.103*sin(u*pi)) for u in np.linspace(0,1,8)],[size*(.024+.063*sin(pi*u)) for u in np.linspace(0,1,8)],high,6)
  m.ball(c+n*size*.234,(size*.197,)*3,high,12,7)
 def volute(m,c,u,v,n,span,phase,mat,clock=1):
  grid=np.linspace(.0,1,33)
  line=[c+n*(.013+.013*t)+(u*cos(t*9.3+phase)+v*(clock*sin(t*9.3+phase)))*span*(.973-.837*t) for t in grid]
  m.tube(line,[span*(.151-.084*t) for t in grid],mat,8)
 for index,sg in enumerate((-1,1)):
  k='东' if sg>0 else '西';tail='.001' if index else ''
  source=D.objects['石狮 · 桥南'+tail];old=source.data;centre=V((12.471*sg,-248.73,0))
  low=Mesh();m=Mesh()
  # Identify complete built-in strokes. Reuse the historical modelling study
  # for the base dimensions but unite the volume above the seat.
  v=[v.co.copy()-centre for v in old.vertices]
  root_ids=list(range(len(v)))
  def rep(a):
   while a!=root_ids[a]:
    root_ids[a]=root_ids[root_ids[a]];a=root_ids[a]
   return a
  for edge in old.edges:
   f,g=edge.vertices;root_ids[rep(f)]=rep(g)
  groups={}
  for i,co in enumerate(v):groups.setdefault(rep(i),[]).append(i)
  tags={}
  for ref,ids in groups.items():
   zmax=max(v[j].z for j in ids)
   on=zmax>1.399
   dest=m if on else low
   for j in ids:
    tags[j]=(dest,len(dest.v))
    dest.v.append(tuple(v[j] if on else v[j]+centre))
  for p in old.polygons:
   mm=old.materials[p.material_index];dest=tags[p.vertices[0]][0]
   dest.poly(tuple(tags[j][1] for j in p.vertices),body if dest==m else mm,p.use_smooth)
  # Brow ridge, supporting cheek planes and grooves around the mouth.
  for h in (-1,1):
   m.ball((h*.319,-.68,2.95),(.321,.367,.267),body,19,12)
   m.tube([(h*x,y,z) for x,y,z in [(.025,-1.069,3.36),(.165,-1.145,3.413),(.257,-1.111,3.432),(.412,-.989,3.416),(.497,-.771,3.392)]],(.032,.053,.057,.044,.022),body,10)
   m.tube([(h*x,y,z) for x,y,z in [(.043,-1.144,3.139),(.16,-1.186,3.057),(.248,-1.166,2.986),(.388,-1.059,2.951),(.473,-.913,3.029)]],(.041,.049,.053,.041,.016),body,11)
   for i in range(3):
    x=.213+.071*i;z=3.009+.024*i;y=-1.176+.018*i
    m.ball((h*x,y,z),(.022,.024,.026),body,10,7)
   # Muscle and tufted elbow, above the extended forefoot.
   m.tube([(h*.472,-.441,2.39),(h*.562,-.49,2.185),(h*.521,-.634,1.878),(h*.449,-.731,1.543)],(.183,.127,.096,.081),body,12)
   for j in range(3):
    m.tube([(h*(.512+.042*j),-.34+.044*j,2.333),(h*(.662+.024*j),-.221+.056*j,2.194),(h*(.689+.013*j),-.154+.033*j,2.039),(h*.593,-.102+j*.028,1.891)],(.069,.084,.077,.034),body,9)
   for j in range(3):
    row=[]
    for u in np.linspace(0,1,12):
     x=.415+.124*(j-1);row.append((h*x,-.954-.181*u,1.529+.023*cos(u*3)-.084*u*u))
    m.tube(row,np.linspace(.041,.009,12),body,9)
   # Mane over the shoulders with incised spirals following the curve of the back.
   for level in range(5):
    az=.161+level*.496;u0=.551*cos(az);v0=.16+.427*sin(az)
    for row in (0,1):
     cc=V((h*(u0+.026*(1-row)),v0-.113*row,2.796-.246*row-.063*cos(az)))
     m.ball(cc,(.182,.189,.186),body,12,9)
     volute(m,cc+V((h*cos(az)*.13,sin(az)*.139,0)),V((-h*sin(az),cos(az),0)),V((0,0,1)),V((h*cos(az),sin(az),0)),.147,level*.74,body,h)
  # A low continuous neckband, small bell and carved hanging ribbons.
  for d in (-.073,-.033,.039,.073):
   line=[]
   for a in np.linspace(0,tau,81):
    line.append((.668*cos(a),-.203+.649*sin(a),2.508+d+.106*sin(a)))
   m.tube(line,.035 if abs(d)>.05 else .047,body,10,False)
  m.ball((0,-.823,2.327),(.151,.074,.144),body,16,11)
  for a in arange(9):
   m.tube([(r*cos(a),-.899+.043*r,2.333+r*sin(a)) for r in (.03,.088,.146)],(.024,.039,.019),body,8)
  m.lathe((0,-.858,2.009),[(.111,0),(.136,.018),(.109,.043),(.087,.122),(.069,.148),(.046,.171),(.041,.246)],body,23)
  m.ball((0,-.86,1.994),.043,body,10)
  for h in (-1,1):
   for j in (0,1):
    m.tube([(h*(.064+.049*j+.138*sin(t*pi*.781)),-.812+.192*t*t+.04*j,2.301-.573*t-.078*j) for t in np.linspace(0,1,13)],np.linspace(.057,.031,13),body,9)
  # A small carved ball in the front recess of one base; the pair need
  # not be exact mirror copies. It does not project into the route.
  if sg==1:
   center=V((.08,-.963,1.572))
   m.ball(center,.229,body,27,16)
   for i in range(6):
    a=i*pi/6
    m.tube([center+.226*V((cos(a)*cos(t),sin(a)*cos(t),sin(t))) for t in np.linspace(0,tau,39)],.0168,body,6,False)
   m.tube([center+.231*V((cos(t),sin(t),0)) for t in np.linspace(0,tau,39)],.0188,body,7,False)
  # Brow arc ends in a coiled ridge, unlike a modern smooth drilled sphere.
  for h in (-1,1):
   for j in range(3):
    xx=h*(.376+.05*j);yy=-1.068+.067*j;zz=3.147-.009*j
    m.tube([(xx+h*.104*t,yy+t*.142,zz+.094*t+.021*sin(t*6.2)) for t in np.linspace(0,1,12)],np.linspace(.038,.015,12),body,7)
  skin=fuse(m,'桥南 · 青石狮 '+k);skin.location=centre
  skin['依据']='石狮二。体姿、毛旋与项饰系造型推演。'
  obj0=low.finish('狮座 · 工样',uv=True)
  source.data=obj0.data;kill(obj0)
  if old.users==0:D.meshes.remove(old)
  # Low floral boss and running foliage on each outward-facing plinth.
  relief=Mesh();X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
  for axis,face,off in ((X,-Y,1.088),(X,Y,1.088),(Y,X,.819),(Y,-X,.819)):
   c=centre+face*off+Z*.734
   if axis==X:
    emblem(relief,c,face,axis,Z,.167,2)
    for h in (-1,1):
     wave=[c+axis*h*(.133+.649*u)+Z*(.095*sin(2.13*pi*u))+.014*face for u in np.linspace(0,1,28)]
     relief.tube(wave,.021,mid,7)
     volute(relief,c+axis*h*.423+Z*.063,axis,Z,face,.113,-pi/3,high,h)
   for h in (-1,1):
    for i in range(-3,4):
     xy=c+axis*i*(.245 if axis==X else .284)+Z*(h*.228)
     xy+=face*.033
     for j in (-1,1):
      row=[xy+face*(.038*sin(u*pi))+axis*(.091*j*sin(.93*pi*u))+Z*(h*(.096-.199*u)) for u in np.linspace(.0,1,9)]
      relief.tube(row,[.008+.021*sin(pi*t) for t in np.linspace(.0,1,9)],mid,6)
  post=D.objects['石表 · 桥南'+tail];base=V((sg*13.664,-252.91,0))
  for j,mm in enumerate(list(post.data.materials)):
   if mm.name=='青白石 · 凿':post.data.materials[j]=high
   elif mm.name=='狮身青石 · 风化':post.data.materials[j]=mid
  for face in (-Y,Y):
   for h in (-1,1):
    c=base+X*.557*h+face*.124+Z*5.199
    volute(relief,c,X,Z,face,.179,.407,mid,-h)
    volute(relief,c+X*.273*h,X,Z,face,.129,.137,mid,h)
  for axis,face in ((X,Y),(X,-Y),(Y,X),(Y,-X)):
   c=base+face*.681+Z*.583
   for h in (-1,1):
    volute(relief,c+axis*h*.43,axis,Z,face,.119,.335,mid,h)
   emblem(relief,c,face,axis,Z,.144,1)
  for z,r in ((1.093,.492),(1.233,.464),(5.491,.419),(5.726,.419),(5.925,.533)):
   relief.lathe(base,[(r-.021,z-.036),(r+.009,z-.015),(r+.014,z+.005),(r-.016,z+.021)],mid,10,cap=False)
  relief.finish('桥南 · 须弥座卷草与仰覆莲 '+k,uv=True)
 if 'skip' not in args:(root/'records/guardians.json').write_text(json.dumps(study,ensure_ascii=False,indent=1),encoding='utf8')
 note('STONE GUARDIANS',study)
guardian_stonework()
