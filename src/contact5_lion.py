"""Print shot 09 with source-clock visibility, dressed V5 pedestrians and fitted umbrella handles."""
from pathlib import Path
src=Path(__file__).resolve().parent
raw=(src/'expose.py').read_text('utf8').split('def take(key):')[0]
exec(compile(raw,'casting_pass','exec'),globals())
rows=json.loads(D.texts['五代·roles.json'].as_string());hidden=json.loads(D.texts['五代·removed.json'].as_string())
assert len(rows)==1059
S.render.image_settings.color_depth='8';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=11
S.cycles.denoiser='OPENIMAGEDENOISE' if 'cpu' in args else 'OPTIX'
S.cycles.adaptive_threshold=.057
S.render.use_persistent_data='flush' not in args
S.render.use_simplify=True;S.cycles.texture_limit_render='1024'
S.cycles.diffuse_bounces=2;S.cycles.max_bounces=4
S.cycles.transparent_max_bounces=7
key='lion';take=takes[key];n=take[2]
assert take[3]==8 and n==120
out=root/dest/key;out.mkdir(parents=True,exist_ok=True)
cam=D.objects['镜 · lion'];S.camera=cam
setprofile(key,take[4],take[12])
S.render.simplify_subdivision_render=1
S.render.use_motion_blur=False
if 'tight' in args:
 S.cycles.texture_limit_render='512'
 S.cycles.denoising_use_gpu=False;S.cycles.denoiser='OPENIMAGEDENOISE'
 S.cycles.debug_use_compact_bvh=True
for label in hidden:
 if not D.objects[label].hide_render:D.objects[label].hide_render=True
run('contact5_lion_cast')
for n0,a0 in lion_people.items():
 for child in a0.parent.children_recursive:
  if child.name.startswith(('油伞 · 三十二骨','布包','背绳')):child.hide_render=False
for label,inst,*_ in rows:
 if label.startswith(tuple(str(j)+' · ' for j in range(116,125))):
  for o0 in D.objects[label].children_recursive:
   if o0.type in ('MESH','CURVE','CURVES'):o0.hide_render=True
run('contact5_lion_hands')
def print_lions():
 sel=next(v.split(':')[1] for v in args if v.startswith('lion:'))
 items=list(range(1,121)) if sel=='all' else [int(j) for j in sel.split(',')]
 for i in items:
  file=out/f'{i:04d}.png'
  if file.exists() and file.stat().st_size>20000 and 'skip' in args and file.read_bytes()[-8:]==b'IEND\xaeB\x60\x82':continue
  S.frame_set(origin+i-1);S.camera=cam
  mat=cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()
  names=[]
  for label,inst,collection,lo,hi,speed,rate,lod in rows:
   o=D.objects[inst]
   p=o.matrix_world@V((0,0,.91));px=mat@p.to_4d()
   keep=lo<=origin and hi>=origin+119 and px.w>-.8 and abs(px.x)<1.17*px.w+4.0 and abs(px.y)<1.17*px.w+7
   if lod=='远':keep=keep and label.startswith('东街')
   if label.startswith(('西次间 · ','门里 · ')):keep=False
   if o.hide_render==keep:o.hide_render=not keep
   if keep:names.append(label)
  assert not any('桥畔横街' in who for who in names) and '27 · 前往东街' in names and '115 · 持缰西行' in names
  assert D.objects['V5 · 122 · 桥畔横街'].hide_render
  fit_wrists(i);measure_contact(i)
  note('ACTORS',key,i,len(names),names)
  S.render.filepath=str(file)
  b.ops.render.render(write_still=True)
  note('PRINT',key,i,cam.name)
print_lions()
note('DONE')
