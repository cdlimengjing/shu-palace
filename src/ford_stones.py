"""Conserve the stonework of the southern forecourt and three crossings.
The survey positions and landing heights are retained. Adjacent stones share
a low-frequency setting-out deviation. The individual toes and arrises do not.
Colours are in sRGB and dimensions are metres.
"""
def settle_crossings():
 from mathutils.bvhtree import BVHTree
 import collections
 group('60｜桥头 · 旧铺石与风物')
 rng=random.Random(191247);r=rng.uniform;choose=rng.choice;ma=D.materials
 log=dict(roads={},rail={},stones=0,fracture=0,sprouts=0,wash=0,leaf=0,seed=191247)
 def tone(label,deck):
  # In the old material, repair blocks inherited shop canopy shelter even
  # on the unsheltered road. Only use the outdoor material on this pavement.
  m=ma['桥道 · 磨蚀'].copy();m.name=label
  t=Shader('',tree=m.node_tree);t.bs=next(k for k in t.nt.nodes if k.type=='BSDF_PRINCIPLED')
  def old(k):
   s=t.bs.inputs[k]
   return s.links[0].from_socket if s.is_linked else s.default_value
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  inv=lambda a:t.op('SUBTRACT',1.,a)
  def curve(a,u,v,c=0,d=1):return t.remap(a,u,v,c,d,True)
  base=old('Base Color');coat=old('Coat Weight');roll=old('Coat Roughness')
  rock=old('Normal');skin=old('Coat Normal')
  x=t.add('Attribute');x.attribute_name='凿边与滞水'
  edge,basin,recent=t.split(x.outputs['Color'])
  q=t.pos();u,v,z=t.split(q)
  def fract(a,b,c,d):return t.noise(t.vec('MULTIPLY',q,(a,b,c)),d,4.368,.64,.379)
  veins=fract(1.28,3.16,1.5,4.41)
  rain=fract(1.,.579,.1,1.418)
  grain=fract(3.57,.699,1.,34.)
  pin=fract(.93,2.43,1.,78.3)
  # Deep hollows are broken up only at their boundary by the porous fabric.
  q0=add(mul(basin,.217),add(mul(rain,.558),mul(veins,.225)))
  patch=curve(add(mul(rain,.71),mul(veins,.29)),.437,.564)
  film=curve(q0,.439,.554)
  loss=mul(curve(add(mul(rain,.62),mul(veins,.38)),.427,.622),mul(.67,edge))
  stained=curve(add(mul(edge,.59),mul(veins,.41)),.331,.9)
  pale=t.mix(curve(grain,.37,.694),'4b4234','88765c')
  vein=t.mix(curve(veins,.29,.74),'514838','272c21')
  value=t.mix(mul(recent,.277),base,pale)
  value=t.mix(mul(stained,.351),value,vein)
  value=t.mix(mul(loss,.387),value,'212318')
  fac=t.remap(add(mul(grain,.43),mul(veins,.57)),.29,.674,.659,1.287,True)
  value=t.mix(1,value,mul(fac,t.remap(film,0,1,1.07,.699)),'MULTIPLY')
  pepper=mul(curve(pin,.625,.719),curve(veins,.427,.593))
  t.set('Base Color',t.mix(mul(.376,pepper),value,'201e19'))
  t.set('Roughness',t.mix(film,curve(pin,.278,.674,.566,.838),.41))
  wet=mul(add(mul(coat,.238),mul(film,.864)),inv(mul(loss,.781)))
  t.set('Coat Weight',t.op('MINIMUM',wet,.958))
  t.set('Coat Roughness',add(mul(roll,.182),add(.046,mul(inv(film),.321))))
  cut=t.bump(inv(add(mul(pepper,.54),mul(loss,.46))),.604,.0064,rock)
  base2=t.bump(add(mul(grain,.54),mul(veins,.46)),.518,.0071,cut)
  w=t.add('TexImage');w.image=D.images['R0001.png'];w.interpolation='Linear'
  s=w.image_user;s.frame_start=1;s.frame_duration=480;s.use_cyclic=True;s.use_auto_refresh=True
  t.connect(w.inputs[0],t.vec('MULTIPLY',q,(1/10.5,1/10.5,1)))
  f=t.add('NormalMap');f.space='WORLD';f.inputs[0].default_value=.286;t.connect(f.inputs[1],w.outputs[0])
  swash=t.add('Bump');swash.inputs['Strength'].default_value=.346;swash.inputs['Distance'].default_value=.0023
  t.connect(swash.inputs['Height'],veins);t.connect(swash.inputs['Normal'],f.outputs[0])
  film_n=t.mix(mul(patch,.974),skin,swash.outputs[0])
  t.set('Coat Normal',t.vec('NORMALIZE',t.mix(mul(film,.98),base2,film_n)))
  t.set('Specular IOR Level',.207)
  m['注']='未受市棚遮挡。依石块顶面高程、道路边距、砂眼与拼缝综合估计薄水层。'
  return m
 def joint_tone():
  t=Shader('桥隙 · 渍泥砂','443b2f',.8);p=t.pos()
  a=t.noise(p,4.18,4,.713);b=t.noise(p,136,3,.677,.24)
  t.set('Base Color',t.mix(t.remap(a,.28,.73),t.mix(t.remap(b,.362,.71),'302d22','786c50'),'27271b'))
  t.set('Specular IOR Level',.194);t.set('Roughness',t.remap(a,.37,.65,.747,.391))
  t.bump(b,.567,.0046)
  return t.m
 joint=joint_tone()
 def sett(x,y,deck):
  # Shared deviation at the courses. Stone widths and lengths were surveyed
  # before dressing. Pole feet, outer abutments and stair nosings stay fixed.
  if deck:
   k=round(x/18);u=x-k*18;h=3.369 if k else 4.31
   w=min(1.,max(0.,(h-abs(u))/.362),max(0.,min(y+241,-203-y)/.47))
  else:w=min(1.,max(0.,min(21.87-abs(x),-240.29-y)/.64))
  a=.015*sin(.518*y+1.47*x)+.017*cos(2.7*x-.95*y)+.0131*sin(.58*x+4.673*y)
  b=.031*sin(.92*x+1.618*y)+.029*sin(1.224*y-.396*x)+.017*cos(3.146*y+2.415*x)
  return x+w*a,y+w*b
 def path_height(x,y,deck):
  return .563+.003*cos(y*1.72) if deck else .020+.003*sin(x*.85+y*.55)
 def rebuild(k,opposite):
  deck=opposite
  o=D.objects[k];src=o.data
  assert src.users==1 and not o.modifiers
  mat=tone(('桥板' if deck else '府前')+' · 吸水砂岩',deck)
  R=Mesh();joints=Mesh();paint=[];seeds=[]
  positions=np.array([p.co[:] for p in src.vertices],float)
  top0=list();total=0;old=0;toe=0;flaked=0
  # The original coarse stones have 8 points at each of three heights
  # plus a central bed point. Outside this topology the flanking gravel
  # consists of triangles. Keep it face-for-face, including its old UV scale.
  def emit(v,a,b,c):
   paint.append((a,b,c,1.));R.v.append(v)
  while old<len(src.polygons):
   pp=src.polygons[old]
   if len(pp.vertices)!=4:
    R.face([tuple(positions[i]) for i in pp.vertices],src.materials[pp.material_index],pp.use_smooth)
    paint.extend([(.1,.1,.1,1.)]*len(pp.vertices));old+=1;continue
   bot=min(pp.vertices);start=old
   if bot+24>=len(positions) or bot+24 not in src.polygons[old+16].vertices or bot+24 not in src.polygons[old+23].vertices:
    R.face([tuple(positions[i]) for i in pp.vertices],src.materials[pp.material_index],pp.use_smooth)
    paint.extend([(.1,.1,.1,1.)]*len(pp.vertices));old+=1;continue
   old+=24;total+=1
   srcmat=src.materials[pp.material_index].name
   data=positions[bot:bot+25];x,y,z=data[24];sz=.096 if deck else .056
   coarse=(deck and (abs(x-18)<4. or abs(x)<5)) or (not deck and y>-266.91 and x> -15.8)
   wash=not deck and z<.0157
   repair=srcmat=='巷石 · 手凿 00'
   member=mat if not wash else src.materials[pp.material_index]
   age=r(.26,.94) if not repair else r(.17,.457)
   fresh=r(.71,1) if repair else r(0,.12)
   channel=r(.25,.64)
   perimeter=[];silt=r(.001,.0047)
   th=r(-.0014,.0014)
   # Refine straight sections of each arris; keep the cut corners as shorter spans.
   for i in range(8):
    i1=(i+1)%8;d=data[i1,0:2]-data[i,0:2];width=hypot(*d)
    cuts=min(14,max(1,round(width/(.134 if coarse else .37))))
    if coarse and cuts>=4 and rng.random()<.15*age:
     tooth=rng.randint(1,cuts-1);hollow=r(.016,.048);flaked+=1
    else:tooth=-1;hollow=0
    for t in range(cuts):
     a=(t+(r(-.3,.3) if t else 0.))/cuts
     q=data[i]*(1-a)+data[i1]*a
     top=data[i+16]*(1-a)+data[i1+16]*a
     inner=data[i+8]*(1-a)+data[i1+8]*a
     xx,yy=sett(q[0],q[1],deck);u,v=x-q[0],y-q[1]
     dist=max(.015,hypot(u,v));u/=dist;v/=dist
     recess=(hollow if t==tooth else 0)+r(-.0017,.0107)*age
     topx,topy=sett(top[0],top[1],deck)
     if r(0,1)<.16:recess+=age*r(.002,.012)
     bx=xx+u*recess;by=yy+v*recess
     tx=topx+u*(recess+.0025);ty=topy+v*(recess+.0025)
     chamfer=max(.002,top[2]-inner[2]);h=max(z-.0077,top[2]+r(-.0009,.00057)-.178*recess)
     he=h-chamfer*r(.721,1.356)-recess*.17
     perimeter.append((bx,by,q[2],he,tx,ty,h))
   count=len(perimeter);cx,cy=sett(x,y,deck)
   anchor=len(R.v)
   for bx,by,bz,h,tx,ty,tz in perimeter:emit((bx,by,bz),1,.08,fresh)
   for bx,by,bz,h,tx,ty,tz in perimeter:emit((bx,by,h),1,.23,fresh)
   R.bridge(anchor,anchor+count,count,member)
   for bx,by,bz,h,tx,ty,tz in perimeter:
    emit((tx,ty,tz),.619+r(-.116,.134),.311,fresh)
   R.bridge(anchor+count,anchor+2*count,count,member)
   depth=r(.00044,.00256)*age
   side=r(-.002,.0025)
   for l in ((.097,.467,.778) if coarse else (.363,)):
    idx=len(R.v)
    for bx,by,bz,h,tx,ty,tz in perimeter:
     ax=tx+(cx-tx)*l;ay=ty+(cy-ty)*l
     po=sin(ax*21.76-4.526*ay)*cos(ax*2.341+17.37*ay)
     surface=tz+(z-tz)*l+(.00071*po+side*(ax-cx)*sin(l*pi))*age-depth*sin(l*2.566)
     level=min(1,max(.03,channel+(z-surface)*64+po*.031+th*53))
     emit((ax,ay,surface),min(1,(.02+(.21*age if l<.2 else 0))*r(.27,1)),level,fresh)
    R.bridge(idx-count,idx,count,member,True)
   idx=len(R.v)
   emit((cx,cy,z-depth*.493),.0,min(1.,channel+r(.04,.38)),fresh)
   for i in range(count):R.poly((idx-count+i,idx-count+(i+1)%count,idx),member,True)
   # Damp mortar is inset, occasionally chipped open. Ray casts below use
   # this topology, hence leaves can bridge a joint without floating above it.
   if (deck or not wash) and coarse:
    for i,p in enumerate(perimeter):
     ax,ay,az,ah,*_=p
     bx,by,bz,bh,*_=perimeter[(i+1)%count]
     if hypot(ax-bx,ay-by)<.031 and rng.random()<.337:continue
     # Seat a tapered lip up to the bottom of the external chamfer.
     u,v=by-ay,ax-bx;ell=max(.0001,hypot(u,v));u/=ell;v/=ell
     w=r(.0095,.0221) if deck else r(.017,.031)
     zz=min(ah+silt,z-.0063)
     hh=min(bh+silt,z-.0069)
     joints.face([(ax-.004*u,ay-.004*v,zz),(ax+w*u,ay+w*v,zz-.0031),(bx+w*u,by+w*v,hh-.0025),(bx-.004*u,by-.004*v,hh)],joint,True)
     if rng.random()<(.069 if deck else .053):
      seeds.append(((ax+bx)*.5+w*u*.382,(ay+by)*.5+w*v*.382,mean2(zz,hh)))
   # Lines of shaled, splitting sandstone mostly originate at cut corners.
   if coarse and rng.random()<.196*age and not wash:
    a=choose(perimeter)
    x0,y0=a[4:6];mx,my=cx-x0,cy-y0
    dis=hypot(mx,my);h=r(.16,.83);dx,dy=mx/max(dis,.03),my/max(dis,.03)
    line=[];off=0.
    for j in range(14):
     t=.006+h*(j/14);off=.792*off+r(-.017,.019)
     line.append((x0+t*mx+off*dy,y0+t*my-off*dx))
    top0.append(line)
  assert (total==1144 if deck else total>1000),total
  buf=R.finish(k+' · 底样',uv=True)
  db=buf.data;assert len(paint)==len(db.vertices)
  g=db.color_attributes.new(name='凿边与滞水',type='FLOAT_COLOR',domain='POINT')
  g.data.foreach_set('color',np.asarray(paint,np.float32).ravel())
  o.data=db;kill(buf)
  if src.users==0:D.meshes.remove(src)
  db.name=k
  vj=joints.finish(('侧桥' if deck else '府前')+' · 嵌泥与碎砂',uv=True)
  log['roads'][k]=dict(stones=total,verts=len(db.vertices),faces=len(db.polygons),chipped=flaked,mortar=len(joints.f))
  log['stones']+=total
  note('MASON',k,log['roads'][k])
  tree=BVHTree.FromPolygons(R.v,R.f,all_triangles=False)
  def surface(x,y):
   z=path_height(x,y,deck)
   hit=tree.ray_cast((x,y,z+.071),(0,0,-1),.145)[0]
   return hit.z if hit and hit.z>z-.012 else z-.009
  scars=Mesh()
  for points in top0:
   q=[V((u,v,surface(u,v)+.00071)) for u,v in points]
   thick=r(.0011,.00367)
   scars.tube(q,[thick*(1.-.966*i/len(q)) for i in range(len(q))],joint,4,False)
   if rng.random()<.69:
    a=q[4];t=r(0,tau);lim=r(.03,.125)
    p=[]
    for j in range(6):
     xx=a.x+cos(t)*j/6*lim+r(-.007,.007);yy=a.y+sin(t)*j/6*lim+r(-.006,.006)
     p.append((xx,yy,surface(xx,yy)+.00071))
    scars.tube([a]+p,[thick*.707*(1-i/7) for i in range(7)],joint,4,False)
  if scars.f:scars.finish(('侧桥' if deck else '府前')+' · 片理裂纹')
  log['fracture']+=len(top0)
  sweep(deck,surface,seeds)
 def mean2(a,b):return .5*(a+b)
 def sweep(deck,surf,seeds):
  bits=Mesh();fallen=Mesh()
  brown=[ma['落叶 · '+str(i)] for i in range(6)]
  live=[ma['叶脉 · '+str(i)] for i in (1,3,6,11)]
  chaff=ma['篾条'];twigs=ma['青枝细梗'];dirt=ma['行道 · 黄泥'];grit=ma['岸石 · 苔衣']
  def blade(x,y,z,l,w,a,tilt,c,dry):
   T=V((cos(a),sin(a),0));W=V((-T.y,T.x,0));Z=V((0,0,1))
   rows=[];spine=[];s=r(-.23,.24);tw=r(-.47,.48);arch=r(.052,.207) if dry else r(.23,.78)
   for j in range(8):
    f=j/7;side=w*(.063+.937*sin(pi*f)**.756)
    u,v=x+l*(f*T.x+s*f*f*W.x),y+l*(f*T.y+s*f*f*W.y)
    he=(surf(u,v)+.00146 if dry else z)+l*(f*tilt+arch*.13*sin(f*pi))
    p=V((u,v,he))
    q=W*cos(f*tw)+Z*sin(f*tw)
    row=[]
    for sgn in (-1,0,1):
     k=p+q*side*sgn+Z*(side*.144*abs(sgn))
     if dry:k.z=max(surf(k.x,k.y)+.00089,k.z)
     row.append(tuple(k))
    rows.append(row);spine.append(p+Z*.0006)
   fallen.grid(rows,c,True,False,True)
   if dry:fallen.tube([spine[0]-T*l*.123]+spine[:5],[.00087,.00089,.00058,.00042,.00031,.00021],chaff,4,False)
  def collect(x,y,k):
   phase=r(0,tau)
   for j in range(k):
    u=x+r(-.229,.221);v=y+r(-.271,.329)
    # Real pavement only. Do not bridge to the river or inside the quay wall.
    if deck and (abs(u-round(u/18)*18)>(3.25 if abs(u)>8 else 4.21) or not -240.9<v<-203.1):continue
    if not deck and abs(u)>21.76:continue
    z=surf(u,v);q=r(0,1)
    if q<.641:
     l=r(.067,.19);a=phase+r(-1.9,1.86)
     blade(u,v,z,l,l*r(.096,.232),a,r(.012,.098),choose(brown+live[:1]),True)
     log['leaf']+=1
    elif q<.877:
     a=r(0,tau);l=r(.042,.234);p=[]
     for m in range(4):
      xx=u+l*cos(a)*m/3+r(-.004,.006);yy=v+l*sin(a)*m/3+r(-.005,.005);p.append((xx,yy,surf(xx,yy)+.0019))
     bits.tube(p,(.00287,.00232,.00163,.0006),choose([twigs,chaff]),5)
    else:bits.ball((u,v,z+.00141),(r(.006,.024),r(.008,.03),r(.003,.011)),choose([grit,dirt,joint]),6,4)
  for x,y,z in seeds:
   dist=abs(x-round(x/18)*18);edge=(3.352 if abs(x)>8 else 4.28)-dist
   if deck:
    if edge>.61 and rng.random()<.963:continue
    if edge<.132:continue
    chance=.496 if edge<.436 else .096
   else:
    base=min(abs(abs(x)-13.65)+abs(y+252.88),abs(abs(x)-12.46)+abs(y+248.78))
    if base>2.78 and abs(x)<18.92 and rng.random()<.885:continue
    chance=.337 if abs(x)>18.77 or base<2.53 else .052
   if rng.random()<chance:
    for u in range(rng.randint(3,11)):
     blade(x+r(-.019,.021),y+r(-.019,.016),z-.017,r(.032,.137),r(.0015,.006),r(0,tau),r(.31,1.2),choose(live),False)
    log['sprouts']+=1
   for j in range(rng.randint(1,5)):
    rad=r(.0067,.038)
    xx=x+r(-.047,.046);yy=y+r(-.053,.058)
    below=surf(xx,yy)
    bits.ball((xx,yy,below-.0026),(rad,r(.617,1.677)*rad,r(.003,.01)),choose([joint,dirt,grit]),5,3)
   log['wash']+=1
  if deck:
   for x in [0,18,-18]:
    for side in (-1,1):
     for j in range(18 if x!= -18 else 7):
      u=x+side*((3.02 if x else 3.96)+r(-.28,.145))
      collect(u,r(-240.591,-203.421),rng.randint(2,10))
    for i in range(29 if x!=-18 else 5):collect(x+r(-2.72,2.72),r(-240.83,-203.66),choose([1,1,1,2,3,4]))
  else:
   for sign in (-1,1):
    for xx,yy,w,d in [(13.66,-252.913,1.198,1.18),(12.47,-248.73,1.23,1.574)]:
     for n in range(17):
      a=r(0,tau)
      collect(sign*(xx+w*max(-1,min(1,cos(a)*1.586))+r(-.038,.141)),yy+d*max(-1,min(1,sin(a)*1.58)),rng.randint(2,9))
    for j in range(29):collect(sign*r(18.868,21.683),r(-259.39,-243.19),rng.randint(1,7))
   for j in range(209):
    xx=r(-20.7,20.9);yy=r(-262.711,-242.413)
    if abs(xx)<4.1 and rng.random()<.711:continue
    collect(xx,yy,choose([1,1,1,2,2,3,5]))
  if bits.f:bits.finish(('桥面' if deck else '狮子前')+' · 石屑与残枝',uv=True)
  if fallen.f:fallen.finish(('桥面' if deck else '狮子前')+' · 雨压叶与石缝草',uv=True)
 def rails():
  # Restrict the salts to the stone rail and its dowelled infill. Keep the
  # structural blocks on the bridge, piers and temple steps untouched.
  rail=D.objects['三桥细部']
  for j,orig in enumerate(list(rail.data.materials)):
   m=orig.copy();m.name='石栏 · 水垢 '+orig.name;t=Shader('',tree=m.node_tree)
   t.bs=next(q for q in t.nt.nodes if q.type=='BSDF_PRINCIPLED')
   pin=t.bs.inputs['Base Color']
   a=pin.links[0].from_socket if pin.is_linked else pin.default_value[:]
   p=t.pos();u,v,z=t.split(p)
   q=t.noise(t.vec('MULTIPLY',p,(2.16,1.69,.254)),4.32,4,.691,.444)
   rough=t.noise(p,38.136,4,.659,.525)
   dull=t.remap(t.op('ADD',t.op('MULTIPLY',q,.66),t.op('MULTIPLY',rough,.34)),.443,.66,.03,.67,True)
   foot=t.remap(t.op('ADD',z,t.op('MULTIPLY',q,.617)),.781,1.363,1.,0.,True)
   salt=t.mix(t.remap(rough,.31,.71),'252419','646344')
   t.set('Base Color',t.mix(t.op('MULTIPLY',foot,dull),a,salt))
   t.set('Specular IOR Level',.16)
   rail.data.materials[j]=m
  log['rail']={'materials':[m.name for m in rail.data.materials]}
 rebuild('三桥 · 错缝桥面',True);rebuild('金水河外 · 驰道',False);rails()
 if 'skip' not in args:(root/'records/crossing.json').write_text(json.dumps(log,ensure_ascii=False,indent=1),encoding='utf8')
 note('BRIDGE WEATHER',log)
settle_crossings()
