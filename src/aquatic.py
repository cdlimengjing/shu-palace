"""Late lotus and spent blossoms coexist. Duckweed gathers on the lee side of
shoreline vegetation. Rooted stalks move differently to wood and floating rosettes."""
group('26｜水生群落')
R.seed(89263)
lotuscolours=[leafmat('莲衣 · %d'%i,c,.408,.277) for i,c in enumerate(['fff0df','fac9c5','ed8f9c','f4b5ba','cc596c','eaded4'])]
aqualily=[leafmat('荷面 · %d'%i,c,.24,.323) for i,c in enumerate(['435831','6b7a40','455828','354525','586531','72703e','885b2e','64703a'])]
duckcolors=[leafmat('萍 · %d'%i,c,.23,.294) for i,c in enumerate(['617137','77913e','50642a','82913d','4d6522','8a9142'])]
ochre=grain('莲实','a58b32',.633,.39)
lotstem=grain('藕梗','687239',.614,.25,(5,4,.2))
twigbark=grain('漂枝','674326',.66,.36,(.47,7,9))
drip=Shader('雨珠 · 叶上','c7d7d5',.065);drip.set('Transmission Weight',.821);drip.set('IOR',1.333);drip=drip.m
def lotus_skin():
 for j,mat in enumerate(aqualily):
  t,old=alter(mat);p=t.tex()
  wet=t.noise(p,14.53,4,.67,.123)
  fine=t.noise(p,174.,3,.64,.31)
  wax=t.noise(p,6.49,4,.63,.488)
  pits=t.remap(t.noise(p,71.14,3,.59,.237),.665,.738,.0,.91,True)
  ochre0=t.remap(t.op('ADD',t.op('MULTIPLY',wet,.75),t.op('MULTIPLY',wax,.25)),.545 if j in (5,6) else .604,.711,0,1,True)
  base=t.mix(1,old('Base Color'),t.remap(wet,.175,.792,.471,1.46),'MULTIPLY')
  base=t.mix(t.remap(wax,.172,.817,.012,.291),base,'718965')
  c=t.mix(ochre0,base,t.mix(t.remap(wet,.614,.811),'999344','7a4c23'))
  t.set('Base Color',t.mix(pits,c,'564221'))
  t.set('Roughness',t.remap(wax,.247,.79,.254,.571));t.set('Specular IOR Level',.219)
  t.bump(fine,.249,.000561,t.bump(wet,.209,.00153))
 for j,mat in enumerate(lotuscolours):
  t,old=alter(mat);p=t.tex()
  attr=t.add('Attribute');attr.attribute_name='瓣缘'
  wet=t.noise(p,66.8,4,.629,.111)
  tint=t.remap(t.op('ADD',attr.outputs['Fac'],t.op('MULTIPLY',wet,.23)),.31,1.12,.0,1.,True)
  c=t.mix(tint,'fff3da' if j%2 else 'fff5e6',['ed7a91','fa9aaa','db5766','ffb9bd','e16f83','ef9594'][j])
  t.set('Base Color',t.mix(1,c,t.remap(wet,.145,.792,.778,1.141),'MULTIPLY'))
  t.bump(wet,.191,.000561)
  for q in t.nt.nodes:
   if q.type=='BSDF_TRANSLUCENT':t.connect(q.inputs[0],c)
