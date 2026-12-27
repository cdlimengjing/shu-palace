"""Gathered silk, cords and summer hibiscus in the west bay. Real thickness at
seams, the cords run round the pleats; two live small deformations below the knots."""
def west_silk():
 group('33｜西次间书具');R.seed(187914)
 mt=D.materials;gold=mt['包角铜'];red=mt['印泥'];bone=mt['牛角']
 t=Shader('暖阁 · 霁红釉','761a14',.184)
 p=t.tex();r=t.noise(p,19.61,4.86,.71,.571)
 t.set('Base Color',t.mix(t.remap(r,.219,.726),'360d0b','a9231a'));t.set('Coat Weight',.483);t.set('Coat Roughness',.13)
 t.bump(t.noise(p,522,3.1,.68),.132,.000126);lac=t.m
 heavy=jacquard('帘边绀青','162d30','263f40',True)
 t=Shader('暖阁 · 柳绿绫','43583c',.621)
 p=t.tex();q=t.noise(t.vec('MULTIPLY',p,(3.4,4.2,.164)),153.,2.21,.61,.21)
 c=t.mix(t.remap(q,.211,.68,.16,.779),'193633','546747')
 t.set('Base Color',c);t.set('Sheen Weight',.35);t.set('Sheen Tint',col('6b7359'));t.set('Specular IOR Level',.171)
 t.bump(q,.211,.000254)
 m=t.add('BsdfTranslucent');t.connect(m.inputs[0],t.mix(1,c,(1.39,1.13,.819,1),'MULTIPLY'))
 middle=t.add('MixShader');middle.inputs[0].default_value=.164
 t.connect(middle.inputs[1],t.bs.outputs[0]);t.connect(middle.inputs[2],m.outputs[0]);t.connect(t.out.inputs[0],middle.outputs[0])
 silk=t.m
 M=Mesh();M.rod((-2.196,2.351,3.233),(2.196,2.351,3.233),.029,bayLeg,20)
 for i in (-1,1):
  M.ball((2.209*i,2.351,3.233),(.058,.044,.044),gold,27)
  M.rod((i*2.141,2.352,3.233),(i*2.139,2.602,3.22),.014,bayCross,15)
 studyFinish(M,'帘 · 挑杆与铜钮')
 for sign in (-1,1):
  M=Mesh()
  bottom=.493+.053*sign;height=3.222-bottom
  z0=1.756+.062*sign;tie=(z0-bottom)/height
  def coord(u,v,relief=0.):
   d=(v-tie)/(1-tie if v>=tie else tie);f=abs(d)
   w=.157+(.616 if d>0 else .349)*(f**1.079)
   x=1.785+.078*f if d>0 else 1.785-.029*f
   x+=.0182*d*sign+.027*f*f+.016*sin(pi*v*2+.34*sign)
   b1=2.185+sign*.012+.102*v
   ph=31.416*u+sign*.314+.52*sin(pi*v*1.6+u)-.537*v*v+.41*sin(8.83*u)
   r=.034+.043*f+.012*sin(u*pi*7+.86)
   h=bottom+height*v
   h+=(.052*cos(u*7.1+sign)+.023*cos(u*30.3))*(1-v)**7
   h-=.113*(1-u)*sin(v*pi*1.19)**2*f*.91
   return (sign*(x+(u-.5)*w+.0102*sin(2*ph)*f),
           b1+r*(sin(ph)+.18*sin(2*ph+.18))+.04*(u-.5)-relief,h)
  vv=sorted(set([f/104 for f in range(105)]+[tie,.012,.034,.046,.051,.071,.951]))
  uu=sorted(set([f/111 for f in range(112)]+[.006,.02,.045,.055,.976]))
  rows=[[coord(u,v)for u in uu]for v in vv]
  M.grid(rows,silk,True,False,sign<0)
  for v0,v1,m in [(0,.082,heavy),(.016,.019,bayBraid),(.066,.069,bayBraid),(.081,.084,bayBraid)]:
   M.grid([[coord(u,v,.001 if m==heavy else .0024)for u in uu]for v in np.linspace(v0,v1,12)],m,True,False,sign<0)
  for u0,u1,m in [(0,.045,heavy),(.019,.027,bayBraid),(.976,1,heavy)]:
   M.grid([[coord(u,v,.0013 if m==heavy else .0028)for u in np.linspace(u0,u1,9)]for v in vv],m,True,False,sign<0)
  for u in (-.002,.053,.997):
   M.tube([coord(u,v,.00213)for v in vv],.00312,bayBraid,6,False)
  for j in range(11):
   a,b1,h=coord((j+.44)/11,1)
   M.tube([(a,2.349+.044*cos(t),3.226+.054*sin(t))for t in np.linspace(0,tau,23)],.0064,gold,6,False)
   M.rod((a,2.331,3.184),(a,b1,h-.027),.009,heavy,8)
  cloth=studyFinish(M,'帘 · 临窗暗纹绫与滚边')
  # When the rear casements are open, the hems respond first to air moving
  # along the passage. A pair of fixed constraints at rod and knots.
  p=np.array(M.v,dtype='f');x,y,z=p.T
  cloth.shape_key_add(name='自然垂褶')
  for j in range(2):
   k=cloth.shape_key_add(name='帘下微动 '+str(j));k.slider_min=-1.
   d=(np.maximum(0,z0-z)/(z0-bottom))**1.677
   wr=d*np.sin(2.87*x+2.23*z+j*1.3+sign)*(.022 if j==0 else .011)
   Q=p.copy();Q[:,0]+=wr*.591;Q[:,1]+=wr;Q[:,2]+=d*wr*.219
   k.data.foreach_set('co',Q.ravel())
   drive(k,'value','0.81*sin(frame*%.6f+%.4f)+0.17*sin(frame*%.6f+%.5f)'%(.058+sign*.006+j*.066,U(0,tau),.023+j*.014,U(0,tau)))
  M=Mesh();cx,cy,h=coord(.5,tie);cy=2.185+sign*.012+.102*tie
  for i in range(3):
   for sub in range(3):
    def rope(t):
     a=t*36+sub*tau/3
     return (cx+(.1286+.0031*sin(a))*cos(t),cy+(.0894+.0032*sin(a))*sin(t),z0+.053*sign*cos(t)+.016*(i-1)+.0033*cos(a))
    M.tube([rope(t)for t in np.linspace(0,tau,252)],.0035,bayBraid if sub!=1 else gold,5)
  X=cx-.049*sign;Y=cy-.117;Z=z0-.062
  M.tube([(cx+.16*sign,cy+.117,z0+.049),(cx+.154*sign,cy-.045,z0+.017),(X+.058*sign,Y+.015,Z+.053),(X,Y,Z),(X-.006,Y,Z-.087)],.0076,bayBraid,8)
  M.lathe((X-.006,Y,Z),[(.022,-.185),(.023,-.181),(.018,-.16),(.011,-.141),(.013,-.136),(.006,-.121),(.008,-.071)],gold,23)
  M.ball((X-.006,Y,Z-.106),(.019,.019,.024),lac,27)
  M.ball((X,Y,Z),.0185,bayBraid,16)
  for k in range(52):
   a=k*2.396;leng=U(.177,.231);r=U(.004,.022)
   M.tube([(X-.006+cos(a)*r*(.72+t)+.015*t*t+.0071*sin(t*4.1),Y+sin(a)*r*(1.+.38*t)-.01*t,Z-.18-t*leng)for t in np.linspace(0,1,11)],U(.00109,.00213),bayBraid if k%7 else gold,5,False)
  studyFinish(M,'绾帘 · 编绳与红珠流苏')
 # A set-back screen edge at the near door is visible only as the camera
 # enters the bay. It never crosses the actor's face.
 M=Mesh()
 for i in [-1,1]:
  M.box(i*1.743,-2.429,1.767,.162,.157,3.534,bayCross)
  for x in [1.644,1.787]:M.rod((i*x,-2.526,.013),(i*x,-2.526,3.587),.011,bayWood,10)
  for j in range(4):M.box(i*(1.854+j*.116),-2.436,1.719,.027,.054,3.381,bayLeg)
  for j in range(12):M.box(i*2.016,-2.443,.297+j*.236,.568,.061,.023,bayWood)
 studyFinish(M,'隔间 · 格栅立边',.0019)
 return lac
