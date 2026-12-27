R.seed(2971)
group('17｜芙蓉与修竹')
garden0=set(G.objects)
culm=[grain('竹竿 · '+str(i),c,.42,.12,(6,6,.5)) for i,c in enumerate(['526031','69713b','70733a','666136','41502d'])]
petals=[leafmat('芙蓉 · '+str(i),c,.363,.412) for i,c in enumerate(['ffe8e0','fbbec2','e68497','a3314c','fff0e4','ffa5bd'])]
pollen=grain('花药','efbb56',.63)
def flower(m,pt,r,ang,alt,pink=False):
 norm=V((cos(ang)*cos(alt),sin(ang)*cos(alt),sin(alt)))
 rot=norm.to_track_quat('Z','Y').to_matrix()
 def F(x,y,z):return tuple(pt+rot@V((x*r,y*r,z*r)))
 for a in arange(5):
  a+=U(-.065,.065);margin=U(.91,1.15);sl=U(.0,.17);c=pick([petals[1],petals[2],petals[5]]) if pink else pick([petals[0],petals[4],petals[1]])
  for i in range(10):
   u=i/10;s=(i+1)/10
   row=[]
   for t in [u,s]:
    row0=[]
    for j in range(10):
     v=j/4.5-1
     b=a+v*(.262+.639*t**.665)+.237*t
     rad=.047+t*margin*(1-.294*abs(v)**2.42+.037*sin(v*12+4*a))
     z=.48*t**.57+sl*t-.259*t**2+.133*v*v*t+.171*t*v+.042*t*sin(v*14+5*a)
     row0.append(F(cos(b)*rad,sin(b)*rad,z))
    row.append(row0)
   m.grid(row,petals[3] if i<2 else (petals[2 if pink else 5] if i==2 else c),True)
  m.tube([F(.07*cos(a),.07*sin(a),-.19),F(.21*cos(a),.21*sin(a),-.05),F(.29*cos(a),.29*sin(a),.01)],[r*.058,r*.079,r*.001],shoot,5)
 m.rod(F(0,0,.0),F(.017,-.057,.589),r*.042,petals[4],8,r*.029)
 for j in range(26):
  a=2.397*j;rho=U(.039,.119)
  m.ball(F(rho*cos(a),rho*sin(a)-.052,.299+j*.0118),r*U(.023,.041),pollen,5,3)
 for a in arange(5):m.ball(F(.05*cos(a),.05*sin(a)-.059,.605),.036*r,petals[3],6,4)
