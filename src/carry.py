# Oil-paper umbrellas, shoulder poles, baskets and service objects.
parchment=[]
for i,c in enumerate(['b8834c','986443','c89757','935541','817154','b79061','bbae82','7b5a39']):
 t=Shader('油纸伞 · '+str(i),c,.521)
 p=t.tex();v=t.noise(p,27,4,.59,.38);q=t.noise(p,3,2,.64,.19)
 d=t.mix(1,c,t.op('MULTIPLY',t.remap(v,.2,.8,.612,1.307),t.remap(q,.33,.74,.624,1.19)),'MULTIPLY')
 t.set('Base Color',d);t.set('Coat Weight',.426);t.set('Coat Roughness',.162)
 m=t.add('BsdfTranslucent');t.connect(m.inputs[0],d)
 n=t.add('MixShader');n.inputs[0].default_value=.28;t.connect(n.inputs[1],t.bs.outputs[0]);t.connect(n.inputs[2],m.outputs[0]);t.connect(t.out.inputs[0],n.outputs[0])
 parchment.append(t.m)
def umbrella(color,r=.582):
 m=Mesh();height=.836
 m.lathe((0,0,0),[(.017,-.158),(.021,-.147),(.016,-.102),(.015,.047),(.011,.07),(.011,.513),(.023,.517),(.027,.558),(.012,.577),(.012,height),(.029,height+.009),(.021,height+.036),(.014,height+.05)],reed,15)
 for i in range(7):m.rod((0,0,-.129+.009*i),(0,0,-.122+.009*i),.0165,twine,9)
 count=32
 def pt(t,a):
  z=height-(.289*t**1.464+.017*sin(t*pi))*r/.582-.0083*t*(1-cos(a*count))
  return (cos(a)*t*r,sin(a)*t*r,z)
 for i in range(count):
  a=tau*i/count
  m.tube([pt(j/16,a) for j in range(17)],[.0064-j*.000172 for j in range(17)],reed,5)
  m.rod((.018*cos(a),.018*sin(a),.544),pt(.694,a),.00346,reed2,6)
  m.ball(pt(1.011,a),(.006,.005,.008),reed2,7)
  def spt(t,f):return pt(t,a+tau*f/count)
  rows=[[spt(.025+.975*j/14,k/4) for k in range(5)] for j in range(15)]
  m.grid(rows,color,True,False,True);m.tube(rows[-1],.00323,reed2,5)
  if i%4==0:m.tube([spt(.9,k/4) for k in range(5)],.00181,twine,4)
 m.lathe((0,0,.781),[(.106,.037),(.092,.051),(.06,.058),(.023,.067)],crock,32)
 return m.finish('油伞 · 三十二骨')
def carrying_pole():
 m=Mesh()
 for j in range(30):
  def p(k):
   x=(k-15)/15
   return (0,x*.877,.021-.126*x*x)
  m.beam(p(j),p(j+1),.053,.031,reed2)
 for s in [-1,1]:
  for j in range(9):
   t=s*(.79+.007*j)
   m.rod((0,t,.021-.126*(t/.877)**2),(0,t+.006*s,.021-.126*(t/.877)**2),.028,twine,9)
 m.box(0,0,-.006,.071,.293,.022,bolts[2])
 return m.finish('扁担 · 挑担',uv=True,bev=.0031)
def burden(greens):
 m=Mesh();basket(m,(0,0,-.891),.262,.263)
 for a in arange(4):
  m.tube([(0,0,0),(.044*cos(a),.044*sin(a),-.092),(.265*cos(a),.265*sin(a),-.644),(.237*cos(a),.237*sin(a),-.798)],.0059,twine,6)
 m.lathe((0,0,-.033),[(.019,-.014),(.021,.006),(.017,.027),(.009,.031)],twine,9)
 if greens:
  for j in range(98):
   a=U(0,tau);d=U(.002,.237)
   # Folded leafy stems; the central rib has a different colour and curvature from the ruffled lamina.
   p=V((d*cos(a),d*sin(a),-.662+U(-.028,.022)))
   l=U(.127,.243);ww=U(.019,.053);az=a+U(-1,1);el=U(.11,1.422);c=pick(veg);ro=U(-.58,.73)
   n=V((cos(az),sin(az),0));side=V((-sin(az),cos(az),ro))
   rows=[];rib=[]
   for k in range(13):
    q=k/12
    mid=p+n*(l*(.31+cos(el)*.79)*q*q)+V((0,0,l*q*(1.023-q*(1-sin(el)*.76))))
    rib.append(mid)
    r=ww*(sin(q*pi)**.563)*(.45+.941*q)
    rows.append([mid+side*(r*u)+V((0,0,r*u*u*(.347+.162*sin(q*35+u*1.23+a)))) for u in [-1,-.44,0,.4,1]])
   m.grid(rows,c,True)
   if j%3!=0:
    m.tube(rib[:10],[.00376-.00033*k for k in range(10)],whiteveg if j%4==2 else veg[1],5,False)
    for k in [5,7,9]:
     for s1 in [-1,1]:m.rod(rib[k],rows[k+2][2+2*s1],.00087,veg[2],3,.00017)
 else:
  for j in range(40):
   a=U(0,tau);d=U(.002,.194);m.ball((d*cos(a),d*sin(a),-.673+U(-.031,.069)),U(.031,.063),pick([reed,reed2,ochre]),9)
 return m.finish('箩筐 · 鲜货')
def parcel():
 m=Mesh()
 drape(m,[(-.132,.149,.088),(-.108,.168,.127),(-.052,.174,.11),(.003,.159,.118),(.039,.163,.122),(.082,.158,.096),(.117,.108,.061),(.134,.042,.037)],bolts[13],22,9,.013)
 for s in [-1,1]:
  m.tube([(s*.06,.105,.056),(s*.106,.108,-.091),(s*.081,0,-.135),(s*.082,-.123,-.068),(s*.029,-.101,.101),(0,-.035,.139)],[.013,.017,.013,.016,.014,.017],bolts[1],5)
 m.ball((.0,0,.141),(.071,.056,.042),bolts[1],9)
 return m.finish('布包')
def tray():
 m=Mesh()
 m.box(0,0,0,.433,.271,.019,wood)
 for j in [-1,1]:
  m.box(.206*j,0,.018,.021,.27,.028,redwood);m.box(0,.126*j,.018,.421,.017,.027,redwood)
  vase(m,(.11*j,.0,.011),.089,.057,porcelain,1)
 vase(m,(0,.019,.011),.178,.07,crock)
 return m.finish('茶盘',uv=True,bev=.0014)
