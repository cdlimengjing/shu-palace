"""Geometric depth beyond the western light well.
A clear walk between the pots and the parapet. The crowns belong to trees in
the ground three metres below; the foreground bamboos live in large crocks."""
def west_grove():
 gr=group('55｜西廊盆竹与阶下树');R.seed(259447)
 fol=[D.materials['叶脉 · '+str(i)]for i in (0,1,2,2,3,1,5,2,4,6,8,10,11)]
 culm=[D.materials['竹竿 · '+str(i)]for i in range(5)]
 wares=[D.materials['盆盎 · 窑变 '+str(i)]for i in range(4)]
 shoot=D.materials['青枝细梗'];mud=D.materials['花基 · 砂石 0']
 leaf=plantBay['curveleaf'];breeze=plantBay['breeze']
 canopy=sorted([m for m in D.meshes if m.name.startswith('樟朴 · 0级')],key=lambda m:m.name)[:8]
 stone=sorted([m for m in D.meshes if m.name.startswith('洞石 · ')],key=lambda m:m.name)
 note('WEST TREES',len(canopy),len(stone))
 assert canopy and len(stone)>=4
 def potted(x,y,s,k):
  M=Mesh();mat=wares[k%4]
  def lathe(profile,material):M.lathe((x,y,0),[(r*s,h*s)for r,h in profile],material,48)
  lathe([(.279,.002),(.294,.008),(.304,.067),(.288,.077),(.317,.122),(.381,.461),(.389,.487),(.415,.495),(.409,.541),(.371,.545),(.354,.516),(.332,.397),(.307,.108)],mat)
  for w,h in [(.309,.121),(.379,.449),(.383,.467),(.409,.524)]:
   M.tube([(x+w*s*cos(a),y+w*s*sin(a),s*(h+.002*sin(a*4)))for a in np.linspace(0,tau,51)],.0065*s,mat,7)
  lathe([(.349,.472),(.353,.5),(.325,.504)],mud)
  z=.504*s
  for i in range(123):
   a=U(0,tau);d=U(.13,.345)*s
   leaf(M,(x+d*cos(a),y+d*sin(a),z-.005),U(.061,.284)*s,U(.006,.021)*s,a+U(-1.1,1.1),U(-.401,1.23),pick(fol),U(-.648,1.11),4,.518,.242,.061)
  studyFinish(M,'西廊 · 竹盆、窑圈与草根')
  return z
 def sprays(x,y,z,count,az0,maxH):
  M=Mesh()
  for j in range(count):
   az=2.4*j+az0;d=U(.061,.243);h=U(.533,1.134)*maxH
   w=U(.0083,.023);material=pick(culm);bend=U(.219,.681)
   def axis(t):
    r=d+bend*t*t+.071*sin(3.341*t)
    return V((x+r*cos(az)+.191*t*cos(az0),y+r*sin(az),z+t*h-.047))
   joints=R.randint(11,16)
   for i in range(joints):
    a=i/joints;p=axis(a);q=axis((i+1)/joints);r=w*(1.-.911*a*a)
    M.rod(p,q,r,material,9,r*.94)
    M.rod(p,p.lerp(q,.042),r*1.133,pick(culm),10,r*1.206)
    if a<.173 or R.random()<.194:continue
    for side in range(2 if j%3!=0 else 1):
     theta=az+(-1)**(i+side)*U(.56,1.891)
     extent=U(.239,.691)*(.56+.596*sin(pi*a))
     rise=U(-.026,.288)
     def twig(t):return p+V((extent*t*cos(theta),extent*t*sin(theta),rise*t+.129*sin(pi*t)))
     M.tube([twig(t)for t in np.linspace(0,1,8)],[r*.29*(1.-i/8)+.0006 for i in range(8)],shoot,5)
     for m in range(4):
      p0=twig(.314+.223*m);a1=theta+(-1)**m*U(.411,.937)
      end=p0+V((.151*cos(a1),.151*sin(a1),U(-.074,.096)))
      M.rod(p0,end,.00197,shoot,5,.00041)
      for ii in range(5):
       k=U(.136,.253);el=U(-1.411,.32)
       leaf(M,p0.lerp(end,.248*ii),k,U(.009,.025),a1+U(-.851,.831),el,pick(fol[:10]),U(-.63,1.01),5,U(.287,.716),-.281,.087)
  ob=studyFinish(M,'西廊 · 节间与散叶');breeze(ob,.072,U(1.5,2.81),1.483,-.36)
 for x,y,s,k,b1 in [(-1.586,4.407,.896,0,2.81),(1.558,5.611,.979,1,.53),(-3.157,6.166,1.247,2,.14),(2.46,7.924,1.334,3,2.718)]:
  z=potted(x,y,s,k)
  sprays(x,y,z,8 if k<2 else 7,b1,2.376 if k<2 else 3.443)
 # Two vertically articulated stones, soil and new shoots. The walk extends
 # along the inner edge, crosswise behind the pots.
 for x,y,s,k in [(-.787,5.009,.717,2),(.73,7.641,.996,0)]:
  z=potted(x,y,s,k)
  me=stone[2+k];verts=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',verts)
  p=verts.reshape(-1,3);scaled=s/(p[:,2].max()-p[:,2].min())
  o=instance(me,(x,y,z-.086-float(p[:,2].min()*scaled)),(.054,-.123,.858+k),(.712*scaled,.543*scaled,1.07*scaled),studyBase,'西廊 · 盈尺洞石')
  M=Mesh()
  for j in range(28):
   a=U(0,tau);r=U(.146,.291)
   for l in range(5):
    leaf(M,(x+r*cos(a)*s,y+r*sin(a)*s,z-.014),s*U(.15,.337),U(.006,.016),a+U(-1.121,1.158),U(.031,1.247),pick(fol),U(-.68,.611),5,.739,.2,.097)
  studyFinish(M,'西廊 · 丛兰')
 # Heterogeneous specimens of garden camphor, hackberry and autumn leaf
 # colour read across the parapet. Safe setback from plinth and stairs.
 loci=[(-.162,15.831,8.11),(-4.712,16.514,6.49),(4.997,17.331,9.25),(-9.812,17.374,10.39),(2.487,20.744,6.62),(-2.692,22.078,9.866),(-6.346,21.43,7.428),(8.917,21.66,8.943)]
 for j,(x,y,h) in enumerate(loci):
  me=canopy[j%len(canopy)];v=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',v)
  s=h/max(.3,float(v[2::3].max()))
  o=instance(me,studyWorld((x,y,-3.423)),(.019*U(-2,2),U(-.057,.033),2.389*j), (s*U(.894,1.151),s*U(.917,1.219),s),name='西阶 · 阶下大树')
  o['根部高度']=-.061
 # Thin lateral light, partly cut by individual leaves before entering the window.
 studyLight('廊西水光',(-3.392,8.716,3.751),(-1.127,4.491,1.05),1001.,3.141,(1.,.895,.681),3.74)
 studyLight('廊西天光',(1.546,7.741,4.901),(1.253,5.321,1.264),1240.,4.461,(.835,.914,1.),3.672)
 studyLight('帘侧反射',(1.316,.271,2.812),(.405,1.657,1.136),26.74,1.647,(1.,.814,.662),1.541)
 if 'skip' not in args:
  (root/'records/west_cases.json').write_text(json.dumps(dict(trees=loci,datum=list(studyBase.location),region='推演 · 西梢间',herb='丛兰 木芙蓉 修竹',materials='红釉 青花 竹管 丝绫',objects=len(gr.objects)),ensure_ascii=False),encoding='utf-8')
west_grove()
