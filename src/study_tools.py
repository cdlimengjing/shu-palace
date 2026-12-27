"""Hand-bound album, four poems set to the relief of their leaves, brush and
porcelain studies. Distances here are in metres in the west-bay frame."""
def west_tools():
 group('33｜西次间书具');R.seed(201948)
 mt=D.materials;desk=.855
 paper=mt['宣纸绢边'];cloth=mt['书衣 · 蓝'];edge=mt['CY | Page edges'];binding=mt['熟绢 · 暗花']
 smoke=mt['油松烟'];cinnabar=mt['印泥'];gold=mt['包角铜'];horn=mt['牛角'];stone=mt['黛砚']
 enamel=mt['卵白釉'];blue=mt['青花 · 落笔'];lightblue=mt['青花 · 分水'];jade=mt['青白 · 窑火']
 brush=mt['竹笔'];bamboo=mt['斑竹'];ink=mt['墨池']
 obj0=D.objects['书阁 · 杜诗四首'];obj0.hide_render=False
 t=Shader('书阁 · 旧楮薄帙','ebd3b1',.781);p=t.tex()
 broad=t.noise(p,13.851,4.71,.634,.381)
 fine=t.noise(t.vec('MULTIPLY',p,(1.871,.621,1)),729.,2.1,.623,.561)
 fringe=t.noise(t.vec('MULTIPLY',p,(.81,2.654,.47)),296.,2.47,.666,.711)
 tint=t.mix(t.remap(broad,.261,.682,.12,.841),'d0ae81','f7dfba')
 tint=t.mix(t.remap(fine,.219,.747,.017,.115),tint,'784929')
 t.set('Base Color',t.mix(t.remap(fringe,.643,.829,.017,.158),tint,'765730'))
 t.set('Specular IOR Level',.137);t.bump(fine,.316,.000206);buff=t.m
 t=Shader('书阁 · 漫漶朱栏','994625',.872)
 n=t.noise(t.tex(),1213.,2,.768,.134)
 t.set('Base Color',t.mix(t.remap(n,.39,.786,.034,.672),'873025','dba070'));rule=t.m
 M=Mesh()
 M.box(0,.025,desk+.00176,.484,.301,.0035,cloth)
 for j in [-1,1]:
  # Section through twelve vertical columns. Ink in poems.py follows the same
  # piecewise planar surface, with a 192 micron offset for grazing visibility.
  def P(t,u,i=None,layer=1.,raise0=0.):
   if i==None:i=min(11,max(0,int(t*12+1.e-5)))
   a=i/12;f=(t-a)*12
   zz=lambda v:.023+.018*sin(pi*(v+.091))+.0028*v
   wrinkle=lambda e:.00036*sin(3.3*e+i*.26)
   topo=zz(a)+f*(zz(a+1/12)-zz(a))+.5*((1-u)*wrinkle(-1)+(1+u)*wrinkle(1))
   return (j*t*.237,.025+u*.147,desk+.0035+(.0+topo-.0035)*layer+raise0)
  # Exposed leaf edges with slight horizontal registration errors and
  # a heavier folded outer lip. The book sits on the cloth instead of hovering.
  for k in range(36):
   lay=k/35
   dt=0 if k==35 else U(-.0031,.0041);du=0 if k==35 else U(-.0043,.0038)
   def L(t,u,z=0.):return P(t+dt*t,u*(1.+du),layer=lay,raise0=z)
   if k:
    for side in (-1,1):
     M.grid([[L(i/12,side,h) for i in range(13)]for h in (-.00109,-.00021,-.00001)],pick([edge,buff,paper]),True)
    M.grid([[L(1.,v,h) for v in np.linspace(-1.,1.,9)]for h in (-.00115,-.00024,0.)],pick([edge,paper,buff]),True)
   if 0<k<35:
    M.grid([[L(i/12,v)for i in range(13)] for v in (-1.,-.831,.834,1.)],paper,False,False,j<0)
  for i in range(12):
   # Upper quads meet at a common edge with a 20 micron overlap at the fold.
   pts=[P(t,u,i) for t,u in ((i/12-.00022,-1.),((i+1)/12+.00022,-1.),((i+1)/12+.00022,1.),(i/12-.00022,1.))]
   M.face(pts if j>0 else pts[::-1],buff)
   if i>0:
    M.tube([P(i/12,u,i,raise0=.00011)for u in [-.852,.857]],.000219 if i not in (1,11) else .000384,rule,6)
  for u in (-.852,.856):
   for offset,rad in [(0.,.000401),(.016,.000173)]:
    M.tube([P(q/12,u+copysign(offset,u),raise0=.000121) for q in range(1,12)],rad,rule,6)
  for i in range(4):
   y=.025+.263*(i/3-.5)
   M.tube([(j*.001,y,desk+.02795),(j*.0019,y,desk+.02869),(j*.0042,y,desk+.02911),(j*.0058,y,desk+.02803)],.00054,binding,6)
  # Gentle cockling on a couple of free corners outside the text field.
  for v in (-1,1):
   r=U(.041,.078);dy=U(.049,.112);h=U(.000431,.0024)
   M.grid([[(x,y,z+.00011+h*t*t*s*s)for t in np.linspace(0,1.,9)for x,y,z in [P(1.-r*(1.-t),v*(1.-dy*(1-s)))]]for s in np.linspace(0,1.,9)],buff,True,False,j*v<0)
  # A small, explicitly ornamental two-part "山水" leisure seal on blank paper.
  # Shape cut into the field of vermilion. Not an attribution or a copied seal.
  if j==1:
   def mark(a,b1,off=.00027):return P((6.5-a*.389)/12,.497+b1*.0492,6,raise0=off)
   def stroke(path,rad=.000491,m=rule,high=.00031):
    M.tube([mark(x,y,high) for x,y in path],rad,m,7)
    for a,b1 in [path[0],path[-1]]:M.ball(mark(a,b1,high),rad,m,8)
   stroke([(-1,-2.09),(1,-2.09),(1,2.09),(-1,2.09),(-1,-2.09)],.000558)
   stroke([(-.73,-1.51),(-.73,-.33),(.72,-.33),(.72,-1.52)],.00076)
   stroke([(.01,-1.79),(.01,-.33)],.00079)
   stroke([(-.037,.127),(-.037,1.652),(-.116,1.779),(-.38,1.6)],.000628)
   stroke([(-.733,.681),(-.335,.681),(-.498,1.181),(-.737,1.381)],.00061)
   stroke([(.103,.769),(.727,.325)],.00057)
   stroke([(-.022,.629),(.368,1.253),(.768,1.471)],.000679)
   # granulated losses at a few corners
   for _ in range(46):
    a=pick([-1,1])+U(-.06,.06);v=U(-2.,2.)
    M.ball(mark(a,v,.000827),U(.000045,.000249),buff,6)
 # A slip of silk tucked under the book returns across the desk.
 M.grid([[(.109+.011*s+.0081*sin(t*3.9),.167+.107*t,desk+.0009+.00265*exp(-t*4)+.0011*t*sin(3*t+s)) for s in (-1,0,1)]for t in np.linspace(0,1,26)],cinnabar,True)
 studyFinish(M,'诗册 · 上下朱栏、楮纸层与山水闲印')
 # A dark wet inkstone on the reader's right. Carve a real rounded well rather
 # than placing a dark disc above a flat plate.
 M=Mesh();x=-.373;y=.031;z=desk+.00061;phi=-.1474
 def pt(a,b1,c):return (x+cos(phi)*a-sin(phi)*b1,y+sin(phi)*a+cos(phi)*b1,z+c)
 def power(x,p):return copysign(abs(x)**p,x)
 def rim(a,b1,h,dx=0,dy=0,q=.337):
  return [pt(dx+a*power(cos(t),q),dy+b1*power(sin(t),q),h)for t in arange(112)]
 rows=[rim(*r) for r in [(.074,.094,0),(.078,.101,.003),(.0819,.106,.009),(.082,.106,.033),(.081,.106,.038),(.079,.104,.04),(.073,.097,.0403),(.069,.092,.039),(.065,.089,.034),(.064,.088,.033),(.057,.064,.032,0,-.019,.552),(.054,.039,.032,0,-.045,.893),(.05,.034,.031,0,-.045,.941),(.049,.033,.02,0,-.045,1.),(.043,.028,.018,0,-.045,1.)]]
 M.grid(rows,stone,True,True);M.face(rows[0][::-1],stone);M.face(rows[-1],stone)
 M.grid([rim(.0495,.0338,.029,0,-.045,1),rim(.045,.03,.0285,0,-.045,1)],ink,True,True);M.face(rim(.045,.03,.0285,0,-.045,1),ink)
 for k in range(5):
  a=U(.01,6.3);r=.007+.0054*k
  M.tube([pt(r*cos(t)+.001*k,.036+r*sin(t),.03282+.0004*sin(t))for t in np.linspace(a,a+4.13,33)],.000186,ink,6,False)
 for k in range(36):
  a=U(-.049,.047);b1=U(-.073,.074)
  if (a/.058)**2+((b1+.045)/.046)**2>1.:
   M.ball(pt(a,b1,.033), (U(.00044,.0021),U(.00027,.00191),.00093),ink,7)
 M.box(*pt(.055,.046,.047),.024,.093,.015,horn,phi-.081)
 for i in range(5):M.box(*pt(.0546,.032+.004*i,.05481),.014,.00107,.00082,gold,phi-.081)
 studyFinish(M,'砚池 · 石眼残墨与墨锭')
 # Slightly asymmetrical porcelain brush rest. The inclined shaft rests on one
 # valley and at its handle end. Its damp bristles split as they taper.
 M=Mesh();x=-.076;y=.282;z=desk
 M.box(x,y,z+.004,.176,.038,.008,bayLeg)
 grid=[]
 for j in range(137):
  u=j/136;xx=x+(u-.5)*.168
  peaks=sum(k*exp(-((u-xp)/w)**2) for xp,k,w in [(.097,.028,.066),(.294,.021,.079),(.489,.041,.077),(.736,.028,.082),(.908,.023,.067)])
  h=(.0138+peaks+.0016*sin(76*u)+.00082*cos(99*u))*min(1,.4+u*14,.4+(1-u)*14)
  grid.append([(xx,y+v,z+.008+h*hh) for v,hh in [(-.011,0),(-.016,.18),(-.011,.68),(-.002+.0014*sin(31*u),1),(.007,.911),(.014,.56),(.011,0)]])
 M.grid(grid,jade,True,True)
 M.face(grid[0][::-1],jade);M.face(grid[-1],jade)
 # Rotate the stand across the brush. Solve tangency to the actual folded
 # cross section, with the horn cap resting on the desktop at the other end.
 a=.176;rot=Matrix.Rotation(a+pi*.5,3,'Z');p0=V((x,y,z))
 M.v=[tuple(p0+rot@(V(v)-p0))for v in M.v]
 valley=.0201
 q0=p0+rot@V((valley,0,0));ln=.266
 clearance=.0074
 sample=(np.array(grid)-np.array(p0)).reshape(-1,3)
 sample=sample[np.abs(sample[:,0]-valley)<clearance]
 top=.031
 for _ in range(6):
  slope=(top-.00631)/.263
  top=max(w-v*slope+sqrt(clearance**2-(u-valley)**2) for u,v,w in sample)
 q=q0+V((0,0,top));d=V((cos(a),sin(a),-slope)).normalized()
 note('BRUSH',tuple(q),tuple(q+d*ln))
 M.rod(q,q+d*ln,.00641,brush,20,.00577)
 for k,(s0,s1,r,mat) in enumerate([(-.032,.001,.0074,horn),(.002,.0039,.00671,gold),(.007,.009,.00662,horn),(.236,.238,.00621,gold),(.241,.267,.00627,horn)]):
  M.rod(q+d*s0,q+d*s1,r,mat,22)
 for j in range(51):
  v=V((0,cos(j*2.4),sin(j*2.4)))*(.00644*sqrt((j+.24)/51))
  pts=[q-d*(.031+.039*u)+v*(1-u**1.314)-V((0,.00443*u*u,.00262*u**3))for u in np.linspace(0,1,12)]
  M.tube(pts,[.00117*(1-(i/11)**1.487)+.00003 for i in range(12)],ink if j%4 else stone,5,False)
 M.tube([q+d*.261+V((.024*sin(t),.004*sin(2*t),-.003*sin(t)))for t in np.linspace(0,pi,23)],.00056,binding,5)
 # Square paste box, cover beside it and agate seal. No imaginary document.
 x=-.393;y=.246;z=desk+.00013
 M.lathe((x,y,z),[(.029,0),(.033,.003),(.041,.022),(.04,.027),(.036,.027),(.032,.016)],enamel,52)
 M.ball((x,y,z+.0224),(.036,.036,.0056),cinnabar,49)
 M.lathe((x+.022,y+.081,z),[(.0283,0),(.034,.002),(.039,.011),(.04,.016),(.036,.016),(.032,.008)],enamel,46)
 M.box(x+.0801,y+.037,z+.019,.024,.024,.037,mt['青白 · 窑火'],.179)
 M.ball((x+.0801,y+.037,z+.039),(.012,.011,.011),jade,15)
 studyFinish(M,'笔山 · 五峰、斑竹管、砚旁小印')
 # Underglaze-blue water vessel and a sculpted five-legged stand
 M=Mesh();x=.367;y=-.035;z=desk
 M.lathe((x,y,z),[(.041,.015),(.051,.017),(.053,.021),(.052,.025),(.042,.026),(.036,.025)],bayLeg,72)
 for i in range(5):
  a=tau*i/5
  M.tube([(x+cos(a)*r,y+sin(a)*r,z+h)for r,h in [(.053,.0015),(.056,.0044),(.053,.009),(.049,.014),(.043,.019)]],[.003,.005,.0041,.0045,.0056],bayLeg,11)
  M.tube([(x+.047*cos(a+t*tau/5),y+.047*sin(a+t*tau/5),z+.015-.0051*sin(t*pi))for t in np.linspace(0,1,16)],.00281,bayWood,7)
 z+=.026
 prof=[(.032,0),(.033,.005),(.035,.008),(.045,.016),(.054,.029),(.059,.043),(.061,.059),(.059,.072),(.055,.078),(.047,.086),(.032,.091),(.027,.093),(.027,.097),(.03,.099),(.03,.102),(.0277,.103),(.024,.102),(.023,.099),(.024,.089),(.043,.081),(.054,.068),(.057,.059),(.056,.046),(.05,.035),(.036,.017)]
 M.lathe((x,y,z),prof,enamel,114)
 def around(a,h):
  rr=float(np.interp(h,[v[1]for v in prof[:15]],[v[0]for v in prof[:15]]))+.00022
  return (x+rr*cos(a),y+rr*sin(a),z+h)
 for h,r in [(.008,.00057),(.012,.00046),(.016,.00081),(.081,.000714),(.0839,.00032),(.093,.00049),(.101,.00062)]:
  M.tube([around(a,h+.00034*sin(3*a))for a in np.linspace(0,tau,121)],r,blue,5,False)
 for k in range(5):
  o=k*tau/5+.183
  M.tube([around(o+t*1.301,.046+.012*sin((t-.252)*tau))for t in np.linspace(0,1,41)],.00077,blue,6)
  for l in range(7):
   a=tau*l/7;v=o+.641;h=.056
   M.grid([[around(v+.233*u*cos(a)-.067*s*sin(pi*u)*sin(a),h+.0148*u*sin(a)+.005*s*sin(pi*u)*cos(a))for s in (-1,-.5,0,.5,1)]for u in np.linspace(0,1,12)],lightblue if l%2 else blue,True)
  for s in (-1,1):
   for l in range(3):
    a0=o+.195+l*.287;h=.047-.0111*cos(tau*(a0-o)/1.3)
    M.grid([[around(a0+.261*t+.044*v*sin(pi*t),h+s*(t*.019-.0027*t*l+.0036*v*sin(pi*t)))for v in (-1,0,1)]for t in np.linspace(0,1,13)],blue,True)
  for l in range(18):M.ball(around(o+.656+U(-.087,.084),.056+U(-.0041,.004)),U(.00069,.00116),blue,7)
 M.lathe((x,y,z),[(.055,.053),(.0569,.057),(.0564,.058)],jade,81)
 studyFinish(M,'水丞 · 青花折枝五瓣与小木座')
 # A small patinated cylindrical brush pot at the far corner.
 M=Mesh();x=.745;y=-.295;z=desk
 M.lathe((x,y,z),[(.061,0),(.062,.008),(.059,.014),(.058,.148),(.061,.152),(.061,.158),(.047,.158),(.046,.029)],bamboo,56)
 for j in range(5):
  a=j*2.4;h=U(.202,.339);p=V((x+.017*cos(a),y+.018*sin(a),z+.034));d=V((.223*cos(a),.211*sin(a),1.)).normalized()
  M.rod(p,p+d*h,.00511,brush if j%2 else bamboo,14)
  M.rod(p+d*h,p+d*(h+.0211),.00614,horn,15)
  M.rod(p+d*(h+.021),p+d*(h+.058),.00563,stone,15,.00037)
 studyFinish(M,'竹筒插笔 · 长短五管')
 note('DESK',obj0.name,len(obj0.data.polygons),'triangles',obj0.hide_render)
west_tools()
