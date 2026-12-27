"""Shops along the southern bank. Stalls face the palace with a lane between them and the river."""
R.seed(35483)
group('18｜南岸商肆')
def fabric(n,c,fine=False):
 t=Shader(n,c,.642)
 d=t.pbr('rough_linen',.53 if fine else .782,c,(.09,.49),(.48,.83),.26,'BOX')
 t.set('Sheen Weight',.163 if fine else .274);t.set('Sheen Tint',col(c))
 if fine:
  q=t.tex();a=t.noise(t.vec('MULTIPLY',q,(51,86,16)),3.16,3,.68,.18)
  h=t.noise(t.vec('MULTIPLY',q,(4.64,7.3,1.61)),1.347,4,.59,.266)
  ww=t.op('MULTIPLY',t.remap(a,.153,.814,.586,1.31),t.remap(h,.208,.745,.657,1.17))
  t.set('Base Color',t.mix(1,d,ww,'MULTIPLY'))
  t.bump(a,.383,.0013,t.bs.inputs['Normal'].links[0].from_socket)
  t.set('Specular IOR Level',.229)
 return t.m
cloths=[fabric('篷布'+str(i),c) for i,c in enumerate(['c1a16b','765239','a07c57','4b6367','c6ac8e','807e63','a65d3c'])]
reed=surface('篾条','ac773e','medieval_wood',.61,.51,(.39,.62),.25,'BOX')
reed2=grain('青篾','847137',.46,.145,(2,2,.37))
twine=grain('棕绳','967444',.76)
coals=grit('火膛','26231f',.68)
stove=grit('泥炉','544435',.87)
supper=material('蒸饼','e9d6ac',.6)
porcelain=material('青瓷','98a496',.245)
crock=material('褐釉','523521',.248)
paper=grain('皮纸','e4c99d',.73,.12)
blackoil=grain('油松烟','181512',.46,.163)
veg=[leafmat('菜叶 · '+str(i),c,.17,.43) for i,c in enumerate(['6d812c','53682b','6e8a33','395632','6a732e','3f691d','6b7333'])]
whiteveg=material('菜梗','c8cf8d',.58)
glow=Shader('油灯火','fd9528',.32);glow.set('Emission Color',(1,.29,.034,1));glow.set('Emission Strength',8.2);glow=glow.m
def vase(m,p,h,d,c,kind=0):
 profile=[
 [(.56,0),(.64,.016),(.65,.043),(.63,.058),(.86,.33),(.993,.58),(1,.682),(.938,.758),(.824,.805),(.69,.848),(.542,.884),(.54,.95),(.59,.959),(.59,.992),(.536,.999),(.49,.98),(.48,.88),(.57,.76),(.79,.641),(.5,.12)],
 [(.32,0),(.36,.04),(.35,.2),(.56,.277),(.799,.49),(.96,.71),(1,.95),(1.02,.981),(.958,1),(.91,.765),(.754,.53),(.46,.32),(.209,.29)],
 [(.769,0),(.81,.04),(.84,.48),(.941,.75),(.9,.91),(.87,.92),(.87,.97),(.9,.986),(.85,1),(.81,.984),(.82,.917),(.752,.08)]][kind]
 m.lathe(p,[(r*d,z*h) for r,z in profile],c,28)
def basket(m,p,r=.243,h=.233):
 x,y,z=p
 for j in range(34):
  a=tau*j/34
  def pt(w,k):return (x+r*cos(a)*w,y+r*sin(a)*w,z+k*h)
  m.tube([pt(.12,.008),pt(.71,.012),pt(.84,.201),pt(1,1)],(.006,.008,.006,.005),reed if j%3 else reed2,5)
 m.lathe(p,[(r*.692,.002),(.749*r,.022),(.836*r,h*.216),(.989*r,h),(.971*r,h),(.801*r,h*.21),(.66*r,.031)],wood,34)
 for j in range(max(2,round(h/.014))):
  t=(j+1)/round(h/.014)
  u=.776+.221*t
  m.lathe(p,[(r*u,h*t-.006),(r*u+.002,h*t-.003),(r*u+.001,h*t+.004)],reed if j%4!=0 else reed2,34,cap=False)
 m.lathe(p,[(r-.015,h-.021),(r+.007,h-.018),(r+.008,h-.008),(r,h+.001),(r-.012,h+.002),(r-.015,h-.021)],reed,40,cap=False)
