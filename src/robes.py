"""Slack woven garments. Dimensions are in metres for a wearer of about 1.66 m."""
R.seed(38794)
run('faces')
dyes=['384752','70604b','7d6b54','73675d','928570','695043','524c43','4f5e62','545e51','62403b','8a5248','7b4e46','55585b','958368','67554c','38404a','435751','545751','56504a','71362c','364b58','2c404b','474039','b79e7f','50322c','364144','605569']
bolts=[fabric('布匹 · %02d'%i,c,True) for i,c in enumerate(dyes)]
sole=grain('纳底','69533e',.764,.24,(1,1,5))
shoes=grain('千层布','282322',.64)
leather=grain('鞣革','392920',.554,.234)
indigo=bolts[0]
ochre=grain('织边','b2905f',.672,.16)
def drape(m,rows,c,n=32,flutes=10,waves=.008,depth=.0,forward=0,cap=True):
 # Each row contains height, half-width, half-depth, centre Y and an optional material override.
 phase=U(0,tau);a0=len(m.v);lo=rows[0][0];hi=rows[-1][0]
 for i,q in enumerate(rows):
  z,x,y=q[:3];v=q[3] if len(q)>3 else 0;mat=q[4] if len(q)>4 else c
  f=(z-lo)/(hi-lo+1e-6);j=len(m.v)
  for a in arange(n):
   folds=cos(flutes*a+phase+f*.72+.47*cos(3*a-f*4.1))*.53+.27*sin(flutes*2*a-phase-f*.64)+.22*cos(6*a+3*phase+f*3)
   folds+=.48*sin(f*27+sin(a+phase)*2+cos(a*3)+.641*cos(a*4))
   r=waves*folds
   fall=depth*max(0,sin(pi*f))*max(0,-cos(a))**2
   m.v.append(((x+r)*sin(a),v-(y+r)*cos(a)+fall+forward*f,z+waves*.61*(sin(a*2+f*.94+phase)+cos(a*4+f*1.53))))
  if i:m.bridge(j-n,j,n,mat,True)
 if cap:
  m.poly(tuple(range(a0,a0+n))[::-1],c);m.poly(tuple(range(j,j+n)),c)
def band(m,line,w,c,n=6):
 # A border follows the tangent as the lapel runs across the fabric, side vector set by x-z normal.
 rows=[]
 for k,p in enumerate(line):
  delta=V(line[min(k+1,len(line)-1)])-V(line[max(0,k-1)])
  cross=V((-delta.z,0,delta.x)).normalized()
  rows.append([tuple(V(p)+cross*((i/n-.5)*w)+V((0,-.0042*sin(pi*i/n),0))) for i in range(n+1)])
 m.grid(rows,c,True)
 for sign in [-1,1]:m.tube([row[0 if sign<0 else -1] for row in rows],w*.051,c,5)
def jacket(c,trim,sash,uniform,female,skin,casual):
 m=Mesh();w=.917 if female else 1
 p=[(-.079,.189,.127,.0),(-.029,.194,.137,.009),(.021,.18,.126,.004),(.056,.165,.11),(.087,.16,.104),(.101,.152,.103),(.137,.161,.112),(.159,.179,.136,.002),(.18,.182,.138,.0),(.197,.171,.127),(.216,.185,.135),(.241,.177,.132),(.296,.18,.136),(.36,.187,.143,-.008),(.419,.194,.139,-.007),(.467,.214,.132,-.006),(.49,.213,.116,-.001),(.532,.203,.107),(.553,.151,.092),(.569,.106,.082),(.578,.073,.066)]
 drape(m,[(q[0],q[1]*w,*q[2:]) for q in p],c,52,13,.0116 if casual else .00987)
 # Neck seated inside a layered standing undercollar.
 drape(m,[(.476,.075,.062),(.54,.066,.07),(.592,.057,.062,-.005),(.643,.061,.063,-.011),(.681,.055,.051,-.009)],skin,24,9,.00078)
 drape(m,[(.499,.098,.081),(.552,.093,.084),(.586,.086,.076),(.609,.081,.071,-.003)],liner,24,11,.0042)
 for s in (-1,1):
  line=[]
  for i in range(21):
   f=i/20;z=.604-f*(.236 if s<0 else .469)
   x=(.076-.083*f-.004*sin(pi*f)) if s<0 else (.077-.221*f-.042*sin(pi*f))
   x*=s*w
   h=np.interp(z,[q[0] for q in p],[q[1] for q in p])*w
   d=np.interp(z,[q[0] for q in p],[q[2] for q in p])
   y=-max(.4,1-(x/h)**2)**.5*d-.0139-.007*(s==1)-.012*sin(pi*f)
   line.append((x,y,z))
  band(m,[(x-s*.01,y+.005,z+.002) for x,y,z in line],.047,liner)
  band(m,line,.052,trim)
  if uniform:band(m,[(x+s*.017,y-.006,z-.003) for x,y,z in line],.0062,ochre,3)
  pts=[(s*.083*sin(a),-.004-.077*cos(a),.576+.005*sin(a*3)) for a in np.linspace(pi*.41,pi,13)]
  m.tube(pts,.022,trim,7)
 if uniform:
  drape(m,[(.083,.191*w,.144),(.093,.188*w,.132),(.141,.188*w,.134),(.149,.184*w,.13)],leather,32,10,.001)
  for a in arange(15):
   m.box(sin(a)*.186*w,-cos(a)*.137,.117,.036,.012,.042,brass,a)
 else:
  drape(m,[(.039,.199*w,.146),(.052,.201*w,.148),(.074,.201*w,.15),(.09,.199*w,.148),(.11,.196*w,.146),(.128,.197*w,.147),(.143,.198*w,.149)],sash,36,8,.0077)
  for j in range(4):
   m.tube([(.199*w*sin(a),-.149*cos(a),.066+.02*j+.011*sin(a+3*j)+.0036*cos(3*a+j)) for a in np.linspace(0,tau,35)],.0061,sash,5)
  m.ball((-.1,-.113,.101),(.039,.032,.033),sash,13)
  for i in [-1,1]:
   band(m,[(-.1+(.046*i-.051)*t-.024*sin(3*t),-.129-.015*t-.023*sin(2.74*t),.106-(.157+.033*i)*t) for t in np.linspace(0,1,16)],.042,sash)
  if casual:
   m.ball((.172,.014,.023),(.053,.064,.081),trim,10)
   m.tube([(.143,-.046,.118),(.178,.011,.087),(.153,.054,.122)],.0086,twine,5)
 return m.finish('交领短袍' if casual else '交领衣')
