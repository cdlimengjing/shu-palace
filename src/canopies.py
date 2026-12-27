"""Transfer the C++ crown growth to the permanent planting sites. City-scale
groves retain every surveyed stem as editable points with per-tree rotations
and growth scales in the project file. Never realize the city into one mesh."""
import collections,hashlib
def crowns():
 R.seed(3167751)
 group('52a｜林木 · 叶型母株')
 mats=D.materials
 def lit_leaf(i,face,back):
  s=Shader('樟朴 · 叶色 %02d'%i,face,.517)
  g=s.add('NewGeometry');island=g.outputs['Random Per Island']
  r=s.add('ObjectInfo').outputs['Random']
  c=s.mix(g.outputs['Backfacing'],face,back)
  c=s.mix(s.remap(r,.293,.998,.0,.183),c,'89903e')
  light=s.op('MULTIPLY',s.remap(island,0,1,.758,1.163),s.remap(r,.0,1,.673,1.263))
  c=s.mix(1,c,light,'MULTIPLY')
  s.set('Base Color',c);s.set('Specular IOR Level',s.remap(island,0,1,.128,.323))
  s.set('Roughness',s.remap(island,0.,1.,.374,.637))
  s.set('Sheen Weight',s.remap(g.outputs['Backfacing'],0,1,.01,.092))
  trans=s.add('BsdfTranslucent');s.connect(trans.inputs[0],s.mix(1.,c,(1.176,1.069,.731,1),'MULTIPLY'))
  mix=s.add('MixShader');mix.inputs[0].default_value=.28
  s.connect(mix.inputs[1],s.bs.outputs[0]);s.connect(mix.inputs[2],trans.outputs[0])
  s.connect(s.out.inputs[0],mix.outputs[0])
  return s.m
 leaves=[lit_leaf(i,x,y) for i,(x,y) in enumerate([
 ('202f1b','354027'),('263921','415831'),('314523','4e5a33'),('3f5127','5b6539'),('49602d','6a7643'),('526b2f','727e49'),('657839','87914c'),('798643','939959'),('87954a','a4ac65')])]
 def bark(name,col1,col2):
  s=Shader('树衣 · '+name,col1,.71)
  p=s.tex();q=s.vec('MULTIPLY',p,(2.46,2.14,.777))
  n=s.noise(p,1.96,4.7,.591,.92)
  relief=s.noise(q,15.7,4.36,.675,.365);h=s.noise(q,69.6,3.9,.673,.407)
  face=s.img('chinese_hackberry_bark',s.vec('MULTIPLY',p,(.625,.68,.722)),'diff','BOX')
  colour=s.mix(s.remap(n,.283,.69),col1,col2)
  if face:colour=s.mix(.446,colour,face)
  moss=s.op('MULTIPLY',s.remap(s.split(p)[2],0.,1.643,1,.013,True),s.remap(n,.371,.616,.09,.91))
  colour=s.mix(moss,colour,'3f4c29')
  s.set('Base Color',s.mix(1,colour,s.remap(relief,.358,.668,.462,1.45),'MULTIPLY'))
  s.set('Specular IOR Level',.191)
  r=s.bump(relief,.55,.0134);s.bump(h,.304,.00217,r)
  return s.m
 wood=[bark('朴','564836','776d58'),bark('枝','524739','8c806a'),mats['青枝细梗']]
 classes=[[],[],[],[]];counts=[]
 file=root/'assets/canopy.bin'
 with file.open('rb') as f:
  magic,n=np.fromfile(f,'<i4',2);assert magic==0x53483032 and n==40
  for i in range(n):
   idx,tier,kind,nv,nf,nl,nt=[int(v) for v in np.fromfile(f,'<i4',7)]
   assert idx==i
   v=np.fromfile(f,'<f4',nv*4).reshape((-1,4));l=np.fromfile(f,'<i4',nf*5).reshape((-1,5))
   assert v.shape==(nv,4) and np.isfinite(v).all() and l[:,:4].min()>=0 and l[:,:4].max()<nv
   assert l[:,4].max()<len(wood+leaves)
   verts=v[:,:3].copy()
   # Within an equivalent age class, crowns splay above clear trunks.
   # A fork leaning over open space gets a taller leader on its shaded side.
   z=verts[:,2];bias=np.clip(z/4.75,0.,1.)
   verts[:,0]*=1.0+.097*bias
   verts[:,1]*=1.0+.084*bias
   verts[:,2]*=1.04
   me=D.meshes.new('樟朴 · %d级%02d'%(tier,i))
   sizes=3+(l[:,2]!=l[:,3]).astype('i')
   loops=l[:,:4][np.arange(4)[None,:]<sizes[:,None]].copy()
   me.vertices.add(nv);me.vertices.foreach_set('co',verts.ravel())
   me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
   me.polygons.add(nf);me.polygons.foreach_set('loop_start',(np.cumsum(sizes)-sizes).astype('i'))
   for m in wood+leaves:me.materials.append(m)
   me.polygons.foreach_set('material_index',l[:,4].copy())
   me.polygons.foreach_set('use_smooth',np.ones(nf,dtype='?'));me.update(calc_edges=True)
   classes[tier].append(me);counts.append([me.name,nv,nf,nl,nt])
   proto=obj('冠层 · 样本 '+str(i),me,(0.,0.,-83.-i))
   proto.hide_render=True;proto.hide_set(True);proto.display_type='WIRE'
   proto['发枝数']=nt;proto['叶或梢簇']=nl
   if tier==0:
    proto.shape_key_add(name='自然舒展')
    phase=U(0,tau)
    for k in range(2):
     sh=proto.shape_key_add(name='叶幕 · 顺风'+str(k));sh.slider_min=-1
     ps=verts.copy();x,y,z=verts.T
     strength=v[:,3]*([.056,.027][k])*np.clip((z-.06)*.4,0.,1.)
     ps[:,0]-=strength*(.76+.38*np.sin(1.723*y+.63*z+phase+k*.78))
     ps[:,1]+=strength*(.48+.63*np.sin(1.32*x+phase+.249*z))
     ps[:,2]+=strength*.334*np.cos(x+.916*y+z*.491+phase)
     sh.data.foreach_set('co',ps.ravel())
     a=U(.037,.061)*(1.+k*1.41)
     drive(sh,'value','0.68*sin(frame*%.7f+%.6f)+0.311*sin(frame*%.7f+%.6f)'%(a,phase+k*1.783,a*.47,phase))
  assert not f.read(1)
 # Restore uneven silhouettes at three distances. Avoid replacing the scanned tree
 # and keep the small terminal twigs on the nearest riverbank.
 keys=['庭中樟','落木黄','杂林 · 樟朴','杂林 · 将黄','杂林 · 幼树','庭阴 · ','庭植 · 香樟','庭植 · 近樟']
 swaps=collections.Counter()
 old=json.loads((root/'work/all-stems.json').read_bytes())
 garden=[(129.7,250.77),(138.73,249.68),(177.75,251),(190.6,258.5),(144.77,299.56),(184.,300.)]
 hero_names=['庭中樟.%03d'%i for i in (23,24,25,26,28,27)]
 for name,g,x,y,z,sx,sy,sz,dna in old:
  if not name.startswith(tuple(keys)):continue
  ob=D.objects[name]
  if name.startswith('庭阴') and not dna.startswith(('庭中樟','落木黄')):continue
  if g in ('41','44') and name.startswith('庭植 · 近樟'):continue
  if g in ('41','44','46a'):tier=1
  elif name in hero_names or (y< -198 and name.startswith('庭中樟') and len(ob.data.polygons)>200000):tier=0
  elif 109<x<199 and 237<y<316 or abs(x)<73 and -256<y< -191:tier=1 if U(0,1)<.803 else 2
  elif abs(x)<480 and -437<y<668:tier=2
  else:tier=3
  m=classes[tier][hero_names.index(name)] if name in hero_names else pick(classes[tier])
  # Preserve the older profile on some yellowing trees so warm foliage follows local patches.
  if ('将黄' in name or '落木黄' in name) and U(0,1)<.397:continue
  ob.data=m;swaps[tier]+=1
  ob['树相']=m.name
  if g in ('41','44','46a'):
   ob.scale=(sx*.914,sy*.908,sz*1.047)
  if x>110 and 220<y<353 and tier==1:
   f=U(.841,1.024);ob.scale=(sx*f,sy*f,sz*U(.923,1.116))
  if tier>=2 and g not in ('41','44','46a'):
   s=U(.953,1.219)
   ob.scale=(sx*s,sy*s,sz*U(.948,1.202))
   if g.startswith('50'):
    bar=ob.get('水距',99)
    if bar<3.04:ob.scale.z*=.957
 note('STANDS',swaps)
 # Unobtrusively darken the occluded side of the air layer. Retain all
 # three-dimensional steam, moving low vapour, cloud light and aerial haze.
 air=D.materials['成都平原 · 空气'].node_tree
 for n in air.nodes:
  if n.type=='VOLUME_ABSORPTION':n.inputs['Density'].default_value=.000273
  if n.type=='EMISSION':n.inputs[1].default_value=.000273
 grounds=json.loads((root/'work/wood-locations.json').read_bytes())
 groups=collections.defaultdict(list)
 for region,x,y,z,r,sx,sy,sz,idx in grounds['stems']:
  # A separate branch of the modifier per prototype avoids instantiating every
  # tree in Python. Mesh vertices remain individually editable in edit mode.
  block=0 if region<=1 and abs(x)<245 and y>=-176 else 1 if region<=2 and y> -176 else 2 if region<=2 else 3 if region==3 else 4
  groups[block,idx].append((x,y,z,r,sx,sy,sz))
 down={}
 for (block,idx),p in sorted(groups.items()):
  lab=['苑林','夹河','南坊','里巷','郊野'][block]
  group('52'+chr(98+block)+'｜连林 · '+lab)
  me=D.meshes.new('株位 · '+lab+'%02d'%idx);a=np.array(p,'f')
  me.vertices.add(len(a));me.vertices.foreach_set('co',a[:,:3].copy().ravel())
  me.update()
  attr=me.attributes.new('生长尺度','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',a[:,4:7].copy().ravel())
  rot=np.c_[np.sin(a[:,0])*.062,np.cos(a[:,1])*.055,a[:,3]]
  attr=me.attributes.new('朝向','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',rot.astype('f').ravel())
  ob=obj('连林 · '+lab+'%02d'%idx,me);ob['数量']=len(a);ob['区域']=block
  protoid=28+idx if block>=3 else 14+(idx+(block*4))%14
  ob['树种号']=protoid
  proto=D.objects['冠层 · 样本 '+str(protoid)]
  if protoid not in down:
   nt=D.node_groups.new('营林 · '+str(protoid),'GeometryNodeTree')
   nt.interface.new_socket(name='生长点',in_out='INPUT',socket_type='NodeSocketGeometry')
   nt.interface.new_socket(name='树木',in_out='OUTPUT',socket_type='NodeSocketGeometry')
   I=nt.nodes.new('NodeGroupInput');O=nt.nodes.new('NodeGroupOutput');I.location=(-655,225);O.location=(325,225)
   inst=nt.nodes.new('GeometryNodeInstanceOnPoints');inst.location=(54,225)
   src=nt.nodes.new('GeometryNodeObjectInfo');src.location=(-417,77)
   src.transform_space='ORIGINAL';src.inputs['Object'].default_value=proto
   src.inputs['As Instance'].default_value=False
   nt.links.new(I.outputs[0],inst.inputs['Points'])
   nt.links.new(src.outputs['Geometry'],inst.inputs['Instance'])
   for k,n in zip(['Rotation','Scale'],['朝向','生长尺度']):
    at=nt.nodes.new('GeometryNodeInputNamedAttribute');at.data_type='FLOAT_VECTOR'
    at.inputs['Name'].default_value=n;at.location=(-220,-180 if n=='朝向' else -376)
    nt.links.new(at.outputs['Attribute'],inst.inputs[k])
   nt.links.new(inst.outputs[0],O.inputs[0]);down[protoid]=nt
  ob.modifiers.new('依坡就势 · '+lab,'NODES').node_group=down[protoid]
 C.view_layer.update()
 report=dict(trees=grounds['count'],added=sum(map(len,groups.values())),variants=counts,replaced=dict(swaps),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),sites=hashlib.sha256((root/'work/wood-locations.json').read_bytes()).hexdigest())
 assert report['added']==len(grounds['stems'])
 note('WOODLAND',report['trees'],report['added'],len(down))
 if 'edition' in args and 'skip' not in args:
  (root/'records/canopy.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
crowns()
