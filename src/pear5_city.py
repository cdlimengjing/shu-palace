"""Detached camera pass. Use the existing shot profiles; never toggle the retired bodies back on."""
from pathlib import Path
src=Path(__file__).resolve().parent
raw=(src/'expose.py').read_text('utf8').split('def take(key):')[0]
exec(compile(raw,'casting_pass','exec'),globals())
rows=json.loads(D.texts['五代·roles.json'].as_string());hidden=json.loads(D.texts['五代·removed.json'].as_string())
cats={o:c.name[:3] for c in D.collections for o in c.objects}
S.render.image_settings.color_depth='8';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=8
S.cycles.denoiser='OPENIMAGEDENOISE' if 'cpu' in args else 'OPTIX'
S.cycles.adaptive_threshold=.057
S.render.use_persistent_data='flush' not in args
S.render.use_motion_blur='blur' in args
S.render.use_simplify=True;S.cycles.texture_limit_render='1024'
S.render.simplify_subdivision_render=1
S.cycles.diffuse_bounces=2;S.cycles.max_bounces=4
S.cycles.transparent_max_bounces=7
S.render.motion_blur_shutter=.34
assert len(rows)==1059
def shoot(key,items):
 row=takes[key];_,name,n,start,number=row[:5];code=row[12] if len(row)>5 else 'sky' if number==12 else 'principal'
 folder=root/dest/key;folder.mkdir(parents=True,exist_ok=True)
 cam=D.objects['镜 · '+key] if len(row)>5 and row[5] is not None else normal[number]
 S.camera=cam;setprofile(key,number,code)
 S.render.simplify_subdivision_render=1
 if 'tight' in args:
  S.cycles.texture_limit_render='256' if number in (2,12) else '512'
  S.cycles.denoising_use_gpu=False;S.cycles.denoiser='OPENIMAGEDENOISE'
  S.cycles.debug_use_compact_bvh=True
 if 'clip' in args:
  # Use a fixed set across a shot. The guard band includes off-screen shadows.
  cams=[]
  for t in (0,n//4,n//2,n*3//4,n-1):
   S.frame_set(start+t);S.camera=cam
   cams.append(np.asarray(cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()))
  obs=[o for o in S.objects if o.type=='MESH' and not o.hide_render and not o.parent and not o.animation_data and cats.get(o,'')[:2] in ('14','16','17','50','41','44','46','51','52','53','54','60','61','62') and not o.instance_type=='COLLECTION']
  if obs:
   pts=np.stack([np.asarray(o.bound_box)for o in obs]);mats=np.stack([np.asarray(o.matrix_world) for o in obs])
   pts=np.concatenate([pts,np.ones((*pts.shape[:2],1))],axis=2)@mats.transpose(0,2,1)
   ok=np.zeros(len(obs),bool)
   for cp in cams:
    proj=pts@cp.T;u,v,_,w=proj.transpose(2,0,1);ext=1.38*w+45
    ok|=(w.max(1)>-18)&((u+ext).max(1)>0)&((v+ext).max(1)>0)&((u-ext).min(1)<0)&((v-ext).min(1)<0)
   for o,visible in zip(obs,ok):
    if not visible:o.hide_render=True
   note('CULL',len(obs),int(sum(~ok)))
 for label in hidden:
  if not D.objects[label].hide_render:D.objects[label].hide_render=True
 if key=='craft':
  dish=D.objects['陶肆 · 正在放下的青碗']
  dish.hide_viewport=False;dish.hide_render=False
  assert dish.parent and dish.animation_data and dish.animation_data.action
  note('RESTORED',dish.name,dish.animation_data.action.name)
 for i in items:
  file=folder/f'{i:04d}.png'
  if file.exists() and file.stat().st_size>20000 and 'skip' in args and file.read_bytes()[-8:]==b'IEND\xaeB\x60\x82':continue
  S.frame_set(start+i-1);S.camera=cam
  mat=cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()
  names=[]
  for label,inst,*info in rows:
   o=D.objects[inst]
   if info[-1]=='远' and o.animation_data and o.animation_data.action and label.startswith('行路 · 衣'):
    if o.hide_render:continue
   p=o.matrix_world@V((0,0,.91));px=mat@p.to_4d()
   keep=px.w>-.8 and abs(px.x)<1.17*px.w+4.0 and abs(px.y)<1.17*px.w+7
   if label.startswith('行路 · 衣'):keep=number in (2,12) and not o.hide_render
   if label.startswith('西次间 · '):keep=keep and key in ('library','main9')
   if info[-1]=='近' and number in (2,12):keep=keep and px.w<150
   if info[-1]=='远' and number not in (2,12):keep=keep and label.startswith('东街') and number in (1,3)
   if label.startswith('门里 · '):keep=keep and key in ('gate','main4')
   if o.hide_render==keep:o.hide_render=not keep
   if keep:names.append((label,round(px.w,1)))
  note('ACTORS',key,i,len(names),sorted(names,key=lambda x:x[1])[:9])
  S.render.filepath=str(file)
  b.ops.render.render(write_still=True)
  try:
   import runpy
   runpy.run_path(str(root/'src/pear5_progress.py'))
  except Exception as exc:note('VIEWER',exc)
  note('FRAME',key,i)
for opt in args[3:]:
 if ':' in opt:
  key,items=opt.split(':');shoot(key,list(range(1,takes[key][2]+1)) if items=='all' else [int(j) for j in items.split(',')])
note('ROLL END')
