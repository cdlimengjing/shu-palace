"""Four-beat walk for the pack pony. A level road is never assumed. The
toe-off curve and heel contact extrapolate in the same metric clock as the body."""
def packhorse():
 group('59a｜西行驮马与马夫')
 R.seed(27151);frames=list(range(-1,372));every=frames[::2];tailframes=frames[::3]
 p0=V((18.786,-250.87,0));period=1.224;speed=1.026
 def clock(f):
  t=(f-1)/24
  return t+.027*(sin(t*2.62-.34)+sin(.34))+.014*sin(1.5*t)
 def rootpos(f):
  t=clock(f)
  return p0+V((-speed*t,.034*sin(t*1.98)+.029*cos(t*1.335),0))
 def T(f):return tau*(clock(f)/period+.164)
 def spine(f):
  a=T(f);w=V((-.006*sin(a*2-.31),.024*sin(a-.53),.019+.0131*cos(a*2+1.52)))
  return w, Euler((.039*cos(a+.18),.022*sin(a*2+.17),-.027*cos(a-.46))).to_matrix()
 def poll(f):
  t=f/24;q=T(f)-.72
  bend=.096*cos(2*q-.61)+.41*swell(t,3.04,.29)-.257*swell(t,2.53,.361)
  yaw=.063*sin(q)+.17*swell(t,3.08,.69)
  p=V((.818+.017*sin(q*2)-.033*bend,.034*sin(q)+.216*yaw,1.499-.173*bend+.018*cos(2*q+.56)))
  return p,RZ(yaw)@RY(.979+.443*bend)@RX(-.049*sin(q))
 track=hkeys(obj('西行驮马'),frames,lambda f:(rootpos(f),(0,0,pi)))
 body=hkeys(obj('马 · 躯干重心',parent=track),frames,spine)
 head=hkeys(obj('马 · 枕骨',parent=body),frames,poll)
 pface=animal_head(head,False,every);pface.y*=-1
 m=Mesh()
 rib=[(-.782,1.051,.043,.066),(-.754,1.044,.118,.128),(-.691,1.031,.193,.201),(-.622,1.034,.245,.246),(-.478,1.029,.272,.274),(-.343,1.013,.264,.265),(-.237,.979,.255,.284),(-.102,.931,.286,.326),(.047,.913,.311,.344),(.181,.93,.303,.358),(.296,.96,.286,.369),(.387,.972,.258,.373),(.485,.957,.223,.345),(.558,.947,.159,.269),(.589,.961,.087,.19),(.612,.971,.021,.071)]
 def sinew(v,p,a):
  v.y*=1-.106*swell(p.x,-.238,.176)*swell(v.z,1.03,.088)-.397*max(0,sin(a))**8*swell(p.x,.352,.21)
  v.z+=.016*swell(p.x,-.552,.147)*cos(3*a)**2+.0032*cos(4*a+.4)
  return v
 ellipse(m,[(x,0,z,w,d,0) for x,z,w,d in rib],bay,46,3,sinew)
 chest=m.finish('马 · 胸肋与尻',parent=body)
 # Skin on the neck runs from a fixed breast attachment to the moving poll.
 def neck(f):
  tip,r=poll(f);x,y,z=tip
  sec=[(.291,0,1.137,.191,.148,-.731),(.375,0,1.119,.213,.258,-.73),(.422,0,1.163,.209,.291,-.783),(.461,.05*y,1.226,.193,.272,-.819),(.501,.12*y,1.281+.16*(z-1.5),.173,.259,-.806),(.582,.34*y,1.359+.38*(z-1.5),.153,.232,-.819),(.674,.67*y,1.429+.674*(z-1.5),.122,.183,-.682),(x-.07,.924*y,z-.014,.104,.144,-.263),(x-.016,y,z+.012,.082,.11,.08),(x+.012,y,z+.016,.051,.066,.157)]
  def model(v,p,a):
   v.y*=1.-.331*max(0,sin(a))**4+.054*sin(3*a)
   return v
  M=Mesh();ellipse(M,sec,bay,24,2,model)
  return M
 neckshape=capture('马 · 颈肩',body,every,neck,1)
 # Root motion is shared by mane bases. Tips lag behind each nod.
 def locks(f):
  p,rot=poll(f);x,y,z=p
  M=Mesh();rng=random.Random(730)
  spline=[(.237,0,1.304),(.341-.119,0,1.329),(.326,0,1.455+(z-1.5)*.15),(.472,.217*y,1.569+(z-1.5)*.396),(.58,.482*y,1.603+(z-1.5)*.58),(.717,.86*y,1.617+z-1.5),(.79,y,z+.105)]
  line=list(catmull(spline[1:],6))
  # A low velvet ridge, with a breaking contour of dark and pale fine locks.
  # Strands curl in the lee rather than describing regular vertical rods.
  for z0 in (.032,.073,.111):
   M.tube([V(co)-Zaxis*z0 for co in line],[.048+.0046*sin(i*.57) for i in range(len(line))],mane,11)
  for j in range(197):
   u=(j+rng.uniform(.13,.82))/197
   idx=u*(len(line)-1);v=int(idx);a=V(line[v]).lerp(V(line[v+1]),idx-v)
   side=-1 if rng.random()<.24 else 1
   amp=rng.uniform(.673,1.226);lag=sin(f*.226-j*.071)
   d0=rng.uniform(-.021,.022)
   span=(.103+.057*sin(pi*u))*(.92+.05*cos(j*.931)+.08*cos(j*.257))
   radius=rng.uniform(.0024,.0077) if j%5 else rng.uniform(.0012,.0023)
   lfac=.047+.036*sin(13.1*u)+.024*cos(31*u)
   ps=[];rs=[]
   for v in np.linspace(0,1,12):
    h=.049*sin(pi*v**.634)+.011*cos(1.2*j)*v-.049-.154*v*v*amp
    r=.014+span*(1-(1-v)**2.34)*(.837+.206*amp)+.024*sin(v*3.2+u*21.56)
    g=-lfac*v**1.22+.013*sin(4.86*v+u*19.3)+.015*lag*v*v
    ps.append(a+V((d0*.58+g,side*(r+.006*v*lag),h)))
    rs.append(.00021+radius*(1-v**2.15))
   M.tube(ps,rs,tips if j%8==0 else mane,4,False)
  return M
 capture('马 · 鬃毛',body,frames[::4],locks)
 follower_tail(body,False,(-.691,0,1.196),tailframes)
 forelock=Mesh()
 for j in range(52):
  r=U(.0017,.0054);dy=U(-.043,.046);w=U(.913,1.388)
  ps=[(-.138+.179*u*w,dy+.03*sin(u*3.721+dy*31)+.024*u,.032+.099*sin(u*2.061)+.003*u) for u in np.linspace(0,1,14)]
  forelock.tube(ps,np.linspace(r,.00019,len(ps)),tips if j%7==2 else mane,4,False)
 forelock.finish('骝马 · 额鬃',parent=head)
 # Shoulder and stifle positions under the skin. Actual footprints share a
 # stance index; the root and leg cancel each other until the toe leaves.
 legs=[(False,1,.0),(True,1,.249),(False,-1,.508),(True,-1,.759)]
 report=[];slips=[];tendons=[]
 for fore,side,offset in legs:
  lab=('左' if side==1 else '右')+('前' if fore else '后')
  X=.431 if fore else -.482;Y=(.142 if fore else .16)*side
  factor=.632 if fore else .671
  def sample(f):
   t=clock(f);v=t/period+.164-offset;n=floor(v);phase=v-n
   contact=(n+offset-.164+factor*.5)*period
   q=sat((phase-factor)/(1-factor));bias=smooth(q)
   hoofWorld=p0+V((-(X+speed*(contact+period*bias)),.035*sin((contact+period*bias)*1.98)+.029*cos((contact+period*bias)*1.335)-Y-side*.028*sin(pi*q)**2,0))
   h0=west_z(hoofWorld.x,hoofWorld.y)
   tip=.361*smooth((phase-factor+.094)/.094)*(1-smooth(q/.54))
   heel=.079*(1-smooth(phase/.089))+.079*smooth((q-.781)/.219)
   pitch=tip-heel+(.442 if fore else .416)*sin(pi*q)**1.52*cos(pi*q+.101)
   raiseZ=(.113 if fore else .081)*sin(pi*q)**1.72
   shoe=RZ(pi)@(hoofWorld-rootpos(f))
   shoe.z=h0+abs(sin(pitch))*(.095 if pitch>0 else .047)+raiseZ-.0011
   return shoe,RY(pitch),phase,q,hoofWorld,n,h0
  H={f:sample(f) for f in frames}
  hoofobj=hoof_mesh().finish('马 · 蹄 '+lab,parent=track)
  hkeys(hoofobj,frames,lambda f:H[f][:2])
  tag=None;pin=None
  for f in frames:
   p,r,a,q,foot,st,h=H[f]
   if f>1 and f<=369 and a<H[f-1][2]:
    t=f-a/(a+1-H[f-1][2])
    herd_log['marks'].append(dict(name=lab,f=round(t,4),x=round(foot.x,5),y=round(foot.y,5),z=round(h,5),limb='fore' if fore else 'hind'))
   if a<=factor:
    if st!=tag:tag=st;pin=foot
    slips.append((pin-foot).length)
  def limb(f):
   p,r,a,q,_,__,___=H[f];root1,spin=spine(f)
   fet=p+r@V((-.028,0,.147));claw=p+r@V((0,0,.058))
   live=sin(q*pi);theta=(a-.29)*tau
   M=Mesh()
   if fore:
    joint=root1+spin@V((.413+.039*cos(theta),side*.148,.973))
    elbow=root1+spin@V((.319+.092*cos(theta+1.52),side*.156,.733-.016*sin(theta)))
    knee=twojoint(elbow,fet,V((1,side*.003,0)),.341,.302)
    # The visible carpal bend is shallow during weight acceptance.
    center=elbow.lerp(fet,.543)
    knee=center.lerp(knee,.19+.772*live)
    pts=[(joint,.107,.137),(joint.lerp(elbow,.39)+Xaxis*.033,.116,.169),(elbow,.089,.13),(elbow.lerp(knee,.367),.072,.087),(elbow.lerp(knee,.765),.046,.052),(knee,.05,.055),(knee.lerp(fet,.196),.04,.04),(knee.lerp(fet,.578),.032,.035),(knee.lerp(fet,.862),.037,.043),(fet,.047,.051),(fet.lerp(claw,.67),.041,.045),(claw,.047,.054)]
   else:
    joint=root1+spin@V((-.501+sin(theta)*.031,side*.144,1.114))
    stifle=root1+spin@V((-.345+.097*cos(theta+1.32),side*.163,.694+.043*live))
    hock=twojoint(stifle,fet,V((-1,side*.009,0)),.383,.309)
    # The hock rotates backwards and the stifle forward, unlike the foreleg.
    hock=stifle.lerp(fet,.53).lerp(hock,.719+.223*live)
    pts=[(joint,.123,.145),(joint.lerp(stifle,.27)-Xaxis*.049,.15,.215),(joint.lerp(stifle,.581)-Xaxis*.029,.138,.193),(stifle-Xaxis*.061,.106,.139),(stifle.lerp(hock,.367)-Xaxis*.047,.086,.113),(stifle.lerp(hock,.751),.055,.076),(hock,.05,.061),(hock.lerp(fet,.231),.037,.042),(hock.lerp(fet,.641),.032,.035),(fet,.046,.049),(fet.lerp(claw,.61),.039,.045),(claw,.048,.051)]
   rows=[]
   for i,(v,w,d) in enumerate(pts):
    tangent=pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]
    tilt=.81*atan2(max(.025,-tangent.z),tangent.x)+.19*pi/2
    rows.append((*v,w,d,tilt))
   def colour(p):return darkbay if p.z>.512 else cream if (fore and side==1 or not fore and side==-1) and p.z<.21 else sable
   ellipse(M,rows,colour,16,2)
   return M
  tendons.append(capture('马 · '+lab+'肌腱',track,frames,limb,1))
  report.append([lab,len(H)])
 skin=seamless(False,track,spine,chest,neckshape,tendons,frames,bind=7)
 # Baggage has a separate saddle pad, two baskets and a load that settles.
 pack=hkeys(obj('马 · 驮架',parent=body),every,lambda f:((0,0,-.005-.005*sin(T(f)*2-.98)),(.017*sin(T(f)-.76),.006*cos(T(f)),0)))
 horse_load(pack)
 def front(f):
  a,b=spine(f);h,r=poll(f)
  return rootpos(f)+RZ(pi)@(a+b@(h+r@pface))
 def wrist(f):return V(bracing['缰%d'%f])
 span=[(front(f)-wrist(f)).length for f in frames]
 # The loose span has a fixed rest length; the visible sag follows the chord.
 rope=harness_morph(None,frames,front,wrist,'行马 · 控绳',.127,.0091)
 m=Mesh()
 for k in range(3):
  m.tube([(-.026-.009*k,.067*sin(a),-.166+.107*cos(a)-.009*k) for a in arange(24)+[0]],.0062,twist,7,False)
 m.finish('行马 · 挽绳',parent=bracing)
 for f in frames:del bracing['缰%d'%f]
 herd_log['motion']['pony']=dict(period_s=period,speed=speed,max_hoof_slip_mm=max(slips)*1000,order=[('F' if a else 'H')+('L' if b>0 else 'R') for a,b,c in legs],track=report)
 herd_log['harness']=dict(min_m=min(span),max_m=max(span),samples=len(frames),handler=handler.name)
 herd_log['drover']=driver_track;herd_log['footsteps']=driver_steps
 note('HORSE',herd_log['motion']['pony'],herd_log['harness'],len(herd_log['marks']))
 return track
