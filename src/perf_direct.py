"""Focal planes, practicals and acting across short contiguous cuts."""
def direct():
 def sm(a,b,f):
  u=min(1.,max(0.,(f-a)/(b-a)));return u*u*(3-2*u)
 def hill(q,w,f):return exp(-((f-q)/w)**2)
 def lamp(label,location,aim,power,size,rgb):
  src=D.lights.new(label,'AREA');src.energy=power;src.size=size;src.color=rgb
  ob=D.objects.new(label,src);S.collection.objects.link(ob)
  ob.location=location;ob.rotation_euler=(V(aim)-V(location)).to_track_quat('-Z','Y').to_euler()
  return ob
 def tune(name,energy,size=None):
  objl=D.objects.get(name)
  if not objl:return
  objl.data.energy=energy
  if size:objl.data.size=size
 def wrap(o,n):
  v=obj(n,parent=o.parent,col=o.users_collection[0]);o.parent=v
  return v
 def pivot(ob,f,p,angles,extra=(0.,0.,0.)):
  rot=Euler(angles)
  put(ob,f,tuple(p-rot.to_matrix()@p+V(extra)),rot)
 def keyshape(o,n,xyz,events,low=0):
  k=o.shape_key_add(name=n,from_mix=False);k.slider_min=low
  k.data.foreach_set('co',np.asarray(xyz,'f').ravel())
  for i,val in events:
   k.value=val;k.keyframe_insert(data_path='value',frame=i)
 def reset(lens,stop):
  cam.animation_data_clear();cam.data.animation_data_clear();cam.data.lens=lens
  cam.data.shift_x=cam.data.shift_y=0
  cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=stop;cam.data.dof.focus_object=None
  cam.data.dof.aperture_blades=9;cam.data.dof.aperture_rotation=.14
 def frame(j,where,target,plane,roll=0):
  q=(target-where).to_track_quat('-Z','Y')
  put(cam,j,tuple(where),(q@Quaternion((0,0,1),roll)).to_euler())
  cam.data.dof.focus_distance=max(.15,plane)
  cam.data.dof.keyframe_insert(data_path='focus_distance',frame=j)
 def expression(o,age):
  me=o.data;pos=np.empty(len(me.vertices)*3,'f');me.shape_keys.key_blocks[0].data.foreach_get('co',pos);p=pos.reshape(-1,3)
  mask=np.zeros(len(p),int)
  for face in me.polygons:
   m=me.materials[face.material_index].name
   if '面色' in m or '唇色' in m:mask[list(face.vertices)]=1
   elif '虹膜' in m:mask[list(face.vertices)]=2
  x,y,z=p.T
  def patch(u,v,sx,sz):
   return np.exp(-((np.abs(x)-u)/sx)**2-((z-v)/sz)**2)*(mask==1)*np.clip((-y-.047)/.026,0,1)
  lip=patch(.020,-.076,.012,.008)
  cheek=patch(.043,-.032,.024,.021)
  eyes=patch(.033,-.006,.018,.006)
  jaw=patch(.010,-.095,.032,.019)
  q=p.copy()
  q[:,0]+=np.sign(x)*(.00164*lip+.00052*cheek)
  q[:,1]-=.00103*cheek+.00048*lip
  q[:,2]+=.00257*lip*(1.+.242*np.sign(x))+.00158*cheek+.00094*eyes+.00148*jaw
  keyshape(o,'颊角 · 舒开',q,[(46,.11),(62,.03),(73,.18),(83,.78),(90,.62),(100,.94),(115,.47)] if age else [(762,.56),(781,.42),(791,.22),(803,.6),(810,.64),(824,.35),(846,.4),(870,.34)])
  if not age:return
  # The seller checks the edge of the paper, then meets the buyer's eyes.
  q=p.copy();q[mask==2,2]-=.00223;q[mask==2,1]+=.00014
  q[:,2]-=patch(.029,.002,.023,.004)*.00121
  keyshape(o,'视线 · 梨包',q,[(15,.02),(27,.71),(49,.81),(64,.91),(67,.89),(70,-.31),(73,-.19),(78,-.06),(87,.03),(94,-.13),(102,.05),(112,.10)],-.5)
  q=p.copy()
  q[:,2]-=.00227*jaw+.0011*patch(.01,-.082,.015,.0038)
  keyshape(o,'唇颌 · 呼息',q,[(33,.27),(51,.51),(66,.14),(74,.13),(80,.65),(85,.22),(95,.16),(104,.41),(113,.14)])
 if key=='column':
  S.render.motion_blur_shutter=.41
  tune('云隙东光',3.31);D.objects['云隙东光'].data.angle=.133
  tune('西窗冷反光',16.6,2.1);tune('转角天光',121.,1.24)
  lamp('檐隙 · 映眼',(-11.56,-15.91,5.51),(-13.95,-14.21,4.87),41.,1.23,(.82,.92,1.))
  head=D.objects['面 · 捧卷过廊'];expression(head,False)
  # A dolly keeps near head height and falls away at the end; never zoom and pan together.
  reset(43.2,3.8)
  for j in range(766,868):
   S.frame_set(j);t=(j-769)/95
   ease=sm(794,862,j);idle=sm(765,788,j)
   loc=V((-13.77+4.12*t+.415*ease,-17.46+.76*idle-.205*ease,4.99-.14*idle-.29*ease))
   point=V((-14.855+3.26*t+.188*idle-.208*ease,-14.207+.038*t,4.611+.021*idle-.387*ease))
   target=head.matrix_world.translation+V((.057,-.031,0.))
   focal=(target-loc).dot((point-loc).normalized())
   frame(j,loc,point,focal,-.0017*sin(4*t))
   cam.data.lens=43.2-7.78*sm(790,857,j);cam.data.keyframe_insert(data_path='lens',frame=j)
 if key=='fruit':
  S.render.motion_blur_shutter=.417
  head=D.objects['面 · 果摊主人'];pkg=D.objects['梨三枚 · 包纸']
  expression(head,True)
  lid=head.data.shape_keys.key_blocks.get('眨眼')
  if lid:
   for j,v in [(79,.0),(87,.0),(89,.11),(90,.77),(91,.99),(92,.47),(94,.02),(104,0.),(114,0.)]:
    lid.value=v;lid.keyframe_insert(data_path='value',frame=j)
  cue=wrap(head,'梨摊 · 抬头')
  if 'fullshop' in args:
   # Preserve the original sidelong move, which also shows the shopper.
   tune('沿河 · 街光入眼',3.65,.47)
   lamp('棚口 · 行人散光',(41.45,-247.58,2.34),(39.85,-248.44,1.471),11.7,1.65,(1.,.876,.69))
   lamp('门槛 · 补散射',(39.03,-249.46,2.63),(39.78,-248.35,1.44),16.7,1.48,(1.,.83,.617))
   return
  tune('沿河 · 街光入眼',4.55,.47)
  tune('雨光入棚.001',72.,2.96);tune('沿河 · 街光云下',19.1,2.71)
  lamp('雨棚东侧散光',(41.45,-247.58,2.34),(39.85,-248.44,1.471),37.,1.20,(1.,.876,.69))
  lamp('铺门反光',(39.03,-249.46,2.63),(39.78,-248.35,1.44),61.,1.19,(1.,.83,.617))
  # Local neck pivot and an answering nod, distinct from the shoulder's reach.
  for j in range(15,117):
   S.frame_set(j)
   u=sm(65,75,j)-sm(88,99,j)
   pivot(cue,j,head.location+V((0,0,-.071)),(-.022*u+.063*hill(93,4.4,j),.037*sin((j-71)*.12),.021*u-.035*hill(105,7.,j)))
  reset(48.15,4.05)
  for j in range(45,117):
   S.frame_set(j);u=(j-58)/55
   lift=sm(59,95,j);focus=sm(68,84,j)
   loc=V((39.128+.259*u,-246.559-.042*u,1.337+.093*lift))
   a=head.matrix_world.translation+V((-.016,.079,-.009));p=pkg.matrix_world.translation+V((-.02,.017,.087))
   point=V((39.857,-248.113-.175*lift,1.055+.348*lift-.016*u))
   d1=(p-loc).dot((point-loc).normalized());d2=(a-loc).dot((point-loc).normalized())
   frame(j,loc,point,(1.-focus)*d1+focus*d2+.012,.0011*sin(u*4.))
   if j in [58,72,90,110]:note('FRUIT CUE',j,'head',a[:],'hand',p[:],'dist',d1,d2)
direct()
