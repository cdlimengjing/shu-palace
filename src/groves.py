"""Plant the eroded banks of the two gardens and leave the surveyed paths exposed.
Run after grove_survey.py, grove_plan.py, and the willow C++ binary. Each willow
has a bending field in its own coordinates, with planted roots permanently fixed."""
import ast,hashlib,collections,struct
def bank_woods():
 R.seed(310226)
 group('50a｜柳岸 · 覆水与风梢')
 M=D.materials
 plan=json.loads((root/'work/new-trees.json').read_bytes())
 sites=plan['trees'];stats=plan['summary']
 assert not D.objects.get('垂柳 · 临水')
 for item in plan['relocations']:
  o=D.objects[item['name']]
  assert hypot(o.location.x-item['original'][0],o.location.y-item['original'][1])<.003
  o.location=item['target']
 note('REPLANTED',len(plan['relocations']))
 # Matte silver leaf undersides. A branch gets a family resemblance, then
 # break it with per-leaf and per-tree colour, small differences of wax.
 def leaf(i,front,back):
  t=Shader('柳色 · '+str(i),front,.451)
  g=t.add('NewGeometry');island=g.outputs['Random Per Island']
  per=t.add('ObjectInfo').outputs['Random']
  color=t.mix(g.outputs['Backfacing'],front,back)
  color=t.mix(1,color,t.remap(island,0,1,.60,1.38),'MULTIPLY')
  color=t.mix(1,color,t.remap(per,.016,.966,.813,1.23),'MULTIPLY')
  t.set('Base Color',color);t.set('Specular IOR Level',.251)
  t.set('Roughness',t.remap(island,.056,.951,.364,.603))
  t.set('Sheen Weight',t.remap(g.outputs['Backfacing'],0,1,.012,.081))
  trans=t.add('BsdfTranslucent');t.connect(trans.inputs[0],t.mix(1,color,(1.32,1.104,.73,1),'MULTIPLY'))
  blend=t.add('MixShader');blend.inputs[0].default_value=.323
  t.connect(blend.inputs[1],t.bs.outputs[0]);t.connect(blend.inputs[2],trans.outputs[0])
  t.connect(t.out.inputs[0],blend.outputs[0])
  return t.m
 leaves=[leaf(i,a,c) for i,(a,c) in enumerate([
 ('283b20','475637'),('394924','536141'),('455623','667246'),('59672e','738051'),('606f31','7b834f'),('6e7834','88905a'),('81914a','95a161'),('9c8846','a8985a')])]
 def skin():
  t=Shader('柳皮 · 顺裂','514537',.796)
  p=t.tex()
  u=t.vec('MULTIPLY',p,(2.13,2.71,.354))
  grain=t.noise(u,11.21,4.4,.649,.297)
  v=t.noise(p,3.7,4.13,.693,.416)
  mark=t.noise(p,174,3.1,.71,.512)
  fret=t.remap(grain,.369,.641,.211,1.362)
  basal=t.remap(t.split(p)[2],.08,1.91,1.,.04,True)
  algae=t.op('MULTIPLY',basal,t.remap(v,.462,.713,.32,.896))
  col=t.mix(t.remap(v,.24,.716),'483729','746452')
  col=t.mix(algae,col,'394025')
  t.set('Base Color',t.mix(1.,col,fret,'MULTIPLY'))
  t.set('Specular IOR Level',.198);t.set('Roughness',t.remap(v,.226,.75,.626,.952))
  n=t.bump(grain,.817,.0173)
  t.bump(mark,.361,.00245,n)
  return t.m
 bark=skin()
 materials=[bark,M['香樟树皮'],M['青枝细梗']]+leaves
 def keyed(o,v,weights,phi,amp):
  me=o.data
  o.shape_key_add(name='静垂')
  p=v[:,:3].copy();x,y,z=p.T
  for j in (0,1):
   strength=weights*(1. if j==0 else .424)*amp
   t=phi+1.81*j
   shape=o.shape_key_add(name='西北风 · '+str(j))
   shape.slider_min=-1
   q=p.copy()
   a=1.35*x+.751*y+.171*z+t
   # phase varies along the bank, at a higher rate on the thinner shoots.
   q[:,0]-=strength*(.836+.168*np.sin(a))
   q[:,1]+=strength*(.363+.683*np.cos(a*.812+x))
   q[:,2]+=strength*.166*np.sin(x+y+z*.53)
   shape.data.foreach_set('co',q.ravel())
   rate=(.0398 if j==0 else .0921)*U(.857,1.284)
   drive(shape,'value','0.67*sin(frame*%.7f+%.6f)+0.32*sin(frame*%.7f+%.6f)'%(rate,t,rate*.471,phi))
 def place(site,me,name):
  x,y,z=(site[k] for k in ('x','y','z'))
  ax,ay=site['tilt']
  o=obj(name,me,(x,y,z),(ax,ay,site['rot']),site['scale'])
  o['种植编号']=site['id'];o['水距']=site['bank']
  site['object']=o.name;site['mesh']=me.name
  return o
 def read(f,code,n):return np.fromfile(f,code,n)
 bfile=root/'assets/willow.bin'
 detail={};simple=[];rows=[]
 heroes=[a for a in sites if a['hero']]
 assert all(k['kind']=='willow' for k in heroes)
 with bfile.open('rb') as fp:
  magic,num=read(fp,'<i4',2)
  assert magic==0x57453131 and len(heroes)==11 and num==19
  for j in range(num):
   k,n,N,numleaf,cane=[int(v) for v in read(fp,'<i4',5)]
   v=read(fp,'<f4',n*4).reshape(n,4)
   p=read(fp,'<i4',N*5).reshape(N,5)
   assert k==j and np.isfinite(v).all()
   assert 0<=p[:,:4].min() and p[:,:4].max()<n and p[:,4].max()<len(materials)
   # Compact quad/triangle loop buffer. Mesh normals are computed after import.
   me=D.meshes.new('垂柳 · 枝序 %02d'%k)
   points=np.ascontiguousarray(v[:,:3])
   if k<11:
    # Branches adjacent to the two covered galleries turn away from the tiles.
    # East and west wall faces start at x=193.51 and x=116.49 respectively.
    h=heroes[k]
    a,b0=h['tilt'];c=h['rot'];x=h['x']
    axis=np.asarray(Euler((a,b0,c)).to_matrix()[0])*np.asarray(h['scale'])
    world=points@axis+x
    sign=1 if x>186 else (-1 if x<121 else 0)
    if sign:
     wall=192.93 if sign>0 else 117.21
     s=sign*(world-wall)
     delta=np.logaddexp(0.,s*1.55)/1.55
     points-=np.outer(sign*delta,axis/np.dot(axis,axis))
    # Keep overhanging sprays above the towpath until they reach open water.
    q0=points@(np.asarray(Euler((a,b0,c)).to_matrix())*np.asarray(h['scale'])).T
    q0+=np.array([x,h['y'],h['z']],float)
    xx,yy,zz=q0.T
    bank=np.minimum.reduce([xx-123.2,186.8-xx,yy-254.2,295.8-yy]) if h['site']=='东池' else -yy-203.1
    inland=.5-.5*np.tanh((bank-.08)*3.41)
    # Fold the lower twigs up, preserving the root and all structural branches.
    mask=np.clip((v[:,3]-.19)/.141,0,1)
    points[:,2]+=inland*mask*np.logaddexp(0.,(2.61-zz)*4.)/(4*h['scale'][2])
   counts=3+(p[:,2]!=p[:,3]).astype('i')
   loopidx=p[:,:4][np.arange(4)[None,:]<counts[:,None]].copy()
   me.vertices.add(n);me.vertices.foreach_set('co',points.ravel())
   me.loops.add(len(loopidx));me.loops.foreach_set('vertex_index',loopidx)
   me.polygons.add(N);me.polygons.foreach_set('loop_start',(np.cumsum(counts)-counts).astype('i'))
   for mat in materials:me.materials.append(mat)
   me.polygons.foreach_set('material_index',p[:,4].copy());me.polygons.foreach_set('use_smooth',np.ones(N,dtype='?'))
   me.update(calc_edges=True)
   assert len(me.polygons)==N and len(me.vertices)==n
   if k<11:
    o=place(heroes[k],me,'垂柳 · 临水')
    keyed(o,points,v[:,3],U(-pi,pi),U(.103,.188))
    o['产地']='C++20 · willow.cpp';o['风梢']=cane;o['叶数']=numleaf
    detail[k]=me
   else:simple.append(me)
   rows.append([me.name,n,N,numleaf,cane])
  assert not fp.read(1)
 note('SALIX',len(detail),len(simple),sum(v[3] for v in rows[:11]),'leaves')
 # In the secondary stands even two instances from a species differ in their elevation,
 # incident light, crown aspect, age, angular drift and the neighbours beneath them.
 def variants(keys,a=0,b=1000000):
  return sorted([v for v in D.meshes if v.name.startswith(keys) and a<=len(v.polygons)<b and v.users],key=lambda x:x.name)
 forest=variants('庭中樟',500,45000)
 cypress=variants('侧柏 · ',500)
 red=variants('落木黄',500,45000)
 mid=variants(('庭中樟','落木黄'),45000,120000)
 bamboos=variants('修竹 · 风动')
 assert min(map(len,(forest,cypress,red,mid,bamboos)))>0
 group('50b｜疏林 · 樟柏与林缘')
 toplant=[]
 for data in sites:
  if data['hero']:continue
  r=data['kind'];x,y=data['x'],data['y']
  if r=='willow':me=pick(simple);label='垂柳 · 夹岸'
  elif r=='cypress':me=pick(cypress);label='杂林 · 柏'
  elif r=='bamboo':me=pick(bamboos);label='杂林 · 竹'
  elif r=='amber':me=pick(red);label='杂林 · 将黄'
  elif r=='sapling':me=pick(forest+red);label='杂林 · 幼树'
  else:me=pick(forest);label='杂林 · 樟朴'
  if 96<x<206 and 214<y<349:
   if r in ('tree','amber') and U(0,1)<.532:me=pick(mid)
   if r in ('tree','amber','willow','sapling') and U(0,1)<.788:toplant.append(data)
  place(data,me,label)
 for hero in heroes:toplant.append(hero)
 note('SUCCESSION',len(sites),len(toplant))
 group('50c｜树下 · 腐叶与新生')
 # Leave a succession of wet silt, exposed woody roots, split branches and rotted
 # leaves. These are actual folded surfaces, including the dry leaves in the shade.
 soil=M['缝中潮土'];stem=M['青枝细梗'];tw=M['香樟树皮']
 dry=[M['庭屑 '+str(j)] for j in range(6)]+[M['叶脉 · 9'],M['叶脉 · 11']]
 green=[M['叶脉 · '+str(j)] for j in (1,2,4,5,6,10)]
 herbs=variants(('草汀 · ','苑草 · 荫生'));shrub=variants(('scan.shrub_02','scan.shrub_01'))
 fern=variants('scan.fern');reed=variants('蒲苇')
 assert min(map(len,(herbs,shrub,fern,reed)))>0
 # Ground follows the precise metric region map, including footings of known paths.
 raster=np.load(root/'work/wood-base.npz')
 occ=np.maximum.reduce([raster['s'],raster['p'],raster['w']]);grade=raster['g']
 def height(x,y,off=.0):
  px,py=round(4*(x+475)),round(4*(y+432))
  if occ[py,px]:return None
  if off and np.any(occ[py-off:py+off+1,px-off:px+off+1]):return None
  return .001*int(grade[py,px])
 def arb(nm):
  tp=ast.parse((root/'src/greenery.py').read_text(encoding='utf8'))
  tp.body=[it for it in tp.body if isinstance(it,ast.FunctionDef) and it.name==nm]
  exec(compile(tp,nm,'exec'),globals())
 arb('curveleaf')
 def hummock(j):
  m=Mesh();p=U(-3,3)
  def mound(u,a):
   rr=u*(1+.19*sin(a*3+p)+.21*sin(a*5)+.062*cos(a*7))
   z=.146*exp(-u*4.1)-.084*(u/1.47)**3
   return V((rr*cos(a),rr*sin(a),z+.013*sin(a*8+p)*sin(u*3.1)))
  m.grid([[mound(u,a) for a in arange(28)] for u in (1.51,1.26,.977,.61,.53,.34,.11,.024)],soil,True,True)
  for i in range(R.randint(4,9)):
   a=i*2.39+p;length=U(.766,1.836);sharp=U(-.332,.282)
   w=U(.032,.094);pts=[];radius=[]
   for i0 in range(11):
    d=i0/10.;u=.081+d*length;t=a+.049*sin(9.32*d+p)+sharp*d
    h=mound(u,t);h.z+=.27*exp(-12*d)+.033*cos(d*9+a)
    pts.append(h);radius.append(w*(1-.93*d))
   m.tube(pts,radius,tw,7,False)
   at=pick([3,4,5]);p0=pts[at]
   m.tube([p0,p0.lerp(pts[7],.51)+V((.22*cos(a+.71),.22*sin(a+.71),.02)),pts[8]+V((.11,.21,-.03)),pts[10]+V((-.11,.17,-.19))],[w*.481,w*.28,w*.11,.00075],tw,6,False)
  for i in range(R.randint(43,74)):
   a=U(0,tau);u=U(.36,1.82)
   pt=mound(u,a);pt.z=max(.001,pt.z)+U(-.00071,.00377)
   yaw=U(-pi,pi);l=U(.033,.144);col=pick(dry)
   curveleaf(m,pt,l,l*U(.127,.376),yaw,U(-.026,.067),col,U(-.25,.22),4,U(.063,.328),U(.176,.503),U(-.22,.22))
   if i%4==2:m.rod(pt,pt+V((.016*cos(yaw),.016*sin(yaw),-.003)),.00076,tw,3)
   if i%9==0:
    d=V((cos(yaw),sin(yaw),0));v=V((-d[1],d[0],0))
    q=pt+d*.134+v*.014;q.z=.006
    m.tube([pt,q,q+.059*d-.026*v],[.0039,.0027,.00123],tw,5)
    m.rod(q,q+.11*d+.014*v,.0025,tw,4,.0009)
   if i%7==3:
    for j0 in range(7):
     curveleaf(m,pt,U(.111,.211),U(.004,.015),U(0,tau),U(.215,1.217),pick(green),.261,5,.814,.621)
  return m.finish('树兜 · 裸根与菌土',uv=True)
 fringe=[hummock(j) for j in range(11)]
 counts=collections.Counter()
 def floorcover(me,label,x,y,z,rx,ry,rz):
  obj(label,me,(x,y,z),U(-pi,pi),(rx,ry,rz));counts[label]+=1
 for st in toplant:
  s=st['s'];x=st['x'];y=st['y'];z=st['z']
  if x<0 and y<0:continue
  if s>.58 or st['hero']:
   scale=min(1.17,s)*U(.791,1.151)
   floorcover(pick(fringe).data,'树兜 · 小径边',x,y,z,scale,scale*U(.91,1.087),U(.817,1.193))
  a=U(0,tau)
  for j in range(R.randint(1,4) if s>.53 else 1):
   a+=U(1.18,2.752);d=U(.8,2.34)
   cx=x+d*cos(a);cy=y+d*sin(a);rr=U(.323,1.134)
   if R.random()<.392:
    hh=height(cx,cy,2)
    if hh!=None:floorcover(pick(shrub),'林间 · 灌丛',cx,cy,hh-.037,rr,rr*U(.88,1.22),rr*U(.753,1.268))
   for k in range(R.randint(4,9)):
    u=cx+R.gauss(.0,.41);v=cy+R.gauss(.0,.47);hh=height(u,v,1)
    if hh==None:continue
    if R.random()<.192:
     size=U(.342,1.029)
     floorcover(pick(fern),'阴地 · 蕨',u,v,hh-.023,size,size*U(.764,1.331),size*U(.64,1.153))
    else:
     size=U(.691,1.637);floorcover(pick(herbs),'阴地 · 野草',u,v,hh-.009,size*U(.762,1.263),size,size*U(.72,1.473))
 for ob in fringe:kill(ob)
 # Rushes along the stepped watercourses. Far framings use the same rooted stems.
 group('50d｜水隈 · 汀草')
 for x,y,dx,dy in [(112.,126.7,93,0),(196.98,169.18,0,37.8),(209.31,135.,0,63.),(-199.,138.42,67.,0.),(-203.2,147.,0,66.),(-187.28,263.,0,26.),(-184.,291.21,36.,0.)]:
  rr=U(.33,1.237)
  for j in range(int(hypot(dx,dy)/4)):
   f=U(.02,.98);u=x+f*dx;v=y+f*dy
   if min(abs(u-k) for k in [147,157.2,173,182,-153])<3.01:continue
   for k in range(R.randint(2,5)):
    px=u+U(-.46,.45);py=v+U(-.483,.461)
    if not any(a+.277<px<b1-.277 and c+.277<py<d-.277 for a,b1,c,d in json.loads((root/'records/survey.json').read_bytes())['basins'][1:]):continue
    s=U(.5,1.028)*rr;floorcover(pick(reed),'曲水 · 蒲',px,py,-.302,s*1.155,s*.949,s)
 note('GROVE',stats,dict(counts))
 row=dict(plan=stats,relocated=plan['relocations'],willow=rows,understory=dict(counts),
  growthSHA256=hashlib.sha256((root/'src/willow.cpp').read_bytes()).hexdigest(),
  willowSHA256=hashlib.sha256(bfile.read_bytes()).hexdigest(),
  planSHA256=hashlib.sha256((root/'work/new-trees.json').read_bytes()).hexdigest(),sites=sites)
 if 'edition' in args and 'skip' not in args:
  (root/'records/woods.json').write_text(json.dumps(row,ensure_ascii=False),encoding='utf8')
bank_woods()
