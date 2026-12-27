# Timberwork and double roofs. The old layout and main column grid remain in world space.
def prune(o,predicate):
 bm=bmesh.new();bm.from_mesh(o.data)
 bad=[f for f in bm.faces if predicate(f.calc_center_median(),o.data.materials[f.material_index].name,f)]
 bmesh.ops.delete(bm,geom=bad,context='FACES')
 bm.to_mesh(o.data);bm.free();o.data.update()
def remove_canopy(o,z):
 def rule(p,m,f):
  if p.z<=z-.81:return False
  if m in ['孔雀绿琉璃','暗碧']:return True
  if m in ['楠木','朱漆','旋彩'] and p.z>z-.64 and (max(v.co.z for v in f.verts)>z-.72):return True
  return False
 prune(o,rule)
group('10｜琉璃瓦作')
bluegreen=glaze('瓦垄 · 青釉','346251')
pinegreen=glaze('瓦垄 · 深碧','234940')
edgegreen=glaze('边垄 · 松花','47725b')
greenware=glaze('勾头 · 窑青','375c48')
bronzetile=glaze('脊瓦 · 翠褐','485b40')
redwood=grain('望板 · 赭','592d20',.53,.14,(.54,3.82,2))
paint=grain('彩作 · 青灰','385e58',.61,.22)
edgered=grain('彩作 · 绛','793224',.56,.21)
cream=grain('彩作 · 白粉','c8b883',.64,.18)
rgreen=[green,bluegreen,pinegreen,green,bluegreen,greenware]
def tile_roof(name,X,Y,w,d,z,height,lower=False,quality=1):
 a=w/2;bb=d/2;stop=.445 if lower else 1
 r=min(.125,(.228 if quality else .288)*.42)
 sides=2
 for side in range(sides):
  M=Mesh();E=Mesh();A=Mesh()
  u0=a if side==0 else bb;v0=bb if side==0 else a
  num=round(2*u0/(.222 if quality else .295));pitch=2*u0/num
  def at(x,t,h=0):
   v=-v0+t*bb
   if side==1:v=-a+bb*t
   R=abs(x)/a if side==0 else (a-bb+abs(x))/a
   H=z+height*(.621*t+.379*t*t+.034*R**3+.15*(max(0,1-t))**2*R**6)+h
   return (x,v,H) if side==0 else (-v,x,H)
  def edge(i):
   return -u0+i*pitch
  # Cut each line of tile to the sloping hip. Separate overlapping courses, rounded covering tiles.
  nstep=ceil(bb*stop/.43)
  for j in range(num):
   xx=edge(j+.5);length=min(stop,(u0-abs(xx))/bb)
   if length<.002:continue
   steps=max(1,round(nstep*length/stop))
   k=5 if quality else 3
   for l in range(steps):
    def overlap(l):
     return (l+(.106*sin(l*184.913+j*213.774)+.033*cos(l*7.133+j*.792) if 0<l<steps else 0))*length/steps
    t=overlap(l);t2=overlap(l+1)
    r0=r*(1+.029*cos(j*47.13+l*211.77)+.024*sin(l*.583+j*14.173))
    def row(u,raiseby):
     return [at(edge(j+v),u,raiseby+top) for v,top in [(0,.025),(.5,-.011),(1,.025)]]
    unit=pick(rgreen)
    if (j%61 in (3,4,5) and 1<=l<=5) or (j%137 in (23,24) and l<3):unit=greenware if l%2 else edgegreen
    M.grid([row(t,.0135+.0039*cos(l*56.87+j*2.46)),row(t2,0)],unit,True)
    if quality and l>0:M.face([at(edge(j),t,.018),at(xx,t,-.01),at(xx,t,.005),at(edge(j),t,.042)],pinegreen)
    x0=edge(j)
    def arch(u,offset):
     out=[]
     for i in range(k+1):
      ang=pi*(1-i/k);out.append(at(x0+r0*.84*cos(ang),u,r0*.84*sin(ang)+.032+offset))
     return out
    M.grid([arch(t,.011),arch(t2,0)],pick(rgreen),True)
    if l>0 and quality:M.grid([arch(t,.001),arch(t,.011)],greenware,True)
   # Ceiling slats, flying rafters, scalloped eave drip tiles, round bosses.
   x0=edge(j);p=at(x0,-.004,.022);q=at(x0,.012,.022)
   outward=V((0,-1,0) if side==0 else (1,0,0))
   P=V(p)
   E.rod(p,q,.092+.0018*sin(j*18.4),greenware,14)
   E.rod(P+outward*.022,p,.078,edgegreen,12)
   E.rod(P+outward*.035,P+outward*.022,.047,greenware,8)
   if quality and side==0:
    for k0 in range(6):
     ang=k0*pi/3;E.ball(P+V((.053*cos(ang),-.036,.053*sin(ang))),.0125,edgegreen,5,3)
   E.face([at(xx-.102,-.008,.026),at(xx+.102,-.008,.026),at(xx+.076,-.008,-.086),at(xx,-.008,-.155),at(xx-.076,-.008,-.086)],bluegreen)
   E.beam(at(xx-.073,-.008,-.068),at(xx,-.008,-.128),.016,.016,edgegreen)
   E.beam(at(xx+.073,-.008,-.068),at(xx,-.008,-.128),.016,.016,edgegreen)
   if j%2==0:
    uend=min(2.05,bb*stop*.85,(u0-abs(xx))*.97)
    if uend>.05:A.beam(at(xx,.006,-.31),at(xx,uend/bb,-.58),.147,.162,edgered)
    if uend>1.7:A.rod(at(xx,1.41/bb,-.625),at(xx,min(4.1,bb*stop*.92,u0-abs(xx))/bb,-.87),.106,redwood,8)
    A.beam(at(xx,.002,-.303),at(xx,.009,-.303),.122,.113,paint if j%22!=2 else redwood)
    A.rod(at(xx,.0015,-.303),at(xx,.0025,-.303),.032,cream,6)
  # Solid deck fills the angled hip edges. Disjoint roof slopes meet along the hip.
  for j in range(54):
   def strip(t,u,h):
    x=(u0-bb*t)*(2*u/54-1);return at(x,t,h)
   for k in range(10):
    t=k/10*stop;t1=(k+1)/10*stop
    A.face([strip(t,j,-.034),strip(t,j+1,-.034),strip(t1,j+1,-.034),strip(t1,j,-.034)],tile)
    A.face([strip(t,j,-.298),strip(t1,j,-.298),strip(t1,j+1,-.298),strip(t,j+1,-.298)],redwood)
   for l,r0,c in [(-.098,.10,redwood),(-.148,.05,teal),(-.203,.071,edgered),(-.246,.023,cream),(-.275,.04,blue)]:
    A.beam(strip(0,j,l),strip(0,j+1,l),.21,r0,c)
   for step,h0 in [(1.59,-.6),(2.95,-.78)]:
    A.beam(strip(step/bb,j,h0),strip(step/bb,j+1,h0),.23,.213,edgered)
  for sign in [-1,1]:
   pts=[at(sign*(u0-bb*i*stop/32),i*stop/32,.168) for i in range(33)]
   A.tube(pts,.196,pinegreen,8)
   A.tube([V(p)+V((0,0,.168)) for p in pts],.091,edgegreen,8)
   for i in range(1,32):
    if side==0:A.rod(pts[i],V(pts[i]).lerp(V(pts[i+1]),.081),.205,bluegreen,10)
   if side==0:
    # Sculpted hip ornaments with ceramic bodies, pointed ears, raised tails and paws.
    for j in range(5 if a>15 else 3):
     t=(.84+j*.62)/bb
     if t>stop:continue
     px,py,pz=at(sign*(u0-bb*t),t,.285)
     A.box(px,py,pz,.352,.352,.131,pinegreen,pi/4)
     A.ball((px,py,pz+.23),(.166,.145,.24),bronzetile,10)
     A.ball((px+.114*sign,py-.114,pz+.435),(.139,.132,.123),edgegreen,10)
     A.ball((px+.207*sign,py-.207,pz+.407),(.093,.078,.066),greenware,8)
     for v0e in (-1,1):
      A.rod((px+.116*v0e,py,pz+.34),(px+.137*v0e,py-.07,pz+.063),.053,pinegreen)
      A.rod((px+.084*v0e+.094*sign,py-.067,pz+.482),(px+.11*v0e+.066*sign,py-.02,pz+.623),.055,pinegreen,6,.005)
     A.tube([(px,py,pz+.19),(px-.16*sign,py+.12,pz+.225),(px-.185*sign,py+.18,pz+.4),(px-.15*sign,py+.14,pz+.485)],[.055,.066,.048,.011],bluegreen)
  for mesh,nm in [(M,'瓦垄'),(E,'滴水'),(A,'飞檐')]:
   ob=mesh.finish(name+' · '+nm,(X,Y,0));instance(ob,(X,Y,0),pi)
  del M,E,A
 if not lower:
  T=Mesh()
  def ridge(x,h):return (x,0,z+height*(1+.034*(abs(x)/a)**3)+h)
  n=max(10,int((a-bb)*4.5))
  for j in range(n):
   x0=(a-bb)*(2*j/n-1);x1=(a-bb)*(2*(j+1)/n-1)
   for dz,w0,h,c in [(.18,.61,.33,pinegreen),(.41,.48,.26,greenware),(.566,.671,.109,edgegreen),(.69,.379,.179,green)]:
    T.beam(ridge(x0,dz),ridge(x1,dz),w0,h,c)
   T.rod(ridge(x0,.815),ridge(x1,.815),.172,bluegreen,10)
   T.rod(ridge(x0,.815),ridge(x0+.038,.815),.188,edgegreen,10)
   for sign in [-1,1]:T.ball((x0+.14,.249*sign,ridge(x0,.412)[2]),(.082,.033,.082),edgegreen,8,4)
  for d0 in (-1,1):
   x0=d0*(a-bb);pz=ridge(x0,0)[2]
   h=min(2.3,bb*.21)
   def pt(x,y,z):return (x0+d0*x*h,y*h,pz+h*z+.42)
   T.tube([pt(*p) for p in [(-.24,0,.04),(0,0,.1),(.17,0,.26),(.2,0,.47),(.15,0,.7),(.03,0,.87),(-.13,0,.91),(-.24,0,.84)]],[h*x for x in [.2,.25,.245,.22,.148,.079,.046,.011]],greenware,12)
   for c0 in (-1,1):
    T.ball(pt(-.105,.22*c0,.21),(.115*h,.075*h,.105*h),bluegreen)
    T.ball(pt(-.142,.26*c0,.223),.061*h,edgegreen,8)
    T.tube([pt(-.26,.23*c0,.26),pt(-.108,.24*c0,.341),pt(.06,.234*c0,.403),pt(.163,.119*c0,.68)],[.009*h,.045*h,.041*h,.02*h],edgegreen)
    for j in range(6):
     T.ball(pt(.11,.177*c0,.256+j*.062),(.106*h,.042*h,.044*h),bluegreen,8,4)
   T.tube([pt(-.32,0,.125),pt(-.26,0,.223),pt(-.16,0,.214)],[h*.056,h*.11,h*.085],bluegreen)
   T.rod(pt(.35,0,.5),pt(.46,0,.931),.053*h,bronzetile,8,.009)
  T.finish(name+' · 吻脊',(X,Y,0))
