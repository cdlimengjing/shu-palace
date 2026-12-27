"""Activity visible at courtyard and city scale. Close actors remain separate."""
group('19e｜坊巷与署院远行人')
R.seed(228971)
def townfolk():
 fabrics=[grain('远衣 · '+str(j),c,.77,.17) for j,c in enumerate(['45453c','78574a','50342b','26383e','626c70','a68d66','473a30','5f6750','645058','664638','713a2c','777069','576451','75624b'])]
 hats=grit('远巾','2e2725',.56)
 flesh=grit('远人','9d7754',.72);straw=grit('油伞 · 远','a07547',.54)
 profiles=[]
 for j,c in enumerate(fabrics):
  m=Mesh()
  long=j%3!=2
  m.lathe((0,0,0),[(.234,.322 if long else .679),(.241,.469 if long else .728),(.146,.897),(.167,1.105),(.194,1.296),(.164,1.421),(.078,1.47)],c,9)
  m.lathe((0,0,0),[(.17,.911),(.172,1.001)],pick(fabrics),9)
  m.ball((0,-.026,1.539),(.091,.105,.122),flesh,9,5)
  m.ball((0,-.01,1.611),(.109,.109,.082),hats,8,5);m.ball((0,.026,1.691),.049,hats,7)
  for s in [-1,1]:
   m.tube([(s*.158,0,1.339),(s*.218,.016,1.091),(s*.146,-.188,1.136)],(.097,.121,.093),c,7)
   m.ball((s*.106,-.223,1.165),.058,flesh,6)
  if j%4==1:
   m.rod((.133,-.217,1.033),(.083,-.099,2.171),.019,wood,5)
   m.lathe((.081,-.091,1.876),[(.594,.0),(.507,.071),(.165,.216),(.061,.247),(.036,.309)],pick([straw,boards,redwood,wood]),16)
  if j%3==2:
   m.rod((-.12,-.87,1.388),(-.12,.87,1.389),.021,timber,6)
   for s in [-1,1]:
    m.lathe((-.113,s*.821,.396),[(.197,0),(.255,.33),(.231,.303)],straw,9)
    for u in [-1,1]:m.rod((-.12+u*.224,.821*s,.701),(-.12,.837*s,1.387),.012,timber,5)
  body=m.finish('行路 · 衣')
  m=Mesh();m.rod((0,0,.0),(0,.036,-.771),.093,pick(fabrics),6,.056)
  m.ball((0,-.028,-.786),(.071,.144,.065),hats,7)
  profiles.append((body,m.finish('行路 · 足')))
 actors=[];corridors=[];excluded=0
 def person(x,y,ang,speed,fr=133,tf=240,z=.0,allowPole=True):
  nonlocal excluded
  ix=R.randrange(len(profiles)) if allowPole else pick([0,3,4,6,7,10])
  body,feet=profiles[ix]
  ph=U(0,tau);a=radians(ang);s=U(.906,1.071)
  def pos(f):
   t=(f-fr)/24
   return (x+speed*t*sin(a),y-speed*t*cos(a),z)
  if any(treeblock(*pos(f)[:2]) for f in range(fr,tf+1,12)) and z<=.0:return
  x1,y1,_=pos(tf);dx=x1-x;dy=y1-y
  radius=s*(.985 if ix%3==2 else .675 if ix%4==1 else .359)
  for frame,x0,y0,dx0,dy0,r in corridors:
   if frame!=fr or abs(x-x0)>23 or abs(y-y0)>23:continue
   xx=x-x0;yy=y-y0;vx=dx-dx0;vy=dy-dy0
   t=max(0,min(1,-(xx*vx+yy*vy)/max(.000001,vx**2+vy**2)))
   if hypot(xx+t*vx,yy+t*vy)<radius+r+.067:
    excluded+=1;return
  corridors.append((fr,x,y,dx,dy,radius))
  o=instance(body,pos(fr),a,s);o['actor']='远景'
  legs=[instance(feet,(x,y,z),0,s) for j in range(2)]
  for f in range(fr-3,tf+5,3):
   x0,y0,z0=pos(f);t=(f-fr)/24
   u=ph+t*(5.6+.71*speed)
   roll=.023*sin(u+.28);k=sin(u)
   put(o,f,(x0,y0,z0+.0131*cos(2*u)),(.061+roll*.6,roll,a+.043*k))
   for j,foot in enumerate(legs):
    sign=j*2-1
    put(foot,f,(x0+sign*.081*cos(a),y0+sign*.081*sin(a),z0+.849*s),(.303*k*sign*speed,0,a))
  for f in [o]+legs:
   life(f,fr,tf)
  actors.append([o.name,*pos(fr),*pos(tf),fr,tf])
 for fr,tf in [(133,240),(1249,1440)]:
  # Longitudinal traffic keeps the centre of the official avenue open.
  for k in range(92):
   y=U(-415,-251);side=pick([-1,1])
   x=side*U(7.01,14.41);a=pick([0,180])
   if -259<y<-247 and abs(x)>10.5:continue
   person(x,y,a+U(-6,6),U(.561,1.27),fr,tf)
  for k in range(39):
   xx=U(-84,86)
   person(xx,pick([-244.223,-246.339,-245.371]),pick([90,-90]),U(.69,1.18),fr,tf,.04)
  for side in [-1,1]:
   for i in range(5):
    person(18*side+U(-1.84,1.8),U(-231,-214),pick([0,180]),U(.73,1.05),fr,tf,.561,False)
   for x,y,d,count,rot in [(33,-43,46,9,90),(55,-188,139,19,90),(160,-48,27,7,0),(249,122,405,21,0),(325,-58,167,16,90),(292,126,514,18,0),(471,76,893,29,0),(116,-433,124,14,90),(193,-110,33,6,90),(58,14,35,6,90),(30,-113,32,4,0),(22,93,26,4,0),(168,55,29,7,90)]:
    for k in range(count):
     p=U(-.49,.49)*d
     if rot:xx=side*x+p;yy=y+U(-2.4,2.4)
     else:xx=side*x+U(-2.18,2.18);yy=y+p
     if abs(xx)<11 and yy>-103:continue
     person(xx,yy,rot+pick([0,180])+U(-6,6),U(.56,1.16),fr,tf,0,abs(xx)>240)
 for body,feet in profiles:kill(body);kill(feet)
 note('Distant walk cycles',len(actors),'avoided meetings',excluded)
 (root/'records/corridors.json').write_text(json.dumps(corridors),encoding='utf8')
 (root/'records/traces.json').write_text(json.dumps(actors,ensure_ascii=False),encoding='utf8')
