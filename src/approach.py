"""South of the three bridges. The recorded objects are shown in an interpretive arrangement."""
group('28｜狮表与南坊')
R.seed(867334)
def arrival():
 pat=surface('狮身青石 · 风化','817e6d','rock_pitted_mossy',1.81,(.04,.53),(.51,.832),.71,'BOX')
 dim=surface('石刻 · 背阴','535547','mossy_rock',1.24,.86,(.483,.73),.619,'BOX')
 pale=surface('青白石 · 凿','9b9584','rock_pitted_mossy',2.441,(.06,.713),(.48,.75),.563,'BOX')
 for sign in (-1,1):
  m=Mesh()
  def pt(u,v,z):return (12.471*sign+u,-248.73+v,z)
  for z,w,d,h,c in [(.12,2.15,2.73,.287,oldstone),(.316,2.032,2.617,.14,pat),(.446,1.911,2.48,.149,pale),(.763,1.646,2.19,.58,pat),(1.027,1.83,2.46,.156,pale),(1.192,2.02,2.565,.189,pat),(1.31,1.973,2.493,.103,dim)]:
   m.box(*pt(0,0,z),w,d,h,c)
  for s in (-1,1):
   for i in range(7):
    u=(i-3)*.244;v=(i-3)*.281
    for z in (.511,.966):
     m.ball(pt(u,s*1.09,z),(.118,.086,.116),pale,8)
     m.ball(pt(s*.823,v,z),(.079,.139,.119),pale,8)
   for v in [-.675,0,.675]:
    m.tube([pt(s*.834,v+.203*cos(t),.737+.116*sin(2*t)) for t in np.linspace(0,tau,26)],.034,pale,5)
  # Haunches, throat, flared ears, nostrils, stepped brows and curling mane.
  m.ball(pt(0,.261,2.044),(.617,.835,.872),pat,19,13)
  m.ball(pt(0,-.286,2.493),(.671,.563,.935),pat,18,11)
  m.ball(pt(0,-.576,3.156),(.633,.533,.571),pat,22,16)
  m.ball(pt(0,-1.054,3.117),(.239,.163,.153),dim,14)
  m.ball(pt(0,-.947,2.815),(.376,.184,.176),pat,15)
  m.tube([pt(q,-1.15+.52*q*q,2.926+.066*cos(q*6)) for q in np.linspace(-.327,.327,19)],.024,dim,7)
  for s in [-1,1]:
   m.ball(pt(.459*s,.414,1.808),(.341,.543,.484),pat,13)
   m.ball(pt(.587*s,-.022,1.466),(.218,.354,.167),pat,12)
   m.tube([pt(.336*s,-.31,2.561),pt(.414*s,-.523,2.184),pt(.41*s,-.652,1.585)],[.282,.238,.184],pat,13)
   m.ball(pt(.412*s,-.781,1.523),(.263,.321,.179),pat,12)
   for v in (-.124,0,.124):m.ball(pt(.41*s+v,-.981,1.471),(.076,.138,.094),pale,10)
   m.ball(pt(.261*s,-1.001,3.019),(.237,.191,.161),pat,13)
   m.ball(pt(.213*s,-1.045,3.252),(.109,.073,.099),pale,15)
   m.ball(pt(.206*s,-1.11,3.26),(.043,.026,.047),dim,9)
   m.ball(pt(.531*s,-.57,3.492),(.184,.14,.225),pat,12)
   m.ball(pt(.541*s,-.671,3.497),(.083,.071,.124),dim,11)
   m.tube([pt(.064*s,-1.052,3.323),pt(.239*s,-1.031,3.407),pt(.411*s,-.979,3.362),pt(.47*s,-.784,3.311)],[.054,.096,.087,.058],pat,11)
   m.ball(pt(.102*s,-1.195,3.091),(.045,.043,.03),dark,8)
  for i in range(56):
   a=tau*(i%16)/16+.112*(i//16);b1=-.371+(i//16)*.367
   if sin(a)<-.713 and b1<.59:continue
   x=.668*cos(a)*cos(b1);y=-.384+.615*sin(a)*cos(b1);z=3.043+.757*sin(b1)
   m.ball(pt(x,y,z),(.138,.151,.167),pat,10)
   m.tube([pt(x+cos(a)*.116-sin(a)*.108*t*cos(9.8*t),y+sin(a)*.119+cos(a)*.106*t*cos(9.8*t),z+.114*t*sin(t*9.8)) for t in np.linspace(.094,1,17)],.026,pale,5)
  m.tube([pt(-.051,.843,1.873),pt(.266*sign,1.22,2.158),pt(.383*sign,1.103,2.395),pt(.129*sign,.96,2.479)],(.13,.109,.161,.08),pat,10)
  m.finish('石狮 · 桥南',uv=True,bev=.007)
  m=Mesh()
  cx=sign*13.664;cy=-252.91
  for z,w,h,c in [(.136,2.136,.286,slate),(.34,1.866,.172,oldstone),(.594,1.39,.342,pat),(.807,1.59,.177,pale)]:m.box(cx,cy,z,w,w,h,c)
  m.lathe((cx,cy,0),[(.679,.842),(.599,1.056),(.471,1.11),(.476,1.23),(.359,1.32),(.336,5.423),(.425,5.489),(.409,5.717),(.536,5.821),(.529,5.982),(.412,6.091),(.396,6.16)],pale,10)
  for side in (-1,1):
   m.ball((cx+side*.517,cy,5.147),(.289,.153,.271),pat,11)
   m.ball((cx+side*.828,cy,5.192),(.241,.131,.173),pat,13)
   m.tube([(cx+side*(.343+.724*t),cy,5.248+.074*sin(t*5.91)+.138*t) for t in np.linspace(0,1,17)],.112,pale,8)
  m.ball((cx,cy,6.403),(.292,.291,.375),pat,15,10)
  m.finish('石表 · 桥南',uv=True,bev=.009)
 m=Mesh()
 for x in [-10.83,-5.23,5.23,10.83]:
  ht=10.91 if abs(x)<6 else 8.21
  m.box(x,-466,.231,1.54,2.613,.523,slate)
  m.lathe((x,-466,0),[(.728,.49),(.672,.91),(.489,1.214),(.358,1.38),(.327,ht),(.436,ht+.08),(.171,ht+.51)],pale,10)
  for s in [-1,1]:m.beam((x,-466+1.21*s,.261),(x,-466,2.566),.698,.532,pat)
 for x,w,h in [(0,11.42,10.52),(-8.12,6.72,7.78),(8.12,6.72,7.78)]:
  for delta,t,c in [(0,.394,paint),(-.71,.199,gold),(-1.38,.49,redwood),(-2.03,.29,teal)]:m.box(x,-466,h+delta,w,.357,t,c)
  for s in [-1,1]:
   m.beam((x+s*w*.345,-466,h-2.157),(x+s*w*.447,-466,h-3.411),.317,.292,edgered)
   for i in range(22):
    u=x+w*(i/21-.5)
    m.beam((u,-466,h+1.531),(u,-466+2.34*s,h+.32+.42*(abs(u-x)*2/w)**4),.376*w/7,.144,green)
  m.box(x,-466,h+1.64,w+.78,.41,.411,green)
  if x==0:
   m.box(0,-466.269,9.19,5.372,.207,1.531,redwood)
   m.box(0,-466.375,9.19,5.217,.061,1.363,blue)
 m.finish('忠孝贤良坊 · 位置推拟',uv=True)
 fonts=[f for f in D.fonts if 'Bfont' not in f.name]
 if fonts:
  d=D.curves.new('南坊字','FONT');d.body='坊良賢孝忠';d.align_x='CENTER';d.align_y='CENTER';d.size=.936;d.font=fonts[0];d.extrude=.019;d.materials.append(gold)
  obj('南坊 · 额',d,(0,-466.418,9.168),(pi/2,0,0))
 m=Mesh()
 for h,w,d,t,c in [(.192,17.4,1.902,.442,pat),(.547,16.36,1.493,.383,pale),(2.425,15.49,.83,3.412,oldstone),(2.477,14.738,.892,2.927,pat),(4.255,16.492,1.466,.417,pale),(4.574,16.812,1.289,.311,pat)]:
  m.box(0,-487.75,h,w,d,t,c)
 m.finish('南屏 · 石屏与两侧通道',uv=True)
arrival()
