"""Tile weathering and a late-Ming waterside hall. Main halls retain the
blue-green fired glaze described in the Ming history. The unrecorded garden
pavilion has much quieter tiles with sparse glazing on the edges."""
def rooflight():
 R.seed(53040)
 M=D.materials
 for name in ['筒瓦'+str(i) for i in range(5)]+['孔雀绿琉璃','暗碧','瓦垄 · 青釉','瓦垄 · 深碧','边垄 · 松花','勾头 · 窑青','脊瓦 · 翠褐']:
  if not M.get(name):raise LookupError(name)
 mapping={}
 def tone(src,mode):
  key=src.name,mode
  if key in mapping:return mapping[key]
  if mode=='pavilion':
   m=src.copy();m.name='榭顶 · '+src.name
  else:m=src
  if m.get('分窑'):return m
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def original(k):
   inp=t.bs.inputs[k]
   return inp.links[0].from_socket if inp.is_linked else inp.default_value
  face=original('Base Color');rough=original('Roughness')
  p=t.pos();g=t.add('NewGeometry')
  coarse=t.noise(p,.586,3.2,.633,.121)
  pebble=t.noise(p,38.21,2.637,.617,.722)
  kiln=g.outputs['Random Per Island']
  # The underside below each overlap keeps its damp line. A little slag remains
  # in the glaze. The larger discolouration follows many tiles at once.
  nz=t.op('ABSOLUTE',t.split(g.outputs['True Normal'])[2])
  light=t.remap(nz,.328,.955,.746,1.05)
  band=t.op('MULTIPLY',light,t.remap(kiln,.04,.969,.753,1.204))
  powder=t.remap(coarse,.317,.651)
  if mode=='pavilion':
   # Muted ash-gray body, cooler and wetter on the sheltered slope.
   pale=t.mix(powder,'323934','5d5c55')
   if src.name.startswith(('勾头','边垄','脊瓦')):pale=t.mix(.382,pale,'263e38')
   c=t.mix(.135,pale,face)
   m.diffuse_color=col('48514e')
   sheen=.086;low=.338;high=.604
  elif mode=='plain':
   pale=t.mix(powder,'373634','67645b')
   c=t.mix(.378,face,pale)
   sheen=.034;low=.404;high=.708
  else:
   # Avoid copper-green casts. Deep cyan-green remains visible in direct light.
   pale=t.mix(powder,'233b36','40594a')
   c=t.mix(.481,face,pale)
   m.diffuse_color=col('345148')
   sheen=.184;low=.24;high=.494
  c=t.mix(1.,c,band,'MULTIPLY')
  dust=t.op('MULTIPLY',t.remap(pebble,.573,.754,.0,.22),t.remap(coarse,.376,.676,.073,.917))
  t.set('Base Color',t.mix(dust,c,'89745a'))
  t.set('Roughness',t.op('ADD',t.op('MULTIPLY',rough,.222),t.remap(coarse,.288,.673,low*.778,high*.778)))
  t.set('Coat Weight',t.remap(kiln,.164,.956,sheen*.641,sheen*1.17))
  t.set('Coat Roughness',t.remap(pebble,.268,.79,.161,.344))
  t.set('Specular IOR Level',.294 if mode!='principal' else .368)
  m['分窑']=mode
  mapping[key]=m;return m
 # Clone first so that the principal glaze does not tint the gray body.
 found=set();matched=0
 for o in list(S.objects):
  if o.type!='MESH' or not o.name.startswith('池心榭') or o.data in found:continue
  found.add(o.data)
  for i,m in enumerate(list(o.data.materials)):
   if m.name.startswith(('孔雀绿琉璃','暗碧','瓦垄 · ','勾头 · 窑青','边垄 · 松花','脊瓦 · 翠褐')):
    o.data.materials[i]=tone(m,'pavilion');matched+=1
 for name in ['孔雀绿琉璃','暗碧','瓦垄 · 青釉','瓦垄 · 深碧','边垄 · 松花','勾头 · 窑青','脊瓦 · 翠褐']+['筒瓦'+str(i) for i in range(5)]:
  tone(M[name],'plain' if name.startswith('筒瓦') else 'principal')
 assert matched>=20
 # Moist sandstone absorbs more light at the waterline. Residual lichen on
 # separate courses, mineral wash above them. No continuous band of red paint.
 for nm in list(M):
  name=nm.name
  if not name.startswith(('苑囿 · 红砂岩','苑囿 · 水痕','苑囿 · 石栏','苑囿 · 湖石')):continue
  t=Shader('',tree=nm.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  face=t.bs.inputs['Base Color']
  d=face.links[0].from_socket if face.is_linked else face.default_value[:]
  p=t.pos();x,y,z=t.split(p);geo=t.add('NewGeometry');id=geo.outputs['Random Per Island']
  scatter=t.noise(p,.954,4.29,.626,.491);fine=t.noise(p,77,3.826,.649,.151)
  vert=t.noise(t.vec('MULTIPLY',p,(3.62,3.46,.737)),1.517,5.283,.722,.382)
  high=t.op('ADD',z,t.op('ADD',t.op('MULTIPLY',scatter,.253),t.op('MULTIPLY',fine,.048)))
  wet=t.remap(high,-.071,.178,.939,0.,True)
  kind='红砂岩' in name
  light=t.mix(t.remap(vert,.287,.74),'53402e' if kind else '544d42','906e54' if kind else 'a89c83')
  stone=t.mix(1,light,t.remap(id,.08,.924,.684,1.11),'MULTIPLY')
  base=t.mix(.74 if kind else .417,d,stone)
  base=t.mix(1.,base,t.remap(vert,.241,.809,.591,1.22),'MULTIPLY')
  bloom=t.mix(t.remap(fine,.36,.662),'2f3225','444c2c')
  base=t.mix(wet,base,bloom)
  dust=t.op('MULTIPLY',t.remap(vert,.387,.669,.0,.291),t.remap(z,.22,.791,1.,0.))
  t.set('Base Color',t.mix(dust,base,'3b322a'));t.set('Roughness',t.remap(wet,.219,.845,.723,.364))
  t.set('Specular IOR Level',.239)
  if kind:nm.diffuse_color=col('805844')
 # The raised eaves are supported by bracket arms. An open, load-bearing
 # apron with splayed braces and pierced spandrels leaves enough headroom.
 group('53｜水榭 · 挂落与榫肩')
 m=Mesh();adr=Mesh();rim=M['漆木 · 烟褐'];cell=M['彩作 · 青灰'];ink=M['青枋'];walnut=M['老漆木']
 old=M['雨痕老木'];clay=M['望板 · 赭'];edge=M['彩作 · 白粉'];green=M['旋彩']
 spans=0
 def bay(x,y,angle,width,face):
  nonlocal spans
  spans+=1
  ux=V((cos(angle),sin(angle),0));uy=V((-sin(angle),cos(angle),0));c=V((x,y,0))
  def P(a,b,z):return c+ux*a+uy*(b*face)+V((0,0,z))
  def box(a,b,z,w,d,h,mat):m.box(*P(a,b,z),w,d,h,mat,angle)
  start=width*.5
  for z,w,h,dy,mat in [(3.872,.235,.132,.0,green),(3.788,.218,.055,0,clay),(3.384,.116,.076,0,rim),(3.345,.114,.022,.0,clay),(3.343,.035,.016,-.046,old)]:
   box(0,dy,z,width-.191,w,h,mat)
  n=round((width-.41)/.231);pitch=(width-.41)/n
  for i in range(n):
   a=(i+.5-n*.5)*pitch
   points=[P(a+pitch*.5*cos(t),0.,3.593+.174*sin(t)) for t in [0.,pi*.5,pi,pi*1.5]]
   for k in range(4):m.beam(points[k],points[(k+1)%4],.026,.032,walnut)
   if i%2==0:
    box(a,0,3.592,.023,.049,.328,clay)
    box(a,.017,3.592,.082,.027,.083,ink)
    adr.rod(P(a,.031,3.594),P(a,.049,3.594),.024,cell,8)
   else:
    box(a,0.,3.593,pitch*.932,.035,.026,old)
  for s in (-1,1):
   a=(start-.199)*s
   box(a,0,3.587,.065,.113,.394,walnut)
   foot=(start-.117)*s
   box(foot,0.,3.186,.188,.198,.279,rim)
   box((start-.283)*s,0.,3.277,.41,.172,.109,clay)
   # Shoulder, short ogee, tenon and openwork whorl. Each is carved at a distance from the post.
   for i in range(30):
    t=i/29.
    d=start-.168-.573*t
    z=3.005+.348*(1.-(1.-t)**3.01)
    p=P(s*d,0,z)
    if i:
     m.beam(last,p,.089,.071,green)
     for b1 in (-.036,.036):adr.rod(last+uy*b1,p+uy*b1,.008,cell,5)
    last=p
   for i in range(2):
    a0=start-.291-.147*i;h=3.196+.081*i;r=.085-.046*i
    pts=[P(s*(a0+r*f*cos(u)),0, h+r*f*sin(u)) for u,f in zip(np.linspace(0,6.56,38),np.linspace(.15,1.,38))]
    adr.tube(pts,.015,rim,6)
 for y,sign in [(270.5,-1),(279.5,1)]:
  for x in (151.,155.,159.):bay(x,y,0.,4.,sign)
 for x,sign in [(149,1),(161,-1)]:
  for y in (272.75,277.25):bay(x,y,pi/2,4.5,sign)
 m.finish('榭梁 · 透雕菱格与撑拱',uv=True,bev=.0017)
 adr.finish('榭梁 · 钉榫与镂卷',uv=True)
 # Transverse members, visible pegs and a small carved apron below the tea stand.
 ob=D.objects['水榭 · 置茶小案']
 q=Mesh();h=max(v.co.z for v in ob.data.vertices)
 for j in (-1,1):
  y=.147*j
  q.box(0,y,h-.123,.697,.019,.023,clay)
  q.box(0,y,h-.224,.701,.018,.019,rim)
  for side in (-1,1):
   for i in range(3):
    pos=side*(i+.5)*.1136;u=.0476
    pts=[(pos+u*cos(t),y,h-.174+.044*sin(t)) for t in np.linspace(0,tau,5)]
    for p,v in zip(pts,pts[1:]):q.beam(p,v,.009,.011,walnut)
    if i!=1:q.ball((pos,y,h-.174),(.018,.009,.018),old,10)
   for dx in (0,.04):q.rod((side*(.367-dx),j*.172,h-.084),(side*(.367-dx),j*.181,h-.084),.005,rim,7)
 q.finish('置茶案 · 榫肩透格',tuple(ob.location),tuple(ob.rotation_euler),parent=ob.parent,uv=True,bev=.00086)
 report=dict(treatments=[list(i) for i in mapping],pavilionSlots=matched,aprons=spans)
 if 'skip' not in args:(root/'records/rooflight.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 note('KILN',len(mapping),matched,spans,h)
rooflight()