lotus_skin()
lotusVein=leafmat('荷脉 · 浅蜡','809657',.191,.448)
def waveZ(x,y,fr,basin):
 x-=155 if basin else 0;y-=170+GN if basin else -222
 return sum(amp*sin(x*kx+y*ky+.37*sin(x*2+y*.6+i*.42)+vel*fr/24) for i,(kx,ky,amp,vel) in enumerate([(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]))
def afloat(o,x,y,a,basin,d=.02,roll=.044):
 first=1008 if basin else 241
 z=-.25 if basin else -2.60
 for fr in range(first-6,first+(253 if basin else 132),6):
  t=(fr-first)/24
  xx=x-d*t*.71+.022*sin(1.634*t+a)
  yy=y+d*.64*t+.018*cos(t*1.298+a)
  put(o,fr,(xx,yy,z+waveZ(xx,yy,fr,basin)+.0029),(.77*roll*sin(t*2.041+a),.63*roll*cos(t*1.47+.641*a),a+.038*sin(1.25*t+.12*a)))
def lotus(x,y,size,height,opening=.97,tilt=.25):
 m=Mesh()
 ph=U(-pi,pi);u=V((cos(ph),sin(ph),0))*U(.132,.277)
 p=V((.0,.0,height))
 m.tube([-u*1.6-V((0,0,.71)),-u-V((0,0,.054)),p*.51-u*.32,p*.91+u*.02,p],[.009,.007,.006,.0055,.005],lotstem,8)
 rot=Euler((tilt,U(-.209,.27),ph)).to_matrix()
 def P(x,y,z):return p+rot@V((x,y,z))*size
 t0=U(0,tau);gradient={}
 for j in range(3):
  count=[8,8,6][j]
  for k in range(count):
   a=t0+tau*k/count+.381*j+U(-.14,.12)
   r=U(.89,1.082);w=U(.027,.04)*r*(1-.129*j)
   spread=U(.84,1.19)*[1,.73,.43][j]*opening
   tip=U(.93,1.08)*(.111-.061*spread)
   row=[]
   for l in range(16):
    t=l/15;z=tip*t+.016*sin(pi*t)
    v=w*(sin(pi*t)**.74+.007)
    rho=.008+t*spread*.099*r+.019*(1-opening)*sin(pi*t)
    line=[]
    for h in range(11):
     b=h/5-1;e=rho-v*b*b*.257
     line.append(tuple(P(e*cos(a)-b*v*sin(a),e*sin(a)+b*v*cos(a),z+v*(.286*b*b+.119*b+.051*t*sin(8*b+k*.96))+.012*j+.0031*t*t*sin(5*b+k))))
    row.append(line)
   c=lotuscolours[(k+3*j+int(7*t0))%6]
   idx=len(m.v)
   m.grid(row,c,True,False,True)
   for v0 in range(176):gradient[idx+v0]=(v0//11)/15-.049*abs(v0%11-5)/5
   if k%3==1:
    for i in range(4):
     m.ball(p.lerp(V(row[Uidx(4,8)][Uidx(1,5)]),1.01),.00164*size,drip,6,4)
 if opening>.35:
  for i in range(69):
   a=i*2.397;t=U(.011,.025)
   fromp=P(.011*cos(a),.011*sin(a),.01)
   end=P(t*cos(a),t*sin(a),U(.023,.041))
   m.rod(fromp,end,.00069*size,pollen,4)
   m.ball(end,(.00156*size,.001256*size,.00196*size),ochre,6,4)
  m.lathe((0,0,height),[(.009*size,.008*size),(.014*size,.033*size),(.013*size,.036*size)],pollen,17,rot)
  for i in range(12):
   d=.011*sqrt(i/12);m.ball(P(cos(i*2.397)*d,sin(i*2.397)*d,.036),.00152*size,ochre,6)
 else:
  for a in arange(6):curveleaf(m,V((0,0,height-.016)),.066,.014,a,1.33,lotstem,.0,5,.19,.22)
 o=m.finish('苑 · 余荷' if opening>.46 else '苑 · 含苞',(x,y+GN,-.25))
 attribute=o.data.attributes.new('瓣缘','FLOAT','POINT')
 for index,color in gradient.items():attribute.data[index].value=color
 breeze(o,.021,1.799,3.487)
Uidx=R.randint
def cluster(x,y,n,rmax):
 M=Mesh();used=[]
 for k in range(n):
  a=k*2.399+U(-.32,.29);r=(k/max(1,n-1))**.5*rmax
  cx=cos(a)*r;cy=sin(a)*r;w=U(.114,.303)
  if any(hypot(xx-cx,yy-cy)<.73*(ww+w) for xx,yy,ww in used):continue
  if x+cx<123.34 or x+cx>186.47 or y+cy<149.27 or y+cy>190.68:continue
  if 145<x+cx<149.1 or (144.6<x+cx<165.61 and 162.06<y+cy<177.93):continue
  used.append((cx,cy,w))
  h=U(.09,.313) if k%3==0 else U(.003,.022)
  p=V((cx,cy,h));M.tube([(cx-.31,cy-.14,-.74),(cx-.051,cy-.14,-.28),(cx,cy,h-.044),p],[.0068,.0062,.0059,.004],lotstem,6,False)
  b=U(.0,tau);c=pick(aqualily[:6] if k%6 else aqualily[5:])
  tilt=U(-.54,.54) if h>.08 else U(-.092,.095);marg=U(.08,.327)
  near=x>160 and y<155
  div=128 if near else 48;radial=17 if near else 9
  # Peltate lotus, no lily-like cut to the centre. Notches occur only on the margin.
  def at(t,a):
   nib=max(0,sin(a*5.0+b*5.03))**41*(.031+.027*cos(3*a+b))
   nib+=max(0,cos(a*2.-b*3))**235*(.067+.061*sin(3*a+b))
   radius=w*t*(1+.061*sin(a*4+b)+.039*sin(a*7+b)+t**4*(.007*sin(31*a+b*4)-nib))
   hh=t*tilt*cos(b+a)+.095*t+.034*t*t+.054*t*sin(3*a)+t**4*(.053*sin(8*a+b)+.021*cos(a*13)+.016*sin(a*19+3*b)+.008*sin(a*31-2*b))
   hh+=.013*t**.679*cos((a-b)*16+.089*sin(3*a))+.017*sin(6*a+b)*sin(4.7*t)
   return p+V((radius*cos(a),radius*sin(a),w*hh))
  vs=[[tuple(at(max(.002,j/radial),b+tau*k/div)) for k in range(div)] for j in range(radial+1)]
  M.grid(vs,c,True,True,True)
  for l in range(0,div,div//16):
   alpha=b+tau*l/div
   M.tube([V(v[l])+V((0,0,.000086)) for v in vs],[w*(.00522-.00476*i/radial) for i in range(radial+1)],lotusVein,5,False)
   if near:
    for s in [-1,1]:
     for q in range(1,7):
      v0=.117*q+.067+.026*s+.018*sin(l+q*2.41)
      ps=[at(v0+(q/6*.048+.132)*g/8,alpha+s*(.179*g/8+.02*sin(g*.39)))+V((0,0,.000118)) for g in range(9)]
      M.tube(ps,[w*(.00243-.00208*g/8) for g in range(9)],lotusVein,4,False)
  M.ball(p,(w*.037,w*.037,.0023),lotusVein,9,4)
  for i in range(Uidx(4,15)):
   q=at(U(.05,.87),U(.15,tau-.2)+b)
   v=U(.00136,.0051)
   M.ball(q,(v,v,v*.74),drip,7,4)
 if M.f:breeze(M.finish('苑 · 风翻荷叶',(x,y+GN,-.25)),.014,1.513,2.853)
for x,y,n,r in [(164.94,151.5,9,.92),(161.08,153.02,11,.86),(164.08,160.61,14,1.113),(152.36,161.29,8,1.5),
 (154.52,160.74,9,.83),(136.45,154.83,9,1.43),(136.97,159.83,14,1.52),(143.12,160.65,7,1.3),
 (168.91,167.42,12,1.61),(174.91,184.18,11,1.5),(128.93,161.74,14,1.66),(135.34,150.61,10,1.25)]:
 cluster(x,y,n,r)
for row in [(164.84,151.71,.9,.437,.981,.373),(164.33,151.34,.7,.371,.139,.094),(161.02,153.24,1.11,.483,.912,.39),(160.57,153.34,.86,.393,.22,.12),(153.51,160.08,.91,.486,.896,.34),
 (164,160.04,.925,.573,.951,.158),(136.36,154.29,.91,.398,.964,.196),(137.37,155.02,.79,.501,.15,.122),(136.61,159.69,1,.598,.838,.246),(142.86,160.86,.93,.483,.13,.1),(129,161.58,1.09,.51,.854,.11)]:
 lotus(*row)
def weed(basin,x,y,w,d,cn):
 olist=[]
 for i in range(cn):
  M=Mesh();a=U(0,tau);r=U(.0,1)**.77
  cx=x+cos(a)*w*r;cy=y+sin(a)*d*r+(GN if basin else 0)
  for t in range(Uidx(42,123)):
   j=U(0,tau);l=U(.001,.19)**.963
   px=cos(j)*l;py=.51*sin(j)*l
   z=U(-.0012,.004)
   for n in range(2 if t%3 else 3):
    a=j+2.399*n;rr=U(.003,.0092)
    k=len(M.v);c=pick(duckcolors)
    for u in arange(6):
     M.v.append((px+rr*(cos(a)*(1+cos(u))-.68*sin(u)*sin(a)),py+rr*(sin(a)*(1+cos(u))+.68*sin(u)*cos(a)),z+.00077*cos(u*2)))
    M.poly(tuple(range(k,k+6)),c,True)
   if t%6==0:M.rod((px,py,z),(px-.024,py+.033,z-.044),.00049,lotstem,3)
  o=M.finish(('苑' if basin else '河')+' · 细萍')
  afloat(o,cx,cy,a,basin,U(.0015,.018),.021)
for x,y,w,d,n in [(164.74,150.79,1.21,.597,18),(160.75,152.72,1.6,.61,13),(151.73,161.61,2.18,.26,12),(164,161.27,1.17,.552,11),(135.84,154.47,1.23,.631,17),(136.76,159.21,1.37,.52,10),(142,150.15,1.45,.51,16),(127.6,165.3,.817,1.4,8)]:
 weed(True,x,y,w,d,n)
for x,y,w,d,n in [(23.28,-235.14,1.19,.52,14),(22.64,-221.78,.486,1.72,11),(32.23,-237.94,1.51,.849,14),(35.71,-238.32,.81,.629,12),(27.43,-239.36,2.24,.65,19),(23.89,-204.26,1.483,.66,9)]:
 weed(False,x,y,w,d,n)
def flotsam():
 for basin in (True,False):
  for j in range(34):
   if basin:
    x=pick([U(133,144.37),U(150,166.8)]);y=U(149.39,161.27)+GN
   else:x=U(22.57,42);y=U(-239.58,-220)
   M=Mesh();l=U(.12,.45)
   r=U(.0021,.0087)
   M.tube([(-l*.61,.023,.001),(-l*.11,.014,.0024),(l*.27,.008,.004),(l*.48,-.021,.014)],[r*1.38,r,r*.73,r*.5],twigbark,7)
   M.tube([(-l*.11,.014,.0024),(.0,.052,.008),(l*.231,.096,.022)],[r*.51,r*.41,.0013],twigbark,5)
   for k in range(Uidx(0,4)):
    curveleaf(M,V((l*.237,.096,.022)),U(.06,.126),.021,2.389*k,-.086,pick(tawny),.148,5,.091,.33)
   o=M.finish(('苑' if basin else '河')+' · 漂枝')
   afloat(o,x,y,U(0,tau),basin,U(.003,.043),.061)
flotsam()
def minnow():
 # Subdued carp visible only intermittently below refraction. The narrow caudal
 # peduncle carries the fin. Shape keys travel down the body from head to tail.
 for j in range(5):
  m=Mesh();mat=grain('鲫背 · %d'%j,pick(['927446','88795c','70634b','67594b','84683d']),.337,.266)
  if j in (0,1):
   mat=grain('池鱼 · 金褐'+str(j),'bf9057' if j==0 else '9d9472',.326,.346,(3.2,6,4.1))
   t,orig=alter(mat);p=t.tex();x0,y0,z0=t.split(p)
   scales=t.noise(t.vec('MULTIPLY',p,(.932,1.181,.659)),107,3,.67)
   t.set('Base Color',t.mix(t.remap(z0,-.041,.034,.0,1),'d0bc8d',t.mix(1,orig('Base Color'),t.remap(scales,.21,.778,.418,1.328),'MULTIPLY')))
   t.set('Metallic',.196);t.set('Specular IOR Level',.55)
  for i,(a,w,h) in enumerate([(.146,.002,.004),(.143,.011,.009),(.132,.019,.018),(.121,.023,.024),(.096,.029,.037),(.073,.033,.048),(.038,.034,.057),(.012,.034,.058),(-.018,.031,.053),(-.066,.024,.033),(-.113,.012,.018),(-.139,.009,.013)]):
   k=len(m.v);m.v.extend([(a,w*cos(t),h*sin(t)) for t in arange(20)])
   if i:m.bridge(k,k-20,20,mat)
  for s in [-1,1]:
   m.face([(-.127,0,0),(-.191,.001,s*.054),(-.172,.001,s*.008),(-.181,.004,-s*.006),(-.133,0,-s*.009)],mat)
   m.face([(.064,s*.03,.006),(.049,s*.028,-.022),(.007,s*.078,-.032)],mat)
   m.ball((.112,s*.0225,.012),.00586,ochre,12)
   m.ball((.112,s*.0245,.013),.00417,ebony,12)
   m.ball((.113,s*.0277,.014),.00094,drip,8)
  m.face([(.037,.0,.035),(-.001,.0,.087),(-.074,.0,.029),(-.066,0,.007)],mat)
  if j in [0,1]:
   for s in [-1,1]:
    m.tube([(.084,s*.031,.017),(.072,s*.034,-.003),(.081,s*.022,-.031)],.00096,ebony,5)
    for k in range(9):
     d0=k/8
     m.tube([(-.108,0,0),(-.149,.002,s*.027*d0),(-.192+.023*(1-d0),0,s*(.008+.045*d0))],[.00151,.00112,.00071],mat,5)
    for k in range(16):
     w0=.031*(1-.55*abs(k-10)/9)
     m.tube([(-.079+.011*k,s*w0*.57,.038),(-.077+.011*k,s*w0,.007),(-.080+.011*k,s*w0*.85,-.019)],.00082,mat,4)
  o=m.finish('苑 · 水下游鱼');o.shape_key_add(name='常态')
  ph=U(0,tau)
  for k,fn in enumerate([sin,cos]):
   part=o.shape_key_add(name='摆尾'+str(k));part.slider_min=-1
   for v in part.data:
    f=(.157-v.co.x)/.347;v.co.y+=fn(5.7*f+ph)*.048*f**1.63
   drive(part,'value',('sin' if k==0 else 'cos')+'(frame*.56)')
  a=U(-.64,.582);x,y=[(159.92,154.16),(159.36,154.57),(161.73,155.12),(134.44,157.22),(133.87,156.31)][j]
  z=U(-.537,-.368)
  if j==0:x,y,z,a=163.424,150.546,-.404,.282
  if j==1:x,y,z,a=163.04,150.964,-.475,.158
  for frame in range(1007,1259,7):
   t=(frame-1009)/24;u=t*.316+.064*sin(1.738*t+ph)
   put(o,frame,(x+u*cos(a),y+u*sin(a)+.186*sin(1.55*t+ph)+GN,z+.037*cos(t*2.14+ph)),(0,.051*sin(t*2),a+.281*cos(1.55*t+ph)),1.16+.092*j)
minnow()
run('lightwater')
