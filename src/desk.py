"""Interior of the Chengyun hall. The paintings are open-access examples of 
contemporary art. Their presence in the prince's possession is not documented."""
group('23｜殿内陈设')
R.seed(61802)
prune(D.objects['前殿 · 屏座书案'],lambda p,m,f: p.y<-5.399 and p.y>-6.39 and .58<p.x<2.72 and p.z>.860005)
def imagecloth(file,name,warm=1.0):
 t=Shader(name,'bda478',.82)
 tx=t.add('TexImage');tx.image=D.images.load(str(root/'assets/paintings'/file),check_existing=True)
 t.connect(tx.inputs[0],t.tex('UV'))
 q=t.noise(t.vec('MULTIPLY',t.pos(),(1,3.55,4.17)),368,2.55,.65)
 v=t.remap(q,.15,.844,.747*warm,1.261*warm)
 t.set('Base Color',t.mix(1,tx.outputs[0],v,'MULTIPLY'));t.set('Sheen Weight',.181)
 t.bump(q,.174,.00024)
 return t.m
def scrollpatch(name,knots,rows,sample,c,sub=(0,0,1,1)):
 v=[];uv=[];faces=[]
 for j in range(rows+1):
  for i in range(knots+1):
   a=i/knots;h=j/rows
   k=len(v);v.append(sample(a,h));uv.append((sub[0]+a*(sub[2]-sub[0]),sub[1]+h*(sub[3]-sub[1])))
   if j*i:faces.append((k-knots-2,k-knots-1,k,k-1))
 o=meshobj(name,v,faces,[c],smooth=True)
 me=o.data;idx=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',idx)
 lay=me.uv_layers.new(name='绢面');lay.data.foreach_set('uv',np.asarray(uv,dtype='f')[idx].ravel())
 return o
