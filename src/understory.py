"""A shaded, worn approach to the eastern water pavilion. World units are metres."""
def east_garden():
 group('17｜芙蓉与修竹')
 R.seed(528061)
 watercourt=D.objects['回池 · 水道与桥']
 # The original bank uses a separate, very coarse UV map. Read both scans in metres.
 for mt in [m for m in watercourt.data.materials if m.name.startswith('苑囿 · 苔地')]:
  t,old=alter(mt)
  p=t.pos();x,y,z=t.split(p)
  earth=t.img('brown_mud_leaves_01',t.vec('SCALE',p,.51))
  sedge=t.img('grass_ground',t.vec('SCALE',p,.473))
  a=t.noise(p,.529,5,.663,.632);detail=t.noise(p,6.73,4,.631,.56)
  wear=t.op('ABSOLUTE',t.op('SUBTRACT',x,147.0))
  ground=t.op('MULTIPLY',t.remap(wear,.666,2.79,.0,1,True),t.remap(a,.333,.58,.032,.963,True))
  texture=t.mix(ground,earth,sedge)
  surface=t.mix(1,t.mix(.64,texture,t.mix(ground,'584535','454a29')),t.remap(detail,.171,.765,.426,1.307),'MULTIPLY')
  t.set('Base Color',t.mix(1,surface,t.remap(a,.108,.802,.437,1.198),'MULTIPLY'))
  t.set('Roughness',t.remap(a,.218,.728,.503,.892));t.set('Specular IOR Level',.181)
  t.bump(texture,.497,.026,t.bump(detail,.521,.032))
 # Cast against the actual pavilion and keep the steps, low walls and path open.
 C.view_layer.update()
 back=watercourt.matrix_world.inverted()
 from mathutils.bvhtree import BVHTree
 courtBVH=BVHTree.FromPolygons([v.co for v in watercourt.data.vertices],[p.vertices[:] for p in watercourt.data.polygons])
 def free(x,y):
  if abs(x-147.)<1.91 and y<256 or treeblock(x,y):return False
  h,n,i,dt=courtBVH.ray_cast(back@V((x,y,1.69)),V((0,0,-1)),1.75)
  if h is None or i<0 or i>=len(watercourt.data.polygons):return False
  return watercourt.data.materials[watercourt.data.polygons[i].material_index].name.startswith('苑囿 · 苔地')
 def tuft(count,size):
  m=Mesh()
  for i in range(count):
   a=U(0,tau);d=U(.0,size);h=U(.053,.191)
   p=V((d*cos(a),d*sin(a),-.008));c=pick(fresh+tawny[:3])
   for k in range(R.randint(6,13)):
    angle=a+U(-pi,pi);r=h*U(.6,1.43);s=U(.0038,.0091)
    v=V((cos(angle),sin(angle),0));cen=p+v*U(.0,.032)
    w=V((-sin(angle),cos(angle),0))*s
    end=cen+v*U(.39,.96)*r+V((U(-.017,.018),0,r*U(.18,1.041)))
    mid=.623*end+.377*cen-.17*v*r+V((0,0,.229*r))
    g=len(m.v);m.v.extend(map(tuple,[cen-w,cen+w,mid-w*.657,mid+w*.657,end]))
    m.poly((g,g+1,g+3,g+2),c,True);m.poly((g+2,g+3,g+4),c,True)
  return breeze(m.finish('苑草 · 荫生'),.018,1.514,1.812)
 seed=[tuft(R.randint(17,49),U(.18,.438)) for _ in range(7)]
 under=Mesh();n=0
 for j in range(346):
  x=U(133,199);y=U(223,252.34) if x<188.5 else U(227,285)
  if not free(x,y):continue
  f=U(.56,1.56)
  if j%3==1:scan('shrub_02',(x,y,-.051),U(.38,1.22))
  if j%4==1:scan('fern_02',(x,y,-.012),U(.67,1.731))
  for k in range(13):
   r=U(.0,1.86);q=U(0,tau)
   xx=x+f*cos(q)*r;yy=y+f*sin(q)*r
   if not free(xx,yy):continue
   if k<7:instance(pick(seed),(xx,yy,-.004),U(0,tau),f*U(.48,1.26));n+=1
   else:
    l=U(.046,.179)
    curveleaf(under,V((xx,yy,-.001)),l,U(.014,.036),q,U(-.041,.105),pick(tawny),.127,4,.171,-.123)
    if k==12:under.ball((xx,yy,-.009),(U(.039,.103),U(.049,.127),U(.013,.041)),pick([oldstone,mudbank,oldjoint]),7,4)
 # Buttresses start within the lowest bole and taper into pockets of wet litter.
 for name,x,y,sx,sy,sz,alpha,kind in json.loads((root/'records/planting.json').read_text(encoding='utf8')):
  if not (122<x<209 and 210<y<301 and free(x,y)):continue
  for k in range(R.randint(5,11)):
   a=alpha+k*2.396+U(-.48,.48);l=U(.68,1.571)*sx
   d=V((l*cos(a),l*sin(a),0));u=V((-sin(a),cos(a),0));p=V((x,y,.0))
   pts=[p+v*d+V((0,0,w*sz))+u*U(-.061,.065) for v,w in [(0,.42),(.15,.109),(.34,.069),(.56,.026),(.84,.009),(1,-.041)]]
   under.tube(pts,[sx*z for z in (.153,.142,.097,.054,.03,.012)],bark3,9)
   under.tube([pts[2],pts[3]+u*.151,pts[4]+u*.44-V((0,0,.047))],[.061,.028,.009],bark3,7)
   if k%2:scan('fern_02',tuple(p+.33*d),U(.48,1.52))
  for j in range(112):
   a=U(0,tau);d=U(.29,2.24)
   p=V((x+d*cos(a),y+d*sin(a),.002))
   curveleaf(under,p,U(.037,.177),U(.016,.044),U(0,tau),U(-.046,.17),pick(tawny),U(-.44,.37),5,.19,-.183)
 for o in seed:kill(o)
 if under.f:under.finish('苑地 · 根盘与落叶',uv=True)
 note('Garden understorey',n)
east_garden()
