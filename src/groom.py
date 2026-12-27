"""Wet, pulled-back hair. Working on the existing head topology preserves
the eyelid, expressions, view direction, mouth, pins and headdresses. Drive
new fibres as head children. Fine hairs are seated by ray-casting on skin."""
def groom_heads():
 from mathutils.bvhtree import BVHTree
 from mathutils.kdtree import KDTree
 from collections import defaultdict
 target={'蒸饼摊主':(3,0),'果摊主人':(5,1),'问价':(6,0),'榭下奉茶':(63,0),
         '扫花径':(100,2),'捧卷过廊':(58,2),'青衫伞客':(118,2)}
 strands=[]
 def qshader(name,c1,c2,tint,rough):
  sh=Shader(name,c1,rough)
  randomnode=sh.add('NewGeometry').outputs['Random Per Island']
  sh.set('Base Color',sh.mix(sh.remap(randomnode,.087,.917),c1,c2))
  sh.set('Specular IOR Level',.279)
  sh.set('Sheen Weight',tint)
  sh.set('Sheen Roughness',.437)
  sh.set('Roughness',sh.remap(randomnode,.013,.871,rough-.057,rough+.098))
  return sh.m
 for j,pair in enumerate([('191311','3b302a'),('201a18','46332b'),('171411','493a32'),('252224','615043'),('483d34','84756b')]):
  strands.append(qshader('发丝 · 束 '+str(j),*pair,.054,.401))
 def points(data):
  a=np.empty(len(data)*3,'f');data.foreach_get('co',a)
  return a.reshape(-1,3).astype(float)
 def radial(tree,a,z):
  d=V((sin(a),-cos(a),0))
  p=tree.ray_cast(V((.0,.014,z))+d*.27,-d,.273)[0]
  return p,d
 def smooth(u):
  v=max(.0,min(1.,u));return v*v*(3.-2.*v)
 def fit(head,index,style):
  group(head.users_collection[0].name)
  rng=random.Random(70031+index*215);r=rng.uniform;choice=rng.choice
  me=head.data
  assert me.users==1 and me.shape_keys
  p=points(me.shape_keys.key_blocks[0].data)
  q=p.copy();hairset=[];faces=[];hair=[];eyes=[]
  tag=np.zeros(len(p),np.int32)
  for face in me.polygons:
   f=face.vertices[:];m=me.materials[face.material_index].name
   if '鬓发' in m:hair.append(f);tag[list(f)]=2
   elif '面色' in m or '皮肤浅纹' in m or '唇色' in m:faces.append(f);tag[list(f)]=1
   elif '瞳' in m:eyes.extend(f);tag[list(f)]=4
  skin=np.flatnonzero(tag==1);lid=np.unique(eyes)
  if len(skin)<1000 or not len(eyes):raise RuntimeError((head.name,len(skin),len(eyes)))
  eye0=np.mean(p[lid[p[lid,0]>.0]],axis=0)
  merges=KDTree(len(skin))
  for i in skin:merges.insert(p[i],int(i))
  merges.balance()
  # The scalp is a duplicate of head faces before it was expanded to
  # form the hair mass. Recover true scalp contacts from the source points.
  fitmap={}
  for i in np.flatnonzero(tag==2):
   v,k,d=merges.find((p[i]-[0,.002,.0025])/[1.079,1.066,1.069])
   if d<.000053:fitmap[i]=k
  cap=[];countedge=defaultdict(int)
  for f in hair:
   if all(j in fitmap for j in f):
    cap.append(f)
    for j,k in zip(f,f[1:]+f[:1]):countedge[tuple(sorted((j,k)))]+=1
  # Walk edge-connected strokes without touching head or skull topology.
  edges=np.empty(2*len(me.edges),'i');me.edges.foreach_get('vertices',edges)
  a=edges.reshape(-1,2);x=np.r_[a[:,0],a[:,1]];y=np.r_[a[:,1],a[:,0]]
  label=np.arange(len(tag))
  for _ in range(70):
   old=label.copy();np.minimum.at(label,x,label[y]);label=label[label]
   if (label==old).all():break
  comps=defaultdict(list)
  for j in np.flatnonzero(tag==2):comps[label[j]].append(j)
  counts=defaultdict(int)
  for ids in comps.values():
   v=p[ids];n=len(v)
   if n>110:continue
   low=v.min(axis=0);high=v.max(axis=0)
   # Reduce the old swept tubes that looked like a single ink stroke,
   # retaining only a faint strand at the roots of the new brows.
   if n==66 and high[1]<-.037 and low[2]>.002 and high[2]<.034:
    q[ids,1]+=.00727;counts['brow']+=1
   elif style==1 and n==12 and high[1]<-.042 and high[2]<-.046:
    q[ids,1]+=.059; q[ids,2]=q[ids,2]*.38-.037
    counts['beard']+=1
   elif n==30 and low[2]<.0 and high[2]>.08:
    v=v.reshape(-1,6,3);mean=v.mean(axis=1,keepdims=True)
    v=mean+.447*(v-mean)
    v[0,:,2]+=.012;v[0,:,0]*=.955;v[1,:,0]*=.97
    q[ids]=v.reshape(-1,3);counts['tuft']+=1
   elif n==68 and high[2]>.08:
    v=v.reshape(17,4,3);mean=v.mean(axis=1,keepdims=True)
    q[ids]=(mean+.584*(v-mean)).reshape(-1,3)
    counts['tress']+=1
  # Roll the thick lip into the skull. A fractional increase in height
  # is smoother than a dark hard edge at a forehead, nape or temple.
  boundary={j for e,n in countedge.items() if n==1 for j in e}
  assert len(boundary)>10 and counts['brow']==2,(head.name,len(cap),len(boundary),counts)
  rim=KDTree(len(boundary))
  for j in boundary:rim.insert(V(p[j]),int(j))
  rim.balance()
  feather=np.ones(len(p),'f')
  for i,k in fitmap.items():
   v,_,dist=rim.find(V(p[i]))
   t=smooth(dist/.0214)
   d=(p[i]-p[k])
   q[i]=p[k]+d*(.104+.893*t)
   feather[i]=min(1,.066+1.171*smooth(dist/.0133))
  for seq in [me.vertices]+[k.data for k in me.shape_keys.key_blocks]:
   xyz=points(seq)+(q-p)
   seq.foreach_set('co',np.asarray(xyz,'f').ravel())
  me.update()
  attr=me.attributes.new('发根','FLOAT','POINT');attr.data.foreach_set('value',feather)
  # Use a lighter, broken root band only on the scalp. The long ropes and
  # headdress retain their original shaders. Hairline values are actor-specific.
  m=qshader('发根 · '+str(index),'191511','302824',.069,.456)
  t=Shader('',tree=m.node_tree);t.bs=next(z for z in t.nt.nodes if z.type=='BSDF_PRINCIPLED')
  at=t.add('Attribute');at.attribute_name='发根'
  pos=t.tex()
  uh=t.noise(t.vec('MULTIPLY',pos,(1.98,1.57,.227)),243.,3.511,.624,.196)
  broad=t.noise(pos,29.,4.67,.611,.872)
  soft=t.noise(pos,318.,2.51,.674,.135)
  a0=t.op('ADD',at.outputs['Fac'],t.op('MULTIPLY',t.op('SUBTRACT',soft,.5),.447))
  fade=t.remap(a0,-.061,.811,.087,1,True)
  dr=t.mix(t.remap(uh,.201,.817),'13100e','453831' if style!=1 else '544940')
  dr=t.mix(1.,dr,t.remap(broad,.262,.797,.68,1.23),'MULTIPLY')
  t.set('Base Color',t.mix(fade,'a7785d' if style!=1 else '916348',dr))
  t.set('Roughness',t.remap(uh,.219,.861,.337,.656))
  t.bump(uh,.344,.000276)
  me.materials.append(m)
  for f in me.polygons:
   if all(j in fitmap for j in f.vertices):f.material_index=len(me.materials)-1
  # New fibres originate from real surfaces. Short front hairs, bound long
  # tresses and slack filaments behind the ears have separate profiles.
  scalp=BVHTree.FromPolygons(q,cap)
  skin_tree=BVHTree.FromPolygons(q,faces)
  shell=BVHTree.FromPolygons(q,faces+cap)
  hairM=Mesh()
  def lay(line,radius,dye,fade0=.178):
   if len(line)<3 or max((a-b).length for a,b in zip(line,line[1:]))>.026:return
   hairM.tube(line,[radius*(fade0+(1-fade0)*sin(pi*i/(len(line)-1))**.651) for i in range(len(line))],dye,4,False)
  # Meridians on the crown fold into a small tied coil. The strands
  # wrap asymmetrically around the pin.
  for ids in comps.values():
   if len(ids)!=290:continue
   centre=p[ids].mean(0)
   if centre[2]<.089 or centre[1]<.012:continue
   for f in range(504):
    angle=tau*f/504.+r(-.006,.006)
    thick=r(.00012,.000317)
    path=[]
    wobble=r(-.042,.043);turn=r(1.24,1.913)
    for t0 in np.linspace(0,1,18):
     a=angle+t0*turn+wobble*sin(7*t0)
     el=-.811+t0*2.327
     lift=r(.00012,.00054)+.00116*sin(pi*t0)*(.532+.448*sin(11*angle+turn*t0))
     x=(.051+lift)*cos(a)*cos(el);y=(.057+lift)*sin(a)*cos(el)
     z=(.048+lift)*sin(el)
     path.append(V(centre)+V((x,y,z)))
    lay(path,thick,choice(strands[:4]))
  def faceat(x,z,dist):
   v=skin_tree.ray_cast((x,-.204,z),(0,1,0),.20)[0]
   return v+V((0,-dist,0)) if v else None
  # A wandering boundary is sampled over the entire circumference,
  # including the edges of the nape seen from behind the fruit buyer.
  roots=[]
  for a in np.linspace(-pi,pi,238,endpoint=False):
   top=.077;low=-.093
   if radial(scalp,a,top)[0] is None:continue
   for k in range(11):
    mid=.5*(top+low)
    if radial(scalp,a,mid)[0] is None:low=mid
    else:top=mid
   roots.append((a,top))
  for j in range(1174 if style<2 else 245):
   a,start=choice(roots)
   a+=r(-.017,.017)
   side=1 if a>.032 else -1
   if abs(a)>1.47 and abs(a)<1.9 and start<-.006:continue
   below=r(.0011,.0087)
   length=r(.012,.047) if j%8 else r(.027,.068)
   bend=r(.0011,.069)*side
   az=r(.041,.216)*side*(1.3 if start>.018 else .689)
   if abs(a)>2.133:az=-az
   height=r(.00063,.00162) if j%11 else r(.00213,.00422)
   line=[];wav=r(.001,.0031);frequency=r(5,9.12);phase=r(0,tau)
   for u in np.linspace(0,1,11):
    z=start-below+length*u+(wav*u)*sin(frequency*u+phase)
    pos,dir=radial(shell,a+u*az+bend*sin(pi*u)+.0132*cos(phase+11*u),z)
    if pos is None:break
    line.append(pos+dir*(.00025+height*sin(pi*u)))
   d=choice(strands[:4 if style==1 else 3])
   lay(line,r(.000092,.000229),d,.057)
  # Follow the forehead up round the crown. Clumps separate along the
  # sunward facet rather than terminating together on the profile.
  core=V((0,.018,.032))
  for i in range(574 if style<2 else 70):
   a,z0=choice(roots)
   z0+=r(.0,.0083)
   v0,d=radial(shell,a,z0)
   if not v0:continue
   vstart=(v0-core).normalized()
   end=V((r(-.317,.278),r(.079,.547),1.)).normalized()
   A=r(-.114,.137);a2=r(0,tau);rise=r(.00031,.00173) if i%41 else r(.0026,.0074)
   line=[]
   for u in np.linspace(0,1,21):
    ph=A*sin(pi*u)+.016*cos(a2+6*u)
    d=(Matrix.Rotation(ph,3,'Z')@vstart.lerp(end,u)).normalized()
    pos=shell.ray_cast(core+d*.26,-d,.271)[0]
    if pos is None:break
    line.append(pos+d*(.00034+rise*sin(pi*u)+.00028*sin(a2+16*u)))
   lay(line,r(.000116,.000273),choice(strands[:4]))
  # Retire earlier facial-hair passes for these heads only. Keeping both
  # sets of bristles would turn a slim eyebrow into a solid band in motion.
  for inst in list(head.children):
   if inst.name.startswith(('眉梢与鬓角','近景 · 发际与眉梢','鬓边散发')):
    kill(inst)
  for side in (-1,1):
   # Eyebrows root individually on the brow ridge, following the
   # cross-grain of growth, with a few silver hairs on the older seller.
   for j in range(196 if style!=1 else 343):
    f=rng.betavariate(1.24,1.34);taper=sin(pi*f)**.41
    sx=eye0[0]+.0412*(f-.427)
    h=r(-.0032,.00254)*taper
    sz=.01413+.00491*sin(f*pi)-.00307*f+h*(1.34 if style==1 else 1.)
    dx=r(.00191,.0059)*(.33+.91*f)
    dz=r(.00268,.00567)*(1-1.04*f)-.00136*f
    line=[];lift=r(.00064,.00131)
    for u in [0.,.346,.711,1.]:
     v=faceat(side*(sx+dx*u),sz+dz*u+.00073*sin(pi*u),.00029+lift*sin(pi*u))
     if v is not None:line.append(v)
    dye=choice(strands[:4] if style==1 else strands[1:4])
    if style==1 and j%27==0:dye=strands[4]
    lay(line,r(.000091,.000184)*(1.175 if style==1 else 1),dye,.115)
   # Break away from the cheek in a small arc, with sparse loose ends
   # below the ear. The occupied part is outside the actual face.
   for j in range(98):
    a=side*r(.842,1.405);v0,d=radial(shell,a,r(.011,.036))
    if v0 is None:continue
    length=r(.017,.056);sweep=r(.011,.114)
    if j%13==1:length*=1.29;sweep*=1.65
    line=[];h0=r(.0011,.0033)
    for u in np.linspace(0,1.,10):
     v,d=radial(skin_tree,a+side*(sweep*u+.017*sin(tau*u)),v0.z-length*u)
     if not v:break
     q0=v+d*(h0+.00167*sin(pi*u))
     line.append(v0.lerp(q0,smooth(4.32*u)))
    lay(line,r(.000059,.000166),choice(strands[:3]),.054)
   if style==1:
    for j in range(392):
     x=r(.0014,.024);f=x/.024
     z=-.0613-.0094*f+r(-.0043,.0034)
     v=faceat(side*x,z,.00021)
     if v is None:continue
     length=r(.0053,.0121)*(.715+.644*f)
     dx=r(.0034,.0083);phase=r(0,tau)
     line=[]
     for u in np.linspace(.0,1,6):
      x1=side*(x+dx*u+.000511*sin(phase+u*6.22))
      z1=z-length*u
      v1=faceat(x1,z1,.00092+.00172*u)
      if v1 is None:continue
      line.append(V((x1,min(v1.y,v.y-u*.0011),z1)))
     lay(line,r(.000078,.000215),choice(strands[:4] if j%13 else strands[2:]),.292)
    for j in range(492):
     x=side*r(.00036,.026);v=faceat(x,r(-.103,-.088),.00023)
     if v is None:continue
     length=r(.0131,.049)*(1-.496*(abs(x)/.023)**2)
     dx=r(-.0067,.0062);dy=r(.0,.0087);wave=r(-.0033,.003)
     line=[v+V((dx*u+wave*sin(6*u),dy*u*u-.00461*sin(u*2.77),-length*u)) for u in np.linspace(0.,1.,8)]
     lay(line,r(.000087,.000204),choice(strands[1:4] if j%8 else strands[3:]))
  model=hairM.finish('梳发 · '+head.name[4:],parent=head)
  model['植发']='头皮投影，边发、眉弓、散丝、鬓须独立'
  note('GROOM',head.name,'scalp',len(cap),'boundary',len(boundary),'detail',len(hairM.v),dict(counts))
  return {'name':head.name,'cap':len(cap),'boundary':len(boundary),'detail':len(hairM.v),'counts':dict(counts)}
 report=[]
 for name,values in target.items():
  ob=D.objects.get('面 · '+name)
  if ob and ob.name in S.objects and ob.data.shape_keys:report.append(fit(ob,*values))
 if 'skip' not in args:
  assert len(report)>=6,report
  (root/'records/groom.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
groom_heads()