silkpaper=finishmix('熟绢 · 暗花','c2a577',.74,0,81,.214,1,.00054)
paste=finishmix('宣纸绢边','d9c59e',.769,0,174,.114,1,.00019)
enamel=finishmix('卵白釉','e6e2d2',.172,0,64,.087,1,.000167)
underglaze=finishmix('青花 · 落笔','253d5a',.197,0,151,.437,1,.000116)
underglaze2=finishmix('青花 · 分水','526887',.221,0,95,.382,1,.000138)
glazed=finishmix('青白 · 窑火','98afa6',.245,0,42,.189,1,.000262)
darkbamboo=finishmix('斑竹','89603a',.508,0,31,.446,1,.000377)
brightbrush=finishmix('竹笔','ae8055',.389,0,43,.397,1,.000415)
oxhorn=finishmix('牛角','35241f',.286,0,46,.257,1,.00041)
inkstone=finishmix('黛砚','3c3734',.579,0,42,.673,1,.0013)
wetink=material('墨池','181514',.136)
vermilion=finishmix('印泥','932923',.528,0,169,.31,1,.00062)
bronzed=finishmix('包角铜','a68049',.452,.672,51,.287,1,.00058)
def assemble_desk():
 M=Mesh()
 z=4.220
 art=imagecloth('1975.94_detail.png','谢时臣 · 雨中归庄图节选',.821)
 # Slight cockling of the silk. The spindles hold it captive, so the edges lift gently.
 def sheet(u,v):
  return (1.177+.626*u,-6.142+.294*v,z+.0032+.0134*exp(-min(u,1-u)*58)+.000293*sin(v*8+u*32)*sin(pi*u)+.000164*cos(u*74+.17*v))
 scrollpatch('案上 · 明代山水手卷',139,37,sheet,art,(.05,.037,.979,.964))
 M.box(1.49,-5.995,z+.00115,.643,.441,.0023,silkpaper)
 for s in (-1,1):
  yy=-5.995+.18*s
  for k in range(3):M.box(1.49,yy+s*k*.001983,z+.00256,.635,.00078,.0003,bronzed)
  for j in range(34):
   x=1.179+j*.01871
   for k in (-1,1):
    M.face([(x+k*.0094,yy+s*.012,z+.00235),(x+k*.01861,yy,z+.00235),(x,yy,z+.00235)],paste)
  x=1.49+s*.337
  M.rod((x,-6.216,z+.027),(x,-5.774,z+.027),.0265,paste,72)
  for side in (-1,1):
   my=-5.995+side*.22
   for k in range(9):
    r=.02577-k*.001568
    M.rod((x,my,z+.027),(x,my+side*(.0014+k*.000193),z+.027),r,paste if k%2 else silkpaper,42)
   M.lathe((x,my,z+.027),[(.011,.001),(.014,.011),(.011,.015),(.014,.018),(.0145,.023),(.008,.025)],oxhorn,24,Matrix.Rotation(-side*pi/2,3,'X'))
   M.rod((x,my+side*.016,z+.027),(x,my+side*.017,z+.027),.013,bronzed,24)
 for j in range(3):
  x=.82+j*.109;yy=-5.914+.011*j
  M.rod((x,yy-.216,z+.045),(x,yy+.21,z+.045),.045,pick([silkpaper,paste]),42)
  for s in (-1,1):M.rod((x,yy+s*.219,z+.045),(x,yy+s*.241,z+.045),.017,oxhorn,16)
  for k in (-1,1):M.rod((x,yy+k*.011,z+.045),(x,yy+k*.021,z+.045),.046,plum,32)
 # A gently battered wooden seal case and red paste.
 for i in range(4):
  M.box(1.881,-5.596,z+.025,.074,.082,.043,carved)
  M.box(1.881,-5.596,z+.047,.078,.086,.009,oxhorn)
  M.box(1.881,-5.596,z+.051,.072,.08,.005,carved)
  break
 M.lathe((1.922,-5.749,z),[(.022,.0),(.027,.005),(.038,.017),(.039,.031),(.036,.033),(.031,.021),(.014,.012)],glazed,52)
 M.lathe((1.922,-5.749,z),[(.024,.016),(.032,.023),(.027,.024),(.021,.026),(.006,.027)],vermilion,41)
 for i in range(25):
  a=U(0,tau);r=U(.012,.027);k=U(.0009,.002)
  M.ball((1.922+r*cos(a),-5.749+r*sin(a),z+.02462),k,vermilion,5)
 # Inkstone carved as a single ring of slate. Circular grinding bed and a well to one side.
 x=2.075;y=-5.756
 def rounded(a,b,r,h):
  return [(x+cos(ang)*r+xx*(a-r),y+sin(ang)*r+yy*(b-r),z+h) for k,(xx,yy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for ang in np.linspace(k*pi/2,(k+1)*pi/2,10)]
 M.grid([rounded(*args0) for args0 in [(.079,.113,.012,.001),(.087,.119,.014,.004),(.09,.121,.014,.033),(.089,.12,.014,.037),(.086,.116,.014,.041),(.076,.104,.027,.041),(.067,.099,.032,.039),(.063,.096,.034,.037),(.061,.094,.034,.036)]],inkstone,True,True)
 M.face(rounded(.061,.094,.034,.03597),inkstone)
 M.ball((x+.003,y+.044,z+.0375),(.049,.034,.0019),wetink,63,19)
 for side in (-1,1):
  # Residual ink against a low scalloped lip, one worn and chipped edge.
  for k in range(7):
   xo=x+.072*side+.003*sin(k*5.41);yo=y-.082+.027*k
   M.tube([(xo+.004*sin(phi),yo+.0125*cos(phi),z+.0412+.00016*sin(phi*3.7)) for phi in np.linspace(.0,5.96,14)],.00075,oxhorn if k%2 else inkstone,4,False)
  M.tube([(x+side*(.081+.00017*sin(t*67)),y+.098*t,z+.0417) for t in np.linspace(-1,1,37)],.00086,inkstone,6,False)
 for k in range(38):
  a=U(0,tau);r=U(.034,.081)
  M.ball((x+r*cos(a),y+.033+r*.81*sin(a),z+(.03631 if r<.056 else .0415)),(U(.0005,.0023),U(.0004,.0015),.0004),wetink,7,4)
 for i in range(12):
  a=U(0,2*pi);r0=U(.025,.048)
  M.ball((x+cos(a)*r0,y+.044+sin(a)*r0*.65,z+.0384),U(.0004,.00138),wetink,7,3)
 for i in range(5):
  M.tube([(x+r*cos(t),y-.013+r*sin(t),z+.03646) for r,t in [(i*.007+.014+U(-.0004,.0004),a) for a in np.linspace(.65*i,.65*i+U(2.6,4.1),24)]],.00032,wetink,4,False)
 M.box(2.016,-5.753,z+.054,.022,.089,.014,oxhorn,.079)
 for i in range(3):M.box(2.017,-5.728+i*.0043,z+.0618,.017,.0016,.0012,bronzed,.097)
 # A small mountain brush rack. Hairs narrow separately into the wet point.
 x=2.334;y=-5.763
 grid=[]
 for j in range(89):
  u=j/88;xx=x+(u-.5)*.188
  peaks=0
  for p0,k,w0 in [(.122,.031,.077),(.377,.044,.071),(.625,.032,.075),(.875,.038,.061)]:
   peaks+=k*exp(-((u-p0)/w0)**2)
  h=(.0183+peaks+.00181*sin(73*u)+.00096*cos(111*u))*min(1,.37+u*14,.37+(1-u)*14)
  grid.append([(xx,y-.011-.002*sin(24*u),z+.001),(xx,y-.014,z+h*.27),(xx,y-.009,z+h*.7),(xx,y-.002+.0015*cos(36*u),z+h),(xx,y+.006,z+h*.88),(xx,y+.013,z+h*.5),(xx,y+.01,z+.001)])
 M.grid(grid,glazed,True,True)
 M.face(grid[0][::-1],glazed);M.face(grid[-1],glazed)
 for k in range(4):
  x1=x+(k-1.5)*.047
  M.tube([(x1+.006*sin(t*6),y-.0108-.0038*t,z+.006+t*.013) for t in np.linspace(0,1,17)],.00051,underglaze,5)
 for i in range(3):
  phi=[.12,-.019,.067][i];length=[.267,.219,.235][i];r=[.0061,.0049,.0072][i]
  d=V((sin(phi),cos(phi),-.116)).normalized()
  q=V((x+(i-1)*.047,y,z+.024))-d*(.103+.009*i)
  M.rod(q,q+d*length,r,brightbrush if i%2 else darkbamboo,28,r*.82)
  for t0,t1,rad,c in [(-.022,.004,1.13,oxhorn),(.008,.01,1.08,bronzed),(.001,.003,1.16,glazed),(length-.023,length,.935,oxhorn),(length-.026,length-.024,.961,bronzed)]:
   M.rod(q+d*t0,q+d*t1,r*rad,c,21)
  for j in range(28):
   a=2.4*j;v=V((cos(a),0,sin(a)))*r*sqrt((j+1)/28)
   line=[q-d*(.021+t*.034)+v*(1-t**1.48)-V((.0013*t**3,0,.00576*t*t)) for t in np.linspace(0,1,12)]
   M.tube(line,[.0015*(1-(j/11)**1.712)+.00006 for j in range(12)],wetink if i==0 or j%3==0 else inkstone,5,False)
 # Darkened spots and fine parallel scoring from daily use.
 for i in range(134):
  x=U(1.044,2.669);y=U(-6.35,-5.482)
  if x<1.871 and y<-5.773:continue
  l=U(.008,.129);h=U(.0001,.00068)
  M.face([(x-l,y,z+.000173),(x,y-h,z+.00019),(x+l*.042,y+.00036,z+.000158)],pick([darkbamboo,plum,carved]))
 M.finish('笔山 · 湖笔与水墨砚',uv=True)
 # Thin porcelain, nested foot and slightly wandering hand-painted blue bands.
 M=Mesh();x,y,z=2.21,-6.07,4.22
 M.lathe((x,y,z),[(.044,.001),(.049,.003),(.054,.007),(.074,.009),(.091,.019),(.092,.022),(.09,.023),(.086,.022),(.067,.014),(.045,.011),(.023,.01)],enamel,112)
 M.lathe((x,y,z),[(.026,.01),(.026,.015),(.025,.021),(.03,.024),(.039,.03),(.048,.039),(.054,.05),(.058,.062),(.061,.075),(.063,.081),(.0638,.082),(.063,.083),(.0618,.083),(.0601,.081),(.0577,.075),(.054,.062),(.05,.052),(.043,.042),(.033,.032),(.019,.027)],enamel,137)
 def ring(r,h,ww,c):
  M.tube([(x+r*cos(t),y+r*sin(t),z+h+.00031*sin(3*t+.497)) for t in np.linspace(0,tau,164)],ww,c,6,False)
 for r,h,w in [(.026,.014,.00066),(.026,.017,.00041),(.06365,.0812,.00047),(.05807,.062,.00061),(.05856,.065,.00034),(.0456,.0362,.00066),(.092,.021,.00053),(.087,.0226,.00039)]:
  ring(r,h,w,underglaze)
 def f(a,u):
  r=np.interp(u,[.030,.039,.050,.062,.075],[.039,.048,.054,.058,.061])+.00029
  return (x+cos(a)*r,y+sin(a)*r,z+u)
 for i in range(18):
  q=tau*i/18
  pts=[f(q+.128*t,.049+.0061*sin(t*pi)) for t in np.linspace(-1.46,1.46,21)]
  M.tube(pts,[.000236+.00032*sin(a*pi/20) for a in range(21)],underglaze,5,False)
  for s in [-1,1]:
   for k in range(2):
    a0=q-.082*s
    vs=[]
    for t in np.linspace(0,1,9):
     d=a0+t*(.111*s+.082*(1-k));h=.049+t*s*(.011-.0038*k)
     vs.append([f(d-.023*sin(pi*t)*v,h+.00071*v*sin(pi*t)) for v in (-1,0,1)])
    M.grid(vs,underglaze2 if k else underglaze,True)
  for j in range(5):
   a=j*tau/5;M.ball(f(q+.027*cos(a),.049+.00152*sin(a)),(.00068,.00064,.00108),underglaze,6)
  for s in [-1,1]:
   M.tube([(x+.08*cos(q+t*.21),y+.08*sin(q+t*.21),z+.01981+.0014*s*sin(pi*t)) for t in np.linspace(0,1,12)],.00039,underglaze,6,False)
 M.finish('青花折枝盏与托',uv=True)
 tea=Shader('茶汤 · 琥珀','be8547',.058);tea.set('IOR',1.333);tea.set('Transmission Weight',.82)
 tea.set('Specular IOR Level',.492)
 M=Mesh()
 M.lathe((x,y,z),[(.028,.032),(.039,.042),(.049,.052),(.0548,.065),(.0558,.069),(.0553,.070),(.05456,.06874),(.0538,.06856),(.048,.06848),(.018,.06845)],tea.m,133)
 for k in range(43):
  a=pick([2.726,1.928,4.659,1.801])+U(-.316,.236);r=U(.0514,.0542)
  M.ball((x+r*cos(a),y+r*sin(a),z+.06869),U(.00034,.001032),tea.m,8,4)
 for i in range(3):
  a=i*2.3;v=V((cos(a)*.016,sin(a)*.022,-.003))
  M.tube([V((x,y,z+.054))+v+V((sin(t*4.57)*.002,t*.027-.013,.002*t)) for t in np.linspace(0,1,11)],.00068,inkstone,6)
 M.finish('茶汤 · 液面与沫')
 light('偏窗映纸',(1.14,-6.984,5.18),(1.83,-5.99,4.221),11.7,.65,(.98,.918,.836))
def artwalls():
 # Tall wooden side screens carry mounted sheets. Rollers, ties and edging are real objects.
 for k,s in enumerate([-1,1]):
  m=Mesh();x=5.652*s;y=4.273;z=5.347
  art=imagecloth(('1968.213_web.jpg','1962.43_web.jpg')[k],['巫峡云涛','陆治 · 山水'][k],.983)
  w=.913 if k==0 else 1.075;h=2.39
  for v in [-1,1]:
   m.box(x+v*.686,y,5.751,.098,.188,3.502,carved)
   m.box(x+v*.686,y,4.151,.17,.735,.091,oxhorn)
   m.box(x+v*.686,y,7.529,.121,.217,.064,bronzed)
   m.box(x,y,5.749+v*1.618,1.34,.173,.12,oxhorn)
   for j in range(12):
    m.box(x+v*(j+1)*.05,y-.048,5.722,.012,.039,3.216,timber)
  m.box(x,y+.017,5.74,1.285,.096,3.23,plum)
  m.box(x,y-.157,z+1.014,1.216,.013,2.934,silkpaper)
  for v in [-1,1]:
   z1=z+1.021+v*1.445
   m.rod((x-.672,y-.166,z1),(x+.672,y-.166,z1),.031,oxhorn,16)
   for p in [-1,1]:m.rod((x+.59*p,y-.166,z1),(x+.64*p,y-.166,z1),.034,bronzed,16)
  def at(u,v):return (x+(u-.5)*w,y-.17-.0036*cos(pi*2*u+.53)-.0022*sin(v*31+u),z-.249+v*h)
  scrollpatch('绢本 · 侧屏书画',18,48,at,art)
  m.finish('厅侧 · 悬轴',uv=True,bev=.0014)
  light('绢面散光',(x-.45*s,y-2.6,6.81),(x,y,5.962),53,1.29,(1,.813,.621))
assemble_desk();artwalls()
