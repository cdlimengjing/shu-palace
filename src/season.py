"""Small-scale repairs after walking every set. The ground, ceramic, paper, and cloth
are in metres. Keep the joiner's shape changes in the geometry, independent of samples."""
def aged():
 group('34｜百货与市棚')
 R.seed(33633)
 # A long pole initially stood on the line from the lens to the fruit seller.
 # Move the whole outer seam and the pole together, including the wind keys.
 pole=D.objects['檐下布幌.002']
 def controls(me):
  return [me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [])
 def read(a):
  p=np.empty(len(a)*3,np.float32);a.foreach_get('co',p);return p.reshape(-1,3)
 for a in controls(pole.data):
  p=read(a);p[:,0]-=.889*np.clip((42.86-p[:,0])/4.55,0,1)
  p[:,2]-=.073*np.clip((.276-p[:,2])/.151,0,1)
  a.foreach_set('co',p.ravel())
 # Correct the bottom of the MPFB neck where vertebrae protruded through a high collar.
 # Mask excludes both the chin and beard. Retain blink, sideburn and cap geometry.
 patched=set()
 for it in S.objects:
  if it.type!='MESH' or not ('面 ·' in it.name or it.name.startswith('发式 · ')):continue
  me=it.data
  if me in patched or not it.get('source') and not any(m.name.startswith('面色 ·') for m in me.materials):continue
  patched.add(me)
  p=read(me.vertices)
  valid=np.zeros(len(p),bool)
  slots={i for i,m in enumerate(me.materials) if m.name.startswith('面色 ·')}
  for t in me.polygons:
   if t.material_index in slots:valid[list(t.vertices)]=True
  y=p[:,1];z=p[:,2]
  fade=valid*np.clip((-z-.092)/.051,0,1)*np.clip((y+.078)/.047,0,1)
  for a in controls(me):
   q=read(a);q[:,0]*=1-.404*fade
   q[:,1]-=(q[:,1]-.006)*.572*fade
   a.foreach_set('co',q.ravel())
  if any(k in it.name for k in ('问价','果摊主人','青衫伞客','蒸饼摊主','捧卷过廊','榭下奉茶')):
   # An asymmetrical change in expression as attention moves from the goods to the customer.
   k=it.shape_key_add(name='抬眼与收颊',from_mix=False)
   a=read(k.data);x,y,z=a.T
   u=np.exp(-((np.abs(x)-.018)/.013)**2-((z+.072)/.017)**2)
   u*=np.clip((-y-.079)*69,0,1)
   z+=u*(.00229+.00086*np.sin(x*89));y+=u*.00138
   cheek=np.exp(-((np.abs(x)-.039)/.022)**2-((z+.038)/.021)**2)*np.clip((-y-.044)/.042,0,1)
   y-=.00161*cheek;z+=.0016*cheek
   v=np.exp(-((np.abs(x)-.029)/.028)**2-((z-.018)/.0073)**2)*np.clip((-y-.048)/.021,0,1)
   z+=.00189*v
   k.data.foreach_set('co',a.ravel())
   f0=1054 if '榭下' in it.name else 796 if '捧卷' in it.name else 82 if '果摊主人' in it.name else 46 if '问价' in it.name else 51
   for f,bv in [(f0-24,0),(f0-9,.18),(f0,1),(f0+13,.846),(f0+32,.11),(f0+53,0)]:
    k.value=bv;k.keyframe_insert(data_path='value',frame=f)
 def skin_more(m):
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  base=t.bs.inputs[0].links[0].from_socket
  u=t.tex()
  x,y,z=t.split(u)
  fine=t.noise(u,878,4,.626,.76)
  sundot=t.noise(u,243,5,.663,.52)
  dark=t.mix(t.remap(sundot,.653,.815,0,.491),base,'713e2d')
  small=t.mix(1,dark,t.remap(fine,.26,.801,.903,1.116),'MULTIPLY')
  t.set('Base Color',small)
  t.set('Specular IOR Level',.301)
  t.set('Subsurface Weight',.137);t.set('Subsurface Scale',.00321)
  t.set('Roughness',t.remap(sundot,.216,.759,.407,.674))
  t.bump(fine,.201,.00022)
 for m in D.materials:
  if m.name.startswith('面色 · '):skin_more(m)
 if mat('所择青梨') or D.objects.get('所择青梨'):
  for it in S.objects:
   if it.name.startswith('所择青梨'):it.data.materials[0]=mat('香梨 · 3')
 # Thinner cladding and leaf edges at the front counter.
 for me in D.meshes:
  if not me.name.startswith('小菘菜'):continue
  v=read(me.vertices);x,y,z=v.T
  w=np.clip((z-.062)/.174,0,1)
  x+=w*.0136*np.cos(52*y+37*z);y+=w*.015*np.sin(75*x+23*z);z+=w*.0064*np.sin(187*y+108*x)
  me.vertices.foreach_set('co',v.ravel())
 for m in D.materials:
  if not m.name.startswith('菜叶 · '):continue
  t=Shader('',tree=m.node_tree);t.bs=next(v for v in t.nt.nodes if v.type=='BSDF_PRINCIPLED')
  inp=t.bs.inputs['Base Color'];c=inp.links[0].from_socket
  n=t.noise(t.tex(),66,6,.574,.894)
  t.set('Base Color',t.mix(1,c,t.remap(n,.267,.751,.531,1.79),'MULTIPLY'));t.bump(n,.368,.0038)
 # Steam: break the uniform pleats and bamboo hoops. The quantity of dishes stays unchanged.
 for o in [o for o in S.objects if o.name.startswith('摊头 · 早食')]:
  me=o.data;a=read(me.vertices);x,y,z=a.T
  w=np.clip((z-1.083)/.116,0,1)
  x+=.0021*w*np.sin(312*y+563*z)+.0012*w*np.sin(67*z+43*x)
  y+=.0019*w*np.sin(194*x+31*y+17)
  z+=w*(.00221*np.sin(x*192-y*157)+.00116*np.cos(128*x+13*z))
  me.vertices.foreach_set('co',a.ravel())
 M=Mesh();lash=mat('棕绳');wire=mat('青篾');slip=mat('篾条')
 for x,n in [(45.854,2),(46.514,1)]:
  for j in range(n):
   h=1.068+.119*j
   for i in range(24):
    a=2*pi*i/24-.081
    pts=[(x+(.2538+.0006*sin(k))*cos(a+.0022*sin(k)), -248.17+(.2538+.0006*sin(k))*sin(a+.0022*sin(k)),h+.011+.009*k) for k in range(11)]
    if i%3:M.tube(pts,.00091,lash,4)
    if i%4==1:
     for v in (.024,.089):
      for c in range(4):
       t=a+.006*c
       M.tube([(x+r*cos(t),-248.17+r*sin(t),h+v-.011*cos(ang)) for ang,r in ((0,.253),(.5,.258),(1.21,.2613),(1.98,.2613),(2.6,.258),(pi,.253))],.00104,lash,5)
  soot=mat('黛砚')
  for j in range(27):
   a=U(-pi,pi);ph=U(-.32,.33);hl=U(.016,.085);hh=U(.914,.978)
   M.tube([(x+.2856*cos(a+t*.029+ph*.018*sin(8*t)),-248.17+.2856*sin(a+t*.029+ph*.018*sin(8*t)),hh+hl*t+.003*sin(t*13)) for t in np.linspace(0,1,9)],.00072,soot,4)
 M.finish('炊具 · 扎篾与炉痕',uv=True)
 light('沿河 · 街光返照',(40.84,-245.466,1.784),(39.84,-248.4,1.461),46,2.14,(.956,.94,.89))
 light('沿河 · 街光炉前',(45.369,-246.911,1.362),(46.157,-248.73,1.31),11,1.613,(1,.807,.62))
 light('沿河 · 街光云下',(40.015,-244.29,1.533),(40.774,-246.021,1.67),43,2.1,(.87,.918,.975))
 note('fit heads',len(patched))