def hibiscus(short=False):
 m=Mesh()
 def leaf(p,a,sz):
  ax=V((cos(a),sin(a),U(-.57,.47)))*sz
  cross=V((-sin(a),cos(a),U(-.64,.64)))*sz
  d=p+ax*.329;mid=d+ax*.47
  m.rod(p,d,.0024,shoot,5,.0018)
  c=pick(fresh)
  def pt(t,u,v):
   return tuple(d+t*ax+u*cross+V((0,0,v*sz)))
  for i in [-1,1]:
   outline=[(0,0,0),(-.087,.246,.077),(-.042,.41,.092),(.099,.324,.092),(.137,.442,.106),(.405,.529,.061),(.359,.337,.093),(.482,.37,.08),(.792,.409,.034),(.654,.183,.073),(.781,.147,.04),(1,0,-.114)]
   border=[pt(t,u*i,h+U(-.021,.022)) for t,u,h in outline]
   for j in range(len(border)-1):
    vs=[tuple(mid),border[j],border[j+1]]
    m.face(vs if i<0 else vs[::-1],c,True)
   for j in [5,8]:m.rod(d,border[j],.0009,fol[6],4,.00029)
  m.tube([tuple(d),tuple(mid),pt(1,0,-.114)],[.0016,.00093,.00031],fol[6],5)
 for k in range(7):
  a=k*tau/7+U(-.48,.48);lean=U(.45,1.05)
  d=V((cos(a),sin(a),1));h=U(.75,1.79)
  pts=[V((.14*cos(a),.14*sin(a),-.08)),V((.212*cos(a),.212*sin(a),.307)),V((lean*.46*cos(a),lean*.46*sin(a),h*.55)),V((lean*.87*cos(a),lean*.87*sin(a),h*.78)),V((lean*cos(a),lean*sin(a),h))]
  m.tube(pts,[.03,.025,.018,.012,.004],bark3,8)
  for j in range(8):
   a1=a+U(-2.13,2.13);idx=1+(j//3)
   start=pts[idx].lerp(pts[idx+1],U(.05,.96))
   q=start+V((cos(a1)*U(.122,.351),sin(a1)*U(.122,.356),U(.087,.346)))
   mid=start.lerp(q,.53)-V((0,0,.042));m.tube((start,mid,q),(.007,.004,.002),shoot,6)
   for i in range(7):
    t=U(0,1);p=(start if t<.5 else mid).lerp(mid if t<.5 else q,t*2%1)
    leaf(p,a1+U(-1.56,1.56),U(.097,.176))
   if j>2 and U(0,1)<.32:
    flower(m,q,U(.058,.088),a1,U(.22,1.07),U(0,1)<.35)
   else:
    m.ball(q,(.013,.013,U(.021,.038)),pick([shoot,shoot,fol[0],petals[1]]),7,5)
 return breeze(m.finish('木芙蓉'),U(.017,.038),U(1.64,2.34),2.59)
def bamboo():
 # Taper, slight bow, collar at each node, opposing sprays.
 m=Mesh()
 for j in range(8):
  ph=j*2.3972;d=U(.11,.82);h=U(3.9,9.2);r=U(.028,.069);mat=pick(culm)
  def pos(t):return V((d*(1+t+t*t*.911)*cos(ph),d*(1+t+t*t*1.19)*sin(ph),h*t-.14))
  for i in range(23):
   t=i/23;fr=pos(t);to=pos((i+1)/23);w=r*(1-t**2*.91)
   m.rod(fr,to,w,mat,8,w*.953);m.rod(fr,fr.lerp(to,.043),w*1.153,culm[1],9,w*1.07)
   if t<.29 or U(0,1)<.28:continue
   a=ph+U(-1,1)+(-1)**i*.9
   for k in range(3):
    az=a+U(-1,1);tip=fr+V((cos(az)*U(.56,1.36),sin(az)*U(.56,1.36),U(.11,.81)))
    mid=fr.lerp(tip,.38)+V((0,0,.173))
    m.tube([fr,mid,tip],[w*.31,.007,.0012],shoot,4,False)
    for z in range(5):
     p=mid.lerp(tip,.19*z);a1=az+U(-1.31,1.31);q=p+V((.219*cos(a1),.219*sin(a1),U(-.217,.24)))
     m.rod(p,q,.0025,shoot,4,.0005)
     for l in range(5):curveleaf(m,p.lerp(q,l*.238),U(.171,.333),U(.014,.031),a1+U(-.82,.82),U(-1.38,.133),pick(fresh),U(-.79,1.02),3,.72,-.21,.076)
 return breeze(m.finish('修竹 · 风动'),U(.096,.179),U(1.28,1.72),1.3)
def marsh():
 m=Mesh()
 for j in range(5):
  d=V((U(-.17,.17),U(-.16,.16),-.039))
  for i in range(14):
   a=U(0,tau);L=U(.384,1.07)
   curveleaf(m,d,L,U(.01,.027),a,U(.33,1.48),pick(fresh),U(-.86,.86),7,1.15,-.38,U(-.32,.38))
  if j%2:
   p=d+V((.126,-.077,.745));m.rod(d,p,.0031,shoot,4)
   m.rod(p,p+V((.021,-.007,.155)),.0126,wood,7,.0091)
 return breeze(m.finish('蒲苇'),.051,2.43,1.46)
def pad():
 m=Mesh()
 for i in range(7):
  r=U(.106,.279);a=U(0,tau);d=U(0,.927);h=U(.005,.041)+U(0,.34)*(i%2)
  p=V((d*cos(a),d*sin(a),h))
  if h>.046:m.tube([p-V((.18,.14,h+.75)),p-V((.021,.03,.19)),p],[.011,.009,.006],shoot,6)
  pts=[]
  c=pick([fol[0],fol[1],fol[2],fol[4],fol[5],fol[6],fol[7]])
  for j in range(7):
   t=.003+.997*j/6;row=[]
   for k in range(31):
    u=a+6.074*k/30;R=r*t*(1+.042*sin(u*4+2)+.029*sin(u*8+.35))
    z=(.014*t+.012*sin(u*3.0)*t**2+.011*sin(u*7+.7)*t**3+.076*h*sin(u*2)*t)*r/.19
    row.append(tuple(p+V((R*cos(u),R*sin(u),z))))
   pts.append(row)
  m.grid(pts,c,True,False,True)
  for q in range(0,31,3):m.tube([row[q] for row in pts],[.0017,.0014,.001,.00084,.00069,.00054,.00029],fol[6],4,False)
 if U(0,1)<.64:
  p=V((.113,.213,.43));m.rod((-.2,-.15,-.65),p,.008,shoot,7)
  m.lathe(p,[(.012,-.03),(.047,.026),(.049,.04),(.04,.041)],fol[7],13)
  for j in range(13):m.ball(p+V((U(-.03,.03),U(-.03,.03),.041)),.004,wood,5)
 return breeze(m.finish('秋荷与莲蓬'),.019,1.67,1.19)
def lots():
 flowers=[hibiscus() for _ in range(3)];bamboos=[bamboo() for _ in range(3)]
 reeds=[marsh() for _ in range(3)];pads=[pad() for _ in range(5)]
 for x,y,z,s in [(45.15,-242.13,.031,.68),(40.87,-241.93,.039,.86),(32.6,-242.37,.034,.75),(26.16,-241.79,.031,1.19),(23.4,-202.38,-.04,1),(-32.86,-202.31,-.04,1.27),(166.1,149.12,.018,1.036),(160.56,148.81,.002,.69),(146,145.81,0,1.38),(142,146,.012,1.49),(149.43,163.05,.02,.78),(164.86,163.76,.021,1.025),(153.32,175.9,.021,.91),(144.93,172.12,.015,1.136),(181.61,146,.01,1.5),(123,163.35,.01,1.06)]:
  instance(pick(flowers),(x,y,z),U(0,tau),s)
 for x,y in [(143,194),(165,193),(169,192),(111,188),(180,197),(131,192),(118,180),(118,156),(139,145),(177,146),(190,159),(192,177),(193,169),(146.2,176.4),(163.7,175.72),(81,-263.85),(24,-267.4),(48,23),(-44,28),(-55,-9),(52,17),(54,-69),(-54,-51)]:
  for j in range(3):
   instance(pick(bamboos),(x+U(-1.25,1.27),y+U(-.79,.87),-.039),U(0,tau),U(.65,1.65) if j else .6)
 # Abutments and protected pond margins host reeds, never the center of the ceremonial channel.
 for x,y in [(138.3,150.19),(143.6,150.25),(144.57,161.89),(144.12,164.16),(152.7,161.49),(164.03,161.93),(174.64,189.91),(185.9,157.71),(161.15,150.12),(166.5,150.24),(177,149.71),(132.66,189.21),(124,165)]:
  for j in range(4):
   a=x+U(-.68,.68);v=y+U(-.53,.53)
   instance(pick(reeds),(a,v,-.329),U(0,tau),U(.5,1.28))
  for i in range(3):instance(pick(pads),(x+U(-1.5,1.5),y+U(-1.1,1.1),-.249),U(0,tau),U(.46,1.28))
 for x in [-21.98,-14.15,14.06,22.28,23.18,27.4,29.5,30.1,31.7,35.18,37.5,43,58]:
  for y in [-204.23,-239.84,-234.78,-221.57]:
   if y>-237 and abs(x)>22.37:continue
   if U(0,1)<.27:continue
   for j in range(3):
    instance(pick(reeds),(x+U(-.47,.47),y+U(-.413,.413),-2.82),U(0,tau),U(.5,1.27))
    scan('rock_moss_set_01',(x+U(-.38,.38),y,-3.22),U(.229,.61))
 for o in flowers+bamboos+reeds+pads:kill(o)
 M=Mesh()
 for side in (-1,1):
  M.box(side*116,-242.09,-.286,187.68,1.46,.687,soil)
  for i in range(136):
   x=(22.9+i*1.361)*side;M.box(x,-242.89,.019,1.34,.169,.128,oldstone)
 M.finish('岸畔泥土',uv=True,bev=.007)
 for side in [1,-1]:
  for q in range(205):
   x=side*U(22.93,164);y=-242.041+U(-.56,.572)
   if abs(x)<52 and side>0:
    if q%3==0:scan('shrub_02',(x,y,.018),U(.185,.45))
    scan('fern_02',(x,y,.022),U(.36,1.16))
   else:scan('shrub_02',(x,y,.02),U(.27,1.12))
   if q%4==1:scan('rock_moss_set_01',(x,y,-.176),U(.11,.455))
 for i in range(700):
  x=U(22.81,54.32);y=U(-242.801,-241.57)
  scan('grass_medium_02',(x,y,.024),U(.44,1.278))
 for i in range(432):
  x=U(113,202);y=U(134,203)
  if 118<x<191 and 146.4<y<193.84 or abs(x-147)<2:continue
  scan('shrub_02',(x,y,-.068),U(.49,1.3))
  if i%3==0:scan('rock_moss_set_01',(x,y,-.45),U(.359,1.51))
 for x,y,z,d in [(39.53,-241.77,.01,.91),(30,-242.17,.025,.7),(164.37,175.27,0,1.52),(149.43,174.74,0,1.17),(163.9,163.34,.0,.58),(165.87,149.405,-.367,.455),(160,149.37,-.298,.56),(149.64,162.25,-.32,.58),(145.22,162.72,-.18,.7),(144,148.97,-.23,.86),(122.89,163.36,-.23,1.58)]:
  for j in range(8):
   xx=x+U(-d,d);yy=y+U(-d*.54,d*.54)
   scan('rock_moss_set_01',(xx,yy,z-.27),U(.118,.61)*d)
   scan('fern_02',(xx,yy,z-.012),U(.56,1.07)*d)
 for i in range(350):
  x=U(115,197);y=pick([U(145.1,146.65),U(194,195)])
  if abs(x-147)<2:continue
  scan('grass_medium_02',(x,y,-.025),U(.58,1.39))
lots()
for ob in list(G.objects):
 if ob not in garden0 and 92<ob.location.x<217 and 113<ob.location.y<226:ob.location.y+=GN
