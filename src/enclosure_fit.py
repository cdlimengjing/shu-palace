"""Reconcile later transverse walls with the legacy batched promenade.
The small service entrances and uncarved balustrades are interpretive.
Physical navigation is checked on the finished geometry, not on the plotting coordinates.
"""
from mathutils.bvhtree import BVHTree
def reconcile():
 R.seed(12857142)
 site=[58,132,200,279,344]
 o=D.objects['甬道 · 宫苑铺装']
 me=o.data
 assert me.users==1 and o.matrix_world==Matrix.Identity(4) and not me.shape_keys
 bm=bmesh.new();bm.from_mesh(me)
 for v in bm.verts:v.tag=False
 toss=[];counts={y:0 for y in site}
 for u in bm.verts:
  if u.tag:continue
  v=[u];u.tag=True
  for j in v:
   for e in j.link_edges:
    q=e.other_vert(j)
    if not q.tag:q.tag=True;v.append(q)
  if len(v)!=8:continue
  coords=np.array([s.co[:] for s in v])
  x,y,z=(coords.min(axis=0)+coords.max(axis=0))*.5
  w,d,h=np.ptp(coords,axis=0)
  yy=round(y)
  if yy not in site or abs(y-yy)>.01:continue
  if (abs(abs(x)-19)<.01 and abs(w-9)<.01 and abs(z-2.34)<.01 and abs(d-2)<.01) or (
   abs(abs(x)-10)<.01 and abs(w-12)<.01 and .36<d<2.25 and .29<z<5.17):
   counts[yy]+=1;toss.extend(v)
 assert list(counts.values())==[14]*5,counts
 n=len(me.polygons)
 bmesh.ops.delete(bm,geom=toss,context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
 assert n-len(me.polygons)==420
 note('RETIRED',counts,n,len(me.polygons))
 group('46c｜后寝 · 檐廊格扇')
 mat=D.materials
 light,body,base,shade,um,clay,verm,wet,brick,cap,edge=(mat[n] for n in (
 '青白石 · 凿','阶石','花基 · 砂石 1','花基 · 砂石 3','雨痕老木','宫墙','营柱 · 旧绛','漆木 · 烟褐','砖砌','瓦垄 · 深碧','脊瓦 · 翠褐'))
 decor=Mesh()
 # The thin doorway is returned to the thick partition with a capped masonry pier.
 # Leaves are folded against the inner face, clear of the entire 2 m walkway.
 for y in site:
  for s in (-1,1):
   cx=23.13*s
   for z,w,d,h,m in [(.368,1.37,2.103,.827,body),(.823,1.33,2.065,.163,shade),
     (2.597,1.188,1.86,3.441,clay),(4.262,1.431,2.21,.171,verm),
     (4.452,1.671,2.416,.259,cap),(4.681,1.578,1.847,.235,cap),
     (4.862,1.352,1.292,.159,edge),(4.998,1.398,.553,.151,cap)]:
    decor.box(cx,y,z,w,d,h,m)
   # Each tiled cap has its own edge and ridge. Blend into the tall opening at the axis.
   for x0,x1 in [(4.333,10.762),(14.792,22.67)]:
    span=x1-x0;units=round(span/.275)
    for j in range(units):
     x=s*(x0+span*(j+.5)/units)
     for a in (-1,1):
      decor.rod((x,y+a*.638,4.148+U(-.009,.008)),(x,y+.113*a,4.507),U(.041,.056),pick([edge,cap,cap]),6)
   for t in (-1,1):
    x=12.69*s+t*1.457
    decor.box(x,y,.143,.392,.979,.412,shade)
    decor.box(x,y,.394,.331,.914,.096,body)
    # One small pair partly opened northwards. Never obstruct service passage.
    angle=pi*.5+t*U(.059,.124)
    p=(x+.688*cos(angle),y+.337+.688*sin(angle),1.739)
    decor.box(*p,1.383,.121,3.317,verm,angle)
    for h in [.311,1.31,2.605,3.269]:
     decor.box(p[0]+t*.071,p[1],h,1.363,.078,.121,wet,angle)
    decor.rod((x,y-.733,3.799),(x,y-.361,3.072),.087,um,8)
    decor.box(x,y-.686,3.706,.323,.538,.184,wet)
   for k in range(15):
    x=12.69*s-1.975+3.95*k/14
    for t in (-1,1):
     decor.rod((x,y+1.222*t,4.018),(x,y,4.693),.069,pick([cap,cap,edge]),7)
   # Two contrasting stone-faced stepping slabs run into the door jambs.
   for dy in [-1.191,1.192]:
    decor.box(12.69*s,y+dy,-.017,2.628,.428,.088,shade)
 # Tight joints on the platform are left in stone. Vary erosion over repeated posts by millimetres.
 o=decor.finish('寝院 · 门扇压顶与转角墩',uv=True)
 def weather(o,amount=.004):
  p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel())
  x,y,z=p.T.copy()
  p[:,0]+=amount*(np.sin(y*1.183+x*.279+z*5.2)+.427*np.cos(z*21+x*5.43))
  p[:,1]+=amount*(np.sin(y*3.31+z*2.43+x*.79)+.317*np.sin(x*6.25+z*9.65))
  p[:,2]+=amount*(np.sin(x*3.58+y*3.97+z)+.213*np.sin(y*6.24-x*12.73+z*3.87))
  o.data.vertices.foreach_set('co',p.ravel());o.data.update()
 weather(o,.0047)
 # Aperture survey. The legacy infill, new leaf pair, jambs and gate proper are all tested.
 bvh=[]
 for item in [D.objects['甬道 · 宫苑铺装'],D.objects['萧墙 · 宫墙与御河驳岸'],o]+[p for p in S.objects if p.name.startswith('寝院 · 随墙小门')]:
  assert item.matrix_world==Matrix.Identity(4)
  bvh.append((item.name,BVHTree.FromPolygons([v.co for v in item.data.vertices],[p.vertices[:] for p in item.data.polygons])))
 passes=0
 for y in site:
  for x in [-12.69,0,12.69]:
   r=1.04 if x else 3.099
   for u in np.linspace(x-r,x+r,11):
    for z in [.178,.449,1.027,1.66,2.03,2.541,3.025]:
     for key,tree in bvh:
      p=tree.ray_cast(V((u,y-2.065,z)),V((0.,1.,0.)),4.13)[0]
      if p is not None:raise AssertionError([key,y,u,z,p])
     passes+=1
 note('PASSAGES',passes)
 # A narrow outside kerb and two levels of stocky handrails follow each terrace.
 # Thick posts flank open stair ends. Neither pillars nor rails occupy the central doorway.
 # The undersill drainage gaps are modelled between individual panels.
 sets=[];summaries=[];occupants=[]
 for house,cy,w,d,n in [('圜殿',89,49,24,9),('存心殿',164,53,25,9),('寝殿',240,45,19,9),('后寝',313,36,16,7)]:
  ob=D.objects[house]
  assert abs(ob.location.y-cy)<.01 and abs(ob.rotation_euler.z)<.01
  tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
  def surface(x,y):
   p=tree.ray_cast(V((x,y,2.113)),V((0,0,-1)),.371)[0]
   if p is None:raise ValueError((house,'stone ledge',x,y))
   return p.z
  W=w+5;D0=d+5
  M=Mesh();stones=[body,light,light,light,base];old=[]
  f0=0
  def post(p):
   if any((q-p).length<.147 for q in old):return
   old.append(p)
   x,y,z=p;z-=.027;shift=U(-.019,.019);k=U(.959,1.031)
   col=pick(stones)
   for h,a,b,mm in [(.077,.333,.184,body),(.193,.283,.082,col),(.641,.241,.877,col),(.995,.281,.085,light),(1.066,.255,.075,body),(1.158,.237,.134,col)]:
    M.box(x,y,z+k*h,a,a,k*b,mm,shift)
   M.lathe((x,y,z+k*1.188),[(.144,.001),(.156,.037),(.149,.091),(.123,.112),(.096,.151),(.083,.175),(.053,.204)],col,8,sm=False)
  def rail(a,b1,step=False):
   a=V(a);b1=V(b1);dist=(a-b1).length
   K=ceil(dist/(2.51 if step else 2.156));d0=(b1-a).normalized()
   points=[]
   for i in range(K+1):
    p=a.lerp(b1,i/K+U(-.064,.064)/K if 0<i<K else i/K)
    if not step:p.z=surface(p.x,p.y)-.01
    points.append(p);post(p)
   for p,q in zip(points,points[1:]):
    def beam(z,w,h,c,g=.0):
     off=V((0,0,z))
     M.beam(p+off+d0*g,q+off-d0*g,w,h,c)
    beam(.092,.259,.21,body)
    beam(.237,.209,.081,pick(stones))
    beam(.499,.154,.394,pick(stones),.082)
    beam(.704,.186,.084,base)
    beam(.897,.183,.143,light,.088)
    if step:beam(-.166,.31,.343,body)
    else:
     for t in [.242,.5,.758]:
      x,y,z=p.lerp(q,t)
      M.lathe((x,y,z),[(.063,.692),(.07,.735),(.049,.796),(.069,.841)],body,8,sm=False)
    for j in (-1,1):
     delta=V((d0.y,-d0.x,0)).normalized()*j*.081
     for z in (.386,.603):
      m0=delta+V((0,0,z))
      M.beam(p+m0+d0*.233,q+m0-d0*.233,.032,.032,body)
  span=W*.5-.164;band=D0*.5-.182
  for side in [-1,1]:
   rail((span*side,-band,2),(span*side,band,2))
   last=-span
   for u,width in [(-.34*W,4.5),(0,8),(.34*W,4.5)]:
    l=u-width*.5-.047;r=u+width*.5+.047
    rail((last,side*band,2),(l,side*band,2))
    for x in [l,r]:
     # Stair tread 13 is flush with the platform. Bottom post is carried by
     # the projecting wing of the footing, rather than hanging over the last riser.
     yt=side*(D0*.5+4.33)
     rail((x,side*band,1.99),(x,yt,.139),True)
     M.box(x,yt,.059,.41,.424,.24,body)
    last=r
   rail((last,side*band,2),(span,side*band,2))
   # Square dressings at the base of the first storey reflect the same lift heights as the legacy platform.
   for hh,t,hei,mm in [(.296,.167,.094,base),(.454,.154,.12,body),(1.488,.187,.091,shade),(1.612,.288,.182,light)]:
    M.box(0,side*(D0*.5+.014),hh,W+.035,t,hei,mm)
    M.box(side*(W*.5+.014),0,hh,t,D0+.052,hei,mm)
   # Keep the covered passage between the colonnade and kerb open.
  pad=M.finish(house+' · 阶首望柱与石槛',(0,cy,0),uv=True);weather(pad,.0043)
  summaries.append(dict(hall=house,posts=len(old),staircases=6))
  sets.append(pad.name)
  for j,(x0,x1,role,dye) in enumerate([
    (-.117*w,-.117*w,'候值',19),(.118*w,.118*w,'候值',19),(-.351*w,-.26*w,'递送',7),(.403*w,.319*w,'随侍',12)]):
   facing=pi/2 if x1>x0 else -pi/2 if x0>x1 else -1.621*x0/w
   y=-d/2-1.446+j*.102
   level=[surface(x0+(x1-x0)*k*.25,y) for k in range(5)]
   assert max(level)-min(level)<.09
   occupants.append((j,cy,x0,x1,y+cy,role,dye,facing,float(min(level))))
 group('46b｜重殿 · 进退与听候')
 report=[]
 items=[me for me in D.meshes if me.name.startswith('行路 · 衣') and len(me.polygons)==260]
 feet=[me for me in D.meshes if me.name.startswith('行路 · 足')]
 for j,cy,x0,x1,y,role,dye,angle,z in occupants:
  me=pick(items).copy();me.name='南廊 · '+role;me.materials[0]=mat['布匹 · %02d'%dye]
  sc=U(.926,1.027);phase=U(0,tau)
  ob=instance(me,(x0,y,z),angle,sc,name='后殿廊下 · '+role)
  legs=[instance(pick(feet),(0,0,0),angle,sc,name='后殿廊下 · 靴履') for s in (-1,1)]
  table=[]
  for f in range(1244,1448,2):
   t=(f-1249)/191;u=t+.062*t*(1-t)*(t-.5)
   travel=abs(x0-x1)*24/191;osc=sin(t*40.63+phase)
   x=x0+(x1-x0)*u;dy=.021*cos(t*41.3+phase)
   v=sin(t*6.3+phase)
   put(ob,f,(x,y+dy,z+.014+travel*(osc*osc-.5)*.034),(.013+.014*v,.01*osc,angle+.137*v+.013*osc))
   for sign,leg in zip([-1,1],legs):
    put(leg,f,(x+sign*.089*cos(angle),y+dy+sign*.089*sin(angle),z+sc*.855),(.391*sign*travel*osc,0,angle))
   if f%6==0:table.append([f,round(x,4),round(y+dy,4),round(z,4)])
  report.append(dict(name=ob.name,action=role,points=table,first=1244,last=1446,dye=dye))
 doc=dict(oldBlocksRemoved=len(toss)//8,axisGates=5,sideGates=10,clearRays=passes,halls=summaries,performers=report)
 (root/'records/enclosure.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding='utf8')
 note('REAR POSTS',summaries,'halls',len(report))
reconcile()