aged()
def hall_dress():
 R.seed(400833);group('35｜通廊与细作')
 M=Mesh();wood=mat('老漆木');timber=mat('雨痕老木');slip=mat('梁木','楠木');green=mat('青枋');brown=mat('漆木 · 烟褐');rust=mat('彩作 · 绛');gold=mat('暗金 · 销金','鎏金')
 # Exposed structure inside the south gate reveals the scale of the room in shadow.
 for x in (-2.882,2.882):
  M.box(x,-175,7.347,.433,20.84,.764,green)
  M.box(x,-175,7.106,.449,20.86,.142,rust)
  for j in range(5):
   y=-185.466+5.241*j
   M.box(x,y,6.994,.688,1.531,.312,rust)
   M.box(x,y,6.743,.572,.843,.21,green)
 for y in [-184.815,-180.261,-175.,-169.739,-165.354]:
  M.box(0,y,7.386,5.772,.378,.574,green)
  for side in [-1,1]:
   M.box(0,y+side*.201,7.357,5.779,.052,.106,rust)
   M.box(0,y+side*.231,7.325,5.779,.012,.018,gold)
 for j in range(19):
  x=-2.677+.299*j
  M.box(x,-175,7.688,.129,21.019,.201,brown)
 # Repaired pavers and a threshold set slightly proud of the gate floor.
 stone=mat('殿庭 · 青石');edge=mat('桥道 · 磨蚀')
 for q in range(22):
  y=-185.989+q*.999
  x=-8.729
  while x<8.73:
   l=min(8.732-x,U(.93,1.719))
   if l>.063:M.box(x+l*.5,y+.5,U(-.027,-.024),l-.015,.98,.072,stone if U(0,1)<.86 else edge)
   x+=l
 for y in (-185.605,-164.473):
  M.box(0,y,.054,5.196,.362,.096,slip)
  M.box(0,y,.107,5.207,.101,.017,wood)
  for side in (-1,1):
   M.box(side*2.412,y,.075,.349,.391,.133,timber)
 M.finish('端礼门 · 穿枋与门限',bev=.0047,uv=True)
hall_dress()
run('relief')
