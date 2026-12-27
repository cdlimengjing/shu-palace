"""Further work at normal viewing distances: brackets, tile relief, screen, bench and tea ware."""
def finishmix(n,c,rough=.48,metal=0,freq=3,contrast=.37,gain=1,depth=.003):
 t=Shader(n,c,rough,metal);p=t.tex()
 v=t.noise(p,freq,4.0,.64,.193);u=t.noise(p,freq*7,3,.681,.427)
 gainmap=t.remap(t.op('ADD',t.op('MULTIPLY',u,.27),t.op('MULTIPLY',v,.73)),.25,.754,(1-contrast)*gain,(1+contrast)*gain)
 t.set('Base Color',t.mix(1,c,gainmap,'MULTIPLY'));t.set('Roughness',t.remap(v,.25,.81,max(.1,rough-.165),min(.9,rough+.2)))
 t.bump(t.noise(p,freq*19,3,.639),.378,depth)
 return t.m
burnish=finishmix('铜泛金','b18742',.371,.69,13,.494,1,.00088)
remgold=finishmix('暗金 · 销金','c89847',.414,.645,5.3,.59,.9,.00072)
bronze=finishmix('镂铜 · 氧化','72502f',.466,.49,17,.63,.77,.00068)
jade=finishmix('嵌碧','15483f',.31,.22,6,.543,1,.00077)
carved=finishmix('老漆木','5d281b',.414,.04,4,.62,1,.0021)
plum=finishmix('心板','642c1c',.409,.07,7.7,.43,.87,.0013)
def paths(m,ps,r,c,s=7):
 m.tube([tuple(v) for v in ps],r,c,s,False)
def circle_xz(m,x,y,z,r,rod,c,num=48):
 paths(m,[(x+r*cos(a),y,z+r*sin(a)) for a in np.linspace(0,tau,num+1)],rod,c)
def deco(m,p,w,h,c,style=0):
 x,y,z=p
 # Interlocked ruyi scrolls with cloud feet.
 for s in [-1,1]:
  for j,(cx,cz,rad) in enumerate([(0,.214,.41),(.427,.054,.312),(.693,-.203,.19)]):
   if j==0 and s<0:continue
   pts=[]
   for k in range(19):
    t=k/18;a=-pi*.31+tau*t*1.226;r=rad*(1-.83*t)
    pts.append((x+w*s*(cx+cos(a)*r),y-.007*t,z+h*(cz+sin(a)*r)))
   paths(m,pts,max(.0014,.058*h),c,5)
  pts=[(x+s*w*(.112+t*.916),y,z+h*(-.485-.117*sin(pi*t*2)+.325*t*t)) for t in np.linspace(0,1,11)]
  paths(m,pts,.071*h,c,6)
def stoneFlower(m,x,y,z,r,c,bg):
 m.rod((x,y+.006,z),(x,y-.012,z),r*.96,bg,30)
 circle_xz(m,x,y-.012,z,r*.931,r*.032,c,27)
 for a in arange(8):
  out=[]
  for b in [0,1]:
   p=[]
   for t in np.linspace(0,1,7):
    d=(.132+.682*t)*r
    u=a+(-1 if b==0 else 1)*.314*sin(pi*t)**.719
    p.append((x+cos(u)*d,y-.015-r*.068*sin(t*pi),z+sin(u)*d))
   paths(m,p,r*.023,c,5)
  m.ball((x+.453*r*cos(a),y-.024,z+.453*r*sin(a)),(r*.307,r*.052,r*.111),c,8,5,Matrix.Rotation(-a,3,'Y'))
 m.ball((x,y-.024,z),(r*.179,r*.122,r*.179),c,10)