bayRed=west_silk()
def cut_rose():
 group('33｜西次间书具');R.seed(146532)
 mt=D.materials
 # Use the same species and anatomy as in the east garden, with a separate
 # summer-flower palette. No bitmap leaves or floral image planes.
 env=dict(globals());g=(root/'src/greenery.py').read_text(encoding='utf8')
 exec(g[g.index('def curveleaf'):g.index('def tree_proto')],env)
 h=(root/'src/garden_live.py').read_text(encoding='utf8');exec(h[h.index('def flower'):h.index('def hibiscus')],env)
 env.update(shoot=mt['青枝细梗'],pollen=mt['花药'],petals=[mt['芙蓉 · '+str(j)]for j in range(6)])
 M=Mesh();x,y,z=-1.375,.146,.729
 M.lathe((x,y,z),[(.087,0),(.096,.004),(.097,.014),(.089,.018),(.084,.023)],bayLeg,57)
 M.lathe((x,y,z+.023),[(.058,0),(.072,.006),(.066,.013),(.075,.03),(.094,.055),(.111,.093),(.12,.143),(.118,.181),(.107,.226),(.068,.287),(.047,.331),(.041,.37),(.04,.411),(.044,.439),(.057,.449),(.056,.456),(.049,.459),(.046,.454),(.033,.437),(.03,.343),(.051,.301)],bayRed,115)
 for h in [.036,.449]:
  rr=.0658 if h<.1 else .0413
  M.tube([(x+rr*cos(a),y+rr*sin(a),z+h+.00067*sin(6*a))for a in np.linspace(0,tau,76)],.0012,mt['包角铜'],6)
 studyFinish(M,'花几 · 红釉胆瓶与木托')
 M=Mesh();base=V((x,y,z+.472));shoot=env['shoot']
 fol=[mt['叶脉 · '+str(i)]for i in (0,1,2,2,3,5,6,10,4,5)]
 def leaf(p,angle,sz):
  a=V((cos(angle),sin(angle),U(-.71,.427)))*sz
  c=V((-sin(angle),cos(angle),U(-.644,.814)))*sz
  b0=p+a*.32;mid=b0+a*.36
  M.rod(p,b0,.00151,shoot,5,.0011)
  mat=pick(fol)
  for side in [-1,1]:
   vs=[(0,0,.0),(-.089,.151,.063),(-.074,.281,.071),(.065,.296,.06),(.049,.363,.071),(.21,.407,.052),(.368,.545,.034),(.346,.319,.075),(.536,.392,.094),(.71,.319,.036),(.949,.347,-.021),(.748,.132,.043),(.917,.096,.021),(1.0,0,-.071)]
   edge=[b0+a*s+c*(t*side)+V((0,0,h*sz))for s,t,h in vs]
   for j in range(len(vs)-1):M.face([tuple(v) for v in ((mid,edge[j],edge[j+1]) if side<0 else (mid,edge[j+1],edge[j]))],mat,True)
   for j in (6,10):M.rod(b0,edge[j],.00049,mt['叶脉 · 6'],4,.00018)
  M.tube((b0,mid,b0+a),[.00086,.00063,.00021],mt['叶脉 · 6'],6)
 for k,(az,l,d) in enumerate([(-1.32,.362,.189),(.058,.507,.403),(2.357,.711,.243),(1.419,.39,.254),(3.507,.332,.302)]):
  off=V((cos(az),sin(az),.0))
  def pt(t):return base+off*(d*t**1.437+.012)+V((.023*sin(k+t*4.3)*t,.024*cos(3.3*t+k)*t,l*t+.031*sin((3.86+.71*k)*t)))
  M.tube([base-V((0,0,.094))]+[pt(t)for t in np.linspace(0,1,21)],[.0062]+[.0058-.00356*t for t in np.linspace(0,1,21)],shoot,8)
  for i in range(7):
   r=.23+i*.109;ang=az+(-1)**i*U(.597,1.81)
   p=pt(r);tip=p+V((.053*cos(ang),.053*sin(ang),U(-.036,.064)))
   M.rod(p,tip,.00261,shoot,6,.0011)
   leaf(tip,ang,U(.081,.137))
   if i in (4,6) and k<4:M.ball(tip+V((.007,0,.012)),(.012,.015,.022),env['petals'][pick([1,5])],12)
  env['flower'](M,pt(1.),U(.068,.086),az*.71-.837,U(.34,1.16),k in (0,2,3))
 studyFinish(M,'瓶供 · 折枝木芙蓉与新蕊')
 # A bronze tripod censer with real through-loops and relief lines.
 M=Mesh();x=1.389;y=-.153;z=.638
 t=Shader('暖阁 · 炉铜','61472e',.492,.678);p=t.tex()
 v=t.noise(p,13.61,5.,.694);q=t.noise(p,297,3.493,.642,.2)
 t.set('Base Color',t.mix(t.remap(v,.482,.732),t.mix(t.remap(q,.38,.71),'593323','a0794b'),'3d5a49'));t.bump(q,.23,.00097)
 bronze=t.m
 M.lathe((x,y,z),[(.146,.0003),(.152,.007),(.156,.013),(.154,.018),(.146,.025),(.14,.021)],bayLeg,80)
 z+=.021
 for i in range(3):
  a=-pi/2+tau*i/3
  M.lathe((x+.078*cos(a),y+.078*sin(a),z),[(.017,0),(.023,.006),(.018,.017),(.014,.027),(.022,.049),(.027,.056)],bronze,29)
 M.lathe((x,y,z),[(.066,.027),(.086,.034),(.103,.049),(.119,.066),(.123,.091),(.119,.116),(.113,.124),(.092,.132),(.093,.146),(.103,.15),(.104,.158),(.084,.161),(.082,.151),(.087,.125),(.109,.1),(.102,.068),(.077,.049)],bronze,89)
 M.lathe((x,y,z),[(.075,.057),(.101,.087),(.103,.103)],mt['黛砚'],49)
 for i in (-1,1):
  M.tube([(x+i*(.115+.052*sin(a)),y,z+.138+.047*cos(a))for a in np.linspace(.413,3.31,37)]+[(x+i*.101,y,z+.078)],.011,bronze,13)
  M.rod((x+i*.115,y,z+.184),(x+i*.092,y,z+.153),.009,bronze,10)
 for i in range(3):
  M.tube([(x+.122*cos(a),y+.122*sin(a),z+.079+i*.013+.009*cos(12*a))for a in np.linspace(0,tau,216)],.00192,bronze,7,False)
 studyFinish(M,'香几 · 双耳三足炉')
 return env
plantBay=cut_rose()
