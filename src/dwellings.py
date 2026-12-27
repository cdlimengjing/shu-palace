"""Cadastral limits come from the parent file. Local infill is interpretive.
Garden plantings do not grow on roofs or in the middle of the axial way. The
walled rear courts have working people and side planting; the gallery stays open."""
def court_life():
 R.seed(172938)
 group('37｜坊巷树阴与院中人')
 from mathutils.bvhtree import BVHTree
 from mathutils.kdtree import KDTree
 C.view_layer.update()
 timber=mat('雨痕老木');plates=mat('杉木横板');wood=mat('楠木');lac=mat('漆木 · 烟褐')
 stone=mat('阶石');soil=mat('缝中潮土');fence=mat('青篾');reed=mat('篾条')
 trim=mat('砖砌');vase=mat('青瓷');china=mat('青白 · 窑火')
 greens=[mat('叶脉 · '+str(i)) for i in (1,3,4,5,6,11)]
 slate=[mat('筒瓦'+str(i)) for i in range(5)]
 # Survey for free-growing margins. Exclude eaves, passages through buildings and columns.
 block=[]
 for o in S.objects:
  if o.type!='MESH' or not o.users_collection:continue
  name=o.name
  if not (name.startswith(('过街檐下','沿河木铺','里巷 · 署后','礼仪庭与内外','萧墙','配殿','东府 · ','西府 · ','宮垣','池心榭','曲渠 · 砖','回池 · 水道','城南 · 雨棚','后苑院舍','寝殿','后寝','存心殿','圜殿','承运殿 · 十一间','前庭东西庑','宗庙','西南署舍'))) or any(k in name for k in ('滴水','木柱','吻脊','瓦垄','飞檐')):continue
  m=o.data
  if not len(m.polygons):continue
  a=o.matrix_world.copy();inv=a.inverted()
  box=np.asarray([(a@V(c))[:] for c in o.bound_box])
  if box[:,1].max()<-429 or box[:,1].min()>508 or box[:,0].min()>306 or box[:,0].max()<-306:continue
  bvh=BVHTree.FromPolygons([v.co for v in m.vertices],[f.vertices[:] for f in m.polygons])
  block.append((box.min(0),box.max(0),inv,bvh))
 def open0(x,y,s=1.32):
  if 119.<x<191 and 249<y<301:return False
  if abs(x)>81 and 110<y<352 and abs(x)<213:return False
  if abs(x)<12 and y> -178:return False
  for low,high,inv,tree in block:
   if x+s<low[0] or x-s>high[0] or y+s<low[1] or y-s>high[1]:continue
   for u,v in ((x,y),(x+s,y),(x-s,y),(x,y+s),(x,y-s)):
    point=inv@V((u,v,36));d=inv.to_3x3()@V((0,0,-35.47))
    if tree.ray_cast(point,d.normalized(),d.length)[0] is not None:return False
  return True
 existing=json.loads((root/'records/planting.json').read_bytes())
 loc=KDTree(len(existing))
 for i,k in enumerate(existing):loc.insert((k[1],k[2],0),i)
 loc.balance()
 trees=[a for a in D.meshes if a.users and a.name.startswith(('庭中樟','落木黄')) and 300<len(a.polygons)<45000]
 trees.sort(key=lambda me:me.name)
 cyp=sorted([a for a in D.meshes if a.users and a.name.startswith('侧柏 · ')],key=lambda me:me.name)
 bushes=sorted([a for a in D.meshes if a.users and a.name.startswith(('木芙蓉','shrub_02','scan.shrub_02','修竹')) and len(a.polygons)<38451],key=lambda me:me.name)
 M=Mesh();new=[];bed=[];paths=[]
 # Plan the staff paths before planting. All trajectories are generated at eye or body height and measured in metres.
 def lane(x,y,xx,yy):
  count=ceil(hypot(xx-x,yy-y))
  return all(open0(x+(xx-x)*u/count,y+(yy-y)*u/count,.37) for u in range(count+1))
 def walk(x,y,angle,pace,length=193):
  a=radians(angle)
  dx=sin(a)*length/24*pace;dy=-cos(a)*length/24*pace
  # The central paved paths are clear by construction.
  if abs(x)>10 and not lane(x,y,x+dx,y+dy):return False
  for x0,y0,dx0,dy0,*_ in paths:
   du=dx0-dx;dv=dy0-dy;u=x0-x;v=y0-y
   f=min(1,max(0,-(du*u+dv*v)/max(.000001,du*du+dv*dv)))
   if hypot(u+f*du,v+f*dv)<1.281:return False
  for j in np.linspace(0,1,8):
   if loc.find((x+j*dx,y+j*dy,0))[2]<.792:return False
  paths.append([x,y,dx,dy,pace,a]);return True
 for y,d in [(62,1),(117,-1),(147,-1),(192,1),(219,1),(267,-1),(293,-1),(331,1)]:
  if y in (62,147,219,293):continue
  s=pick([-1,1])
  for j in range(2 if d>0 else 3):
   walk(s*U(4.52,6.42),y-1.887*j*d,(180 if d==1 else 0)+U(-8,7),U(.761,.936))
 for side in (-1,1):
  for y in [64,73,91,112,144,158,178,195,222,246,257,290,316,335]:
   x=side*U(31.8,49.6);a=pick([180,0,90,-90])+U(-3,3)
   if walk(x,y,a,U(.66,1.12)):
    walk(x+side*U(-.37,.42),y+1.36,a,U(.671,1.01))
  for y in (204,275,125,47):
   for j in range(3):walk(side*(16.69+1.46*j),y+U(-.4,.54),side*90+U(-3,2),.852)
  for j in range(32):
   x=side*U(87,233);y=U(-169,113);a=pick([.0,90,180,270])
   walk(x,y,a,U(.68,.974))
 def put_tree(x,y,h,kind='court',is_bed=True):
  if not open0(x,y,min(2.01,1.195*h)):return False
  if loc.find((x,y,0))[2]<1.839*h:return False
  if any(hypot(x-a,y-b)<max(1.549,1.777*(h+k)/2.) for a,b,k,*_ in new if abs(x-a)<6 and abs(y-b)<6):return False
  if any(hypot(x-a-u*dx,y-b-u*dy)<2.78 for a,b,dx,dy,*_ in paths if abs(x-a)<14 and abs(y-b)<14 for u in (0,.25,.5,.75,1.)):return False
  me=pick(cyp if kind=='court' and cyp and U(0,1)<.263 else trees)
  scale=(h*U(.87,1.321),h*U(.932,1.219),h*U(.949,1.167))
  o=instance(me,(x,y,.016),U(0,tau),scale,name='庭阴 · '+kind)
  new.append([x,y,h,me.name,o.name])
  r=U(.822,1.633)*min(1.07,h)
  M.lathe((x,y,-.059),[(r*1.18,.002),(r*1.107,.085),(r*.838,.107),(r*.391,.174),(.118,.217)],soil,13)
  if is_bed:
   for i in range(11):
    t=tau*i/11
    M.box(x+r*cos(t),y+r*sin(t),.102,.147,r*.557,.256,stone if kind=='court' else trim,t+U(-.05,.041))
  for i in range(R.randint(14,32)):
   a=U(.0,tau);d=U(.126,r)
   M.ball((x+d*cos(a),y+d*sin(a),.117),(.177,.22,U(.116,.333)),pick(greens),5,3)
  return True
 # Shops at wider junctions often kept shady eaves and work areas. Leave service lanes intact.
 for side in (-1,1):
  for x,y,h in [(23.4,-264.5,.82),(29.7,-285.9,.785),(22.8,-296,1.08),(22.6,-310.82,.772),(26.1,-317.65,.912),(24.72,-331,.836),(22.78,-338,1.037),(29.61,-353.3,.859),(23.48,-366,1.246),(35.5,-268.4,1.141),(47.74,-269.4,.937),(34.46,-284.38,.982),(42.5,-314.94,.846)]:
   for i in range(6):
    xx=side*(x+U(-1.275,2.731));yy=y+U(-1.968,1.331)
    if min(abs(yy-v) for v in [-290.38,-324.52,-358.66,-392.8])<3.742:continue
    if put_tree(xx,yy,h*U(.871,1.207),'market',False):break
  # Paired foundation plantings become less regular towards the private apartments.
  for y in (68,94,113,147,168,189,218,245,261,295,316,335):
   for j in range(R.randint(2,4)):
    put_tree(side*U(33.241,47.95),y+U(-4.56,4.71),U(.714,1.621),'court')
  for y in (111,191,266,331):
   for x in (15.133,23.89):put_tree(x*side,y+U(-.8,.893),U(.653,.962),'court')
  for j in range(72):
   u=U(94,236);v=U(-172,112)
   put_tree(u*side,v,U(.631,1.768),'side',False)
  for j in range(61):
   if j%2:u=U(250.031,256.4);v=U(-186,399)
   else:u=U(45,237);v=U(-198,-186)
   if abs(v+58)<10.9:continue
   put_tree(u*side,v,U(.697,1.438),'wall',False)
  for i in range(75):
   x=U(42,236);y=U(-412,-267)
   if min(abs(y-v) for v in [-290.38,-324.52,-358.66,-392.8])<4.5:continue
   put_tree(x*side,y,U(.829,1.633),'market',False)
 M.finish('坊园 · 花池与地被',uv=True)
 # Distant carriers in plain, muted garments. Planar travel is linear, except for the transferred body weight.
 people=[o for o in S.objects if o.name.startswith('行路 · 衣') and o.type=='MESH' and max(max(abs(v[0]),abs(v[1])) for v in o.bound_box)<.421]
 legs=[o for o in S.objects if o.name.startswith('行路 · 足') and o.type=='MESH']
 for x,y,dx,dy,speed,a in paths:
  sc=U(.94,1.06);phase=U(0,tau)
  body=instance(pick(people),(x,y,.012),a,sc,name='内廷 · 远行')
  leg=pick(legs);lower=[instance(leg,(x,y,.858),a,sc,name='内廷 · 步履') for j in [0,1]]
  for f in range(1246,1447,3):
   t=(f-1249)/24;u=t*24/193
   angle=phase+(5.3+.717*speed)*t;v=sin(angle)
   cx=x+dx*u+.021*cos(a)*v;cy=y+dy*u+.021*sin(a)*v
   put(body,f,(cx,cy,.032-.0145*cos(2*angle)),(.046+.012*sin(2*angle),.02*cos(angle),a+.074*sin(angle-.331)))
   for side,z in zip((-1,1),lower):
    put(z,f,(cx+side*.089*cos(a),cy+side*.089*sin(a),.851*sc+.023),(.263*speed*v*side,0,a))
 # At the back of the street add lean-tos, gable knee braces, handcarts and sheds.
 M=Mesh()
 def shade(x,y,s,w,d,h):
  # Roof ridge to gutter. Narrow slats underneath are supported by real posts.
  def point(u,v):return V((x+s*d*(u-.5),y+v*w*.5,h+u*.46+.061*cos(v*pi)-.075*sin(pi*u)))
  colour=pick(slate)
  M.grid([[point(u,v) for v in np.linspace(-1,1,11)] for u in np.linspace(.0,1,5)],colour,True)
  for u in [0,1]:
   M.beam(point(u,-1),point(u,1),.121,.178,lac)
   for v in [-.866,.866]:
    p=point(u,v);M.rod((p.x,p.y,-.017),p,.11,timber,8,.093)
    M.rod((p.x,p.y,-.003),(p.x,p.y,.41),.171,trim,8)
    M.beam(p-V((0,0,.666)),point(u,v*.681),.081,.1,timber)
  for i in range(round(w/.182)):
   v=-1+(i+.53)*.364/w
   M.tube([point(u,v) for u in (0,.25,.5,.75,1)],.047,pick(slate),5)
  M.box(x,y,.261,.322,.913,.523,trim)
  for i in range(7):
   u=x+U(-.412,.287);v=y+U(-w*.38,w*.38);r=U(.164,.29)
   M.lathe((u,v,.012),[(.58*r,0),(.89*r,.129),(r,.347),(.802*r,.51),(.561*r,.559),(.531*r,.646),(.447*r,.634),(.464*r,.414)],pick([vase,mat('乌褐 · 罐'),china,trim]),13)
 for side in (-1,1):
  for i in [0,2,3,5,6,8,9,11]:
   y=-279-11.38*i
   if (i+int(side))%3:shade(side*U(29.64,31.34),y-5.71,side,U(2.912,3.46),U(3.712,4.981),U(2.221,3.257))
  for x,y in [(38.65,-264.5),(23.65,-265.47),(44.98,-285.71),(33.63,-295.87),(31.86,-316.91)]:
   if open0(x*side,y,1.42):shade(x*side,y,side,U(2.7,3.32),U(3.12,3.74),U(2.03,2.73))
 # Aged projecting stalls with shutters and shade on the river side; no invented shop names.
 for i in range(6):
  x=-(27+i*11.26)
  if i in (1,4):continue
  M.box(x,-250.63,1.778,6.731,.133,.221,lac)
  for u in [-2.8,-.912,.963,2.8]:
   M.rod((x+u,-250.62,0),(x+u,-250.614,3.184),.102,timber,6)
  for j in range(7):
   M.box(x+U(.717,2.359),-250.29+U(-.03,.16),1.061,.214,.092,2.09,pick([plates,timber]),(.149,U(-.121,.109),.0))
 M.finish('坊园 · 附厦与杂货',uv=True)
 # Fill corner caps, moulded eaves, shutters and put a deep gable on the sun-lit fronts.
 M=Mesh()
 for s in [-1,1]:
  for x,y in [(19.,113),(17.,190),(17.,265),(16.,331)]:
   u=s*x;v=y-1.641
   if not open0(u,v,.992):continue
   M.lathe((u,v,.01),[(.418,.01),(.446,.073),(.423,.21),(.672,.768),(.713,.88),(.684,.946),(.603,.952),(.567,.775)],trim,16)
   for j in range(32):
    a=U(.0,tau);d=U(.0,.42)
    M.ball((u+d*cos(a),v+d*sin(a),1.03+U(.0,.237)),(.285,.24,U(.237,.661)),pick(greens),7,4)
 M.finish('后殿 · 栽植',uv=True)
 print('GROW',len(new),len(paths),len(block),flush=True)
 (root/'records/rear.json').write_text(json.dumps(dict(trees=new,walks=paths),ensure_ascii=False),encoding='utf8')
court_life()
