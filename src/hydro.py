# Water plane coordinates are the same as those used in the offline 96 Hz solver.
group('11｜雨脚与水道')
def water_shader():
 t=Shader('双水 · 浅影','355141',.104);p=t.pos();x,y,z=t.split(p)
 t.set('Transmission Weight',.62);t.set('IOR',1.333)
 n=t.add('TexImage')
 n.image=D.images.load(str(root/'water/R0001.png'),check_existing=True)
 n.image.source='SEQUENCE';n.image.colorspace_settings.name='Non-Color'
 iu=n.image_user;iu.frame_start=1;iu.frame_duration=480;iu.use_cyclic=True;iu.use_auto_refresh=True
 t.connect(n.inputs[0],t.vec('SCALE',p,1/10.5))
 nm=t.add('NormalMap');nm.space='WORLD';nm.inputs[0].default_value=.618;t.connect(nm.inputs[1],n.outputs[0])
 waterxy=t.vec('MULTIPLY',p,(.53,1.72,1))
 wind=t.vec('ADD',waterxy,t.combine(t.value('frame*0.0023'),0,t.value('frame*.0019')))
 pattern=t.noise(wind,2.02,3.1,.42,.19)
 surf=t.noise(t.vec('MULTIPLY',wind,(1,1.26,1)),10,2,.5,.1,t.value('frame*.0075'))
 lightwind=t.remap(t.noise(wind,.36,2),.21,.76,.11,.74,True)
 norm=t.bump(pattern,lightwind,.008,nm.outputs[0])
 t.bump(surf,.147,.0018,norm)
 t.set('Roughness',t.remap(pattern,.2,.82,.025,.093))
 t.set('Base Color',t.mix(t.remap(t.noise(p,.28,2),.25,.69),'243831','5c6243'))
 return t.m
water=water_shader()
def unwrap_water():
 for k in ('宮垣 · 内外城及三桥','回池 · 水道与桥'):
  me=D.objects[k].data;bm=bmesh.new();bm.from_mesh(me)
  bad=[f for f in bm.faces if me.materials[f.material_index].name=='水镜' or (k=='回池 · 水道与桥' and '残荷' in me.materials[f.material_index].name and len(f.verts)==4)]
  bmesh.ops.delete(bm,geom=bad,context='FACES');bm.to_mesh(me);bm.free()
