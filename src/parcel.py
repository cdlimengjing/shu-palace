"""Street handover, separate from the loose pear the buyer is inspecting.
A thin, folded sheet encloses three fruits. Work in palm space; every hand pose
is derived from one animated parcel. Dimensions are in metres before actor scale."""
def street_parcel():
 R.seed(661204)
 group('19a｜南岸早市')
 actor=D.objects['05 · 果摊主人'];trunk=next(o for o in actor.children if o.name.startswith('交领'))
 head=next(o for o in actor.children if o.name.startswith('面 ·'))
 skin=next(m for m in trunk.data.materials if m.name.startswith('面色'))
 for it in list(actor.children):
  if it.name.startswith(('掌','衣纹 · upper','衣纹 · fore','腕与里袖','通袖 · ')):kill(it)
  elif it.name.startswith('衣纹 · thigh'):
   for v in it.data.vertices:
    s=.67+.33*min(1,max(0,(v.co.z-.149)/.21));v.co.x*=s;v.co.y*=s
  elif it.name.startswith('衣裾'):
   for k in it.data.shape_keys.key_blocks:
    p=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',p)
    v=p.reshape(-1,3);a=np.clip((.064-v[:,2])/.181,0,1)
    v[:,1]-=.047*a;v[:,0]*=1+.069*a
    k.data.foreach_set('co',p)
 trunk.animation_data_clear();head.animation_data_clear()
 # Package supported on folded paper, with crimped edges and different heights at the four corners.
 t=Shader('绵纸 · 竹纤维','a58258',.877)
 c=t.tex();u=t.vec('MULTIPLY',c,(1,1,.367))
 v=t.noise(u,179,5,.716,.415);w=t.noise(c,814,3,.647,.278);q=t.noise(c,18,6,.601,.662)
 p=t.mix(t.remap(v,.231,.759,.163,.881),'836444','d7bf87')
 t.set('Base Color',t.mix(1,p,t.remap(q,.14,.81,.698,1.371),'MULTIPLY'))
 t.bump(t.op('ADD',v,w),.46,.000583)
 sheet=t.m;fibre=mat('棕绳');twig=mat('雨痕老木')
 M=Mesh();rx=.109;ry=.087
 def rad(z):return float(np.interp(z,[-.001,.0,.013,.047,.072,.096,.123,.174],[.724,.752,.83,.957,.981,.939,.90,.884]))
 def pos(a,h):
  # A relaxed fold between pinches at the four corners.
  c=cos(a);s=sin(a)
  d=.113+(.042*sin(a*2.0)**8-.019*s+.004*cos(a*11+.541))*h
  z=d*h
  r=rad(z)+.027*sin(a*8.0+.926+1.131*h)+.012*cos(31.0*a-.415*h)+.0057*cos(59*a+1.592*h)+.016*cos(4*a+2.156*h)
  return (rx*c*r,ry*s*r,z+.00137*cos(a*7.0+h)*h)
 M.grid([[pos(a,h) for a in arange(143)] for h in np.linspace(0,1,31)],sheet,True,True)
 M.face([pos(a,0) for a in arange(143)][::-1],sheet)
 for j in range(8):
  a=tau*(j+.17)/8
  M.tube([pos(a+.086*v,.96*v) for v in np.linspace(0,1,14)],.00091,sheet,4)
 # Shallow curl where the paper springs outward.
 M.tube([pos(a,1) for a in np.linspace(0,tau,149)],.00132,sheet,6)
 for x,y,z,r,cl in [(-.043,.006,.048,.045,3),(.042,.003,.048,.044,5),(.001,-.012,.122,.0465,1)]:
  rot=Euler((U(-.31,.27),U(-.42,.27),U(-1.1,1.3))).to_matrix()
  M.lathe((x,y,z),[(a*r,w*r) for a,w in [(.053,-.822),(.301,-.945),(.558,-.823),(.769,-.617),(.933,-.326),(.994,-.019),(.928,.276),(.754,.643),(.566,.846),(.277,.965),(.129,.935),(.064,.861)]],mat('香梨 · '+str(cl)),29,rot)
  M.tube([V((x,y,z))+rot@V((.008*i,.004*sin(3*i),r*(.815+.589*i))) for i in np.linspace(0,1,6)],[.00252,.00241,.00223,.00172,.00147,.00118],twig,7)
 paper=M.finish('梨三枚 · 包纸',uv=True);paper.parent=actor
 # Hands cup the paper and rest against its irregular outside. Fingers close further near the tip.
 v,faces=potter_hand();x,y,z=v.T
 wx=.117;wy=.093;wz=.052
 tip=np.clip((-y-.088)/.092,0,1);pinky=np.clip((-z-.012)/.021,0,1)
 x-=.021*tip**2+.008*pinky*tip
 y+=.009*tip**2;z-=.009*tip
 thumb=np.clip((z-.036)/.027,0,1)*np.clip((-x-.01)/.024,0,1)*np.clip((y+.108)/.01,0,1)
 z+=.006*thumb;x+=.021*thumb
 # Evaluate the actual sheet in the same tangent frame as the fingers.
 a=np.arctan2((y+wy)/ry,(x+wx)/rx)
 span=np.hypot((x+wx)/rx,(y+wy)/ry)
 contact=[]
 for side in [-1,1]:
  work=v.copy();w=work[:,0];u=work[:,1]
  need=[]
  for i,angle in enumerate(a):
   angle=angle if side>0 else pi-angle
   h=np.clip((z[i]+wz)/.12,0,1)
   for j in range(3):
    P=pos(angle,h);h=np.clip(h+(z[i]+wz-P[2])/.118,0,1)
   need.append(np.hypot(P[0]/rx,P[1]/ry)+.013)
  need=np.asarray(need)
  fac=np.maximum(need,span)/np.maximum(span,.01)
  w[:]=(x+wx)*fac-wx;u[:]=(y+wy)*fac-wy
  contact.append((work,int(np.sum(span<need))))
 cloth=mat('布匹 · 04');edge=mat('布匹 · 18')
 parts={}
 for side in [-1,1]:
  coords,active=contact[int(side>0)]
  M=Mesh()
  M.v=[(side*a,b,c) for a,b,c in coords]
  for face in faces:M.poly(face if side>0 else face[::-1],skin,True)
  hand=M.finish('五指 · 捧梨');hand.parent=actor
  sub=hand.modifiers.new('指骨曲面','SUBSURF');sub.levels=1;sub.render_levels=1
  sleeve,shape=make_sleeve(cloth,edge,'work',side);sleeve.parent=actor
  arm=reveal_arm(skin,'work');arm.parent=actor
  parts[side]=hand,sleeve,shape,arm
 prior={};log=[];peak=0;nearest=1e3
 for f in range(-4,146):
  tm=(f-1)/24
  def s(a,b):return smooth01((f-a)/(b-a))
  lower=s(16,49)-s(56,88)
  present=s(54,97)-.485*s(106,139)
  gaze=s(11,43)-s(67,88)
  reach=s(25,51)-s(60,86)
  bend=.137+.292*reach+.101*present+.016*cos(tm*3.245)
  pelvis=V((.008*sin(tm*1.24),0,.853-.028*reach+.002*cos(2.17*tm)))
  orient=Euler((bend,.037*sin(tm*1.41),-.201+.121*lower+.087*present+.023*cos(tm*2.12)))
  H=orient.to_matrix();put(trunk,f,tuple(pelvis),orient)
  nod=.086*(s(90,99)-s(100,107))
  look=Euler((.154+.454*gaze+.029*sin(tm*2.415)+nod,-.028*cos(tm*2.427),-.146+.144*gaze+.051*sin(tm*2.1)))
  put(head,f,tuple(pelvis+H@V((0,-.026,.709))),look)
  # Lower momentarily to gather the paper, lift and turn towards the woman.
  center=V((-.061+.066*lower-.043*present+.009*cos(2.6*tm),-.438-.048*lower-.236*present+.007*sin(2.1*tm),.964-.088*lower+.148*present+.017*sin(tm*2.16)))
  spin=Euler((.024+.076*lower-.084*present,.017*cos(tm*2.76)-.057*lower,-.147+.286*lower-.169*present+.013*sin(tm*3.29)))
  rot=spin.to_matrix()
  put(paper,f,tuple(center),spin)
  dists=[]
  for side in [-1,1]:
   hand,sleeve,par,arm=parts[side]
   shoulder=pelvis+H@V((side*.191,-.003,.497))
   wrist=center+rot@V((side*wx,wy,wz))
   d=(wrist-shoulder).length;peak=max(peak,d);dists.append(d)
   elbow=twojoint(shoulder,wrist,V((side*.583,.372,-1.071)),.304,.276)
   sew((sleeve,par),f,shoulder,elbow,wrist,tm)
   alignbone(arm,f,elbow,wrist,.274,prior)
   put(hand,f,tuple(wrist),spin)
  d=1e4
  # Clear both top layers of the baskets. Obstacles are in world space.
  for X,Y in [(40.045,-247.922),(39.348,-247.922)]:
   p=actor.matrix_world@center
   for zz,rr in [(.839,.243),(.917,.182),(.992,.114)]:
    dr=hypot(p.x-X,p.y-Y)
    d=min(d,hypot(max(0,dr-rr-.132),max(0,p.z-zz-.056)))
  nearest=min(nearest,d)
  log.append([f,*[round(t,5) for t in center],*[round(t,5) for t in dists],round(d,5)])
 note('PARCEL reach / samples / clearance',peak,[a for w,a in contact],nearest)
 report=dict(dimensional_units='m',notes='Both wrist transforms share the offering. Three-volume conservative clearance to basket tops.',peak_m=peak,near_m=nearest,grip_vertices=[a for w,a in contact],samples=log)
 (root/'records/pear.json').write_text(json.dumps(report,separators=(',',':')))
 if peak>.582:raise ValueError('wrist reach: '+str(peak))
street_parcel()