def bracket_set(scale=1):
 m=Mesh()
 def arm(z,length,y,along=False):
  # Cantilevered, stepped upturned arms, bearing ends with inset saddle.
  for sign in [-1,1]:
   points=[(0,-.1),(.62,-.1),(.75,-.064),(.82,0),(.89,.032),(1,.032),(1,.183),(.68,.183),(.66,.126),(0,.126)]
   def p(i,d):
    x,h=points[i]
    return (y+d,length*sign*x,z+h) if along else (length*sign*x,y+d,z+h)
   for j in range(10):m.face([p(j,-.107),p(j,.107),p((j+1)%10,.107),p((j+1)%10,-.107)],teal)
   for i in [-.107,.107]:m.face([p(j,i) for j in range(10)],paint)
   x=length*.87*sign
   block(y if along else x,x if along else y,z+.218,.279)
   for j in range(2):
    dd=.113*(j*2-1)
    if along:m.beam((y+dd,.16*x,z+.067),(y+dd,x,z+.13),.026,.031,cream)
    else:m.beam((.16*x,y+dd,z+.067),(x,y+dd,z+.13),.026,.031,cream)
 def block(x,y,z,w):
  for dz,l,h,c in [(-.045,.7,.08,blue),(.015,.86,.052,cream),(.081,1,.084,edgered)]:
   m.box(x,y,z+dz,w*l,w*l,h,c)
  for i in [-1,1]:
   for j in [-1,1]:m.box(x+i*w*.359,y+j*w*.359,z+.156,w*.295,w*.282,.113,teal)
 block(0,0,-.144,.614)
 arm(.091,.61,0);arm(.081,.765,0,True)
 arm(.406,.89,-.585);arm(.41,1.234,0,True)
 arm(.76,1.143,-1.026);arm(.75,1.56,0,True)
 for s in [-1,1]:
  m.beam((s*.43,-.1,.22),(s*.43,-1.61,.82),.163,.22,edgered)
  m.box(s*.43,-1.6,.834,.187,.13,.22,teal)
  m.box(s*.43,-1.672,.858,.094,.024,.11,gold)
  m.beam((s*.795,-.59,.577),(s*.951,-1.51,.968),.139,.157,teal)
 m.box(0,-1.39,1.068,2.31,.27,.16,edgered)
 m.box(0,-1.385,1.112,2.37,.301,.026,cream)
 return m.finish('三出跳 · 斗栱',uv=True,bev=.009)
