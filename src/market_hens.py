"""Domestic birds feeding on spilled grain along two stall fronts. Distinct
leg and head clocks let the bird hold a gaze through a quick step. In a peck
the tip of the bill meets the actual stone at the target. No airborne steps."""
def grouse():
 group('59c｜檐角 · 家鸡觅食')
 R.seed(297608)
 turmeric=fur('鸡 · 喙爪','92612c','be934c',.033,.569)
 crown=fur('鸡 · 冠','6e241b','a54433',.082,.483)
 dun=fur('鸡 · 黄腹','9c754e','edd49e',.476,.664)
 ink=fur('鸡 · 绿尾','151d1d','29413d',.173,.381)
 copper=fur('鸡 · 栗背','49281c','965b38',.363,.652)
 brown=fur('鸡 · 褐斑','422a22','7d4d36',.359,.611)
 cream0=fur('鸡 · 米麻','917e62','dbcbaa',.412,.533)
 grey=fur('鸡 · 青羽','272a29','4f4a47',.237,.523)
 silver=fur('鸡 · 颈圈','4c4540','98795a',.246,.511)
 gold=fur('鸡 · 绣颈','80502f','b48952',.353,.575)
 pepper=fur('鸡 · 少羽','413228','765442',.75,.711)
 glint=material('鸡 · 黄眼','ac7525',.165)
 grain=hp('篾条')
 def feather(m,p,axis,side,wide,shade,bend):
  rows=[]
  u=axis.normalized();n=u.cross(side).normalized()
  phase=U(-1.7,1.7)
  for t in np.linspace(.0,.999,8):
   c=p+axis*t+bend*t*t
   w=wide*(.07+sin(pi*t**1.377)**.689)
   rows.append([c+side*w*(a+.016*sin(31*t+phase))+n*w*(.165*a*a+.031*sin(21*t+phase)) for a in (-1,-.52,0,.5,1)])
  m.grid(rows,shade,True)
  if wide>.014:m.tube([a[2]+n*.0004 for a in rows],np.linspace(.0013,.00018,len(rows)),shade,4,False)
 sand=fur('鸡 · 沙麻','69462f','bc945b',.41,.559)
 bar=fur('鸡 · 翎缘','321f19','4a3b2d',.31,.577)
 rust=fur('鸡 · 颈红','753819','bc572f',.37,.543)
 mist=fur('鸡 · 芦黄','b4966e','dec99d',.442,.647)
 def pennon(M,p,q,normal,w,tone,rim=None,nib=False):
  axis=q-p;lat=axis.cross(normal).normalized();rows=[]
  for u in [0,.238,.443,.702,.853,.945,1]:
   mid=p.lerp(q,u)+normal*(.0033*sin(pi*u)+.0013*u)
   sw=w*(.012+sin(pi*u**1.332)**.688)
   rows.append([mid+lat*(a*sw)+normal*sw*(.121-.227*abs(a)**1.6) for a in [-1,-.759,-.082,.11,.81,1]])
  for i,line in enumerate(rows):
   k=len(M.v);M.v.extend(line)
   if i:
    for j in range(5):
     dye=tone if not rim else rim if (i>=6 or (i>=3 and j in (0,4))) else bar if nib and i<5 and j==2 else tone
     M.poly((k-6+j,k-5+j,k+1+j,k+j),dye,True)
 def anatomy(o,who,shade,rooster,chick):
  main,neck,wing,tail=shade;M=Mesh()
  # The keel sits low between feathered thighs; it rises steeply at the breast.
  profile=[(-.179,.033,.036,.037),(-.126,.018,.081,.077),(-.065,-.003,.096,.103),(.004,-.012,.102,.113),(.056,-.007,.093,.111),(.112,.012,.066,.091),(.144,.025,.038,.057),(.15,.029,.009,.013)]
  if chick:profile=[(u*.84,v,w,d) for u,v,w,d in profile]
  ellipse(M,[(u,0,z,w,d,0.) for u,z,w,d in profile],main,28,2)
  samples=np.array(list(catmull(profile,4)))
  def surface(x,a,off):
   z,w,d=(float(np.interp(x,samples[:,0],samples[:,k])) for k in (1,2,3))
   return V((x,(w+off)*cos(a),z+(d+off)*sin(a)))
  # Curved rosettes on the breast, pale fringes and broken bars on the back.
  for row,x in enumerate(np.linspace(-.094,.144,16)):
   for j in range(28):
    a=(j+.5*(row%2)+U(-.26,.26))*tau/28;u=x+U(-.0041,.0051)
    n=V((.16 if u>.082 else -.12,cos(a),sin(a))).normalized()
    p=surface(u,a,-.00052)
    q=surface(u-U(.022,.045),a-.129*cos(a),U(.001,.005))
    shade0=pick([main,main,main,wing,brown]) if chick else pick([main,main,wing,silver,grey]) if rooster else pick([copper,copper,brown,brown,sand])
    trim=main if chick else pick([grey,silver,cream0]) if rooster else pick([bar,sand,brown,gold])
    pennon(M,p,q,n,U(.012,.0179),shade0,trim,j%3==0)
  for s in [-1,1]:
   M.ball((-.033,s*.075,.007),(.112,.041,.073),main,22,13,RY(-.108))
   for row in range(10):
    for j in range(11):
     x=(j+R.random()*.806+.38)/11-.5
     u=(row-5)/5;v=x*sqrt(max(.0,1.-u*u))*.13
     p0=V((-.033+u*.108,s*(.075+.0417*sqrt(max(0.,1-u*u-(v/.074)**2))),v+.012))
     d=V((-.053+.02*u,-.013*s-.009*s*abs(v),-.012+.007*x))
     normal=V((u*.47,s,v*6)).normalized()
     c=pick([grey,grey,ink,silver]) if rooster else pick([copper,main,brown,brown]) if not chick else main
     edge=pick([silver,cream0,grey]) if rooster else pick([bar,sand,brown]) if not chick else wing
     pennon(M,p0,p0+d,normal,U(.009,.0135),c,edge,row%2==0)
   for j in range(10):
    u=(j+.5)/10
    axis=V((-.136+.043*u,.003*s,-.031+.096*u))
    feather(M,V((-.021+.039*u,s*(.096+.008*sin(u*pi)),-.047+.084*u)),axis,Zaxis,.0166,pick([wing,main,wing]),V((-.007,-s*.02,.009)))
   for row in range(3):
    for j in range(11):
     a=(j+.28*(row%2))/11
     pos=V((.094-.044*row-.057*a*a,s*(.112+.005*cos(3.07*a)-.011*row),.059-.086*a-.007*row))
     feather(M,pos,V((-.063,.004*s,-.029+U(-.019,.005))),Zaxis,.013,pick([main,main,main,wing]),V((-.006,-s*.004,-.0091)))
   M.ball((-.013,s*.046,-.072),(.045,.043,.061),main,16,9)
  for k in range(23):
   s=U(-1,1);w=U(.66,1.029)
   reach=(.233 if rooster else .125 if not chick else .071)*w
   feather(M,V((-.105,s*.038,.04)),V((-reach,s*.033,reach*(2.14 if rooster else 1.31)*w)),Yaxis,.021 if not chick else .013,pick([tail,tail,wing]),V((-.046 if rooster else -.014,.004*s,-reach*(1.826 if rooster else .369))))
  rigid=M.finish(who+' · 尾翎与覆羽',parent=o)
  H=Mesh();H.ball((-.009,0,-.001),(.05,.039,.043),neck,26,13)
  H.ball((.011,0,-.009),(.036,.036,.027),neck if chick else crown,19,12)
  for j in range(132):
   theta0=U(.181,2.964);phi=U(.764,5.53)
   normal=V((sin(theta0)*cos(phi),sin(theta0)*sin(phi),cos(theta0)))
   p=V((-.009+.048*normal.x,.038*normal.y,.042*normal.z))
   if p.x>.002 and abs(p.y)>.016:continue
   tone=neck if chick else pick([silver,grey,cream0]) if rooster else pick([brown,sand,gold])
   pennon(H,p,p+V((U(-.017,-.006),.008*normal.y,-.018)),normal,.0061,tone,neck)
  if not chick:
   H.ball((-.006,0,.035),(.046,.009,.018),crown,16,8)
   for i in range(6):
    r=.027 if rooster else .011
    H.tube([(.028-i*.015,0,.041),(.025-i*.015,.002,.051+r*.256),(.018-i*.016,-.002,.046+r*(1.411+.317*sin(i*.956)))],[.01,.007,.0019],crown,7)
  for s in (-1,1):
   if not chick:H.ball((.017,.011*s,-.048),(.013,.0069,.032 if rooster else .021),crown,14,7,RY(.091))
   H.ball((.017,s*.034,.011),(.0094,.0067,.0091),glint,16,8)
   H.ball((.018,s*.0398,.011),(.0057,.0034,.0054),pupil,16,9)
   H.ball((.008,.026*s,-.008),(.0071,.0036,.0062),dun,12,7)
  H.tube([(.025,0,.003),(.044,0,-.001),(.057,0,-.004),(.069,0,-.013)],(.012,.0103,.0067,.00062),turmeric,10)
  H.tube([(.026,0,-.01),(.046,0,-.016),(.064,0,-.012)],(.011,.0063,.0011),turmeric,8)
  head=H.finish(who+' · 转头与啄食',parent=o)
  return rigid,head
 def one(index,who,start,direction,scale,shade,pauses,pecks,rooster=False,chick=False):
  # Distance along a short foraging route in metres at this bird's own size.
  frames=list(range(-2,149,2));ang=direction;theta=RZ(ang);pos=V((*start,0))
  stride=.248 if not chick else .292
  # Each pause is in double support. Snap to half-strides, not arbitrary
  # positions at which a foot would remain suspended during a peck.
  half=stride*scale*.5
  pauses=[(a,b,max(1,round(d/half))*half) for a,b,d in pauses]
  def runlength(t):
   return sum(smooth((t-a)/duration)*length for a,duration,length in pauses)
  def clip(f):
   t=(f-1)/24;movement=runlength(t)/scale
   angle=movement*tau/stride+.175*index
   H=V((movement,0,0))
   track=pos+theta@(H*scale);z=stall_z(track.x,track.y,.04)
   support=.617;plants=[]
   for s in [-1,1]:
    phase=(angle/tau+.5*(s>0))%1
    q=sat((phase-support)/(1-support))
    travel=stride*(support*.5-phase+smooth(q));p=V((travel,s*.038,0))
    sole=track+theta@(p*scale)
    h=stall_z(sole.x,sole.y,.038);p.z=(h-z)/scale+.006+.047*sin(q*pi)**1.713
    plants.append((s,p,q))
   attack=max(swell(t,f0,.094 if chick else .119)*.93+.07*swell(t,f0,.187) for f0 in pecks)
   breast=V((.036*attack,.011*sin(angle),.236-.071*attack+.006*sin(2*angle)+.0031*cos(t*2.56)))
   tilt=.611*attack+.035*sin(2*angle-.17)+.012*cos(3.017*t)
   glance=(.48*sin(3.17*t+index)+.218*cos(6.274*t+.3*index))*(1-attack)
   forward=.141+.058*attack-.018*sin(2*angle+.317)
   high=.433 if rooster else .403 if not chick else .362
   look=V((forward,.011*sin(t*3.1)+.048*glance,high+.011*cos(2*angle)+.013*sin(4.37*t+index)))
   face=RZ(glance)@RY(.107+.197*sin(t*5.141)+.972*attack)@RX(.149*cos(t*3.987)*(1-attack))
   tip=face@V((.069,0,-.013))
   w=track+theta@((look+tip)*scale)
   ground=stall_z(w.x,w.y,.04)
   look.z=umix(look.z,(ground-z+.001)/scale-tip.z,attack)
   return (track+Zaxis*z,plants,breast,RY(tilt)@RX(.085*sin(angle+.43)),look,face,angle,tip)
  # Align full contact with an integer source frame so a single peck is inspectable.
  pecks=[(round((p*24+1)/2)*2-1)/24 for p in pecks]
  data={f:clip(f) for f in frames}
  root1=obj(who,scale=scale)
  hkeys(root1,frames,lambda f:(data[f][0],(0,0,ang)))
  rigid,head=anatomy(root1,who,shade,rooster,chick)
  hkeys(rigid,frames,lambda f:data[f][2:4])
  hkeys(head,frames,lambda f:data[f][4:6])
  def bend(f):
   _,plants,c,r,p,l,phase,tip=data[f];m=Mesh()
   a=c+r@V((.066,0,.054));q=p+l@V((-.017,0,-.019))
   v=q-a;forward=max(0.,a.z-q.z)
   axis=atan2(-v.z,max(.004,v.x))
   rows=[]
   for j in range(8):
    u=j/7;pt=a.lerp(q,u)+Xaxis*(.009*sin(pi*u))+.014*sin(2.07*u*pi)*Zaxis
    rad=.071*(1-u)+.034*u-.0091*sin(pi*u)
    rows.append((*pt,rad,rad*1.022,axis))
   ellipse(m,rows,shade[1],14,2)
   # Long slender hackles move with the head, keeping constant topology.
   for j in range(17):
    phi=j*tau/17
    for row in range(3):
     high=rows[7-row*2];low=rows[4-row*2]
     def surface0(pt):
      x,y,z,rr,h,ang=pt
      return V((x,y,z))+RY(ang)@V((0,rr*cos(phi),h*sin(phi)))
     normal=RY(high[-1])@V((0,cos(phi),sin(phi)))
     p=surface0(high)-normal*.00061
     target=surface0(low)+normal*.009-Xaxis*.009
     color=shade[1] if j%3 else shade[0]
     fixed=shade[0] if chick else (grey if j%2 else cream0) if rooster else bar if j%3 else gold
     pennon(m,p,target,normal,.0142,color,fixed,True)
   for s,hoof,u in plants:
    hip=c+r@V((-.016,s*.038,-.054))
    heel=V((hoof.x*.252-.059,s*.041,hoof.z+.081))
    knee=hip.lerp(heel,.309)+Xaxis*.061
    m.tube([hip,knee,knee.lerp(heel,.466),heel],[.031,.027,.024,.01],shade[0],10)
    m.tube([heel,knee.lerp(heel,.963),hoof],[.0093,.0081,.0052],turmeric,8)
    for k in (-1,0,1,2):
     reach=V((.049 if k!=2 else -.03,k*.02 if k!=2 else s*.009,-.0033+.009*sin(u*pi)))
     m.tube([hoof,hoof+reach*.67+Zaxis*.0023,hoof+reach],[.0052,.0042,.0017],turmeric,6)
   return m
  capture(who+' · 颈羽与脚爪',root1,frames,bend)
  strikes=[]
  for t in pecks:
   f=round(1+24*t);p=data[f];pos0=p[0]+theta@((p[4]+p[7])*scale)
   err=pos0.z-stall_z(pos0.x,pos0.y,.04)
   strikes.append([f,*[round(a,6) for a in pos0],round(1000*err,4)])
  herd_log['bird'].append(dict(label=who,points=[[f,*data[f][0][:]] for f in frames],pecks=strikes,scale=scale))
  return root1
 # Adult and two fledged young at the fruit stand. The gap between the
 # load pole, umbrellas and baskets is checked separately against actor tracks.
 h1=one(0,'麻黄母鸡',(43.061,-246.924),3.035,1.036,(copper,gold,brown,ink),[(.027,1.062,.385),(2.019,1.27,.514),(4.871,1.256,.31)],[1.283,1.622,3.791,4.21,4.651])
 h2=one(1,'跟群雏鸡甲',(43.561,-247.181),3.022,.451,(dun,cream0,gold,pepper),[(.26,.931,.339),(1.55,1.661,.466),(4.136,1.418,.436)],[1.334,3.752,4.021,5.764],chick=True)
 h3=one(2,'跟群雏鸡乙',(43.421,-246.626),3.103,.386,(pepper,dun,brown,pepper),[(.09,1.41,.386),(1.888,1.258,.39),(4.403,1.49,.371)],[1.619,3.547,4.067],chick=True)
 h4=one(3,'青尾芦花',(37.763,-247.259),2.905,1.113,(grey,silver,cream0,ink),[(.711,1.652,.506),(3.39,1.277,.302)],[.373,2.837,3.194,5.212,5.5],rooster=True)
 M=Mesh()
 for item in herd_log['bird']:
  for f,x,y,_,e in item['pecks']:
   for j in range(8):
    a=x+U(-.068,.061);b=y+U(-.049,.048)
    M.ball((a,b,stall_z(a,b,.04)+.0014),(.002,.004,.0017),grain,6,4,RZ(U(0,pi)))
 M.finish('檐前 · 散谷',uv=True)
 note('HENS',[(d['label'],len(d['pecks']),max(x[-1] for x in d['pecks'])) for d in herd_log['bird']])
grouse()
