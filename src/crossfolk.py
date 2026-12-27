"""The south-street cast in high and reverse views. Timed shoulder, ankle
and heel contact in metres. New travellers inherit the measured road widths.
A person on a side street may cross the axial path but nobody trades on it."""
def crossed_streets():
 import collections
 read=lambda fn:json.loads((root/'records'/(fn+'.json')).read_bytes())
 traces=read('traces');corridors=read('corridors')
 rng=random.Random(130316);r=rng.uniform;pick=rng.choice
 bed=np.fromfile(root/'records/rainway.f32','f').reshape(1601,427,5)
 def g(x,y):
  if -241<=y<-203 and min(abs(x-18),abs(x+18),abs(x))<3.:return .564
  if y> -259.:return .019
  i=max(0,min(426,round((x+21.3)*10)));j=max(0,min(1600,round((y+419.)*10)))
  z=float(bed[j,i,0])
  if y> -289 and abs(x)<7.39+12*min(1.,(y+289)/29):return .019
  if abs(x)<7.32 and y< -289:return z
  return z+.001
 ma=D.materials;fabric=[ma['布匹 · %02d'%i] for i in (2,4,7,8,9,11,14,15,17,20,21,22,25,26) if ma.get('布匹 · %02d'%i)]
 timber=ma['雨痕老木'];wood=ma['杉木横板'];rope=ma['棕绳'];rim=ma['篾条']
 hats=ma['远巾'];face=ma['远人'];sole=ma['纳底'];straw=ma['油伞 · 远']
 weave=[ma['油纸伞 · '+str(i)] for i in range(8) if ma.get('油纸伞 · '+str(i))]
 pale=ma['里衣'];green=[ma['叶脉 · '+str(i)] for i in (1,3,4,6,9)]
 salt=ma['青瓷'];clay=ma['褐釉']
 group('63｜城南 · 街衢行旅')
 # Build medium-distance silhouettes with separate garments, collars,
 # open sleeves, knots, baskets and head coverings. Share geometry,
 # not motion: stature, stance, step timing and heading are per person.
 models=collections.defaultdict(list)
 def proto(m,name):
  o=m.finish('城南 · 原型 '+name);me=o.data;kill(o);return me
 def torso(kind,i):
  M=Mesh();f=pick(fabric);sash=pick(fabric)
  wide=r(.946,1.125);girlish=i%4 in (1,3) and kind not in ('cart','pole')
  length=r(.256,.433) if girlish or i%3==1 else r(.49,.699)
  if kind in ('pole','cart'):length=r(.604,.701)
  rows=[];a0=r(0,tau);lean=.045 if kind=='cart' else r(.004,.023)
  for z,rx,ry in [(length,.256,.208),(length+.031,.248,.204),(.727,.206,.173),(.898,.182,.141),(.954,.157,.126),(1.049,.166,.128),(1.193,.198,.139),(1.337,.219,.138),(1.412,.193,.116),(1.451,.108,.086),(1.463,.072,.067)]:
   pts=[]
   for a in arange(23):
    fold=.0171*cos(a*7.0-3*z+a0)*max(.07,1-z)+.0047*sin(4*a+z*13.31+a0)
    pts.append(((wide*rx+fold)*sin(a),-(ry+fold)*cos(a)-lean*max(0.,z-.91),z+.012*sin(4*a+a0)*max(.0,1-z)))
   rows.append(pts)
  M.grid(rows,f,True,True)
  M.tube([(.256*wide*sin(a),-.208*cos(a),length+.021+.008*sin(4*a+a0)) for a in np.linspace(.0,tau,30)],.0101,sash,4)
  for sign in (-1,1):
   pts=[(sign*.082,-.063-lean*.53,1.452),(sign*.059,-.132-lean*.51,1.387),(sign*.005,-.148-lean*.44,1.302)]
   if sign==1:pts+=[(-.077,-.151-lean*.27,1.18),(-.122,-.091,1.002)]
   M.tube(pts,.0184,pale if i%2 else sash,5)
  M.grid([[(.196*wide*sin(a),-.166*cos(a),z+.014*cos(a+1.3)) for a in arange(18)] for z in (.895,.951,.995)],sash,True,True)
  M.ball((-.104,-.141,.927),(.042,.033,.055),sash,8)
  M.tube([(-.104,-.141,.929),(-.113,-.207,.821),(-.076,-.228,.714)],.021,sash,5)
  M.lathe((0,-.013,1.435),[(.069,.0),(.068,.102)],face,9)
  cx=r(-.013,.013);cy=-.037-.6*lean
  M.ball((cx,cy,1.562),(.09,.099,.126),face,12,6)
  M.ball((cx,cy-.092,1.551),(.024,.023,.031),face,7,4)
  M.ball((cx,cy+.031,1.61),(.103,.114,.098),hats,11,6)
  if girlish or i%3==0:
   M.ball((cx,cy+.064,1.688),(.067,.064,.053),hats,9,5)
   M.tube([(cx-.091,cy+.063,1.676),(cx+.076,cy+.062,1.722)],.0077,wood,5)
  elif i%4==0 or kind=='cart':
   M.lathe((cx,cy,1.62),[(.042,.042),(.281,.02),(.302,.04),(.163,.111),(.032,.139)],straw,21)
   for a in arange(17):M.rod((cx+.037*cos(a),cy+.037*sin(a),1.759),(cx+.294*cos(a),cy+.294*sin(a),1.664),.0039,rim,4)
  else:M.lathe((cx,cy,1.613),[(.103,0.),(.106,.039),(.082,.079),(.058,.124),(.021,.133)],hats,11)
  if kind=='pole':
   p0=V((-.148,-.024,1.421))
   M.tube([p0+V((0,.877*k,-.112*k*k)) for k in np.linspace(-1,1,17)],.0216,rim,6)
   for sign in (-1,1):
    a=p0+V((0,sign*.813,-.973))
    M.lathe(a,[(.198,0.),(.244,.276),(.239,.302),(.22,.293),(.214,.218)],rim,15)
    for j in range(3):M.tube([a+V((.226*cos(t),.226*sin(t),.066+j*.103)) for t in np.linspace(0,tau,16)],.0076,rope,4)
    for u in (-1,1):
     M.rod(a+V((.229*u,.0,.266)),a+V((0,0,.897)),.0113,rope,4)
    for j in range(8):
     t=j*2.39;M.ball(a+V((.137*cos(t),.137*sin(t),.29+r(-.042,.039))),(.08,.058,r(.087,.179)),pick(green) if i%2==1 else pale,6,4)
  if kind=='shade':
   col0=pick(weave);P=V((.151,-.228,1.192))
   M.rod(P-V((0,0,.123)),P+V((-.087,.135,.913)),.017,wood,6)
   top=P+V((-.087,.135,.896));radius=r(.504,.61)
   M.grid([[top+V((cos(a)*radius*u,sin(a)*radius*u,-.236*u**1.34+.058*u*cos(a+.77)-.012*u*cos(12*a))) for a in arange(48)] for u in (.021,.31,.667,.934,1.)],col0,True,True,True)
   for a in arange(24):M.rod(top,top+V((radius*cos(a),radius*sin(a),-.232+.058*cos(a+.77)-.012*cos(12*a))),.0058,rim,4)
   M.ball(top,(.028,.028,.046),wood,6)
  if kind=='bundle':
   M.ball((0,-.22,1.098),(.217,.147,.204),sash,10,6)
   for k in (-1,1):M.tube([(k*.173,-.302,1.051),(k*.094,-.327,1.198),(k*.061,-.257,1.305),(0,-.211,1.295)],.022,sash,6)
  for sign in (-1,1):
   hand=(sign*.201,-.163,.864+r(-.071,.051))
   if kind=='cart':hand=(sign*.286,-.296,.927)
   elif kind=='shade' and sign==1:hand=(.141,-.212,1.18)
   elif kind=='pole' and sign<0:hand=(-.15,-.341,1.41)
   elif kind=='bundle':hand=(sign*.134,-.315,1.013)
   elif kind=='shelter':hand=(sign*.151,-.325,r(.93,1.153))
   elif i%3==1:hand=(sign*.047,-.193,1.014)
   end=V(hand);start=V((sign*.17,-.011,1.382));elbow=V((sign*(.288 if kind=='cart' else .246),.004,1.121))
   M.tube([start,start.lerp(elbow,.362),elbow,elbow.lerp(end,.43),end.lerp(elbow,.175)],(.074,.103,.112,.124,.093),f,9)
   M.tube([end.lerp(elbow,.227),end.lerp(elbow,.143)],(.107,.101),sash,9)
   M.ball(end,(.043,.067,.052),face,8,5)
  models[kind].append(proto(M,kind))
 for key,n in [('walk',11),('shade',8),('pole',6),('bundle',5),('cart',2),('shelter',9)]:
  for i in range(n):torso(key,i)
 lower=[]
 for i in range(7):
  c=pick(fabric);a=Mesh();b1=Mesh();shoe=Mesh()
  a.lathe((0,0,0),[(.071,.0),(.098,.082),(.094,.211),(.084,.311),(.066,.416)],c,8)
  b1.lathe((0,0,0),[(.068,-.026),(.083,.042),(.087,.148),(.067,.271),(.051,.408)],c,8)
  if i%2==0:
   for z in np.linspace(.244,.384,4):b1.lathe((0,0,z),[(.066,.0),(.063,.023)],rope,8)
  shoe.ball((0,-.041,.063),(.066,.14,.063),sole,9,5)
  shoe.ball((0,-.054,.016),(.071,.151,.016),hats,9,4)
  lower.append((proto(a,'膝上'),proto(b1,'绑腿'),proto(shoe,'布鞋')))
 def barrow():
  # Central wheel with a raised protective box, two braced trays, tied
  # bundles, rope bundle and handles. The wheel turns in its local axle frame.
  M=Mesh();wheel=Mesh()
  for s0 in (-1,1):
   M.beam((s0*.282,-.138,.932),(s0*.161,-1.831,.559),.073,.067,timber)
   M.beam((s0*.152,-1.169,.439),(s0*.422,-1.12,.711),.067,.059,wood)
   M.beam((s0*.267,-.278,.886),(s0*.35,-1.493,.739),.049,.051,wood)
   for k in range(5):M.box(s0*(.177+k*.076),-1.13,.717,.071,1.306,.054,wood)
   M.box(s0*.141,-1.143,.811,.056,1.02,.32,timber)
   for y0 in (-.789,-1.11,-1.474):
    P=V((s0*.329,y0,.752))
    M.lathe(P,[(.172,0.),(.203,.178),(.184,.322),(.131,.348),(.031,.366)],pick((straw,rim)),12)
    for a in arange(8):M.tube([P+V((rad*cos(a),rad*sin(a),z)) for rad,z in [(.18,.0),(.212,.17),(.197,.304),(.023,.381)]],.0065,rope,4)
   for y0 in (-.527,-1.689):
    M.beam((s0*.211,y0,.542),(s0*.521,y0,.733),.037,.048,wood)
    M.beam((s0*.521,y0,.70),(s0*.508,y0,.966),.035,.042,timber)
   M.tube([(s0*.506,-1.69,.939),(s0*.566,-1.173,.879),(s0*.52,-.521,.941)],.0123,rope,5)
   for x0 in (-.031,.031):
    wheel.tube([(x0,.418*cos(a),.418*sin(a)) for a in np.linspace(0,tau,39)],.021,wood,6)
  M.box(0,-1.146,.993,.337,.961,.054,timber)
  M.rod((-.225,-1.147,.438),(.225,-1.147,.438),.054,wood,9)
  wheel.tube([(0,.411*cos(a),.411*sin(a)) for a in np.linspace(0,tau,44)],.037,timber,8)
  for a in arange(14):wheel.rod((0,0,0),(0,.413*cos(a),.413*sin(a)),.019,wood,5)
  wheel.rod((-.147,0,0),(.147,0,0),.088,timber,10)
  return proto(M,'独轮货车'),proto(wheel,'轮辐')
 cartme,wheelme=barrow()
 def lifeline(ob,start,end):
  for t,hide in ((start-.63,True),(start-.34,False),(end+.34,False),(end+.63,True)):
   ob.hide_render=hide;ob.keyframe_insert(data_path='hide_render',frame=t)
 def linear(ob):
  a=ob.animation_data
  for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
   if c.data_path!='hide_render':
    for k in c.keyframe_points:k.interpolation='LINEAR'
 def heading(a):return Matrix.Rotation(a,3,'Z')
 def along(o,f,a,b,prev,L):
  axis=b-a;t=axis.copy();t.normalize()
  base=V((1,0,0)) if abs(t.x)<.955 else V((0,1,0))
  x=(base-t*base.dot(t)).normalized();q=Matrix((x,t.cross(x),t)).transposed().to_quaternion()
  if o in prev and prev[o].dot(q)<0:q.negate()
  prev[o]=q;put(o,f,tuple(a),q,(o.scale.x,o.scale.y,axis.length/L))
 totals=collections.Counter();summary=[]
 def walk(kind,k,p0,p1,scale,first,last,old=None):
  speed=(p1-p0).length*24/(last-first)
  direction=(p1-p0).normalized()
  a=atan2(direction.x,-direction.y);right=V((cos(a),sin(a),0))
  bodyme=pick(models[kind])
  lows=pick(lower);allparts=[]
  if old:
   body=old[0];body.data=bodyme;body.animation_data_clear()
   for o in old[1:]:o.animation_data_clear()
  else:body=instance(bodyme,p0,scale=scale,name='行旅 · '+kind)
  body.scale=(scale,)*3;allparts.append(body)
  limbs=[]
  for j in range(2):
   thigh=old[1+j] if old else instance(lows[0],p0,scale=scale,name='行旅 · 膝上')
   thigh.data=lows[0];thigh.scale=(scale,)*3
   shin=instance(lows[1],p0,scale=scale,name='行旅 · 绑腿')
   shoe=instance(lows[2],p0,scale=scale,name='行旅 · 过街')
   limbs.append((thigh,shin,shoe));allparts.extend(limbs[-1])
  if kind=='cart':
   load=instance(cartme,p0,name='行旅 · 手推独轮车');wh=instance(wheelme,p0,name='行旅 · 随地轮')
   allparts.extend((load,wh))
  period=min(1.386,max(.864,scale*r(.948,1.125)/speed))
  init=r(0,1);lag=r(0,2*pi);swing=r(.0058,.0181);prev={}
  def advance(t):
   return p0+direction*(t*speed+.036*(sin(t*1.56+lag)-sin(lag)))
  def foothold(t,sign):
   q=advance(t)+right*(sign*.091*scale)
   q.z=g(q.x,q.y)
   return q
  slip=0.;contacts={};clock=0
  for fr in range(first-4,last+7,2):
   t=(fr-first)/24
   phase=t/period+init;theta=tau*phase
   p=advance(t);p.z=g(p.x,p.y)+.004
   p+=right*(swing*sin(theta+.29))
   if kind=='cart':p-=right*(swing*sin(theta+.29)*.76)
   p.z+=.008*scale*cos(2.*theta+.02)
   lean=.025+.014*cos(2.*theta-.21)
   if kind=='cart':lean=.052+.005*cos(2.*theta)
   put(body,fr,tuple(p),(.0+lean,.012*sin(theta+.49),a+.025*sin(theta)+.036*sin(.947*t+lag)))
   for j,(thigh,shin,shoe) in enumerate(limbs):
    sign=2*j-1
    u=(phase+.5*j)%1.;stand=.59
    a0=t-u*period+.5*stand*period
    A=foothold(a0,sign);B=foothold(a0+period,sign)
    q=max(0.,(u-stand)/(1.-stand));vf=q*q*(3.-2*q)
    toe=A.lerp(B,vf);toe.z+=.089*scale*sin(pi*q)**1.5
    if q==0.:
     key=(j,round(a0,4));stored=contacts.setdefault(key,toe.copy());slip=max(slip,(stored-toe).length)
    heel=.191*sin(tau*q)*sin(pi*q)
    put(shoe,fr,tuple(toe),(heel,0,a+sign*.078))
    foot=toe+V((0,0,.087*scale))
    hip=p+V((0,0,.849*scale))+right*(sign*.085*scale)
    axis=foot-hip;length=axis.length;axis.normalize()
    up=(direction-axis*direction.dot(axis)).normalized()
    knee=hip.lerp(foot,.507)+up*sqrt(max(.00012,(.413*scale)**2-(length*.5)**2))
    along(thigh,fr,hip,knee,prev,.416);along(shin,fr,knee,foot,prev,.408)
   if kind=='cart':
    base=advance(t);dust=base+direction*1.147;dust.z=.446+g(dust.x,dust.y)
    # Vertically settle the frame with the wheel. Rigid rotation rolls
    # the load without sliding the axle away from its socket.
    pitch=.014*sin(theta*2);roll=.026*sin(theta+.53);rot=Euler((pitch,roll,a))
    put(load,fr,tuple(dust-rot.to_matrix()@V((0,-1.147,.438))),rot)
    spin=(base-p0).dot(direction)/.447
    put(wh,fr,tuple(dust),(pitch+spin,roll,a))
   clock+=1
  for o in allparts:lifeline(o,first,last);linear(o)
  totals[kind]+=1
  summary.append(dict(id=k,kind=kind,start=first,end=last,body=body.name,fromXY=list(p0)[:2],toXY=list(p1)[:2],stepContacts=len(contacts),keys=clock,peakSlip_m=slip,scale=scale))
 def inside(row):
  name,x,y,z,x2,y2,z2,f,last=row
  return (abs(x)<16.4 and -398<y<-252.1 or abs(x)<61.54 and -248.1<y<-242.7 or abs(x)<21 and -234.<y<-210.)
 selected=[]
 for i,row in enumerate(traces):
  if not inside(row):continue
  name,x,y,z,x2,y2,z2,first,last=row
  ob=D.objects[name]
  feet=[D.objects['行路 · 足.%03d'%(14+2*i+j)] for j in (0,1)]
  assert abs((ob.scale.x-feet[0].scale.x))<.002 and ob.animation_data
  width=corridors[i][5]/ob.scale.x
  kind='pole' if width>.811 else 'shade' if width>.565 else 'bundle' if i%4==2 else 'walk'
  center0=V((x,y,0));center1=V((x2,y2,0))
  walk(kind,i,center0,center1,ob.scale.x,first,last,[ob,*feet])
  if first==1249 and abs(x)<15.9 and -373.<y and max(y,y2)<-257:
   selected.append((i,kind,center0,center1,ob.scale.x))
 # Keep the same walking corridors in the reverse view. Each pedestrian
 # walks a later, disjoint time range. No freeze on the aerial hold frame.
 for i,kind,p,q,sc in selected:
  walk(kind,i,p.lerp(q,.097),p.lerp(q,.097+119/191.),sc,241,360)
 def point(x,y):return V((x,y,0))
 # A transverse route is the one place where goods cross the central road.
 # Remain between two intersecting through lanes for the full shot.
 cart_checks=[]
 for f,end,xx,yy,speed in [(1249,1440,5.06,-290.515,-.91),(241,360,1.88,-290.594,-.894),(133,240,6.07,-290.515,-.931)]:
  p=point(xx,yy);q=point(xx+speed*(end-f)/24,yy-.079)
  low=1000.
  for c in corridors:
   if c[0]!=f:continue
   for t in np.linspace(0,1,101):
    d=p.lerp(q,float(t))
    dx=max(0.,abs((c[1]+t*c[3])-(d.x-.841))-.995)
    dy=max(0.,abs((c[2]+t*c[4])-d.y)-.56)
    low=min(low,float(hypot(dx,dy)-c[5]))
  if f==241:
   for _i,_k,start,finish,_scale in selected:
    low=min(low,min(abs(start.x),abs(finish.x))-max(abs(p.x),abs(q.x))-2.84)
  assert low>.035,(f,low)
  walk('cart','cart',p,q,1.,f,end)
  cart_checks.append([f,end,low])
 for o in S.objects:
  if o.name.startswith('临铺 · 交易'):o.data=pick(models['shelter'])
 report=dict(counts=dict(totals),models={k:len(a) for k,a in models.items()},chosenReverse=len(selected),cartClearance=cart_checks,segments=summary)
 note('CROSSINGS',dict(totals),len(selected),cart_checks,max(t['peakSlip_m'] for t in summary))
 (root/'records/approach-people.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
crossed_streets()