def dough(m,p,r):
 x,y,z=p
 m.lathe(p,[(.74*r,0),(.91*r,.227*r),(1*r,.716*r),(.97*r,.89*r),(.75*r,1.108*r),(.44*r,1.316*r),(.22*r,1.273*r)],supper,14)
 for a in arange(8):
  m.tube([(x+cos(a)*r*.687,y+sin(a)*r*.687,z+r*1.135),(x+cos(a+.26)*r*.45,y+sin(a+.26)*r*.45,z+r*1.311),(x+cos(a+.45)*.18*r,y+sin(a+.45)*.18*r,z+r*1.381)],[.002,.007,.004],supper,5)
def steamer(m,x,y,z,r,n):
 for i in range(n):
  h=z+.119*i
  m.lathe((x,y,h),[(r-.013,0),(r,.012),(r,.099),(r-.009,.112),(r-.009,.124),(r-.023,.124),(r-.026,.022)],reed,48)
  for j in [0,1]:
   v=h+.018+j*.064
   m.lathe((x,y,v),[(r,.0),(r+.005,.003),(r+.006,.008),(r,.01)],reed2,48,cap=False)
  for a in arange(8):
   for j in [-1,1]:
    u=a+.037*j
    m.rod((x+(r+.004)*cos(u),y+(r+.004)*sin(u),h+.019),(x+(r+.004)*cos(u),y+(r+.004)*sin(u),h+.084),.0025,twine,5)
 for j in range(3):
  for a in arange(max(1,j*6)):
   rr=(r-.057)*j*.5
   dough(m,(x+cos(a)*rr,y+sin(a)*rr,h+.079),U(.037,.047))
def cabbage():
 m=Mesh()
 m.ball((0,0,.06),(.048,.046,.089),whiteveg,9)
 for i in range(15):
  a=2.39*i;d=(i+1)/15
  start=V((.02*cos(a),.02*sin(a),.007))
  p=start+V((cos(a)*d*.042,sin(a)*d*.042,.08))
  m.tube([start,p,p+V((.036*d*cos(a),.036*d*sin(a),.071))],[.013,.021,.005],whiteveg,6)
  curveleaf(m,p,.16+U(-.042,.058),U(.037,.066),a,U(1.27,1.63)-d*.91,pick(veg),U(-.79,.77),5,.63,.58,U(-.38,.38))
 return m.finish('小菘菜')
cabbages=[cabbage() for _ in range(3)]
def make_lane():
 # Staggered slabs in a gentle crossfall. At the awning line old mud and joints stay darker.
 m=Mesh();m.box(45,-246.64,-.086,74,7.51,.19,dark)
 for j in range(15):
  y=-243.126-j*.485
  x=21.85+U(-.26,.27)
  while x<76:
   w=U(.475,1.226);g=.018 if j<12 else .021
   z=.048+U(-.003,.003)-.0029*abs(j-6)
   if hypot((x+w*.5-42.96)*.817,y+248.77)>.54:
    m.box(x+w/2,y,z-.047,w-g,.481-U(.003,.011),.094,road,U(-.005,.005))
   x+=w
 for j in range(89):
  m.box(22.5+.633*j,-249.39,.061,.611,.31,.131,stone)
  if j%5!=0:m.box(22.5+.633*j,-249.09,.026,.617,.26,.084,slate)
 for j in range(67):m.box(22.75+.796*j,-243,.037,.775,.05,.072,slate)
 m.finish('市面铺石',uv=True,bev=.010)
 # Mud and chaff trapped in joints, leaves blown beneath the eaves.
 m=Mesh()
 for i in range(676):
  x=U(21.8,52);y=pick([U(-249.43,-248.26),U(-245,-242.93),U(-249.12,-242.94)])
  if x<22.2:continue
  r=U(.003,.044);a=U(0,tau);z=.049-.00263*abs((y+243.126)/.485+6)
  if i%3:curveleaf(m,(x,y,z+.002),r*3.42,r*.73,a,U(-.033,.06),pick(tawny),.085,4,.132,.31,U(-.15,.15))
  else:m.ball((x,y,z),(r,r*.74,r*.289),pick([oldstone,slate,soil,grays[1]]),6,3)
 for i in range(94):
  x=U(22.3,51.7);y=pick([-248.914,-243.024,-243.868,-247.26])
  for j in range(6):curveleaf(m,(x+U(-.055,.058),y,.013),U(.054,.146),.0044,U(0,tau),U(.45,1.55),pick(fresh),0,4,.596)
 m.finish('街沿 · 风扫叶',uv=True)
 for i in range(89):
  x=U(21.9,51.8);y=pick([-248.946,-243.025])
  scan('grass_bermuda_01',(x,y,.034),U(.78,1.79))
 M=Mesh()
 for q in range(21):
  a=q*2.39;u=U(.32,.87);x=42.96+cos(a)*u;y=-248.77+sin(a)*u
  M.ball((x,y,.007),(U(.1,.32),U(.083,.227),U(.087,.194)),pick([soil,oldstone,slate]),8,4)
  scan('fern_02',(x,y,.033),U(.291,.716))
 M.finish('树池',uv=True)
