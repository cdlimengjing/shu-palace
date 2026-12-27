"""Aerial-specific detail for the approach. Keep the formal centre and four crossings open.
Longitudinal wear follows wheels and feet, shallow water is constrained to local minima."""
def ribbed():
 group('36｜后殿瓦作与坊肆')
 R.seed(18617)
 tiles=[mat('瓦垄 · 青釉'),mat('瓦垄 · 深碧'),mat('孔雀绿琉璃'),mat('边垄 · 松花')]
 greys=[mat('筒瓦'+str(k)) for k in range(5)]
 # Where shallow roof panels flatten into a single reflection, split the cover into real raised ribs.
 # Clip each course to the original polygon so a hip or valley remains a boundary.
 count=0
 for o in list(S.objects):
  if o.type!='MESH' or not (o.name.split('.')[0] in ('后寝','寝殿','圜殿','存心殿','配殿','前庭东西庑','宗庙','西南署舍','后苑院舍','过街檐下','礼仪庭与内外署院','里巷 · 署后小院与菜圃','联阁与步廊')):continue
  me=o.data;road=o.name=='过街檐下'; more=o.name.startswith(('礼仪庭','里巷','联阁'))
  a=Mesh();baked=0
  verts=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',verts)
  verts=verts.reshape(-1,3)@np.asarray(o.matrix_world)[:3,:3].T+np.asarray(o.matrix_world)[:3,3]
  for face in me.polygons:
   matname=me.materials[face.material_index].name
   if not matname.startswith(('孔雀绿琉璃','暗碧','筒瓦')) or len(face.vertices)>5:continue
   v=verts[face.vertices[:],:]
   low=v.min(axis=0);high=v.max(axis=0)
   if low[2]<(2.69 if road or more else 4.993):continue
   if more and not ((low[1]>-136 and high[1]<375 and abs(low[0])<214) or -424<low[1]<-245 and abs(low[0])<65):continue
   n=np.cross(v[1]-v[0],v[-1]-v[0])
   if abs(n[2])<.161:continue
   ax=int(abs(n[0])>abs(n[1]))
   dim=high[ax]-low[ax]
   if dim<.71:continue
   step=.211 if road else .296 if not more else .311
   i0=ceil((low[ax]-.028)/step)
   for k in range(i0,ceil((high[ax]-.028)/step)):
    coord=k*step+.028
    pair=[]
    for j in range(len(v)):
     p=v[j-1];q=v[j]
     if (p[ax]<=coord)!=(q[ax]<=coord):pair.append(p+(q-p)*((coord-p[ax])/(q[ax]-p[ax])))
    if len(pair)!=2:continue
    p,q=pair
    if np.linalg.norm(p-q)<.076:continue
    if p[2]<q[2]:p,q=q,p
    # Narrow rib over the pan-tile joint. Slight kiln colour and off-centre setting.
    r=U(.043,.056) if road else U(.054,.079)
    shade=pick(greys) if road or more and matname.startswith("筒瓦") else pick([tiles[0],tiles[0],tiles[1],tiles[2],tiles[1]])
    p[2]-=.003;q[2]+=.002
    a.rod(p,q,r,shade,5,r*1.09)
    baked+=1
  if baked:
   a.finish(('街市 · 瓦垄' if road else '寝殿 · 瓦垄')+' · '+o.name)
   count+=baked
 note('Extra roof courses',count)