def eave_detail():
 group('22｜莲纹滴水与细木')
 R.seed(364)
 # True relief on the exposed sides. Small errors in the firing and glaze, rather than a copy of a photo.
 colors=[finishmix('莲瓣瓦 '+str(i),c,.32,.021,26,.43,1,.00114) for i,c in enumerate(['34594a','436854','426552','31544a','233c31','466550'])]
 opal=finishmix('积釉','273d31',.167,.012,17,.433,.94,.0017)
 scarTile=grain('釉裂 · 积灰','312820',.798,.22)
 limebase=finishmix('露胎','785331',.695,.0,41,.79,1,.0016)
 m=Mesh()
 for i in range(6):
  m=Mesh();v=colors[i]
  # Tile cap with concentric rings, center boss and overlapping relief petals.
  m.rod((0,-.02,0),(0,-.04,0),.087,v,30)
  m.rod((0,-.04,0),(0,-.043,0),.072,opal,30)
  for r in [.086,.071,.024]:
   circle_xz(m,0,-.045,0,r,.0051 if r>.07 else .0032,v,32)
  for k,a in enumerate(arange(10)):
   q=[]
   for j in range(7):
    t=j/6;r=.022+.046*t;theta=.271*sin(t*pi)**.6
    q.append([(r*cos(a+w*theta),-.0467-(1-w*w)*.009*sin(pi*t),r*sin(a+w*theta)) for w in [-1,-.5,0,.5,1]])
   m.grid(q,v,True)
   paths(m,[p[0] for p in q],.00191,colors[(i+1)%6],4)
  m.ball((0,-.048,0),(.018,.008,.018),v,12)
  for a in arange(8):m.ball((.0175*cos(a),-.054,.0175*sin(a)),.00314,pick([opal,v]),6,4)
  # Glaze drips, soot and pinholes. The shield is modelled in two halves with a curved lip.
  xx=.111;Z=-.046
  for s in [-1,1]:
   m.face([(xx,-.116,Z+.042),(xx+s*.101,-.10,Z+.041),(xx+s*.076,-.099,Z-.062),(xx,-.116,Z-.142)],v)
   paths(m,[(xx+s*.098,-.113,Z+.042),(xx+s*.078,-.115,Z-.062),(xx,-.123,Z-.142)],.0055,v,6)
   paths(m,[(xx+s*.078,-.119,Z+.039),(xx+s*.068,-.12,Z-.052),(xx,-.126,Z-.13)],.0031,opal,5)
   p=[(xx+s*(.033+.028*(1-t)*cos(t*tau*1.2-.62)),-.126,Z-.016+.034*(1-t)*sin(t*tau*1.2-.62)) for t in np.linspace(0,1,17)]
   paths(m,p,.00341,colors[(i+1)%6],6)
  paths(m,[(xx,-.128,Z+.01),(xx,-.132,Z-.054),(xx,-.128,Z-.094)],.004,v,5)
  m.ball((xx,-.129,Z-.063),(.0097,.006,.0118),v,9)
  for j in range(5):
   t=U(-1,1)
   m.ball((xx+t*.071,-.121,Z+U(-.042,.021)),(U(.00062,.00116),.0014,U(.0007,.00266)),pick([opal,v,limebase]),6,3)
  # Opaque clay under crazed glaze. Short broken rims, pits and iron-rich runoff.
  for j in range(19 if i in (2,4) else 5):
   a=U(-pi,pi);r=U(.073,.089)
   c=pick([opal,opal,limebase,colors[4]])
   m.ball((r*cos(a),-.046,r*sin(a)),(U(.00073,.0023),.00161,U(.0011,.0038)),c,6,3)
  for j in range(1+(i==1)*4):
   u=U(-.055,.059)
   h=U(.007,.034)
   m.tube([(xx+u+.0018*sin(t*7+j),-.12-abs(u)*.029,Z+.033-t*h) for t in np.linspace(0,1,8)],U(.00057,.00123),pick([opal,limebase,colors[4]]),4)
  if i in (0,3,5):
   u=U(-.029,.037)
   m.tube([(xx+u+.015*t+.0027*sin(t*13),-.128+.006*t,Z+.04-.158*t) for t in np.linspace(0,1,12)],.000673,scarTile,4)
  proto=m.finish('缠枝勾头 · 窑口')
  if not i:protos=[]
  protos.append(proto)
 w=72.72;d=36.72;h=5.7;z=14.836
 num=round(w/.222);pitch=w/num
 m=Mesh()
 for j in range(40,306):
  x=-w/2+j*pitch;t=-.004;rel=abs(x)*2/w
  p=(x,-d/2+t*d*.5,z+h*(.621*t+.379*t*t+.034*rel**3+.15*(1-t)**2*rel**6)+.022)
  if -24<x<1:
   # Variations at laying: follow the purlin and keep the drip point within a few mm of its animation.
   pry=.0019*sin(j*2.313)+.0012*sin(j*.573)
   q=V(p)+V((U(-.001,.001),U(-.003,.003),pry))
   o=instance(pick(protos),q,(U(-.013,.014),U(-.018,.017),U(-.019,.019)),(U(.989,1.011),1,U(.987,1.014)))
   if j%2==0:
    u=x+pitch*.5
    m.box(u,-18.35,p[2]-.343,.144,.109,.139,edgered)
    m.box(u,-18.411,p[2]-.343,.127,.014,.119,teal)
    m.box(u,-18.419,p[2]-.343,.092,.011,.083,paint)
    m.box(u,-18.429,p[2]-.343,.056,.011,.057,carved,Quaternion((0,1,0),pi/4).to_matrix())
    m.rod((u,-18.433,p[2]-.343),(u,-18.44,p[2]-.343),.0177,burnish,10)
  if -32<x<32 and j%3==0:
   for s in [-1,1]:m.rod((x,s*15.351,13.748),(x,s*15.384,13.748),.033,remgold,7)
 for o in protos:kill(o)
 m.finish('望板 · 木钉与椽头',uv=True,bev=.00125)
 light('檐前天光',(-16,-22,12.077),(-13,-17.5,14.45),198,5.7,(.834,.897,1))
 light('檐珠 · 天井反光',(-17.64,-20.56,15.55),(-16.3,-18.56,14.73),93,1.86,(.93,.972,1))
