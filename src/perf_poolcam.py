"""Two distinct dolly shots of the same living pond. No time warps.
Align the linear analyser with the moving camera basis, including its tilt.
Evaluate the existing C++ wake frame and the authored agents at source time."""
def across_water():
 from mathutils import Vector
 fish='fishtake' in args
 assert key=='pool' and (fish!=('ducktake' in args))
 f0,f1=(1009,1052) if fish else (1053,1128)
 A=D.objects['回字水池 · 随风']
 assert len([o for o in S.objects if o.name.startswith('池鱼 · ')])==26
 sim=json.loads((root/'records/flock.json').read_bytes())['performance']
 assert len(sim)==7 and all(D.objects.get(n['name']) for n in sim)
 anim=A.modifiers['游凫 · 群波'].texture.image
 assert 'shoal' in anim.filepath and Path(b.path.abspath(anim.filepath)).is_file(),anim.filepath
 m=D.materials['双水 · 浅影']
 assert A.data.materials[0]==m
 nt=m.node_tree;ad=nt.animation_data
 stock=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 axis=nt.nodes['Combine XYZ.001'];weight=nt.nodes['Value.003']
 lamps=[axis.inputs[d] for d in range(3)]+[weight.outputs[0]]
 assert set(x.path_from_id('default_value') for x in lamps)==set(c.data_path for c in stock)
 nt.animation_data.action=None
 cam.animation_data_clear();cam.data.animation_data_clear()
 cam.data.shift_x=cam.data.shift_y=0.
 cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.038
 cam.data.dof.use_dof=True;cam.data.dof.focus_object=None;cam.data.dof.aperture_blades=9
 cam.data.dof.aperture_fstop=5.29 if fish else 4.46
 cam.data.lens=39.84 if fish else 48.3
 def smooth(q):
  q=max(0.,min(1.,q));return q*q*(3.-2*q)
 def bird(k,f):
  r=sim[k]['steps'][f-1001]
  assert r[0]==f
  return V((r[1],r[2],r[3]+.106))
 points=[];travel=[]
 for f in range(f0-3,f1+4):
  u=(f-f0)/(f1-f0)
  if fish:
   p=V((164.873-.485*u,254.213+.396*u,1.151-.218*u+.016*sin(3.784*u)))
   q=V((163.987-.216*u,255.716+.487*u,-.298-.009*u))
   focal=V((164.177-.641*u,255.773+.47*u,-.24-.083*smooth(.031+u*1.63)))
   angle=radians(33.42+41.03*smooth((u+.092)*1.047))
   coeff=.866+.078*smooth(u)
  else:
   p=V((165.469+.854*u,254.956+.731*u,.811-.087*smooth(u)+.005*sin(5.237*u)))
   q=V((163.204+1.069*u,259.433+1.142*u,-.072+.019*sin(4.44*u)))
   focal=bird(0,f).lerp(bird(2,f),.089+.671*smooth((u-.367)/.526))
   angle=radians(51.24+2.81*smooth(u));coeff=.097
  direction=(q-p).normalized()
  zfocus=(focal-p).dot(direction)
  orientation=direction.to_track_quat('-Z','Y')
  put(cam,f,tuple(p),orientation)
  cam.data.dof.focus_distance=zfocus;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
  a=orientation@V((cos(angle),sin(angle),0))
  for sl,value in zip(lamps,[*a,coeff]):
   sl.default_value=value;sl.keyframe_insert(data_path='default_value',frame=f)
  if f0<=f<=f1:
   travel.append([f,*p,*q,zfocus,angle,coeff])
   if not fish:
    X=orientation@V((1.,0.,0.));Y=orientation@V((0.,-1.,0.))
    xy=[]
    for k in range(7):
     v=bird(k,f)-p
     s=cam.data.lens/(v.dot(direction)*36.)
     xy.append([.5+s*v.dot(X),.5+s*16./9.*v.dot(Y)])
    points.append(xy)
 for o in (cam,cam.data,nt):
  a=o.animation_data
  for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
   for k in c.keyframe_points:k.interpolation='LINEAR'
 S.frame_set(f0);S.camera=cam
 if not fish:
  a=np.array(points)
  note('POND SIGHTLINES',np.round([a.min((0,1)),a.max((0,1))],4),np.round(a[[0,-1],0],3))
  assert a.min()>.025 and a.max()<.96
 (out/'dolly.json').write_text(json.dumps(dict(fish=fish,start=f0,end=f1,track=travel,projections=points),indent=1))
 note('POND CAMERA',f0,f1,cam.name,cam.data.lens,cam.data.dof.aperture_fstop,anim.filepath)
across_water()
