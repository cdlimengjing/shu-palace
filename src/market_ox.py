"""A small working ox tethered between two awnings, away from the ceremonial
route. The lowered head and live rope target the same sheaf of cut fodder."""
def market_ox():
 group('59b｜铺边 · 牵牛歇脚')
 R.seed(3917)
 # Leave the east edge of the food counter and its upright clear. The nose
 # and trough do not reach the path of the woman shopping for produce.
 origin=V((29.599,-248.263,.0));angle=1.374
 global_up=RZ(angle)
 ox=obj('早市 · 黄牛',pos=origin,angle=angle)
 f0=list(range(-2,149,2))
 def low(f):
  t=(f-1)/24
  return max(.0,min(1.,.014+.905*swell(t,1.751,.91)+.171*swell(t,1.021,.4)+.97*swell(t,4.967,.902)+.124*swell(t,4.5,.37)))
 def shift(f):
  t=f/24;u=low(f)
  return V((.023*smooth(u),.017*sin(t*1.71),.035+.004*sin(2.68*t))),Euler((.012*sin(t*1.71),.024*u,.0069*sin(1.91*t))).to_matrix()
 def poll(f):
  t=f/24;u=low(f);nibble=sin(7.33*t+.27)
  angle=.153*sin(t*2.591)+.243*swell(t,2.976,.621)-.197*swell(t,.114,.311)
  p=V((.803+.088*sin(u*pi*.829),.059*sin(3.62*t)+.119*angle,1.13-.318*u-.018*nibble))
  return p,RZ(angle)@RY(.622+.381*u+.056*nibble-.043*cos(t*2.147))@RX(.033*cos(t*4.07))
 body=hkeys(obj('牛 · 躯干',parent=ox),f0,shift)
 head=hkeys(obj('牛 · 低头',parent=body),f0,poll)
 bridle=animal_head(head,True,f0)
 # Central tuft between the horn bases and the independent soft ears.
 m=Mesh()
 for j in range(357):
  v=U(-1,1);r=U(-.103,.103)
  a=U(.037,.091);curl=U(.0021,.022);p=U(0,6.26);c=U(.002,.0042)
  u=-.053+.057*v
  h=.121-.026*abs(r/.116)**2+U(-.012,.008)
  pts=[]
  for t in np.linspace(0.,1.,8):
   dx=a*t+curl*.31*sin(p+t*3.47);dy=.0148*sin(t*3.841+p)+.018*t*cos(p)+.0073*t
   dz=.0347*sin(t*2.336)-.016*(1-t)-.0297*t*t
   pts.append((u+dx,r+dy,h+dz+curl*.37*cos(4*t+p)))
  m.tube(pts,np.linspace(c,.00023,len(pts)),pick([hide2,hide,hide,hide3]),4,False)
 m.finish('牛 · 额心卷毛',parent=head)
 def rib_shape(v,p,a):
  v.y*=1.-.163*swell(p.x,-.405,.122)*swell(v.z,.98,.191)+.034*cos(4*a)
  v.z+=.044*swell(p.x,.29,.161)*max(sin(a),0)**4
  return v
 m=Mesh()
 ribs=[(-.799,.992,.061,.09),(-.754,.959,.14,.21),(-.667,.964,.223,.264),(-.539,.96,.261,.284),(-.373,.925,.265,.293),(-.261,.883,.283,.316),(-.094,.849,.307,.344),(.053,.837,.325,.363),(.197,.863,.312,.376),(.302,.902,.286,.388),(.376,.919,.252,.37),(.428,.878,.227,.351),(.495,.864,.178,.301),(.538,.893,.132,.216),(.57,.841,.069,.118)]
 ellipse(m,[(x,0,z,w,d,0) for x,z,w,d in ribs],hide,44,3,rib_shape)
 chest=m.finish('牛 · 胸肋',parent=body)
 def neck(f):
  u=low(f);p,r=poll(f);x,y,z=p
  m=Mesh()
  a=[(.257,0,.889,.153,.247,-.037),(.346,0,.951,.226,.284,-.16),(.444,.09*y,.942-.056*u,.202,.282,-.187+.467*u),(.521,.29*y,.982-.14*u,.176,.233,-.259+.599*u),(.639,.594*y,1.023-.215*u,.149,.206,-.311+.66*u),(x-.079,.84*y,z-.063+.072*u,.122,.167,-.364+.562*u),(x-.026,y,z-.025,.087,.097,-.153+.316*u)]
  def fold(v,p,a):
   v.z-=(.061-.017*sin(p.x*63.17))*max(0,-sin(a))**8
   v.y*=1+.043*sin(57*(v.x+v.z*.149))
   return v
  ellipse(m,a,hide,26,3,fold)
  return m
 neckskin=capture('牛 · 颈褶',body,f0,neck)
 feet=[]
 ground=[]
 for side in (-1,1):
  for fore in (False,True):
   name=('左' if side>0 else '右')+('前' if fore else '后')
   x=.382+.066*side if fore else -.503-.083*side
   y=side*(.168 if fore else .179)
   w=global_up@V((x,y,0))+origin;z=stall_z(w.x,w.y,.041)
   p=V((x,y,z-.0012))
   ground.append([name,*[float(v) for v in (w.x,w.y,z)]])
   hoof_mesh(True).finish('牛 · 蹄 '+name,pos=p,parent=ox,angle=.085*side-.037)
   def limb(f):
    m=Mesh();base,r=shift(f)
    def top(u,z):return base+r@V((u,side*.143,z))
    k=p+V((-.024,.0,.148))
    if fore:
     mid=V((.387+.044*side,y,.414))
     pts=[(top(.344,.96),.128,.147),(top(.362,.832),.129,.16),(top(.347,.694),.094,.122),(top(.339,.628),.08,.103),(mid+Zaxis*.089,.051,.069),(mid,.052,.063),(mid.lerp(k,.337),.039,.044),(mid.lerp(k,.776),.037,.04)]
    else:
     mid=V((-.583-.05*side,y,.487))
     pts=[(top(-.537,1.106),.133,.152),(top(-.55,.961),.151,.194),(top(-.489,.779),.131,.159),(top(-.445,.703),.102,.122),(top(-.484,.611),.08,.109),(mid,.051,.067),(mid.lerp(k,.201),.043,.054),(mid.lerp(k,.677),.036,.04)]
    pts.extend([(k,.046,.054),(p+Zaxis*.063,.05,.061)])
    ellipse(m,[(*a,r,d,pi/2) for a,r,d in pts],hide,18,2)
    return m
   feet.append(capture('牛 · 腕胫 '+name,ox,f0,limb))
 seamless(True,ox,shift,chest,neckskin,feet,f0,bind=3)
 follower_tail(body,True,(-.708,0,1.137),f0[::2])
 # The animal is tethered to a dedicated post rather than the thin shade pole.
 nail=V((.862,.741,.948))
 def hold(f):
  p,r=shift(f);q,h=poll(f)
  return p+r@(q+h@bridle)
 def mouth(f):
  p,r=shift(f);q,h=poll(f)
  return p+r@(q+h@V((.423,.0,-.092)))
 harness_morph(ox,f0,hold,lambda f:nail,'牛 · 歇缰',.217,.0083)
 M=Mesh();wood=hp('雨痕老木');board=hp('杉木横板');beam=hp('楠木')
 M.tube([(.858,.735,.016),(.856,.745,.62),(.862,.741,.954),(.862,.741,1.026)],[.061,.053,.048,.045],wood,10)
 for j in range(5):rope_loop(M,nail-Zaxis*(.013*j),Zaxis,.051,.0076,twist)
 M.tube([nail-Zaxis*.064,nail+V((-.097,.032,-.169)),nail+V((-.129,.051,-.289)),nail+V((-.087,.068,-.321)),nail+V((-.037,.04,-.271)),nail-Zaxis*.039],.0074,twist,7)
 lowpoints=np.array([mouth(f)[:] for f in f0 if low(f)>.783])
 middle=np.mean(lowpoints,0);xc,yc=middle[:2];zc=lowpoints[:,2].min()
 # Two planks of a small feed box above a bed of straw, underslung on battens.
 for u in (-1,1):
  for v in (-1,1):M.box(xc+.154*u,yc+.277*v,zc*.46,.052,.065,zc*.88,wood)
  M.box(xc+u*.208,yc,zc-.127,.033,.672,.168,board,(0,u*.167,0))
  M.box(xc,yc+u*.339,zc-.137,.449,.032,.176,wood)
  M.box(xc+.151*u,yc,.141,.048,.657,.033,wood)
 M.box(xc,yc,zc-.191,.398,.676,.024,board)
 food=[straw,rush,twist,hp('叶脉 · 5'),hp('叶脉 · 3'),hp('叶脉 · 10')]
 for j in range(951):
  u,v=U(-.158,.158),U(-.288,.288)
  zz=zc-.081+U(-.082,.045)+.056*max(0,1.-(u/.16)**2-(v/.302)**2)
  alpha=U(0,tau);r=U(.023,.077)
  P=V((xc+u,yc+v,zz));axis=V((r*cos(alpha),r*sin(alpha),U(-.047,.064)))
  M.tube([P-axis,P+Zaxis*U(.001,.035),P+axis],[.0013,.0043,.0017],pick(food),4,False)
 for j in range(182):
  x=U(.61,1.297);y=U(-.417,.576)
  P=origin+global_up@V((x,y,0));z=stall_z(P.x,P.y,.04)
  M.tube([(x,y,z+.0018),(x+U(-.025,.025),y+.037,z+.0031),(x+U(-.053,.052),y+.056,z+.005)],.0016,pick(food),4,False)
 M.finish('牛 · 旧木草槽与拴柱',uv=True,parent=ox)
 herd_log['motion']['ox']=dict(origin=origin[:],angle=angle,feet=ground,fodder=[float(xc),float(yc),float(zc)],muzzleMovement_m=round(max(mouth(f).z for f in f0)-zc,4),lowPoints=[f for f in f0 if low(f)>.86])
 note('OX',herd_log['motion']['ox'])
 return ox