townfolk()
group('29｜归鸟')
def birds():
 # Shoulder leads wrist and wrist leads the separated primaries.
 charcoal=grit('乌羽','292825',.63)
 pale=grit('腹羽','78756c',.58)
 darkwing=grit('翼羽','393934',.733)
 def swift(i,p,q,fr,tf,sc):
  m=Mesh()
  m.ball((0,0,0),(.162,.053,.046),charcoal,14,8)
  m.ball((.026,.0,-.017),(.111,.048,.041),pale,11)
  m.ball((.117,0,.022),(.061,.053,.052),charcoal,13)
  m.rod((.147,0,.031),(.207,0,.028),.017,darkwing,5,.002)
  for s in [-1,1]:
   m.face([(-.112,0,0),(-.22,s*.074,-.03),(-.281,s*.081,-.043),(-.237,0,-.024)],darkwing)
   m.ball((.154,.039*s,.04),.006,dark,6)
  body=m.finish('飞过庭墙',scale=sc)
  delta=V(q)-V(p);a=atan2(delta.y,delta.x)
  wings=[]
  for j in [-1,1]:
   m=Mesh()
   m.grid([[(-.121+.204*k/6,j*(.023+.06*v),.01+.021*sin(k*pi/6)+.017*v) for k in range(7)] for v in range(4)],darkwing,True)
   u=m.finish('翼根',parent=body)
   m=Mesh()
   for l in range(8):
    w=.233-l*.012;q1=.041-l*.022
    m.face([(q1,0,.0),(q1-.024,.0,.0),(q1-.068-l*.008,j*w*.83,.011),(q1-.049-l*.008,j*w,-.026),(q1-.04-l*.008,j*w*.73,-.012)],darkwing if l%2 else charcoal)
   v=m.finish('飞羽',(0,.198*j,.054),parent=u);wings.append((j,u,v))
  for f in range(fr-4,tf+6,1):
   t=(f-fr)/24;progress=(f-fr)/(tf-fr)
   u=U0=26.33*t+.92*i
   k=.17+.83*min(1,max(0,1.5+cos(2.57*t+i)*1.87))
   loc=V(p).lerp(V(q),progress)+V((.785*sin(t+i),.971*cos(t*1.245+i),.71*sin(1.662*t+i)+.039*cos(u)))
   put(body,f,loc,(.128*sin(1.153*t+i),.082*cos(2*t+i),a+.068*cos(t+i)))
   for j,wing,feathers in wings:
    put(wing,f,None,(j*(.15+k*.857*sin(u)),0,.0))
    put(feathers,f,None,(j*(k*.574*sin(u-1.099)-.104),0,j*(.069+.167*k*cos(u))))
  for o in [body]+[o for s,x,y in wings for o in (x,y)]:life(o,fr,tf)
 for i in range(6):
  x=U(-8,8);y=U(-7,7);z=U(-1.94,1.86)
  swift(i,(78+x,-443+y,90+z),(151+x,-422+y,86+z),133,240,U(.716,1.21))
 for i in range(5):
  a=U(-5,7);b1=U(-7,3);h=U(-1,1)
  swift(i+9,(64+a,-27+b1,17.51+h),(-39+a,-39+b1,23.73+h),624,768,U(.709,1.083))
