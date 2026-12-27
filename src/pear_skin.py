"""Two registered skin fields on a fixed neutral mesh. Neither reference
is a render layer. Both eye openings have physical, separately moving globes."""
def surface_layers():
 t=Shader('肤 · 颧与颈','b38167',.53)
 def att(name):
  at=t.add('Attribute');at.attribute_name=name
  return at.outputs['Vector']
 def tex(name,uv):
  img=D.images.load(str(atlas/name),check_existing=True)
  if not img.packed_file:img.pack()
  tx=t.add('TexImage');tx.image=img;tx.interpolation='Cubic';tx.extension='EXTEND'
  t.connect(tx.inputs['Vector'],uv)
  return tx.outputs['Color']
 v=att('真皮 · 原位')
 uv=att('经纬 · 正');uv2=att('经纬 · 侧')
 side,edge,lip=t.split(att('面域'))
 lid,flush,occlusion=t.split(att('睑缘'))
 x,y,z=t.split(v)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 fac=t.noise(v,24.5,4.2,.563,.31)
 grain=t.noise(v,286.,3.12,.62,.18)
 fine=t.noise(t.vec('MULTIPLY',v,(1.,1.,.844)),1060.,3.86,.64,.32)
 medium=t.noise(v,689.,3.3,.57,.65)
 a=tex('portrait.png',uv)
 c=tex('profile.png',uv2)
 foundation=t.mix(t.remap(fac,.24,.71),'af7350','d9a482')
 albedo=t.mix(side,a,c)
 albedo=t.mix(edge,albedo,foundation)
 albedo=t.mix(mul(lid,.79),albedo,'754139')
 albedo=t.mix(mul(lip,.29),albedo,'a9594c')
 albedo=t.mix(mul(flush,.179),albedo,'c17156')
 albedo=t.mix(1.,albedo,t.remap(occlusion,0.,1.,.991,.175),'MULTIPLY')
 albedo=t.mix(1.,albedo,t.remap(grain,.12,.836,.861,1.08),'MULTIPLY')
 albedo=t.mix(1.,albedo,t.remap(fine,.2,.79,.867,1.09),'MULTIPLY')
 # A soft zone of roots beneath the geometric hairline.
 ht,_,_=t.split(att('发缘'))
 fuzzy=add(ht,add(mul(sub(grain,.52),.4),mul(sub(fac,.48),.557)))
 albedo=t.mix(t.remap(fuzzy,.113,.92,0.,.976,True),albedo,'211714')
 albedo=t.mix(1.,albedo,(.851,.884,.914,1.),'MULTIPLY')
 t.set('Base Color',albedo)
 nz=t.remap(z,-.082,-.066,0.,1.,True)
 nose=mul(t.remap(t.op('ABSOLUTE',x),.003,.022,1.,0.,True),nz)
 damp=add(mul(nose,.71),mul(lid,.22))
 t.set('Specular IOR Level',add(.261,mul(.153,damp)))
 rough=t.remap(add(mul(medium,.726),mul(fac,.274)),.214,.684,.39,.63)
 t.set('Roughness',sub(rough,mul(damp,.087)))
 t.set('Subsurface Weight',.174);t.set('Subsurface Scale',.001235)
 t.set('Subsurface Radius',(1.,.437,.255))
 # The pore field has its own normals and roughness. Tone changes on the
 # two different reference cameras do not displace any geometry.
 r=t.remap(fine,.26,.49,.11,.73,True)
 t.bump(add(mul(r,.68),mul(medium,.42)),.365,.000145)
 return t.m