def canopy(x,y,w,d,h,c,lean=.29):
 m=Mesh();p=U(.0,4)
 def a(u,v):
  return (x+(u-.5)*w,y+v*d+.036*sin(u*12+p)*v,h-lean*v-.097*sin(pi*v)-.086*sin(pi*u)*v+.019*sin(u*73+p)+.009*cos(u*125+v*.84)+.045*cos(u*6.42+v*.86))
 m.grid([[a(i/70,k/16) for i in range(71)] for k in range(17)],c,True)
 for u in [0,1]:
  start=V(a(u,1));m.rod(tuple(start),tuple(start-V((.0,-.07,h-lean-.079))),.034,reed2,10,.049)
  m.tube([a(u,j/18) for j in range(19)],.0094,twine,5)
  m.rod(a(u,0),a(u,1),.025,reed,9)
  for j in range(6):m.rod(tuple(start-V((0,0,j*.012))),tuple(start-V((0,0,j*.012+.011))),.041,twine,7)
 m.tube([a(j/38,1) for j in range(39)],.017,reed2,6)
 for i in range(25):
  u=i/25;v=(i+1)/25
  pts=[]
  for j in range(5):
   t=j/4;pts.append([(a(s,1)[0],a(s,1)[1]+.013*sin(i+u+t*2),a(s,1)[2]-t*(.121+.021*cos(i))) for s in (u,u+.02,v)])
  m.grid(pts,c,True)
 o=m.finish('檐下布幌',uv=True);breeze(o,.013,2.32,2.2)
def shutters(m,x,y,z,w,h,style):
 # Folding counter shutters, lattice with oiled paper and pegged ends.
 if not style:
  m.box(x,y-.072,z,w,.053,h,paper)
  for j in range(6):m.box(x+w*((j+.5)/6-.5),y,z,.023,.046,h,wood)
  for j in range(10):m.box(x,y+.006,z+h*((j+.5)/10-.5),w,.037,.021,wood)
 else:
  for j in range(5):m.box(x+w*((j+.5)/5-.5),y,z,w*.191,.061,h,pick([timber,boards,wood]))
  for j in [-1,1]:m.box(x,y+.041,z+j*h*.324,w-.02,.046,.083,wood)
 for i in [-1,1]:
  m.box(x+i*w*.486,y+.013,z,.057,.085,h,ebony)
  m.box(x,y+.023,z+i*h*.48,w,.081,.056,timber)
