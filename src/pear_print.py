"""Camera tests on the original market stage. Each file is a new render."""
def block_market():
 # Two cameras on the same side of the axis. Physical tracking dolly, with
 # separate focus motors. The cameras are never parented to the actor.
 wide=obj('市肆 · 手中的梨',D.cameras.new('手中 · 42'))
 near=obj('市肆 · 抬眼',D.cameras.new('回望 · 47'))
 def sm(f,a0,a1):return float(step((f-a0)/(a1-a0)))
 for lens,f,stop in [(wide,37.65,4.65),(near,47.,5.7)]:
  lens.data.lens=f;lens.data.dof.use_dof=True
  lens.data.dof.aperture_blades=9;lens.data.dof.aperture_fstop=stop
  lens.data.dof.aperture_rotation=.14;lens.data.clip_start=.025
  lens.data.display_size=.136
 def at(c,f,loc,point,focus):
  q=(point-loc).to_track_quat('-Z','Y')
  put(c,f,tuple(loc),q)
  c.data.dof.focus_distance=max(.15,(focus-loc).dot((point-loc).normalized()))
  c.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
 for j in range(-1,100):
  f=j+take[3]-1
  S.frame_set(f)
  m=sceneunit.matrix_world
  pupil=m@V((.016,-.088,.001))
  package=D.objects['梨三枚 · 包纸'].matrix_world@V((.0,.008,.127))
  t=j/95.;dip=sm(j,-4.,36.);rise=sm(j,39.,75.)
  aim=sm(j,34.,62.)
  a=V((39.066+.213*t,-246.628-.089*t,1.485-.111*dip+.063*rise))
  p=V((39.954-.124*dip+.106*rise,-248.377+.163*dip-.149*rise,1.327-.103*dip+.184*rise))
  at(wide,f,a,p,package.lerp(pupil,.13+.87*aim))
  h=sm(j,43.,68.)
  u=(j-46.)/50.
  a=V((39.311+.151*u,-247.523-.062*u,1.414+.103*h+.015*u))
  p=V((39.843+.017*u,-248.36-.106*h,1.434+.056*h+.017*u))
  at(near,f,a,p,pupil)
 cut=47
 for j,cc in [(1,wide),(cut,near)]:
  marker=S.timeline_markers.new('托梨' if j==1 else '抬眼',frame=j+take[3]-1)
  marker.camera=cc
 S.camera=wide
 return (wide,near,cut)
def shoot():
 S.render.resolution_x=w;S.render.resolution_y=w*9//16
 S.render.use_border=False
 origcam=cam
 S.camera=cam
 S.frame_start=take[3];S.frame_end=take[3]+take[2]-1
 if 'performance' in args:wide,near,cut=block_market()
 if 'portrait' in args:
  alt=obj('肖像 · 望向街口',D.cameras.new('人像 · 近'))
  alt.data.lens=76.
  alt.data.dof.use_dof=True
  alt.data.dof.aperture_blades=9;alt.data.dof.aperture_fstop=5.7
  S.camera=alt
  if 'tall' in args:S.render.resolution_y=w*5//4
 def frame(j):
  S.frame_set(take[3]+j-1)
  if 'performance' in args:
   S.camera=wide if j<cut else near
   if 'dolly' in args:S.camera=wide
  if 'portrait' in args:
   center=sceneunit.matrix_world@V((0.,-.032,-.029))
   pos=sceneunit.matrix_world@V((.353,-.936,.035))
   target=sceneunit.matrix_world@V((.012,-.034,-.043 if 'tall' in args else -.025))
   locate(alt,pos,target)
   alt.data.dof.focus_distance=(pos-sceneunit.matrix_world@V((.031,-.088,0.))).length
   alt.data.lens=69. if 'tall' in args else 51.
  note('EYES',j,tuple(round(q,4) for q in sceneunit.matrix_world.translation))
 if task=='save':
  frame(84)
  run('pear_stage')
  return
 for j in (range(1,97) if task=='all' else range(*[int(s) for s in task.split(':')]) if ':' in task else [int(s) for s in task.split(',')]):
  if (out/f'{j:04d}.png').exists():continue
  frame(j)
  write_frame(f'{j:04d}')
shoot()