def pigment(m,x,y,z,r,side,angle=0):
 # Raised cloud-dragon on the recessed center of a carved panel, no rank inscribed.
 def loc(u,v,d=.0):
  return V((x+side*r*(u*cos(angle)-v*sin(angle)),y-r*d,z+r*(v*cos(angle)+u*sin(angle))))
 for j in range(3):circle_xz(m,x,y-.006,z,r*(1-.041*j),.012*r,burnish)
 for j in range(25):
  a=tau*j/25
  paths(m,[loc(cos(a+b)*v,sin(a+b)*v,.016) for v,b in [(.912,.002),(.812,.076),(.808,.094),(.882,.194),(.907,.22)]],.012*r,remgold,5)
 def body(t):
  a=1.53+t*6.817
  return (.546*cos(a)-.054*cos(4*a),.594*sin(a)+.05*cos(3*a))
 pts=[]
 for j in range(71):
  t=j/70;u,v=body(t)
  pts.append(loc(u,v,.033+.053*sin(t*12.56)))
 sizes=[r*(.115-.083*(j/70)**1.169) for j in range(71)]
 paths(m,pts,sizes,remgold,10)
 for j in range(1,68,2):
  p=pts[j];a=(pts[j+1]-pts[j-1]).normalized();n=V((a.z,0,-a.x))
  rad=sizes[j];m.tube([p+n*cos(t)*rad+V((0,-1,0))*sin(t)*rad+.29*rad*a*cos(3*t) for t in np.linspace(.09,3.09,8)],r*.0096,bronze,5,False)
  if j%4==1:m.tube([p+n*.74*rad,p+n*1.49*rad+a*.9*rad,p+n*1.35*rad+a*2.11*rad],[.022*r,.029*r,.001*r],burnish,6)
 for t,sg in [(.21,1),(.41,-1),(.57,1),(.72,-1)]:
  u,v=body(t);p=loc(u,v,.109)
  elbow=loc(u*.456,v*.682,.117)
  foot=loc(u*.462+.203*sg,v*.42-.12,.161)
  m.tube([p,elbow,foot],[r*.061,r*.046,r*.032],burnish,7)
  for k in [-1,0,1]:
   m.tube([foot,foot+V((r*.056*sg,0,.073*r*k)),foot+V((r*.119*sg,.0,r*(.123*k-.029)))],[.026*r,.019*r,.002*r],burnish,5)
 m.ball(loc(.071,.516,.138),(r*.184,r*.113,r*.142),burnish,16)
 m.ball(loc(.216,.423,.151),(r*.167,r*.086,r*.077),remgold,13)
 for i in [-1,1]:
  m.ball(loc(.126+i*.087,.528,.223),r*.033,bronze,10)
  m.ball(loc(.144+i*.087,.532,.25),r*.014,cream,8)
  paths(m,[loc(.021+i*.06,.619,.154),loc(-.088+i*.107,.72,.142),loc(-.249+i*.117,.734,.114)],.021*r,remgold,6)
  paths(m,[loc(.317-.24*t,.419+i*.083-.19*sin(pi*t)+i*.021*sin(3*t*pi),.189) for t in np.linspace(0,1,19)],.009*r,remgold,5)
 for j in range(7):
  a=j*.761
  paths(m,[loc(-.061-.092*t+.029*j-.088*sin(t*pi),.517-.203*t+.086*cos(a)*t,.131) for t in np.linspace(0,1,11)],.017*r,burnish,5)
 m.ball(loc(.011,.072,.086),r*.081,remgold,14)