ribbed()
def avenue():
 group('36｜后殿瓦作与坊肆')
 R.seed(934208)
 mud=mat('行道 · 黄泥');earth=mat('缝中潮土');stone=mat('桥道 · 磨蚀');soil=mat('大地')
 wet=mat('洼中止水')
 nuts=[mat('筒瓦'+str(k)) for k in range(5)]
 mass=[mat('叶脉 · '+str(k)) for k in (1,3,4,6,9,11)]
 wood=mat('雨痕老木');timber=mat('杉木横板');brown=mat('漆木 · 烟褐')
 rope=mat('棕绳');wicker=mat('篾条');reed=mat('青篾')
 covers=[mat('篷布'+str(k)) for k in range(7)]
 # Rain on rammed earth darkens low track marks. Embed a coarser revision of the paving at the centre.
 t=Shader('城南 · 受雨老路','59462d',.622)
 v=t.pos();x,y,z=t.split(v)
 q=t.noise(t.vec('MULTIPLY',v,(.83,.18,.73)),1.03,5,.635,.368)
 granular=t.noise(v,3.68,7,.631,.314);small=t.noise(v,64.72,4,.725)
 pigment=t.mix(t.remap(q,.163,.78), '413324','8b7355')
 grainy=t.mix(1,pigment,t.remap(granular,.169,.757,.483,1.379),'MULTIPLY')
 # Damp gullies and the recesses under the canopy are lower and cooler in value.
 t.set('Base Color',grainy);t.set('Roughness',t.remap(q,.247,.738,.341,.851))
 t.bump(t.op('ADD',granular,t.op('MULTIPLY',small,.766)),.611,.026)
 road=t.m
 t=Shader('城南 · 积雨','493e32',.221);t.set('Specular IOR Level',.412)
 t.set('IOR',1.335);t.set('Coat Weight',.36);t.set('Coat Roughness',.107)
 p=t.pos();w=t.noise(t.vec('MULTIPLY',p,(2.37,1.45,1.)),3.521,4,.531)
 t.bump(w,.271,.003)
 pit=t.m
 # A partially buried surface is one material, with slurry driven by crossfall.
 t=Shader('城南 · 石隙湿砂','6f6655',.697)
 p=t.pos();x,y,z=t.split(p)
 var=t.add('NewGeometry').outputs['Random Per Island']
 a=t.noise(p,.413,6,.647,.96);q=t.noise(p,6.476,6,.65,.573)
 rut=t.noise(t.vec('MULTIPLY',p,(1.06,.176,1)),2.767,4,.57,.3)
 rim=t.remap(t.op('ABSOLUTE',x),3.373,8.166,.0,.666,True)
 cold=t.mix(t.remap(var,.016,.997,.045,.674),'60594e','847e70')
 rough=t.mix(1,cold,t.remap(q,.227,.791,.753,1.362),'MULTIPLY')
 eddy=t.op('ADD',t.op('ADD',a,rim),t.op('MULTIPLY',rut,.316))
 soilc=t.mix(t.remap(q,.133,.721,.174,1),'483927','72573a')
 t.set('Base Color',t.mix(t.remap(eddy,.453,1.167,.018,.955,True),rough,soilc))
 t.set('Specular IOR Level',.314)
 t.set('Roughness',t.remap(eddy,.36,1.42,.41,.791,True))
 t.bump(t.op('ADD',q,t.op('MULTIPLY',rut,.462)),.63,.0139)
 pave=t.m
 M=Mesh()
 # One continuous crossfall. The new surface spans all four lanes, preserving the central stone flags.
 pts=[]
 for j in range(583):
  y=-418.137+j*.2529
  row=[]
  for i in range(177):
   x=-21.17+i*.24
   rx=abs(x);theta=rx+.17*sin(y*.332)+.119*cos(y*.677+rx)
   ruts=sum(exp(-((theta-k)/.154)**2) for k in (8.91,10.373,12.97,14.56,17.713))
   z=.013+.009*sin(y*.227+.3*x)*cos(x*1.624)+.003*sin(x*1.055+4.2*y)
   z+=U(-.004,.004)-.022*ruts
   if rx<6.74:z=.006+.002*sin(y*.137)+.0021*cos(x*3.713+.679*y)
   if y>-290.1:z-=(y+290.1)*.0054
   row.append((x,y,z))
  pts.append(row)
 M.grid(pts,road,True)
 # Weathered slabs and buried margins, offsets and infiltration vary across repairs.
 for j in range(118):
  y=-410.426+j*1.041
  left=U(-7.56,-6.678);edge=U(6.838,7.83)
  x=left
  while x<edge-.183:
   l=min(U(1.12,2.254),edge-x);k=x+.5*l
   c=pave
   # Light flaking exposes shallow, discontinuous joints. Damage favours outer corners.
   hh=U(.014,.019)-max(0,abs(k)-5.85)*.0041
   w=(l-.026)*.5;d=.508
   q=[(k-w+U(-.019,.024),y-d+U(-.014,.016)),(k+w+U(-.021,.009),y-d+U(-.022,.01)),(k+w-U(.009,.054),y+d-U(-.017,.006)),(k-w+U(.0,.025),y+d-U(.0,.028))]
   M.block([(x0,y0,z+U(-.0013,.0016)) for z in (-.052,hh) for x0,y0 in q],c);x+=l
 # Pools coalesce amongst tracks, with the traffic strip kept passable.
 def patch(x,y,rx,ry,c,h):
  rim=[];phase=U(.19,5.96)
  for a in arange(24):
   t=1+.187*cos(3*a+phase)+.108*sin(7*a)+U(-.081,.112)
   rim.append((x+t*rx*cos(a),y+t*ry*sin(a),h))
  for j in range(len(rim)):M.face([(x,y,h),rim[j-1],rim[j]],c)
 for side in [-1,1]:
  for k in range(266):
   y=U(-398.913,-271.486);x=side*(pick([8.914,10.35,12.98,14.56,17.724,18.61])+U(-.216,.235)-.178*sin(.332*y)-.11*cos(.677*y))
   if y>-286 and abs(x)<13:continue
   patch(x,y,U(.047,.326),U(.094,1.57),pick([pit,earth,pit,road,pit]),U(.006,.0178))
  for k in range(48):
   y=U(-379,-258);x=side*U(1.38,16.9)
   patch(x,y,U(.078,1.091),U(.21,1.372),pick([pit,road,pit]),.0205 if y>=-289 else .0155)
  # A scattering of chips collected at and below the shoulders.
  for k in range(2827):
   y=U(-389,-255)
   x=side*(U(14.764,20.68) if k%3 else U(6.34,8.369))
   M.ball((x,y,U(.0,.016)),(U(.009,.118),U(.024,.121),U(.011,.039)),pick([mud,earth,road,stone]),5,3)
 M.finish('城南 · 辙痕与补石',uv=True)
 R.seed(3392149)
 # Eave goods, shutters and trestles form clusters, leaving the four crossing streets clear.
 M=Mesh()
 sites=[]
 for side in (-1,1):
  for i in (0,2,3,5,6,8,9,11):
   y=-279-i*11.38
   x=side*(18.6+U(-.68,.42));w=U(3.28,5.626);h=U(2.161,2.626)
   sites.append([x,y])
   # Cloth pulled toward the centre at the tie-down. Broad curved hanging edge.
   c=pick(covers);u=U(-.13,.062)
   def roof(a,b0):
    return (x+side*(a-.43)*3.42+side*(.108*sin(pi*b0)+.037*cos(11*b0))*(1-a),y+w*(b0-.5),h+.278*a-.143*sin(a*pi)-.131*sin(pi*b0)+.039*sin(6.28*3.11*b0+u)+.023*cos(a*16.84+b0*7.8))
   if not (i==6 and side==1 or i==9 and side==-1):
    M.grid([[roof(a,b0) for b0 in np.linspace(0,1,23)] for a in np.linspace(0,1,8)],c,True)
    for j in (0,1):
     for a in (0,1):
      p=roof(a,j)
      M.rod((p[0]+U(-.062,.062),p[1]+U(-.036,.041),-.047),p,.056,wood,6,.037)
     M.rod(roof(0,j),roof(1,j),.027,reed,5)
     M.tube([roof(j,t) for t in np.linspace(0,1,18)],.022,rope,4)
    for j in range(23):
     a=j/23;b0=(j+1)/23;d=.145+.045*sin(j*1.77)
     M.face([roof(0,a),roof(0,b0),V(roof(0,b0))-V((0,0,d)),V(roof(0,a))-V((0,0,d+.016))],c,True)
   z=U(.649,.83)
   M.box(x,y,z-.042,.954,w-.5,.084,wood)
   for j in (-1,1):
    for a in (-1,1):M.box(x+j*.33,y+a*(w*.5-.394),z*.47,.091,.096,z*.96,timber)
   for j in range(8):
    yy=y+(w-.717)*(j/7-.5)
    if j%2==0 and i%2:
     M.lathe((x,yy,z),[(.101,0),(.184,.128),(.194,.254),(.146,.344),(.117,.364),(.14,.406),(.109,.413)],pick([mat('青瓷'),mat('乌褐 · 罐'),mat('褐釉')]),10)
    else:
     M.lathe((x,yy,z),[(.146,.0),(.192,.151),(.186,.184),(.152,.162)],wicker,9)
     for k in range(9):M.ball((x+U(-.097,.097),yy+U(-.116,.116),z+U(.158,.213)),U(.047,.086),pick(mass if i%2 else covers),5,3)
   # Shallow crates and a small handcart outside the passage.
   if i in (0,5,9):
    x0=x-side*1.35;y0=y+w*.49+1.586
    for s in [-1,1]:
     ax=x0+s*.491
     M.box(x0+s*.332,y0-.268,.559,.081,2.95,.088,wood)
     M.box(x0+s*.423,y0+.116,.97,.049,1.358,.526,timber)
     for u in range(3):M.box(x0+s*.447,y0+.116,.769+u*.17,.038,1.389,.042,wood)
     M.tube([(ax,y0+.471*cos(a),.514+.471*sin(a)) for a in np.linspace(0,tau,24)],.047,timber,6)
     for a in arange(12):M.rod((ax,y0,.514),(ax,y0+.459*cos(a),.514+.459*sin(a)),.021,wood,4)
    M.rod((x0-.61,y0,.514),(x0+.61,y0,.514),.101,wood,9)
    M.box(x0,y0+.113,.648,.888,1.364,.092,wood)
    for k in range(4):M.ball((x0,y0-.273+.264*k,.957),(.387,.195,.306),pick(covers),9,5)
   if i in (0,2,5,8,11):
    # Hand-painted cloth banners attached to each stall, without unverified trade names.
    for j in [-1,1]:
     u=x-side*1.38;v=y+j*(w/2-.296)
     M.rod((u+.66*side,v,h+.134),(u-.39*side,v,h+.086),.022,timber,5)
     c=pick(covers)
     M.grid([[(u+q*.384+.094*sin(t*7.1+q),v+.068*cos(t*4+q),h+.08-t*1.213) for q in (-1,-.5,0,.5,1)] for t in np.linspace(0,1,13)],c,True)
 M.finish('城南 · 雨棚、货担与手车',uv=True)
 # Groups browsing under the awnings. Time, distance and orientation are independently staggered.
 # Duplicate the actual small moving bodies, use a settled stance with a weight shift on the spot.
 src=[o for o in S.objects if o.name.startswith('行路 · 衣') and o.type=='MESH']
 legs=[o for o in S.objects if o.name.startswith('行路 · 足') and o.type=='MESH']
 def radius(o):
  return max(max(abs(p[0]),abs(p[1])) for p in o.bound_box)
 close=[o for o in src if radius(o)<.435]
 for x,y in sites:
  side=copysign(1,x)
  for d,speed in [(-1.057,.64),(.058,1.18),(1.096,.847)]:
   if d>1 and U(0,1)>.68:continue
   if U(0,1)<.18:continue
   isshop=d>0 and d<1
   xx=x+side*(.719 if isshop else -(.817+U(.015,.199)));yy=y+d+U(-.173,.148)
   a=side*(-pi/2 if isshop else pi/2)+U(-.437,.45);scale=U(.91,1.081)
   phase=U(.0,pi)
   o=instance(pick(close), (xx,yy,.013),a,scale,name='临铺 · 交易')
   for k in (-1,1):instance(pick(legs),(xx+cos(a)*.091*k,yy+sin(a)*.091*k,.845*scale+.013),(.059*k,0,a),scale,name='临铺 · 脚步')
   for f in range(1246,1447,5):
    t=(f-1249)/24*speed
    put(o,f,(xx,yy,.013+.008*sin(t*2.42+phase)),(.118+.12*cos(t*2.12+phase),.034*sin(t+phase),a+.079*sin(t*2.31+phase)))
 # Cloth, crockery and traffic are separated by a narrow stone channel. Their loci are recorded.
 (root/'records/awning.json').write_text(json.dumps(sites))
 note('Avenue vendor groups',len(sites))
avenue()