def facade(x,w,h,floors,ident):
 m=Mesh();y=-250.51;high=h+2.5*(floors-1);tile_m=pick(grays)
 m.box(x,y-3,.024,w-.021,8.32,.361,slate);m.box(x,y+.828,.241,w-.02,.71,.142,stone)
 m.box(x,y-6,high*.5,w,.301,high,lime)
 for s in (-1,1):
  m.box(x+s*(w*.5-.117),y-3,high/2,.21,6.14,high,lime)
  m.box(x+s*(w*.5-.147),y,high/2,.291,.272,high+.14,wood)
 for i in range(4):
  u=x+(w-.28)*(i/3-.5)
  m.rod((u,y,.32),(u,y,high+.21),.127,timber,12)
  m.lathe((u,y,.204),[(.2,0),(.2,.19),(.156,.26),(.171,.29),(.141,.34)],stone,12)
  m.beam((u,y,.681+high-.96),(u,y+1.342,high-.296),.163,.211,wood)
  m.beam((u,y,high-.939),(u,y+.76,high-.323),.084,.121,timber)
  m.box(u,y+.211,high-.327,.193,2.76,.216,timber)
  m.box(u,y+.506,high-.439,.31,.238,.12,wood)
  m.box(u,y+.814,high-.44,.31,.186,.14,wood)
 for i in range(3):
  w0=(w-.28)/3;x0=x+w0*(i-1)
  if i!=1:
   m.box(x0,y,.637,w0,.144,.878,wood)
   for k in range(11):m.box(x0+w0*((k+.5)/11-.5),y+.087,.65,w0/11-.006,.061,.813,pick([boards,wood,timber]))
   m.box(x0,y+.18,1.079,w0+.13,.58,.123,boards)
   if ident%3==i:
    for j in [-1,1]:shutters(m,x0+j*w0*.24,y+.21,1.851,w0*.469,1.421,True)
   else:
    for j in range(8):
     r=U(.063,.142)
     vase(m,(x0+U(-w0*.35,w0*.35),y+.21,1.14),r*1.86,r,pick([crock,porcelain,stove]))
   m.box(x0,y,2.761,w0,.189,.299,timber)
   for j in range(10):m.box(x0+w0*(j/10-.5),y+.096,2.76,.039,.014,.226,reed)
  else:
   m.box(x0,y-.167,.239,w0,.383,.291,timber)
   m.box(x0,y-3.52,1.641,w0*1.82,.105,2.993,blackoil)
   for j in range(5):m.box(x0+w0*.407-j*.079,y-.276,1.44,.071,.778,2.3,pick([wood,timber]))
  if floors>1:
   m.box(x0,y,3.28,w0,.19,.579,lime)
   for j in [-1,1]:shutters(m,x0+j*w0*.239,y+.106,4.374,w0*.457,1.582,(ident+j)%3==0)
 for z in [h-.213,high-.136]:m.box(x,y,z,w,.318,.316,wood)
 for s in [-1,1]:
  def roofpt(u,t):return (x+u,y-3.42+s*5.1*t,high+1.631*(1-t)**1.434-.199*t+.071*(u*2/w)**8*t)
  for i in range(7):
   m.face([roofpt(u,t) for u,t in [(-w/2,i/7),(w/2,i/7),(w/2,(i+1)/7),(-w/2,(i+1)/7)]],tile_m)
  n=round(w/.174)
  for i in range(n):
   u=w*((i+.5)/n-.5)
   m.tube([roofpt(u,j/10) for j in range(11)],.055,pick(grays),7)
   if s==1:
    m.rod((u+x,y-.29,high+.114),(x+u,y+1.636,high-.283),.055,timber,7)
    for j in range(8):m.box(u+x,y+1.58-.169*j,high-.238+j*.033,.171,.162,.041,wood)
  m.box(x,y-3.42+s*5.01,high-.234,w+.038,.171,.189,ebony)
 m.box(x,y-3.42,high+1.673,w+.16,.264,.231,tile_m)
 if floors==2:
  for j in range(3):
   m.box(x,y+.58+j*.32,3.135-j*.119,w,.377,.115,grays[0],(-.325,0,0))
   m.box(x,y+.58+j*.32,3.066-j*.119,w,.357,.058,timber,(-.325,0,0))
  for k in range(18):
   m.beam((x+(k/17-.5)*w,y,3.182),(x+(k/17-.5)*w,y+1.35,2.79),.086,.079,timber)
 m.finish('沿河木铺 · %d'%ident,uv=True,bev=.0035)
 # Suspended wooden tablet and cloth tassel, no invented signage.
 m=Mesh();u=x+w*.383
 m.rod((u,y+.14,2.816),(u,y+1.744,2.745),.05,wood,9)
 for v in [.971,1.45]:m.rod((u,y+v,2.781),(u,y+v,2.41),.0093,twine,6)
 m.box(u,y+1.21,2.31,.063,.665,.366,timber)
 for z in [2.141,2.482]:m.box(u,y+1.21,z,.089,.704,.033,wood)
 for v in [.898,1.526]:m.box(u,y+v,2.314,.089,.034,.361,wood)
 m.finish('市招木匾',uv=True,bev=.0045)
def bench(m,x,y,w,d,h):
 for s in (-1,1):
  for t in (-1,1):m.box(x+s*(w/2-.11),y+t*(d/2-.068),h*.498,.087,.082,h*.99,timber)
  m.box(x+s*(w/2-.11),y,h-.133,.106,d-.042,.127,wood)
  m.box(x+s*(w/2-.11),y,.21,.055,d-.04,.063,timber)
  m.box(x,y+s*(d/2-.072),h-.112,w-.032,.061,.083,wood)
 for j in range(4):m.box(x,y+((j+.5)/4-.5)*d,h-.021,w,d/4-.009,.042,pick([boards,timber]))