birds()
group('23｜殿内陈设')
# Furniture is stowed off-axis. The ritual approach and threshold remain clear.
def verandah():
 group('30｜廊下器用')
 m=Mesh()
 def tabletop0(x,y,z,w,d,h,clay=False):
  m.box(x,y,z+h,w,d,.073,wood)
  for i in [-1,1]:
   for j in [-1,1]:
    u=x+i*(w/2-.117);v=y+j*(d/2-.11)
    m.box(u,v,z+h*.49,.068,.068,h,ebony)
   m.box(x,y+i*(d/2-.107),z+h-.077,w-.192,.06,.117,timber)
  if clay:
   for u in [-.29,.342]:vase(m,(x+u,y-.11,z+h+.038),.113,.072,porcelain,1)
   vase(m,(x+.233,y+.088,z+h+.04),.236,.091,crock,0)
   m.box(x-.321,y+.128,z+h+.067,.237,.169,.046,boards,.197)
 for x,y in [(154.961,276.85),(-166.137,277.33)]:
  h=0 if x>0 else .226
  tabletop0(x,y,h,2.16,.86,.817,True)
  for s in [-1,1]:tabletop0(x+s*.172,y+.884*s,h,1.27,.393,.468)
 for s in [-1,1]:
  for x,y in [(17.7,-14.24),(29.18,-13.86)]:
   p=V((x*s,y,3.37))
   m.lathe(p,[(.401,0),(.449,.044),(.454,.151),(.593,.383),(.641,.71),(.623,.931),(.539,1.012),(.544,1.052),(.57,1.08),(.57,1.119),(.503,1.112),(.492,1.061),(.512,.97),(.494,.76)],bronze,42)
   m.rod(p+V((0,0,.948)),p+V((0,0,.955)),.538,water,42)
   for j in [-1,1]:
    m.ball(p+V((j*.628,0,.699)),(.086,.134,.125),bronzed,14)
    m.tube([p+V((j*.722,.094*cos(t),.637+.103*sin(t))) for t in np.linspace(0,tau,24)],.018,bronze,8)
 m.finish('榭内茶桌与廊下贮水缸',uv=True,bev=.0022)
verandah()