def brackethall(X,Y,w,d,z,n,h,k,proto):
 A=Mesh()
 for side in (-1,1):
  for i in range(n*2+1):
   x=w*(i/(2*n)-.5)
   sc=k*(1 if i%2==0 else .868)
   instance(proto,(X+x,Y+side*d/2,z+.1),0 if side<0 else pi,sc)
  for i in range(1,round(d/3)):
   instance(proto,(X+side*w/2,Y+d*(i/round(d/3)-.5),z+.1),side*pi/2,k)
  for out,dz,t,v,m in [(1.475,1.2,.22,.21,teal),(1.43,1.057,.15,.08,edgered),(1.42,.935,.16,.048,cream)]:
   A.box(X,Y+side*(d/2+out*k),z+dz*k,w+.7,t*k,v*k,m)
  for i in range(n):
   mid=X+w*((i+.5)/n-.5);y=Y+side*(d/2+.353*k)
   for j in (-1,1):
    for num in range(3):
     rx=.34*k;rz=.126*k
     xc=mid+j*(.77+num*.52)*k
     ps=[(xc+rx*(1-t/28)*cos(t*.35),y,z+rz*sin(t*.35)) for t in range(28)]
     A.tube(ps,.0185*k,paint if num==1 else cream,4,False)
    for s in [-1,1]:A.beam((mid+j*w/n*.45,y,z+s*.33*k),(mid+j*.25*k,y,z+s*.33*k),.025,.032,paint)
  for i in range(n+1):
   x=X+w*(i/n-.5)
   for j in [-1,1]:
    A.beam((x,y,z-.58*k),(x+j*.81*k,y,z-.342*k),.171,.196,edgered)
    A.beam((x,y+side*.09,z-.57*k),(x+j*.71*k,y+side*.09,z-.34*k),.037,.052,cream)
 A.finish('额枋 · 缠枝',(0,0,0),uv=True)