def stall(x,y,h,kind,w=2.31):
 m=Mesh();bench(m,x,y,w,.726,h)
 if kind==0:
  for j in [-1,1]:
   u=x-.46+j*.33;z=h+.351
   m.lathe((u,y,h),[(.268,0),(.288,.172),(.286,.287),(.221,.356)],stove,28)
   m.lathe((u,y,h),[(.236,.306),(.275,.346),(.288,.365),(.273,.37),(.233,.342)],iron,34)
   steamer(m,u,y,z,.253,2 if j==-1 else 1)
   scan('wooden_bucket_01',(u,y+.055,.037),.871)
  for j in range(4):vase(m,(x+.313+j*.173,y+.06,h),U(.074,.208),.082,pick([crock,porcelain]),1)
  vase(m,(x+.873,y-.183,h),.347,.145,crock,2)
  for j in range(25):
   a=U(0,tau);m.rod((x+.873+.052*cos(a),y-.183+.052*sin(a),h+.176),(x+.873+.184*cos(a),y-.183+.184*sin(a),h+U(.43,.61)),.0042,reed,5)
 elif kind==1:
  for j in (-1,0,1):
   u=x+j*.697;basket(m,(u,y,h),.287,.155)
   for k in range(14):
    a=k*2.398;r=sqrt(k/14)*.208
    xx=u+r*cos(a);yy=y+r*sin(a);z=h+.091+.11*(1-k/14)+U(-.016,.014)
    if j>0:instance(pick(cabbages),(xx,yy,z-.04),(.41*sin(a),.388*cos(a),a),U(.69,1.16))
    else:scan('food_pomegranate_01' if j==-1 else 'food_pears_asian_01',(xx,yy,z),U(.9,1.18) if j<0 else U(1.44,1.89))
  for j in range(5):
   u=x-.96+.495*j
   if j%2==1 or y>-248.32:continue
   basket(m,(u,y+.54,.043),.224,.29)
   for k in range(8):
    a=k*2.397;instance(pick(cabbages),(u+.13*cos(a),y+.54+.13*sin(a),.269),(.71*sin(a),.71*cos(a),a),1.16)
 else:
  for i in range(7):
   r=U(.095,.151);vase(m,(x+w*((i+.5)/7-.5),y+U(-.186,.18),h),r*U(1.51,2.57),r,pick([porcelain,crock,wood]),pick([0,1,2]))
  for i in range(3):
   scan('wicker_basket_01',(x-.51+i*.418,y,.055),1.14)
   scan('food_ginger_01',(x-.51+i*.418,y,.136),.93,(1.322,0,U(-.4,.4)))
 m.finish('摊头 · '+['早食','果蔬','陶器'][kind],uv=True)
make_lane()
for i,(x,w,h,f) in enumerate([(25.8,7.45,3.31,2),(33.27,7.21,3.28,1),(40.117,6.32,3.04,2),(46.91,7.11,3.38,1),(54.16,7.26,3.23,2),(61.79,7.81,3.13,1),(69.58,7.48,3.61,1)]):
 facade(x,w,h,f,i)
 if i in (0,1,2,3,5):canopy(x+.46,-249.77,w*.72,2.12,U(2.71,2.91),cloths[[1,3,0,4,3,2][i]])
stall(46.644,-248.17,.717,0)
stall(40.045,-247.922,.682,1)
stall(34.87,-247.711,.669,2)
stall(31.316,-248.341,.684,1)
stall(26.05,-248.129,.683,0)
for i in range(8):
 m=Mesh()
 x=24.5+i*3.48;y=-249.456
 vase(m,(x,y,.082),U(.361,.718),U(.162,.32),crock,pick([0,2]))
 m.finish('贮水壶',uv=True)
for o in cabbages:kill(o)
for x in [46.74,40.72,32.13]:
 light('铺内浅照',(x,-248.66,2.58),(x,-247.51,.69),27,1.61,(1,.673,.409))
 light('雨光入棚',(x+.81,-245.43,3.2),(x,-248.41,1.13),118,3.4,(.91,.935,1))
# Smaller stalls on the opposite side of the central avenue.
M=Mesh()
for sign in [-1,1]:
 for i in range(6 if sign<0 else 2):
  x=sign*((27 if sign<0 else 79)+i*11.26);y=-256.46
  hut(M,x,y,5.51,6.29,U(4.11,6.85),pick(grays),pick([lime,timber]),False,2)
  if i%3!=1:
   canopy(x,-250.73,7.77,2.388,2.802,pick(cloths))
   bench(M,x,-249,3.5,.743,.734)
 for j in range(12):
  if j in (1,4,7,10):continue
  x=sign*(21.984+U(-1.18,1.28));y=-279-j*11.38
  hut(M,x+sign*6,y,4.58,5.26,U(2.98,6.75),pick(grays),pick([lime,wood]),True,1)
  if j%3!=1:
   M.box(x,y,2.42,4.63,6.88,.107,pick(cloths),(.0,-.141*sign,.0))
   for dx in (-1.97,1.97):
    for dy in (-2.79,2.79):M.rod((x+dx,y+dy,0),(x+dx,y+dy,2.52+dx*.14*sign),.075,wood,7)
   bench(M,x,y,2.5,1.13,.736)
M.finish('过街檐下',uv=True)
