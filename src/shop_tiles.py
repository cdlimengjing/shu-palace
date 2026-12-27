"""South street. Plain curved cover and pan courses, old mortar, side walls,
weatherboards and repairs. Survey dimensions come from shop.facade. Apply
the same C++ settlement field to every point in the new and existing frames.
"""
def shop_roofs():
 import struct,subprocess,io,hashlib
 from tempfile import TemporaryDirectory
 group('62｜南市 · 瓦木与山墙')
 rng=random.Random(460743);r=rng.uniform;choose=rng.choice
 ma=D.materials;timber=ma['杉木横板'];lumber=ma['雨痕老木'];old=ma['楠木'];soot=ma['漆木 · 烟褐'];rope=ma['棕绳'];bamboo=ma['篾条']
 modules=[];receipt=[]
 def clay(name,tone,under,glaze=.12):
  t=Shader('市房 · '+name,tone,.67);pos=t.pos();g=t.add('NewGeometry')
  random0=g.outputs['Random Per Island']
  rise=t.split(g.outputs['True Normal'])[2]
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  damp=t.noise(t.vec('MULTIPLY',pos,(2.221,.711,1.677)),.869,4.72,.63,.337)
  scar=t.noise(t.vec('MULTIPLY',pos,(1.39,.87,2.81)),8.671,4.854,.659,.384)
  lime=t.noise(pos,76.13,4,.72,.574)
  pits=t.noise(pos,167.,3.71,.73,.249)
  cavity=t.remap(rise,.221,.872,.49,1.,True)
  gray=t.mix(t.remap(scar,.244,.787,.137,.77),tone,under)
  variation=mul(t.remap(random0,.0,.99,.79,1.214),t.remap(lime,.28,.78,.62,1.261))
  wet=t.remap(damp,.371,.685,.851,.077)
  flake=t.remap(add(mul(lime,.57),mul(scar,.43)),.563,.717,.0,.405,True)
  pigment=t.mix(1,gray,mul(variation,cavity),'MULTIPLY')
  lichen=t.mix(t.remap(lime,.37,.693),'36402b','707042')
  color=t.mix(mul(flake,wet),pigment,lichen)
  color=t.mix(mul(.586,t.remap(pits,.628,.79)),color,'463423')
  color=t.mix(1,color,t.remap(wet,.02,.837,1.13,.64),'MULTIPLY')
  t.set('Base Color',color);t.set('Roughness',t.remap(wet,.067,.792,.768,.411))
  t.set('Specular IOR Level',.23);t.set('Coat IOR',1.336)
  t.set('Coat Weight',mul(mul(cavity,wet),glaze));t.set('Coat Roughness',t.remap(scar,.281,.694,.13,.29))
  s=t.bump(scar,.48,.0044);t.bump(t.op('ADD',pits,lime),.49,.0022,s)
  return t.m
 clay0=[clay('柴窑小青瓦 '+str(i+1),a,b,.406) for i,(a,b) in enumerate([('343837','585950'),('444544','716f66'),('454848','535657'),('393c3a','505147'),('564e42','716052'),('505049','7e7769')])]
 lip=clay('瓦口 · 粗陶断面','685143','544639',.09)
 seam=clay('缝泥 · 苔黑','232421','443625',.17)
 putty=clay('脊灰','6a6358','807767',.22)
 def plaster(k,c):
  t=Shader('市房 · 夯土灰皮 '+str(k),c,.842);q=t.pos();u,v,z=t.split(q)
  add=lambda a,b:t.op('ADD',a,b);mul=lambda a,b:t.op('MULTIPLY',a,b)
  v0=t.noise(t.vec('MULTIPLY',q,(1.827,2.516,.246)),4.117,4.29,.651,.317)
  bare=t.noise(q,1.144,6.17,.721,.161)
  gran=t.noise(q,32.49,4.619,.661,.19)
  raw=t.noise(q,111.,3,.678,.523)
  gone=t.remap(add(mul(bare,.742),mul(gran,.258)),.551,.63,0,.813,True)
  dirt=t.mix(t.remap(gran,.2,.74),'453b2c','806447')
  wall=t.mix(gone,c,dirt)
  wall=t.mix(1.,wall,t.remap(gran,.277,.726,.714,1.214),'MULTIPLY')
  spray=t.remap(add(z,mul(v0,.797)),.284,1.458,.891,.017)
  wet=t.remap(v0,.42,.679,.031,.481)
  t.set('Base Color',t.mix(add(wet,spray),wall,'443525'))
  t.set('Specular IOR Level',.138)
  n=t.bump(t.op('SUBTRACT',1.,gone),.593,.032);t.bump(raw,.553,.0053,n)
  return t.m
 mud=[plaster(j,c) for j,c in enumerate(['94856d','ac9a83','a79476','96795a'])]
 # Build one dimensioned shell per tenancy. The old geometries for the
 # display, windows and structural frame are retained with their bevels.
 for house,(x,w,h,level) in enumerate([(25.8,7.45,3.31,2),(33.27,7.21,3.28,1),(40.117,6.32,3.04,2),(46.91,7.11,3.38,1),(54.16,7.26,3.23,2),(61.79,7.81,3.13,1),(69.58,7.48,3.61,1)]):
  oldbox=D.objects['沿河木铺 · '+str(house)];stock=oldbox.data
  assert stock.users==1 and oldbox.matrix_world==Matrix.Identity(4)
  seed=int.from_bytes(hashlib.sha256(stock.name.encode()).digest()[:4],'little')
  y=-250.51;ridge=y-3.42;z=h+(level-1)*2.5
  roof=Mesh();gable=Mesh();hardware=Mesh()
  bm=bmesh.new();bm.from_mesh(stock)
  # Erase only the former straight dark ribs, the large plane and ridge.
  remove={v for f in bm.faces if stock.materials[f.material_index].name.startswith('筒瓦') for v in f.verts}
  assert min(v.co.z for v in remove)>2.449 and len(remove)>4500
  bmesh.ops.delete(bm,geom=list(remove),context='VERTS');bm.to_mesh(stock);bm.free();stock.update()
  for i,m in enumerate(list(stock.materials)):
   if m.name=='灰墙':stock.materials[i]=mud[(3+house)%4]
  n=round(w/r(.172,.194));delta=w/n
  pitch=5.1;camber=r(.024,.057);curve0=r(1.6,2.85)
  light=choose([0,0,1,2,3])
  patches=[(r(-w*.47,w*.47),r(.1,.931),r(.35,1.397),r(.054,.21),choose([0,1,2,3,5])) for i in range(3+house%3)]
  count=0;chips=0;new=0
  def roofH(a,t):
   return z+1.631*max(0,1-t)**1.434-.199*t+.071*(a*2/w)**8*t+.014*cos(.81*a+house*4)*t-.024*sin(t*pi)-camber*exp(-((a+.25*w)/curve0)**2)
  def make_course(side,lower=False):
   nonlocal count,chips,new
   extent=1.036 if lower else pitch
   p1=y+.371 if lower else ridge
   pieces=6 if lower else rng.randint(26,31)
   def height(u,t):
    return (3.248-.382*t+.038*(2*u/w)**8-.022*sin(t*pi)-.011*cos(u)) if lower else roofH(u,t)
   # A shadow board closes the roof. Its front edge is above the exposed
   # rafter but behind both the pan and convex tile noses.
   rows=[]
   for i in range(17):
    t=i/16
    row=[]
    for j in range(18):
     u=w*(j/17-.5)
     row.append((x+u,p1+side*t*extent,height(u,t)+(.011 if not lower else .013)))
    rows.append(row)
   roof.grid(rows,seam,True,False,side<0)
   if not lower:
    gable.beam((x-w*.5+.086,p1+side*(extent-.065),height(-w*.39,.98)-.033),(x+w*.5-.064,p1+side*(extent-.065),height(w*.42,.98)-.023),.148,.169,choose((lumber,soot,old)))
   # Bottom surfaces are visible at the open ends. Orient every course
   # toward the sky, overlap its neighbour by 17 to 31 per cent.
   def tile(centre,span,k,up,wet,shade,tilt):
    nonlocal count,chips
    count+=1;damage=r(0,1)<(.126 if k==pieces-1 else .021)
    if damage:chips+=1
    width=span*r(.978,1.026);phase=r(0,tau)
    row=(k+r(-.047,.051)+(.03 if up else 0))/pieces
    length=(1.185+r(-.044,.109))/pieces
    if k==0:row=-.0038
    if k==pieces-1:length=(1.+r(.029,.086)/extent-row)
    outer=row+length
    sag=r(-.0038,.0037)
    list0=[]
    # Half sections at the bottom and at the upper overlapping part.
    div=6 if up else 4
    if side<0 and not lower:div-=1
    c0=rng.randrange(1,div)
    shift=r(.007,.034) if damage else 0.
    for v in [0.,.769,1.]:
     line=[]
     for m in range(div+1):
      a=2*m/div-1
      u=centre+a*width*(.481+.016*v)+tilt*(v-.4)+.0019*sin(a*7.3+phase)
      t=row+length*v-(shift/extent if m==c0 and v==1. else 0.)
      if up:rise=.042+.042*sqrt(max(0,1-a*a))
      else:rise=.018+.034*a*a
      dz=rise+.0165*v+sag+.0026*sin(phase+3.381*a+v)+wet
      line.append((x+u,p1+side*extent*t,height(u,t)+dz))
     list0.append(line)
    roof.grid(list0,shade,True,False,side<0)
    a=list0[-1]
    # The leading edge is thin in silhouette, duller than a rain-washed top.
    b=[(xx,yy-side*.004,zz-(.0139 if not damage else .0192)) for xx,yy,zz in a]
    roof.grid([a,b],lip if damage else shade,False,False,side<0)
    if k==pieces-1:
     a1=[(xx,yy-.121*side,zz+.0067) for xx,yy,zz in b]
     roof.grid([b,a1],seam,True,False,side<0)
   for j in range(n+1):
    us=-w*.5+delta*j;phase=r(0,tau)
    tone=choose([light,light,light,0,1,2,3]);set0=r(-.0045,.0045)
    for k in range(pieces):
     t=(k+.5)/pieces
     u=us+.0045*sin(t*9.766+phase)+set0
     paint=tone;repair=False
     for px,py,rx,ry,kind in patches:
      if ((us-px)/rx)**2+((t-py)/ry)**2<r(.71,1.218):paint=kind;repair=True
     if repair:new+=1
     swap=choose([0,1,2,3,4,5]) if r(0,1)<.097 else paint
     edge=clay0[swap]
     if j<n:tile(u+delta*.5,delta*.927,k,False,set0,clay0[choose([paint,0,3,paint])],r(-.003,.006))
     tile(u,delta*.577,k,True,set0,edge,r(-.006,.004))
   # Rain blackened timber margin in front of the first exposed purlin.
   if lower:
    gable.box(x,p1+side*extent-.058,2.858,w+.093,.083,.126,soot)
    for side0 in (-1,1):
     gable.beam((x+side0*(w*.5-.116),y,3.177),(x+side0*(w*.5-.118),p1+extent,2.841),.109,.13,lumber)
   else:
    for sg in (-1,1):
     u=sg*(w*.5-.043)
     for v in range(12):
      t0=v/12;t1=(v+1)/12
      a=(x+u,p1+t0*side*extent,height(u,t0)-.043)
      b=(x+u,p1+t1*side*extent,height(u,t1)-.043)
      gable.beam(a,b,.107,.161,choose((old,lumber,soot)))
  make_course(1);make_course(-1)
  if level==2:make_course(1,True)
  # Close both ends with mud and timber, never leave a bright triangular
  # hole in a gable. Unequal bays follow the local ridge deflection.
  for sg in (-1,1):
   xx=x+sg*(w/2-.127)
   for j in range(22):
    a=-2.723+j*6.205/22;b=a+6.205/22
    h1=roofH(xx-x,abs(a)/pitch);h2=roofH(xx-x,abs(b)/pitch)
    poly=[(xx+sg*.081,ridge+a,z-.133),(xx+sg*.081,ridge+b,z-.133),(xx+sg*.081,ridge+b,h2+.014),(xx+sg*.081,ridge+a,h1+.014)]
    gable.face(poly if sg>0 else poly[::-1],mud[(house+3)%4])
    gable.face([(xx-sg*.074,p1,p2) for u,p1,p2 in poly],old)
   gable.box(xx+sg*.091,y-3,z-.022,.113,6.343,.179,lumber)
   for j,yy in enumerate([-.0,-2.06,-1.031,1.036,2.089,3.36,-2.63]):
    height=max(.147,roofH(xx-x,abs(yy)/pitch)-z)
    gable.beam((xx+sg*.095,ridge+yy+.036,z-.041),(xx+sg*.094,ridge+yy,z+height-.03),.104 if j else .157,.116,lumber if j%2 else old)
   for sign in (-1,1):
    y1=sign*(2.677 if sign<0 else 3.006)
    gable.beam((xx+sg*.084,ridge+sign*.133,z+.132),(xx+sg*.086,ridge+y1*.71,z+.568),.081,.077,soot)
    for j in range(6):
     t=j/6*abs(y1)/pitch;t1=(j+1)/6*abs(y1)/pitch
     gable.beam((xx+sg*.087,ridge+sign*t*pitch,roofH(xx-x,t)-.075),(xx+sg*.087,ridge+sign*t1*pitch,roofH(xx-x,t1)-.075),.112,.163,old)
  # Stacked bedding, earthen ridge and saddling caps, with irregular laps.
  n1=round(w/.264)
  for j in range(n1):
   a=(j/n1-.5)*w;b=((j+1)/n1-.5)*w
   ht=roofH((a+b)*.5,0)
   gable.box(x+(a+b)*.5,ridge,ht+.031,b-a+.004,.252,.158,seam)
   gable.box(x+(a+b)*.5,ridge,ht+.107,b-a-.002,.233,.069,putty)
   rise=(1-min(1,j*.667,(n1-1-j)*.667))*.065
   rows=[]
   for u in (a-.013,b+.018):
    row=[]
    for stage in range(10):
     phi=(.035+.93*stage/9)*pi
     row.append((x+u,ridge+.15*cos(phi),roofH(u,0)+.116+.122*sin(phi)+rise+r(-.0025,.0025)+(.011 if u>b else 0.)))
    rows.append(row)
   roof.grid(rows,choose(clay0[:4]),True,False,False)
   if j in (0,n1-1):roof.face(rows[0 if j==0 else -1],putty)
  # Repair battens, a wooden grille, pins and iron stain at the upright.
  for sg in (-1,1):
   ax=x+sg*(w/2-.111)
   for zz in [1.397,2.368,h-.197]+([3.57,4.813,z-.241] if level>1 else []):
    for v in (-1,1):hardware.rod((ax+v*.048,y+.132,zz),(ax+v*.048,y+.167,zz),r(.013,.025),soot,8,.019)
  if level==2:
   for j in range(3):
    xx=x+(j-1)*(w-.28)/3
    hardware.box(xx,y+.088,5.248,(w-.28)/3-.07,.037,.236,soot)
    for i in range(13):
     u=xx+(w-.28)/3*(i-6)/14
     hardware.beam((u-.036,y+.136,5.133),(u+.037,y+.136,5.354),.037,.033,lumber)
  for model,kind in ((roof,'仰合瓦'),(gable,'山墙与脊'),(hardware,'钉与气窗')):
   ob=model.finish('南市 · '+kind+' '+str(house),uv=kind!='仰合瓦')
   modules.append((seed,ob))
  receipt.append(dict(index=house,x=x,width=w,level=level,seed=seed,n=count,new_courses=new,chipped=chips,faces=len(roof.f)))
 # Re-use the compiled joinery modeller on a single binary batch, with
 # per-shop seeds taken from the original mesh names. No application globals.
 raw=io.BytesIO();raw.write(struct.pack('<III',0x4a433031,0,len(modules)))
 for seed,ob in modules:
  me=ob.data;xy=np.empty(len(me.vertices)*3,'f')
  me.vertices.foreach_get('co',xy)
  raw.write(struct.pack('<IIIf',3,len(me.vertices),seed,.48));raw.write(xy.tobytes())
 with TemporaryDirectory(prefix='kiln-',dir=root/'work') as td:
  src=Path(td)/'bed';dst=Path(td)/'clay'
  src.write_bytes(raw.getvalue())
  exe=root/'work'/('joinery.exe' if os.name=='nt' else 'joinery')
  run0=subprocess.run([str(exe),str(src),str(dst)],check=True,capture_output=True)
  note(run0.stdout.decode().strip());v=np.fromfile(dst,dtype='<f4')
 assert np.isfinite(v).all()
 k=0
 for seed,ob in modules:
  me=ob.data;l=3*len(me.vertices)
  me.vertices.foreach_set('co',v[k:k+l]);me.update();k+=l
 assert k==v.size
 if 'skip' not in args:(root/'records/kiln.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=1),encoding='utf8')
 note('SOUTH KILNS',sum(k['n'] for k in receipt),sum(k['faces'] for k in receipt),'roof faces',sum(k['chipped'] for k in receipt),'chipped')
shop_roofs()