def skirt(c,trim,style,female,detail):
 m=Mesh()
 long=style in ('uniform','service','robe') or female
 length=U(.576,.704) if long else U(.176,.251)
 uniform=style=='uniform';n=60 if detail else 32
 phase=U(-pi,pi)
 # Extra volume at the front and sides lets the knees pass one another.
 for i in range(25):
  f=i/24;t=1-f;z=.095-(length+.095)*t
  depth=.124+(.118 if long else .083)*t
  width=.162+(.121 if long else .059)*t**.786
  idx=len(m.v)
  for j in range(n):
   a=tau*j/n
   x=cos(a*14+t+phase+.472*sin(a*3))+.33*cos(23*a+phase+f*2)+.44*sin(a*4+f*3)+.195*sin(t*21+sin(6*a)*1.79)
   p=(.005+.0117*t)*x
   m.v.append(((width+p)*sin(a),-(depth+p)*cos(a)-.014*t,z+.0104*t*cos(4*a+phase)+.011*sin(a+phase)*t))
  if i:m.bridge(idx-n,idx,n,trim if i==1 and style!='work' else c,True)
 # The lower edge is open. Pleats follow the moving legs.
 o=m.finish('衣裾')
 o.shape_key_add(name='静垂')
 for j,name in enumerate(['迈步','拂风','膝前']):
  k=o.shape_key_add(name=name);k.slider_min=-1
  for idx,(x,y,z) in enumerate(m.v):
   t=min(1,(.103-z)/(.091+length))**1.26
   u=atan2(x,-y)
   if j==0:
    q=sin(u*2)*.038
    k.data[idx].co=(x+q*t*.35,y+(.122 if long else .076)*t*tanh(8*x)+.013*t*cos(u*8),z+t*q*.554)
   elif j==1:
    k.data[idx].co=(x+t*.021*sin(3*u+.13),y+t*.027+t*.016*sin(u*5),z+.018*t*cos(u+.639))
   else:k.data[idx].co=(x+sin(u)*t*.013,y-t*(.089 if long else .052)*max(0,cos(u))**2,z+.036*t*max(0,cos(u)))
 return o