unwrap_water()
def waterbed(name,x,y,z,width,depth,nx,ny):
 xx,yy=np.meshgrid(np.linspace(-width/2,width/2,nx,dtype='f'),np.linspace(-depth/2,depth/2,ny,dtype='f'))
 p=np.stack((xx,yy,0*xx),axis=2).reshape(-1,3);i=np.arange(nx*ny).reshape((ny,nx))[:-1,:-1].ravel()
 fs=np.column_stack((i,i+1,i+nx+1,i+nx))
 o=meshobj(name,p.tolist(),fs.tolist(),[water],None,True,(x,y,z))
 o.shape_key_add(name='平流')
 for j,(kx,ky,amp,vel) in enumerate([(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]):
  a=xx*kx+yy*ky+.37*np.sin(xx*2+yy*.6+j*.42)
  for i,fn in enumerate([np.sin,np.cos]):
   key=o.shape_key_add(name='微风 %d·%d'%(j,i));key.slider_min=-1
   p[:,2]=(fn(a)*amp).ravel()
   key.data.foreach_set('co',p.ravel());drive(key,'value',('cos' if i==0 else 'sin')+'(frame*%.8f)'%(vel/24))
 return o
waterbed('回字水池 · 随风',155,170+GN,-.25,64.14,42.18,410,277)
waterbed('金水河 · 随风',0,-222,-2.6,362,38.1,884,125)
mud=surface('水底 · 沉砂','555131','brown_mud_leaves_01',2.7,.72,(.6,.9),.46)
m=Mesh();m.box(155,170,-.942,64,42,.08,mud)
# Seal the spandrel, including its outer edge. Separate arch stones follow the rise of the soffit.
for side in [-1,1]:
 x=147+side*1.611
 for i in range(40):
  t=-5+i*.25;u=t+.25
  def Z(y):return 1.145-1.35*(y/5.0)**2
  def P(t,h,d=0):return (x+d*side,155.6+t,Z(t)+h)
  def deck(t):return .092+.835*(1+cos(pi*t/6.73))-.052
  m.face([P(t,.003),P(u,.003),(x,155.6+u,deck(u)),(x,155.6+t,deck(t))],slate)
  m.face([P(t+.005,-.005,.006),P(u-.005,-.005,.006),P(u-.005,.249,.006),P(t+.005,.249,.006)],pick([white,stone,white]))
  m.beam(P(t,.265,.009),P(u,.265,.009),.065,.047,stone)
  if i==20:m.box(x+side*.041,155.6,1.25,.105,.26,.41,stone)
 for j in range(36):
  t=-6.73+j*13.46/36;u=t+13.46/36
  m.beam((x,155.6+t,deck(t)-.025),(x,155.6+u,deck(u)-.025),.115,.139,stone)
m.finish('回池 · 分券与水底',(0,GN,0),uv=True)
m=Mesh()
m.box(0,-222,-3.64,574,38,.08,mud)
for a in [-1,1]:
 m.box(a*234,-222,-2.651,106,38,.1,water)
 m.box(a*275,127.5,-2.651,24,661,.1,water)
 m.box(a*275,127.5,-3.64,24,661,.08,mud)
m.box(0,471,-2.651,574,26,.1,water)
m.box(0,471,-3.64,574,26,.08,mud)
# Rain-darkened river abutments and individual radial stones in lieu of a single arc.
for x in [-18,0,18]:
 B=4.5 if x==0 else 3.55
 for side in [-1,1]:
  for j in [-1,0,1]:
   for i in range(34):
    def arch(k,r,h):
     a=pi*k/34
     return (x+side*(B+.029+h),-222+12.7*j-r*cos(a),-2.72+r*.475*sin(a))
    a=i+.016;c=i+.984
    m.face([arch(a,5.546,0),arch(c,5.546,0),arch(c,6.152,.007),arch(a,6.152,.007)],pick([white,white,stone]))
    m.face([arch(a,5.546,0),arch(c,5.546,0),arch(c,5.546,-.37),arch(a,5.546,-.37)],stone)
   for s in [-1,1]:
    for l in range(6):m.box(x+side*(B+.05),-222+12.7*j+s*5.96,-2.5+l*.41,.21,.695,.403,oldstone if l<2 else stone)
   for s in [-1,1]:
    for i in range(4):
     for q in range(4):
      u=5.945-(q+.5)*.738
      a=-2.72+.475*sqrt(max(0,6.16**2-(u-.37)**2))
      if a>.18-i*.422:continue
      m.box(x+side*(B+.012),-222+12.7*j+s*u,.118-i*.422,.03,.726,.412,stone)
  m.box(x+side*B,-222,.538,.188,38.11,.114,white)
m.finish('桥腹 · 分券与水下基底',uv=True)
# Curling leaves follow the same water heights as the animated surface.
drift=[]
for i,c in enumerate(['886337','6a5130','746e38','635c25','553926','8b7937']):
 m=Mesh();leaf=material('落叶 · '+str(i),c,.375)
 rs=[]
 for j in range(9):
  t=j/8;w=.031*max(.005,sin(pi*t))**.8
  rs.append([((t-.5)*.163,w*k,.0035+.009*k*k+.015*(t-.41)**2) for k in [-1,0,1]])
 m.grid(rs,leaf,True);m.rod((-.109,0,.006),(.072,0,.006),.0013,wood,4,.0004)
 drift.append(m.finish('水上残叶'))
for x,y,z,n in [(155,155,-.25,99),(16,-237,-2.6,74)]:
 for i in range(n):
  px=x+U(-21,21);py=y+U(-4.5,4.5 if z>-.5 else 17)
  if z<-.5 and (abs(px)<5 or abs(abs(px)-18)<4.1):continue
  if z>-.5 and abs(px-147)<1.92:continue
  angle=U(0,tau)
  o=instance(pick(drift),(px,py,z),angle,U(.53,1.24))
  if z>-.5:o.delta_location.y=GN
  first=1009 if z>-.5 else 241
  for f in range(first-5,first+251,8):
   a=px+.019*(f-first)/24;b0=py+.023*sin(f*.042+angle)
   dz=.0039*sin(1.85*(a-(155 if z>-.5 else 0))+3.54*(b0-(170 if z>-.5 else -222))+1.48*f/24)+.0061*sin(.91*(a-(155 if z>-.5 else 0))+.69*(b0-(170 if z>-.5 else -222))+.98*f/24+.34*sin(2*a+.6*b0))
   put(o,f,(a,b0,z+dz+.002),(.04*cos(f*.074+angle),.026*sin(f*.073+angle),angle+.06*sin(.027*f+angle)))
for o in drift:kill(o)
