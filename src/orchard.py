"""Local produce at the paper parcel. Add red blush, light bruises, sun
spots, speckled calyces, tied leaves, straw nests and a few clinging droplets.
Use local coordinates and per-island randomness so the fruit moves with hands."""
def orchard():
 rng=random.Random(502944);r=rng.uniform;pick0=rng.choice
 ma=D.materials
 group('34｜百货与市棚')
 def fruit(m,pear):
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  base=t.bs.inputs['Base Color']
  color=base.links[0].from_socket if base.is_linked else base.default_value[:]
  seed=t.add('NewGeometry').outputs['Random Per Island'] if pear else t.add('ObjectInfo').outputs['Random']
  v=t.tex()
  p=t.vec('ADD',v,t.combine(seed,t.op('MULTIPLY',seed,12.268),0.))
  soft=t.noise(p,9.39,3,.622,.38)
  speck=t.noise(p,374.,3.2,.618,.181)
  pores=t.noise(p,692.,2.82,.643,.217)
  big=t.noise(p,28.11,4.8,.644,.477)
  blush=t.remap(t.op('ADD',soft,t.op('MULTIPLY',seed,.23)),.469,.946,.0,.596)
  russet=t.remap(t.op('ADD',big,t.op('MULTIPLY',seed,.149)),.613,.887,.0,.87)
  scar=t.remap(t.op('ADD',t.op('MULTIPLY',speck,.679),t.op('MULTIPLY',big,.321)),.674,.772,.0,.725)
  face=t.mix(blush,color,'ad6e35' if pear else 'bd742d')
  face=t.mix(t.op('MULTIPLY',russet,.742),face,'83502c' if pear else '692814')
  face=t.mix(t.op('MULTIPLY',t.remap(seed,.31,.911,.222,.817),scar),face,'52391f')
  face=t.mix(1.,face,t.remap(speck,.186,.782,.787,1.151),'MULTIPLY')
  t.set('Base Color',face);t.set('Roughness',t.remap(soft,.21,.789,.297 if pear else .318,.616))
  t.set('Specular IOR Level',.289 if pear else .263)
  t.set('Subsurface Weight',.114 if pear else .068)
  t.set('Subsurface Scale',.00132)
  inp=t.bs.inputs['Normal']
  t.bump(t.op('SUBTRACT',pores,scar),.346,.000315,inp.links[0].from_socket if inp.is_linked else None)
 for j in range(6):fruit(ma['香梨 · '+str(j)],True)
 red=ma['food_pomegranate_01']
 fruit(red,False)
 water=Shader('市果 · 雨珠','8d8351',.061)
 water.set('Transmission Weight',.913);water.set('IOR',1.336);water.set('Coat Weight',.217)
 water.set('Coat Roughness',.102)
 straw=ma['篾条'];wood=ma['雨痕老木'];twig=ma['楠木']
 mats=[]
 for i,(a,b) in enumerate([('273818','617034'),('34401a','837939'),('3b3720','7f5720'),('354320','596529'),('383a1d','886f36')]):
  t=Shader('果枝 · 叶 '+str(i),a,.464)
  p=t.tex();v=t.noise(p,87.,4.214,.588,.744)
  t.set('Base Color',t.mix(t.remap(v,.241,.731),a,b))
  t.set('Roughness',t.remap(v,.27,.742,.296,.604))
  t.bump(t.noise(p,304.,4,.649,.581),.216,.000316)
  mats.append(t.m)
 vein=ma['青篾']
 def leaf(m,a,az,el,length,width,bend,tilt,turn):
  x=V((cos(az)*cos(el),sin(az)*cos(el),sin(el)))
  y=V((-sin(az),cos(az),0))
  z=x.cross(y)
  p=V(a)
  line=[];rows=[];c=pick0(mats)
  phase=r(0,tau)
  for j in range(17):
   f=j/16.;path=p+x*(length*f)+z*(.011*sin(pi*f)-bend*f*f)+y*turn*f**2
   line.append(path)
   phi=tilt+.97*sin(f*2.76+phase)
   side=y*cos(phi)+z*sin(phi);up=x.cross(side)
   w=width*(.012+sin(f*pi)**.733)*(.91+.089*sin(21.*f+phase))
   rows.append([path+side*(u*w)+up*(abs(u)*.24*w+.00131*abs(u)*sin(15.31*f+phase)) for u in np.linspace(-1,1,7)])
  m.grid(rows,c,True)
  m.tube(line,np.linspace(.00073,.000116,len(line)),vein,4,False)
  for i in (4,6,8,10):
   for j in (0,6):
    a=rows[i][3]
    m.tube([a,rows[i+1][1 if not j else 5],rows[i+3][j]],(.000243,.000159,.000047),vein,4,False)
  for j in range(rng.randrange(3)):
   p0=pick0(rows[4:13])[rng.randrange(1,6)]
   m.ball(p0,r(.00057,.00122),water.m,7,4)
 market=Mesh()
 basket=D.objects['市集 · 筐内衬草与熟梨'];me=basket.data
 v=np.array([p.co[:] for p in me.vertices])
 # Find the 12 sections of each pear. Preserve the stem and lower contact.
 ids=[min(f.vertices) for f in me.polygons if len(f.vertices)==19 and me.materials[f.material_index].name.startswith('香梨 · ')]
 ids=sorted(ids)[::2]
 assert len(ids)==72,len(ids)
 for j,offset in enumerate(ids):
  raw=v[offset:offset+228].reshape(12,19,3);c=raw.mean(axis=1)
  dif=raw-c[:,None,:]
  t=np.arange(19)[None,:,None]*(tau/19);u=np.linspace(0,1,12)[:,None,None]
  phase=r(0,tau)
  var=.034*np.sin(t*3+phase+u*.677)+.026*np.sin(5*t-u+phase*2)+r(-.051,.032)*np.sin(pi*u*1.3)
  raw[:]=c[:,None,:]+dif*(1.+var)
  if j%36 in (21,28,31,34,35):
   tip=V(v[offset+230:offset+241].mean(axis=0))
   az=r(-pi,pi)
   leaf(market,tip,az,r(.015,.456),r(.043,.066),r(.011,.019),r(.013,.033),r(-.52,.65),r(-.012,.011))
  if j%36>=15:
   for k in range(rng.randrange(1,5)):
    a=rng.randrange(6,11);b=rng.randrange(19)
    rad=r(.00038,.00111)
    market.ball(raw[a,b],(rad,rad,rad*.86),water.m,7,4)
 me.vertices.foreach_set('co',np.asarray(v,'f').ravel());me.update()
 # Straw bedding underneath the pomegranates. Close up the void below
 # the pile so every piece has a solid bearing surface on the screen side.
 scans=sorted([ob for ob in S.objects if ob.name.startswith('food_pomegranate_01') and abs(ob.location.x-39.348)<.389],key=lambda o:o.name)
 assert len(scans)==14,len(scans)
 bottom=[]
 for j,ob in enumerate(scans):
  ob.rotation_euler.x+=r(-.341,.337);ob.rotation_euler.y+=r(-.511,.536)
  ob.scale.x*=r(.941,1.065);ob.scale.z*=r(.938,1.044)
  m=ob.data.copy();ob.data=m
  p=np.array([v.co[:] for v in m.vertices])
  centre=.5*(p.min(axis=0)+p.max(axis=0))
  angle=np.arctan2(p[:,1]-centre[1],p[:,0]-centre[0])
  q=centre+(p-centre)*(1+.029*np.sin(3*angle+r(.0,tau))+.022*np.sin(6*angle+r(.0,tau)))[:,None]
  m.vertices.foreach_set('co',np.asarray(q,'f').ravel());m.update()
 C.view_layer.update()
 for ob in scans:
  lower=min((ob.matrix_world@v.co).z for v in ob.data.vertices)
  if lower<.766:ob.location.z+=.766-lower
  elif lower>.85:ob.location.z-=r(.003,.013)
  bottom.append(lower)
 x=39.348;y=-247.922
 market.lathe((x,y,.698),[(.19,.0),(.229,.062),(.238,.087),(.179,.12),(.108,.154),(.07,.179),(.013,.182)],straw,39)
 for j in range(279):
  a=r(0,tau);b=r(.144,.229);v=r(-.712,.616)
  c=pick0([straw,vein,straw,ma['棕绳']])
  path=[];rise=.772+(.241-b)*.497+r(.0,.024)
  for t0 in np.linspace(-.5,.5,8):
   uu=a+t0*.293
   radius=b+.037*v*t0
   path.append((x+radius*cos(uu),y+radius*sin(uu),rise+.0131*sin(a+5*t0)+.0153*t0))
  market.tube(path,r(.00061,.001475),c,4,False)
 # The last cluster left on its twig and several fallen leaves in crevices.
 for j in range(6):
  a=.23+j*.565
  pivot=(x+.226*cos(a),y+.226*sin(a),.839)
  leaf(market,pivot,a+.429,r(-.616,.8),r(.056,.084),r(.009,.016),r(.008,.033),r(-.861,.38),r(-.016,.014))
 for i in range(19):
  x=r(39.09,40.93);y=r(-247.643,-247.586)
  direction=r(-.167,.014)
  if i%6:
   market.tube([(x+r(.0,.022),y+.0009*j,.683+abs(j)*.00053) for j in (-2,0,2)],.00053,pick0([straw,ma['棕绳']]),4,False)
  else:
   leaf(market,(x,y,.685),r(2.69,3.41),.002,.054,.012,.0019,.23,.003)
 market.finish('果肆 · 稻草与果枝',uv=True)
 note('FRUIT BASKET',len(ids),len(scans),'floor',min(bottom),'top',max(bottom),len(market.f))
orchard()
