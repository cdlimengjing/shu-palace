"""The people in the garden share story time, not each camera's local frame.
Waiting is performed in the old upright poses. Nothing moves the tea stand.
Footfall on the bridge, the pool dynamics and the fall of the tray at 1088
keep their original clocks. Rebuild only curves in a disposable render set."""
def east_clock():
 assert key in ('park','pool','terrace')
 beg=origin;end=beg+take[2]-1
 times=np.arange(beg-3,end+4,dtype=int)
 offset={'park':0,'pool':144,'terrace':384}[key]
 def ss(a,b,v):
  t=np.clip((v-a)/(b-a),0.,1.);return t*t*(3-2*t)
 def units(n):
  a=next((ob for ob in S.objects if ob.name.startswith('%02d · '%n)),None)
  return [a,*a.children_recursive] if a else []
 def tracks(o):
  ad=o.animation_data
  if not ad or not ad.action:return []
  return [c for layer in ad.action.layers for st in layer.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for c in bag.fcurves]
 shared=set()
 def animate(who,clock):
  count=0
  for o in units(who):
   seq=[o]
   if o.type=='MESH' and o.data.shape_keys:seq.append(o.data.shape_keys)
   for ob in seq:
    for c in tracks(ob):
     if c.as_pointer() in shared:continue
     shared.add(c.as_pointer())
     path=c.data_path;index=c.array_index
     if path.startswith('hide_'):continue
     if path.startswith('key_blocks') and '眨眼' in path:continue
     v=np.array([c.evaluate(float(f)) for f in clock])
     if o.name.startswith('面 ·') and path=='rotation_euler':
      if who==63:
       # Glance at the guests, then at the cups. Turn toward the entrance
       # only once the footfalls have come into earshot.
       if index==0:v=.118+.019*np.sin(t*.069+.8)-.081*ss(32,60,t)+.186*ss(83,116,t)-.123*ss(177,208,t)
       if index==1:v=.014*np.sin(t*.071+1.031)-.032*ss(19,51,t)+.025*ss(62,78,t)
       if index==2:v=.047+.033*np.cos(.09*t)-.192*ss(35,58,t)+.246*ss(77,106,t)-.264*ss(169,203,t)
      elif who==65:
       if index==0:v+=.161*ss(112,151,t)-.111*ss(192,234,t)+.021*np.sin(.048*t+.945)*ss(103,143,t)
       if index==2:v+=.306*ss(110,136,t)+.074*ss(158,194,t)-.23*ss(209,246,t)
     if who==65 and o.name.startswith('换重 · ') and path=='location' and index==2:
      v+=.0031*np.sin(.057*t+.31)*ss(111,148,t)
     # Resample motion on every shutter centre and key on either side of the edit.
     assert np.isfinite(v).all()
     ks=c.keyframe_points;ks.clear();ks.add(len(times))
     ks.foreach_set('co',np.ascontiguousarray(np.stack([times,v],1),dtype=np.float32).ravel())
     for k in ks:k.interpolation='LINEAR'
     c.update();count+=1
  note('EAST CLOCK',key,who,count,round(float(min(clock)),3),round(float(max(clock)),3))
 t=times-beg+offset
 if key=='park':
  # They enter from beyond the southern garden path during the next setup.
  for n in (61,62):
   for o in units(n):o.hide_render=True
 if key in ('park','pool'):
  # At most 1030.9, strictly before the first forward reach (1034).
  clock=1018.3+7.86*np.sin(t*.0617+.81)+3.971*np.sin(t*.0284-.87)
  assert len(units(63))>=15
  animate(63,clock)
 if units(65):
  # Finish at the double support measured on this stone surface, near 1143.05.
  x=1034.+t
  q=np.clip((x-1139.05)/8.,0.,1.)
  stop=np.where(x<1139.05,x,1139.05+8*q-4*q*q)
  animate(65,stop)
 if key=='terrace':
  # The off-camera actors are now on the other side of the bridge.
  for who in (61,62):
   if units(who):animate(who,np.full_like(t,1248,dtype=float))
 S.frame_set(beg);C.view_layer.update()
 if 'auditclock' not in args:return
 from mathutils.bvhtree import BVHTree
 actors=units(63)
 tea=next(o for o in actors if o.name.startswith('茶盘.') and '矮足' not in o.name)
 table=next(o for o in actors if o.name.startswith('水榭 · 置茶小案'))
 head=next(o for o in actors if o.name.startswith('面 · 榭下'))
 red=units(65)[0]
 shoes=[o for o in units(65) if o.name.startswith('履')]
 rows=[]
 for f in range(beg,end+1):
  S.frame_set(f)
  def pos(o):return list(o.matrix_world.translation[:])
  foundation=[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in shoes]
  rows.append([f,*pos(tea),*pos(table),*pos(head),*pos(red),*foundation])
 a=np.array(rows)
 assert np.ptp(a[:,4:7],axis=0).max()<.0001
 if key in ('park','pool'):
  assert a[:,3].min()>.99 and a[:,9].min()>1.455
  assert np.ptp(a[:,3])>.001
 if key=='park':
  assert np.max(np.diff(a[:,10]))<.0004 and np.ptp(a[:,10])>2.42
  assert a[-1,-2:].max()<.0019
 if key=='pool':assert np.ptp(a[:,10])<.0001 and a[:,-2:].max()<.0019
 stats=dict(shot=key,frames=len(rows),standingHead_m=a[:,9].min(),trayHeight_m=[a[:,3].min(),a[:,3].max()],standTravel_m=np.ptp(a[:,4:7],axis=0).max(),redStart=a[0,10:13].tolist(),redEnd=a[-1,10:13].tolist(),shoeEnd=a[-1,-2:].tolist())
 note('CONTINUITY',stats)
 (out/'continuity.json').write_text(json.dumps(dict(**stats,framesData=rows),indent=1))
east_clock()