def hallart():
 group('23｜殿内陈设')
 m=Mesh()
 for j in range(-3,4):
  x=j*1.47;y=7.1-.19*abs(j)**1.62;h=4.92-.35*abs(j)
  z0=4.11
  # Raised inserts cover the simple petal relief of the earlier study.
  m.box(x,y-.183,z0+h*.55,1.102,.067,h*.728,carved if j==0 else jade)
  for a in [-1,1]:
   m.box(x+a*.53,y-.236,z0+h*.55,.016,.033,h*.719,burnish)
   for i in range(26):
    v=z0+h*(.208+i*.0273)
    m.box(x+a*.485,y-.224,v,.051,.018,h*.012,remgold)
   for z in [.213,.896]:
    m.box(x,y-.236,z0+h*z,1.097,.033,.024,burnish)
    m.box(x+a*.384,y-.24,z0+h*(z+(.034 if z<.4 else -.034)),.034,.029,h*.054,burnish)
  pigment(m,x,y-.248,z0+h*.545,.451,-1 if j<0 else 1,.11*j)
  for sign in [-1,1]:
   for k in [0,1]:
    q=z0+h*(.55+sign*(.177+k*.077))
    deco(m,(x,y-.235,q),.369,.255 if k else .219,burnish)
    for s in [-1,1]:m.ball((x+s*.372,y-.24,q+sign*.051),(.022,.018,.029),remgold,7)
   for k in [0,1,2]:
    m.rod((x+sign*.35,y-.236,z0+h*(.267+.273*k)),(x+sign*.35,y-.284,z0+h*(.267+.273*k)),.035,remgold,10)
  z=z0+h+.119
  for side in [-1,1]:
   m.tube([(x+side*.71,y-.014,z),(x+side*.53,y-.048,z+.046),(x+side*.362,y-.054,z+.042),(x+side*.145,y-.068,z+.211),(x,y-.068,z+.228)],[.053,.068,.047,.082,.091],carved,10)
   paths(m,[(x+side*.71,y-.072,z),(x+side*.53,y-.108,z+.046),(x+side*.362,y-.105,z+.042),(x+side*.145,y-.159,z+.211),(x,y-.164,z+.228)],.0221,burnish)
  stoneFlower(m,x,y-.131,z+.156,.121,burnish,plum)
 m.box(0,5.946,5.75,1.593,.089,1.111,plum)
 pigment(m,0,5.842,5.755,.461,1)
 for s in [-1,1]:
  for side in [-1,1]:
   deco(m,(side*.581,5.858,5.744+s*.348),.196,.144,remgold)
  m.box(s*.748,5.877,5.757,.03,.034,1.053,burnish)
  m.box(0,5.877,5.747+s*.508,1.519,.034,.033,burnish)
  for j in range(9):
   a=4.913+j*.143
   rr=.083+.023*cos(1.51*j)
   m.lathe((s*1.015,a,5.516),[(rr*.85,-.038),(rr,.0),(rr*.86,.037)],burnish,13,Matrix.Rotation(pi/2,3,'X'))
 # Fine metal rims and cloud scrolls on the front of the dais.
 for i in [-1,1]:
  for j in range(5):deco(m,(i*(2.53+.893*j),2.145,3.772),.313,.182,remgold)
 m.finish('雕屏 · 云龙与宝珠',uv=True)
 # Interior half light, gold warmed by bounced light off the courtyard.
 light('窗牖返光',(-4.156,-.066,8.11),(0,6.21,5.67),518,3.1,(1,.677,.402))
 light('烛台回光',(3.6,4.346,6.48),(0,5.4,5.23),72,1.43,(1,.562,.262))
 light('厅内柔光',(0,-.773,9.124),(-.2,.551,4.81),325,4,(.819,.887,1))
eave_detail()
hallart()
if (root/'src/desk.py').exists():run('desk')
if (root/'src/court.py').exists():run('court')