def roofbuild():
 proto=bracket_set();proto.location=(0,-15,13.36)
 for name,X,Y,w,d,h,n,pl,dbl in [('承运殿 · 十一间',0,0,66,30,10,11,3.36,True),('端礼门',0,-175,52,21,8,9,0,True),('承运门',0,-91,45,17,7.1,7,0,False),('池心榭',155,170+GN,12,9,4.24,3,0,False)]:
  note('瓴瓦',name)
  k=min(1.2,h/7);z=pl+h
  o=D.objects[name]
  remove_canopy(o,z+1.23*k)
  brackethall(X,Y,w,d,z,n,h,k,proto)
  if dbl:
   # Red clerestory band set back behind the first eave.
   m=Mesh();m.box(X,Y,z+2.838*k,w-5*k,d-5*k,3.9*k,red)
   for j in [-1,1]:
    for t,H,c in [(2.87,.18,edgered),(3,.31,blue),(3.231,.085,cream),(3.65,.46,teal),(4.22,.25,edgered)]:
     m.box(X,Y+j*(d/2-2.42*k),z+t*k,w-4.58*k,.24*k,H*k,c)
   m.finish(name+' · 重檐',uv=True)
   tile_roof(name+' · 下',X,Y,w+5.6*k,d+5.6*k,z+1.23*k,h*.57,True,w>60)
   tile_roof(name+' · 上',X,Y,w+.7*k,d+.7*k,z+4.68*k,h*.86,False,w>60)
   brackethall(X,Y,w-5*k,d-5*k,z+3.58*k,n,h,k*.87,proto)
  else:tile_roof(name,X,Y,w+4.2*k,d+4.2*k,z+1.27*k,min(d*.44,h*.8),False,True)
 kill(proto)
roofbuild()
prune(D.objects['彩画 · 门钉 · 细石作'],lambda p,m,f: abs(p.x)>29 and -10.33<p.y<-10.02 and m=='朱漆')