skin=surface_layers()
def skin_channels(ob):
 a=frontpx(P);c=sidepx(P)
 x,y,z=P.T;ax=np.abs(x)
 def h(u,v,w,d):return gauss((ax-u)/w)*gauss((z-v)/d)*step((-y-39.)/40.)
 # Two natural eyes and both lid margins have no photographed pupil
 # or sclera in their UVs. Skin above and below each rim remains attached.
 a[:,1]-=14.85*h(24.,-64.,11.65,14.25)
 a[:,1]-=1.67*h(10.,-63.,8.,12.)
 a[:,1]+=3.16*h(15.,-43.,9.,6.1)
 a[:,1]-=1.2*h(0.,-44.3,4.,7.)
 a[:,0]-=3.23*h(1.,-37.,13.,13.)
 lid=np.zeros(len(P));socket=np.zeros(len(P))
 for sign,sets in zip((-1,1),rings):
  for j,inds in enumerate(sets[:6]):
   up=np.isin(np.arange(28),[0,1,2,3,4,5,6,7,23,24,25,26,27])
   u=abs(a[inds,0]-(668 if sign==1 else 386))
   amount=step((65.-u)/27.)
   v=a[inds,1]
   a[inds,1]=v+np.where(up,-1.,1.)*np.array([10.,8.,6.7,5.2,3.8,1.9])[j]*(.25+.75*amount)
   lid[inds]=[1.,1.,.88,.41,.13,0.][j]
   socket[inds]=np.where(up,[.64,.52,.33,.13,.024,0.][j],[.79,.66,.53,.346,.113,0.][j])
 side=step((y+68.)/37.)
 # Adjust the physical ear to match the photographic pinna on the profile.
 ear=step((ax-66.)/7.8)*step((y+25.)/12.)*step((z+57.)/10.)*step((17.-z)/12.)
 c[:,0]+=ear*(14.+.34*y-.073*z)
 c[:,1]+=ear*(4.-.077*z)
 # Keep the zygomatic side of the nose cleanly out of the side camera.
 c[:,0]+=39.*step((-y-43.)/24.)*step((40.-z)/23.)
 c[:,0]+=13.*step((20.-z)/20.)*step((y+44.)/30.)*(1.-ear)
 # The under-chin and neck have their own unoccluded patch of pigment.
 neck=step((-z-83.)/27.)*step((y+82.)/32.)
 low=step((-z-107.)/13.)
 side=np.maximum(side,neck)
 c[:,0]=c[:,0]*(1.-neck)+(578.+2.34*y+.91*x)*neck
 c[:,1]=c[:,1]*(1.-neck)+(1113.-(z+93.)*1.52)*neck
 edge=step((25.+y)/117.)*step((z+101.)/86.)
 # Prohibit the backdrop of the side camera on the nape, the garment
 # and the facial-hair patch of that camera from bleeding into neck.
 edge=np.maximum(edge,step((y-28.)/29.)*step((-z-36.)/27.))
 edge=np.maximum(edge,step((c[:,1]-1016.)/94.)*step((c[:,0]-633.)/59.))
 edge=np.maximum(edge,step((c[:,0]-746.)/33.)*step((-z-9.)/28.))
 # Avoid reprojecting profile whiskers into the front-camera cheek.
 edge=np.maximum(edge,.84*step((-z-12.)/19.)*step((z+62.)/23.)*step((ax-53.)/10.)*step((-y-24.)/26.))
 edge=np.maximum(edge,step((-z-109.)/16.))
 edge=np.maximum(edge,step((z-68.)/16.)*(1-side))
 edge=np.maximum(edge,step((ax-61.)/10.)*step((-z-18.)/35.)*step((-y-15.)/14.))
 edge=np.maximum(edge,.56*step((ax-64.)/12.)*(1.-ear)*step((y+42.)/21.))
 edge=np.maximum(edge,.64*ear)
 edge=np.maximum(edge,.17*step((ax-53.)/12.)*step((-z-1.)/8.))
 lip=h(8.,-69.,16.,7.6);flush=h(43.,-27.,23.,14.)+h(4.,-38.,12.,14.)
 nostril=h(9.37,-44.3,4.02,2.1)*step((y+109.)/4.7)
 inner=h(2.,-67.,20.3,2.12)*step((y+103.5+.015*x*x)/5.5)
 data3(ob.data,'经纬 · 正',np.c_[a[:,0]/1024.,1.-a[:,1]/1536.,np.zeros(len(a))])
 data3(ob.data,'经纬 · 侧',np.c_[c[:,0]/1024.,1.-c[:,1]/1536.,np.zeros(len(a))])
 data3(ob.data,'面域',np.c_[side,edge,lip])
 data3(ob.data,'睑缘',np.c_[lid,flush,np.minimum(1.,socket+nostril+.89*inner)])
 data3(ob.data,'真皮 · 原位',P*.001)
 # The inner edge is irregular. The angular profile matches the posterior
 # scalp and leaves the ear and its upper cartilage exposed.
 org=P.copy()-np.array([.0,6.,9.])
 axis=np.array([0.,sin(.418),cos(.418)]);fac=np.array([0.,-cos(.418),sin(.418)])
 phi=np.rad2deg(np.arctan2(ax,org@fac))
 beta=np.rad2deg(np.arccos(np.clip(org@axis/np.linalg.norm(org,axis=1),-1.,1.)))
 scalp=np.interp(phi,[0,8,19,32.6,39.7,43.2,47,51,60,64,68,74,90,98,103,114,130,155,180],[81.9,80.8,80.7,81.1,85.3,89.7,94,96,101,104,94,90,87,89,93,115,128,126,122])
 dist=scalp-beta
 under=step((-y-48.)/26.)*step((z-30.)/21.)
 ht=np.clip(.14*dist+.63-under*.295,-.68,1.81)*step((107.-ax)/32.)
 ht=np.minimum(ht,1.27-2.*ear)
 data3(ob.data,'发缘',np.c_[ht,ear,ax*0.])