def garment_limb(kind,c,trim,skin,style,side,detail):
 m=Mesh();long=style in ('service','uniform','robe');n=28 if detail else 16
 # The positive Z axis goes from the proximal joint to the distal one.
 if kind=='thigh':
  p=[(-.066,.079),(-.024,.099),(.061,.102),(.15,.096),(.204,.102),(.252,.092),(.309,.096),(.35,.085),(.361,.099),(.387,.092),(.408,.088),(.447,.076),(.466,.052)]
  drape(m,[(z,r*(.73 if long else .94),r*(.73 if long else .96)) for z,r in p],c,n,7,.009)
 if kind=='shin':
  p=[(-.035,.067),(-.008,.087),(.016,.086),(.038,.097),(.07,.092),(.085,.104),(.113,.104),(.13,.091),(.161,.089),(.22,.078),(.228,.086),(.25,.074),(.266,.064),(.275,.071),(.292,.064),(.302,.058)]
  drape(m,[(z,r*(.7 if long else .894),r*(.67 if long else .92)) for z,r in p],c,n,8,.010)
  p=[(.16,.068),(.2,.067),(.25,.061),(.28,.056),(.345,.043),(.38,.041),(.42,.041),(.439,.038)]
  drape(m,[(z,r,.97*r) for z,r in p],trim if not long else blackhat,n,6,.004)
  if not long:
   for k in range(6):m.tube([((.057-.0035*k)*cos(a),(.059-.0034*k)*sin(a),.281+.021*k+.012*cos(a)) for a in np.linspace(0,tau,19)],.0066,trim,5,False)
 if kind=='upper':
  p=[(-.067,.049),(-.045,.074),(-.021,.089),(.021,.104),(.06,.101),(.091,.108),(.132,.095),(.148,.101),(.154,.116),(.17,.117),(.18,.107),(.213,.109),(.246,.104),(.274,.108),(.293,.092),(.312,.089),(.334,.068)]
  drape(m,[(z,r*.83,r*(.966 if long else .817)) for z,r in p],c,n,9,.009)
 if kind=='fore':
  if long:
   p=[(-.033,.082,.095),(.01,.101,.121),(.048,.109,.126),(.082,.106,.129),(.101,.109,.131),(.136,.118,.136),(.164,.111,.136),(.212,.104,.138),(.255,.105,.143),(.266,.104,.142),(.271,.094,.13)]
   drape(m,[(z,.82*r,.821*h,.0,trim if z>.254 else c) for z,r,h in p],c,n,8,.0084)
   drape(m,[(.248,.061,.056),(.267,.067,.064),(.281,.067,.068),(.288,.06,.058)],liner,n,7,.005)
  else:
   p=[(-.022,.066),(.002,.081),(.03,.096),(.057,.09),(.089,.085),(.099,.094),(.107,.093),(.128,.084),(.141,.089),(.156,.078),(.17,.077),(.172,.067),(.19,.068),(.2,.058)]
   drape(m,[(z,.92*r,.90*r,0,trim if z>.16 else c) for z,r in p],c,n,6,.0088)
   drape(m,[(.122,.044,.048),(.165,.042,.044),(.216,.036,.037),(.256,.031,.029),(.277,.03,.03)],skin,n,5,.0014)
 return m.finish('衣纹 · '+kind)
def shoe(c,side,formal):
 m=Mesh()
 for z,h,d,col0 in [(-.077,.02,1,sole),(-.057,.005,.971,liner),(-.052,.048,.982,shoes)]:
  p=[]
  for k in range(5):
   t=k/4
   pts=[]
   for a in arange(24):
    q=(1+cos(a))/2
    w=(.045+.016*q)*d*(1-.14*t*t*(1 if z>-.054 else 0))
    y=-.055-.125*cos(a)
    pts.append((sin(a)*w+side*.007*q,y,z+h*t+max(0,q-.78)**2*.164))
   p.append(pts)
  idx=len(m.v);m.grid(p,col0,True,True);m.poly(tuple(range(idx,idx+24))[::-1],col0);m.poly(tuple(range(idx+96,idx+120)),col0)
 m.ball((0,-.011,.0),(.049,.073,.052),shoes,16)
 if formal:
  drape(m,[(-.044,.05,.059),(.037,.047,.055),(.122,.057,.056),(.177,.071,.076),(.181,.071,.075)],shoes,20,7,.004)
 else:
  for i in range(3):m.tube([(.049*sin(a),-.049-.021*i-.013*cos(a),-.008+.021*cos(a)) for a in np.linspace(-pi/2,pi/2,11)],.0043,shoes,5)
 return m.finish('履')
def hand(skin,side,grip):
 # Local down -Z, thumb forward; grip center at the base of the fingers.
 m=Mesh();u=side
 m.ball((.003*u,0,-.041),(.024,.044,.061),skin,12)
 m.ball((.0,0,.0),(.021,.032,.038),skin,12)
 for j in range(4):
  y=(j-1.5)*.0195
  w=[.0098,.0106,.0094,.0076][j];length=[.073,.083,.077,.057][j]
  pts=[(.004*u,y,-.068),(.004*u,y*1.031,-.079)]
  for k in range(3):
   a=[.31,.684,.931][k] if not grip else [1.09,2.309,2.967][k]
   dx=(length*[.438,.319,.243][k])
   p=pts[-1];pts.append((p[0]-u*dx*sin(a),p[1]*1.028,p[2]-dx*cos(a)))
  m.tube(pts,[w*1.2,w,w*.986,w*.851,w*.741],skin,7)
  m.ball(pts[-1],w*.749,skin,7,4)
 m.tube([(.0,-.011,-.016),(-.014*u,-.029,-.031),(-.021*u,-.042,-.05),(-.038*u,-.039,-.071),(-.046*u,-.03,-.077)],[.021,.019,.012,.011,.0087],skin,8)
 return m.finish('掌')
