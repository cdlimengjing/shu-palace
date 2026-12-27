"""Small gravity-driven runnels. Recover the end of each fired and tilted
glazed tile in world coordinates, then key the meniscus to the actual ceramic.
The drops keep the original ballistic flight and the rain sound clock."""
from mathutils.bvhtree import BVHTree
def runoff():
 R.seed(261642)
 group('22｜莲纹滴水与细木')
 S.frame_set(812)
 mat=D.materials['檐泉 · 折光'];wet=Mesh();stain=Mesh()
 dark=D.materials['积釉'];dirt=D.materials['釉裂 · 积灰']
 droplet=next(o.data for o in S.objects if o.name=='檐' or o.name.startswith('檐.'))
 small=droplet.copy();small.name='汇水 · 细檐珠'
 for p in small.vertices:
  p.co.x*=.523;p.co.y*=.523;p.co.z*=.545
 small.update()
 upper=max(p.co.z for p in small.vertices)
 taps=[]
 for o in list(G.objects):
  if not o.name.startswith('缠枝勾头 · 窑口'):continue
  q=o.matrix_world
  near=[q@v.co for v in o.data.vertices if v.co.z<-.176 and v.co.x>.088 and v.co.y<-.105]
  if not near:continue
  end=min(near,key=lambda p:p.z)
  taps.append(end.copy())
  if not -21.85<end.x<-5.:continue
  # Thin flecks run along the inside lip. Only part of the bead line catches sky.
  for s in (-1,1):
   if R.random()<.15:continue
   w=U(.009,.8);k=U(.04,.133)
   a=V((.111,-.123,-.188));b=V((.111+s*.078,-.115,-.108))
   t=a.lerp(b,w)
   point=q@(t+V((0,-.00421,-.00188)))
   size=U(.00084,.00281)
   wet.ball(point,(size,size*.681,size*U(.91,1.54)),mat,9,4)
   if R.random()<.33:
    stain.tube([q@(a.lerp(b,min(.973,w+k*i/6))+V((.00017*sin(i*4),-.005,-.00042))) for i in range(7)],U(.000493,.00113),pick([dark,dirt]),4,False)
 assert len(taps)>59,len(taps)
 wet.finish('瓦唇 · 细珠')
 if stain.f:stain.finish('滴水 · 茶褐微迹')
 count=0;dia=[];errors=[];toperr=[];routes=set()
 for o in list(S.objects):
  if not(o.name=='檐' or o.name.startswith('檐.')):continue
  action=o.animation_data
  cb=action.action.layers[0].strips[0].channelbag(action.action_slot)
  def curves(path):return sorted([c for c in cb.fcurves if c.data_path==path],key=lambda c:c.array_index)
  pos=curves('location');scale=curves('scale')
  if len(pos)!=3:continue
  initial=V(tuple(c.keyframe_points[0].co.y for c in pos))
  if initial.z<12:continue
  old=initial+o.delta_location
  tip=min(taps,key=lambda p:abs(p.x-old.x))
  errors.append(round((old-tip).length*1000,4))
  assert errors[-1]<45, (o.name,tip,old)
  routes.add(round(tip.x,4))
  origin=tip+V((U(-.00077,.00077),U(-.0008,.00039),.00102))
  o.data=small
  z=pos[2];a=scale[2];rho=scale[0].keyframe_points[4].co.y
  dia.append(round(18*.523*rho,3))
  base=z.keyframe_points[4].co.y
  o.delta_location=tuple(origin-initial)
  # The neck stays attached while mass accumulates. Free falling drops
  # re-round under surface tension. Motion blur accounts for the remaining streak.
  for i,p in enumerate(z.keyframe_points):
   if i<4:depth=upper*a.keyframe_points[i].co.y
   else:
    dt=(p.co.x-z.keyframe_points[4].co.x)/24
    a.keyframe_points[i].co.y=rho*(1.129 if i==4 else .792+.102*exp(-dt*3.56)*cos(dt*27))
    depth=upper*rho*1.129+base-p.co.y
   p.co.y=initial.z-depth
   if i<=4:toperr.append(abs(p.co.y+o.delta_location.z+upper*a.keyframe_points[i].co.y-origin.z))
  z.update();a.update();count+=1
 assert count>120 and max(toperr)<.00001 and max(dia)<11.3
 note('RUNOFF',count,len(routes),'initial error mm',round(max(errors),4),'now',round(max(toperr)*1e3,6),'diameter',min(dia),max(dia))
 if 'edition' in args and 'skip' not in args:
  (root/'records/runoff.json').write_text(json.dumps(dict(streams=len(routes),drops=count,diameter_mm=[min(dia),max(dia)],prior_max_mm=max(errors),after_max_mm=max(toperr)*1000),indent=1),encoding='utf8')
def leeward():
 # Shi leaves, bud scales, twigs, flecks of grit. Scatter against the stone
 # unevenness, through the sheltered arc behind each post and out of the walkway.
 R.seed(81999)
 model=D.objects['承运殿 · 前廊石'].data
 surface=BVHTree.FromPolygons([v.co for v in model.vertices],[f.vertices[:] for f in model.polygons if f.normal.z>.321])
 group('40｜门内与殿廊')
 leaf=[D.materials['庭屑 '+str(i)] for i in range(6)]
 M=Mesh()
 for k in range(276):
  pole=pick([-15.,-9.,-9.,-15.,-21.])
  a=U(-pi,pi);r=.569+min(.957,abs(R.gauss(.015,.364)))
  x=pole+r*cos(a)
  y=-15+r*sin(a)
  if y>-14.74 and abs(x-pole)<.74:continue
  if -14.697<y<-13.897:continue
  if k%6==0:x=U(-16.8,-6.7);y=U(-13.42,-12.82)
  p=surface.ray_cast((x,y,3.452),(0,0,-1),.107)[0]
  if p is None or p.z<3.355:continue
  p.z+=.0007
  a=U(-pi,pi);l=U(.011,.042)
  d=V((cos(a),sin(a),0))*l;w=V((-d.y,d.x,0))*U(.161,.427)
  if R.random()<.61:
   M.ball(p,(l*.183,.00231,.00147),pick(leaf),6,3,Matrix.Rotation(a,3,'Z'));continue
  c=pick(leaf);curl=U(.00063,.0097);fold=U(.0006,.00531)
  def f(t,u):return p+t*d+w*(.016+max(0.,1.-t*t)**.787)*u+V((0,0,curl*t*t+fold*u*u+.00021*cos(t*11.+u)))
  M.grid([[f(t,u) for u in [-1.,0.,1.]] for t in [-1.,-.74,-.43,-.12,.11,.46,.697,.901,1.]],c,True)
  M.tube([f(t,0) for t in [-1.31,-1.,-.65,0.,.67,.849]],[.000452,.000562,.000431,.000396,.00031,.000139],leaf[4],4)
 assert len(M.f)>600
 M.finish('石隙 · 背风处落英')
 note('LEEWARD',len(M.f))
runoff()
leeward()
