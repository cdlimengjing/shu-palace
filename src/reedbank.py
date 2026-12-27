"""Reed beds colonise the seams in the constructed perimeter of the Hui basin.
Banks respect the rectangular red sandstone lining and documented bridge.
The unexcavated planting and props illustrate one possible season."""
import ast,collections
def edge_plants():
 R.seed(2714433)
 group('54｜临水 · 罅隙生根')
 mat=D.materials
 pool=D.objects['回池 · 水道与桥']
 # Retire the old faceted placeholder rushes above the waterline without
 # altering the excavated geometry or the new lotus clusters.
 bm=bmesh.new();bm.from_mesh(pool.data)
 expired=[f for f in bm.faces if pool.data.materials[f.material_index].name.startswith(('苑囿 · 水草','苑囿 · 残荷'))]
 n=len(expired)
 if n:bmesh.ops.delete(bm,geom=expired,context='FACES');bm.to_mesh(pool.data);pool.data.update()
 bm.free()
 # Move a single connected patch to the reed margin, keeping the bird's head
 # and the interference rings on open water visible throughout the dip.
 reloc=[]
 for name,dx,dy in [('苑 · 风翻荷叶',.488,.019),('苑 · 余荷',.54,.022),('苑 · 含苞',.075,-.037)]:
  o=D.objects[name];p=o.location.copy();o.location.x+=dx;o.location.y+=dy
  reloc.append([name,tuple(p),tuple(o.location)])
 s0=ast.parse((root/'src/greenery.py').read_text(encoding='utf8'))
 s0.body=[j for j in s0.body if isinstance(j,ast.FunctionDef) and j.name in ('curveleaf','breeze')]
 exec(compile(s0,'greenery.py','exec'),globals())
 leaves=[mat['叶脉 · '+str(i)] for i in [0,1,2,4,5,6,9,10]]
 leaves.extend([mat['柳色 · '+str(i)] for i in (1,2,4,6,7)])
 shoot=mat['藕梗'];grass=mat['青枝细梗'];soil=mat['缝中潮土'];moss=mat['岸石 · 苔衣']
 # Bog sedges, arrowheads and long rushes, with scattered brown seed heads.
 spike=material('香蒲 · 褐穗','5c3820',.792);pith=mat['漂枝']
 def wetland(k):
  m=Mesh()
  tilt=U(-pi,pi);d=U(.11,.4)
  for j in range(R.randint(5,11)):
   a=j*2.399+tilt;u=U(.063,d);p=V((u*cos(a),u*sin(a),U(-.282,-.157)))
   w=U(.36,.977)
   for i in range(R.randint(4,13)):
    yaw=a+U(-2.8,2.8);length=U(.466,1.155)*w+.267;height=U(.828,1.469)
    width=U(.0065,.0214);c=pick(leaves[:7]+leaves[8:11])
    if i%8==0 and j%3==0:c=pick([pith,leaves[6],leaves[-1]])
    nu=V((cos(yaw),sin(yaw),0));v=V((-nu.y,nu.x,0));q=U(.211,1.173)
    pts=[]
    for t in np.linspace(0,1,10):
     dx=length*(t*cos(height)*.591+q*t**2.53*.34);dz=length*(t*sin(height)-q*t**3.35*.412)
     center=p+nu*dx+v*(.027*sin(t*4)*t)+V((0,0,dz))
     wd=width*(.54+.46*sin(pi*.79*t))*(1.-.999*t**5)
     pts.append([center-v*wd,center+nu*wd*.41,center+v*wd])
    m.grid(pts,c,True)
   if k%2 and j%3==1:
    delta=V((.083*cos(a),.139*sin(a),U(.847,1.221)))
    q=p+delta
    m.tube([p,p+.55*delta+V((.018,0.,.02)),q],[.005,.004,.0021],shoot,6,False)
    m.tube([q+delta*t for t in (.0,.022,.084,.126,.136,.183)],[.0071,.011,.012,.009,.0024,.0013],spike,7)
   if k%3!=1:
    for j0 in range(3):
     b=a+U(-1.5,1.5);q=p+V((.24*cos(b),.24*sin(b),U(.425,.593)))
     m.tube([p,p.lerp(q,.7)+V((-.026,.09,.02)),q],[.0047,.0038,.0024],grass,5,False)
     curveleaf(m,q,U(.103,.258),U(.037,.067),b,U(-.12,1.1),pick(leaves[:5]),U(-.545,.461),7,.443,.281,.083)
  o=m.finish('菰蒲 · 根丛')
  breeze(o,.034,U(1.415,2.32),1.56)
  return o
 tuft=[wetland(i) for i in range(12)]
 rock=[m for m in D.meshes if m.name.startswith('scan.rock_moss_set_01') and m.users]
 assert rock
 # Anchor scanned mossy stones by the bottom vertex and the centre of their
 # footprint, irrespective of the digitisation origin. None sit on top of water.
 def block(me,x,y,dz,w,h,a):
  v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
  lo=v.min(0);hi=v.max(0);cent=(lo+hi)*.5
  az=Euler((.0,.0,a));k=w/max(hi[:2]-lo[:2]);sz=h/(hi[2]-lo[2])
  p=V((x,y,dz))-az.to_matrix()@V((k*cent[0],k*cent[1],sz*lo[2]))
  o=obj('水际 · 半淹乱石',me,tuple(p),az,(k,k,sz))
  return o
 count=collections.Counter()
 extent=collections.defaultdict(list)
 def safewet(x,y):
  if abs(x-147)<2.57 and y<268:return False
  if abs(x-175.)<2.336 and (y>291.2 or y<258.):return False
  if abs(x-135.)<2.485 and (y>292.4 or y<257.):return False
  if 144.28<x<165.72 and 267.04<y<282.96:return False
  if x<123.21 or x>186.79 or y<254.21 or y>295.79:return False
  if 157.92<x<170.72 and 254<y<264.45:return False
  return True
 def stand(x,y,ax,ay,span,scale):
  angle=atan2(ay,ax);m=Mesh()
  size=U(.701,1.171)*scale
  def p(u,v):return (x+ax*u-ay*v,y+ay*u+ax*v)
  def usable(xx,yy,d):
   return safewet(xx,yy) and all(hypot(xx-a,yy-b)>.434*(d+e) for a,b,e in extent['rock'])
  for i in range(R.randint(3,8)):
   u=U(-.488,.52)*span
   v=U(.18,.687);xx,yy=p(u,v);w=size*U(.663,1.957)
   if not usable(xx,yy,w):continue
   h=size*U(.312,.988)+.142;d=-.664
   if h<.522:h+=.134
   block(pick(rock),xx,yy,d,w,h,angle+U(-.526,.736))
   count['rocks']+=1;extent['rock'].append((xx,yy,w))
   for j in range(R.randint(2,7)):
    a=U(-pi,pi);q=U(.103,.394)*w;u1=xx+cos(a)*q;v1=yy+sin(a)*q
    width=U(.069,.411)*size
    if not safewet(u1,v1):continue
    m.ball((u1,v1,-.334),(.98*width,.75*width,U(.087,.212)),pick([moss,moss,soil]),9,5)
  for i in range(round(span*3.324)):
   u=U(-.68,.677)*span
   v=.146+rfloat()**1.92*1.492;xx,yy=p(u,v)
   if not safewet(xx,yy):continue
   if any(hypot(xx-a,yy-b)<.32*e for a,b,e in extent['rock']):continue
   w=U(.49,1.27)*size*max(.46,1.-abs(u)/span)
   obj('水际 · 菖蒲与菰',pick(tuft).data,(xx,yy,-.244),U(-pi,pi),(w,w*U(.764,1.212),w*U(.71,1.371)))
   count['reeds']+=1
  if m.f:m.finish('水际 · 淤泥与碎石',uv=True)
 rfloat=R.random
 # The banks remain visible between clumps. An alternative location for
 # one stand on the south would cross the low lens path and stays empty.
 for x,y,u,v,w,s in [(128.9,254.26,1,0,8.5,.91),(138.63,254.26,1,0,3.89,.93),(153.6,254.26,1,0,6.38,.811),
 (181.9,254.26,1,0,6.,1.11),(186.69,257.43,0,1,5.46,1.265),(186.67,267.32,0,1,10.61,1.05),(186.67,288.26,0,1,12.86,1.256),
 (178.42,295.67,-1,0,7.33,1.01),(167.54,295.67,-1,0,7.61,1.32),(151.2,295.67,-1,0,16.23,1.236),(129.21,295.67,-1,0,7.41,1.03),
 (123.31,291.7,0,-1,9.4,1.11),(123.31,274.96,0,-1,13.33,1.371),(123.31,262.1,0,-1,5.33,1.068),
 (162.74,267.,-1,0,3.49,.739),(149.16,267.,-1,0,2.321,.675),(165.71,271.21,0,-1,6.341,.917),(165.71,278.,0,-1,3.64,.874),
 (144.15,279.1,0,1,4.81,.782),(144.15,270.84,0,1,5.14,.773),(153.54,282.98,1,0,7.73,.758)]:stand(x,y,u,v,w,s)
 for ob in tuft:kill(ob)
 # The surface of a disused corner is covered by a low bank of floating
 # leaves, occupying the gap before the taller rushes, away from the birds.
 floaters=[m for m in D.meshes if m.name.startswith('回池 · 节候荷叶') and m.users]
 for u,v,p,q in [(129,262.237,3.5,2.8),(130.54,270.71,4.941,1.824),(156.212,292.264,7.2,2.06),(184.3,278.34,1.77,5.91),(165.7,282.61,1.741,3.2),(162.101,265.3,3.41,1.031)]:
  for j in range(69):
   rho=sqrt(R.random());a=U(-pi,pi)
   x=u+cos(a)*p*rho;y=v+sin(a)*q*rho
   if not safewet(x,y):continue
   size=U(.532,1.038)
   if any(hypot(x-x1,y-y1)<.204*(size+s) for x1,y1,s in extent['leaves']):continue
   obj('水际 · 新荷',pick(floaters),(x,y,-.25),U(-pi,pi),(size*U(.787,1.153),size,size))
   extent['leaves'].append((x,y,size));count['lilies']+=1
 # Old low-roughness leaf material glints too harshly on the near banks.
 for m in list(mat):
  if not m.name.startswith(('叶脉 · ','荷面 · ')):continue
  t=Shader('',tree=m.node_tree);t.bs=next((n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if t.bs:
   x=t.bs.inputs['Roughness'];r=x.links[0].from_socket if x.is_linked else x.default_value
   t.set('Roughness',t.op('MAXIMUM',r,.371));t.set('Specular IOR Level',.187)
 # Moving ground fog over the far trees thins at roof height.
 for name in ('晨岚 1','晨岚 2'):
  if name not in D.objects:continue
  for m in D.objects[name].data.materials:
   t=Shader('',tree=m.node_tree)
   for node in list(t.nt.nodes):
    if node.type=='VOLUME_SCATTER':
     k=node.inputs['Density'];s=k.links[0].from_socket
     t.connect(k,t.op('MULTIPLY',s,.615 if name.endswith('1') else .457))
 if 'skip' not in args:
  (root/'records/reedbank.json').write_text(json.dumps(dict(replaced=n,relocations=reloc,counts=dict(count)),ensure_ascii=False,indent=1),encoding='utf8')
 note('FRINGE',n,dict(count))
edge_plants()
