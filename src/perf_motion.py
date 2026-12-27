"""Additional live performance. Source gait WBDS31walkO02S, Fukuchi, Fukuchi & Duarte CC BY 4.0, doi:10.6084/m9.figshare.5722711.v6.
Only derived pelvis excursions are adapted. Actor root, feet, clothing, blocking and eye lines are authored in metres."""
def performance():
 import math
 from mathutils import Euler,Matrix
 def sm(a,b,f):
  u=min(1.,max(0.,(f-a)/(b-a)));return u*u*(3-2*u)
 def hill(q,w,f):return math.exp(-((f-q)/w)**2)
 def follow(o,t):
  result={}
  if not o.animation_data:return result
  ad=o.animation_data
  for l in ad.action.layers:
   for s in l.strips:
    for bag in s.channelbags:
     if bag.slot_handle==ad.action_slot_handle:
      for fc in bag.fcurves:
       if fc.data_path==t:result[fc.array_index]=fc
  return result
 def channel(o,prop='location'):
  maps=follow(o,prop);rest=tuple(getattr(o,prop))
  return lambda f:V([maps[n].evaluate(f) if n in maps else rest[n] for n in range(3)])
 def wrap(o,n):
  v=obj(n,parent=o.parent,col=o.users_collection[0]);o.parent=v
  return v
 def pivot(ob,f,p,angles,extra):
  rot=Euler(angles)
  put(ob,f,tuple(p-rot.to_matrix()@p+V(extra)),rot)
 def keyshape(o,n,xyz,events):
  k=o.shape_key_add(name=n,from_mix=False)
  k.data.foreach_set('co',np.asarray(xyz,'f').ravel())
  for i,val in events:
   k.value=val;k.keyframe_insert(data_path='value',frame=i)
 def face(h,cues,tilt,age):
  me=h.data
  p=np.empty(len(me.vertices)*3,'f');me.shape_keys.key_blocks[0].data.foreach_get('co',p);p=p.reshape(-1,3)
  x,y,z=p.T
  mark=np.zeros(len(x),int)
  for poly in me.polygons:
   name=me.materials[poly.material_index].name
   if '面色' in name or '唇色' in name:mark[list(poly.vertices)]=1
   if '虹膜' in name:mark[list(poly.vertices)]=2
  mask=(mark==1)*np.clip((-y-.042)/.025,0,1)
  def patch(u,v,sx,sz):
   return np.exp(-((np.abs(x)-u)/sx)**2-((z-v)/sz)**2)*mask
  brow=patch(.032,.016,.024,.009)
  eye=patch(.033,-.006,.021,.006)
  cheek=patch(.045,-.032,.023,.02)
  lip=patch(.019,-.068,.011,.007)
  jaw=patch(.01,-.089,.045,.02)
  q=p.copy()
  q[:,2]+=.0019*brow+.00063*eye+.00105*cheek+.00113*lip*(1+.46*np.sign(x))-.001*jaw
  q[:,1]-=.0011*cheek+.0007*lip
  keyshape(h,'眼角 · 起意',q,cues)
  q=p.copy()
  q[mark==2,2]-=.00152;q[mark==2,1]+=.00011
  q[:,2]-=patch(.029,.002,.023,.004)*.00074
  keyshape(h,'视线 · 近物',q,tilt)
  # retain analytic iris, stubble and cheek pigments. Restore contrast of the facial planes.
  for mat in me.materials:
   if not '面色' in mat.name:continue
   sh=Shader('',tree=mat.node_tree);sh.bs=next(n for n in sh.nt.nodes if n.type=='BSDF_PRINCIPLED')
   old=sh.bs.inputs['Base Color'].links[0].from_socket
   point=sh.tex();x0,y0,z0=sh.split(point);ax=sh.op('ABSOLUTE',x0)
   def zone(u,v,sx,sz):
    def sq(d):return sh.op('MULTIPLY',d,d)
    def sub(a,b,s):return sh.op('MULTIPLY',sh.op('SUBTRACT',a,b),1/s)
    return sh.op('MULTIPLY',sh.remap(y0,-.04,-.075),sh.remap(sh.op('ADD',sq(sub(ax,u,sx)),sq(sub(z0,v,sz))),1,0))
   dent=zone(.032,-.005,.027,.014)
   grain=sh.noise(point,371.,3.4,.69,.32)
   tint=sh.mix(sh.op('MULTIPLY',dent,.44),old,'542d23')
   tint=sh.mix(sh.op('MULTIPLY',zone(.037,-.034,.029,.018),.21),tint,'a3503b')
   tint=sh.mix(sh.op('MULTIPLY',zone(.024,-.084,.055,.03),.36 if age else .19),tint,'42312b')
   sh.set('Base Color',sh.mix(1,tint,sh.remap(grain,.25,.74,.67,1.02),'MULTIPLY'))
   sh.set('Subsurface Weight',.149)
   sh.set('Subsurface Scale',.0023)
   sh.set('Specular IOR Level',.36)
 def lamp(label,location,aim,power,size,rgb):
  src=D.lights.new(label,'AREA');src.energy=power;src.size=size;src.color=rgb
  ob=D.objects.new(label,src);S.collection.objects.link(ob);ob.location=location;ob.rotation_euler=(V(aim)-V(location)).to_track_quat('-Z','Y').to_euler()
 if key=='column':
  base=D.objects['58 · 捧卷过廊'];head=D.objects['面 · 捧卷过廊'];spine=D.objects['换重 · 58 · 捧卷过廊']
  chest=next(o for o in spine.children if o.name.startswith('交领衣'))
  leg=[sorted([o for o in base.children if o.name.startswith(name)],key=lambda o:o.name) for name in ['履','衣纹 · thigh','衣纹 · shin']]
  robe=next(o for o in base.children if o.name.startswith('衣裾'))
  steps=[r[1] for r in json.loads((root/'records/steps.json').read_bytes()) if r[-1]==58]
  data=np.loadtxt(root/'work/performance/WBDS31walkO02Smkr.txt',skiprows=1)
  hips=data[:,1:13].reshape(-1,4,3).mean(axis=1)/1000.
  indexes=[6,111,211,311,412,515,616]
  times=[steps[0]-15.5]+steps
  def project(n):return np.interp(n,np.arange(len(data)),hips[:,2])
  def position(t):
   n=np.interp(t,times+[878],indexes+[715])
   side=project(n)-np.interp(n,[6,169,361,554,680],[-.182,-.185,-.197,-.218,-.244])
   z=np.interp(n,np.arange(len(data)),hips[:,1])-hips[:,1].mean()
   return -np.clip(side,-.041,.041),z
  note('REFERENCE',np.round(np.ptp(hips,axis=0),4),np.round([position(t) for t in range(772,864,5)],4))
  path=channel(base);lift=channel(chest);center=channel(head)
  drive=wrap(spine,'托重 · 腰胯');gaze=wrap(head,'过廊 · 先看路')
  footloc=[channel(o) for o in leg[0]];hiploc=[channel(o) for o in leg[1]]
  curve=lambda f:.108*sm(771,824,f)-.056*sm(824,865,f)
  # Step placement changes only while the corresponding foot is airborne.
  def plan(f,j):
   marks=[steps[0]-31,steps[0]-15.5]+steps+[876,892]
   a=marks[j::2]
   u=curve(a[0])
   for v,n in zip(a,a[1:]):u+=(curve(n)-curve(v))*sm(v+.621*(n-v),n-.36,f)
   return u
  scope=globals().copy()
  exec((root/'src/hems.py').read_text('utf8'),scope)
  act=(root/'src/actors.py').read_text('utf8')
  exec(act[act.index('def twojoint'):act.index('def action')],scope)
  ref=scope['hem_origin'](robe)
  prior={};stats=[]
  face(head,[(766,0),(786,.13),(795,.75),(806,.47),(825,.06),(844,.32),(850,.45),(867,.08)],[(765,.18),(785,.3),(802,.07),(807,.97),(822,.86),(826,.08),(860,.25)],False)
  for frame in range(765,868):
   p=path(frame);v=lift(frame);eye=center(frame)
   sw,dz=position(frame)
   route=curve(frame)
   dh=V((.78*sw-.76*v.x,0,.57*dz-.5*(v.z-.866)))
   originHip=v+dh
   offsets=[];goals=[];legs={}
   for j in [0,1]:
    a=footloc[j](frame);a.x+=plan(frame,j)-route
    h=hiploc[j](frame)+dh
    h.z+=(-1 if j==0 else 1)*sw*.16
    offsets.append(h);goals.append(a)
   drop=max(0,max(h.z-a.z-math.sqrt(max(.05,.835**2-(h.x-a.x)**2-(h.y-a.y)**2)) for h,a in zip(offsets,goals)))
   dh.z-=drop;originHip.z-=drop
   for j in [0,1]:
    h=offsets[j];h.z-=drop;a=goals[j];s=j*2-1
    k=scope['twojoint'](h,a,V((s*.062,-1,0)),.424,.414)
    legs[s]=(h-originHip,k-originHip,a-originHip)
    scope['alignbone'](leg[1][j],frame,h,k,.424,prior)
    scope['alignbone'](leg[2][j],frame,k,a,.414,prior)
    put(leg[0][j],frame,tuple(a))
   p.y+=route*base.scale.x
   put(base,frame,tuple(p))
   put(robe,frame,tuple(originHip))
   t=(frame-767)/24
   scope['hem_pose'](robe,ref,frame,t,sin(t*2.7),np.clip((goals[1].y-goals[0].y)/.58,-1,1),legs)
   attention=sm(781,796,frame)-sm(806,816,frame)
   hold=hill(820,7,frame)
   pivot(drive,frame,v,(.031*hold-.012*attention,-.36*sw,-.057*hill(792,13,frame)+.043*hill(843,10,frame)),tuple(dh))
   pivot(gaze,frame,eye+V((0,0,-.081)),(-.072*attention+.049*hold,.012*sin(4*t),-.132*attention+.079*sm(815,824,frame)),(0,0,-.22*dh.z))
   stats.append([frame,float(p.x),float(p.y),float(originHip.z),float(drop),float(max((a-h).length for a,h in zip(goals,offsets))),float(plan(frame,0)),float(plan(frame,1))])
  (out/'track.json').write_text(json.dumps(stats))
  lamp('西窗冷反光',(-12.2,-16.3,5.95),(-13,-14,4.87),23,1.8,(.74,.866,1))
  lamp('转角天光',(-14.55,-13.18,5.7),(-13.5,-14,4.7),90,1.68,(1,.84,.61))
  for j in range(766,868):
   S.frame_set(j)
   u=sm(795,862,j);v=sm(770,792,j)
   cam.data.lens=34+12*v-18*u;cam.data.keyframe_insert(data_path='lens',frame=j)
   cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=2.8
   cam.data.dof.focus_distance=(head.matrix_world.translation-cam.matrix_world.translation).length-.038
   cam.data.dof.keyframe_insert(data_path='focus_distance',frame=j)
   cam.data.shift_y=-.050*v+.031*u;cam.data.keyframe_insert(data_path='shift_y',frame=j)
  note('ACTOR',np.round(np.max(np.asarray(stats),axis=0),5))
performance()
