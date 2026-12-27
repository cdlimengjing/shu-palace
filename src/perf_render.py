from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key,folder,frames,w,spp=args[:5];w=int(w)
out=root/'work/performance'/folder/key
out.mkdir(exist_ok=True,parents=True)
cam=S.camera
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
origin=take[3]
S.timeline_markers.clear()
S.render.engine='CYCLES'
if 'cpuclip' in args:
 S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=4;S.cycles.denoising_use_gpu=False
 cam=D.objects[{'servants':'11｜行过石桥','main8':'08｜殿内浮香','pool':'10｜回池芙蓉'}.get(key,'镜 · '+key)];S.camera=cam
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
 if key in ['terrace','courtyard']:
  star=D.objects['63 · 榭下奉茶' if key=='terrace' else '100 · 扫花径']
  active=set([star,*star.children_recursive,cam])
  if key=='terrace' and 'oldstone' in args:active.update((D.objects['池心榭 · 木柱'],D.objects['池心榭 · 手凿铺地']))
  for o in S.objects:
   if o not in active and o.type!='LIGHT' and not (key=='courtyard' and o.name.startswith('丹墀 · ')):o.hide_render=True
elif 'audit' not in args and 'cropface' not in args:gpu()
S.render.use_persistent_data=True;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.39
S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.render.resolution_percentage=100
S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
S.cycles.samples=int(spp);S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.055
S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=15;S.render.image_settings.color_mode='RGB'
if 'base' not in args:run('perf_motion')
if 'ensemble' in args:run('perf_drips')
if 'hands' in args:run('perf_hands')
if 'portraits' in args:run('perf_surface')
if 'direct' in args:run('perf_direct')
if 'service' in args and key=='terrace':run('perf_tea')
if 'sweep' in args and key=='courtyard':run('perf_bristle')
if 'testcam' in args:run('perf_testcam')
if 'weather' in args and key=='main7':run('perf_roof')
if 'soft' in args:run('perf_soft')
if 'cloth' in args:run('perf_cloth')
if 'tailored' in args and key in ('fruit','column','library'):run('perf_shoulders')
if 'countenance' in args and key in ('fruit','column','library'):run('perf_look')
if 'wrinkles' in args and key in ('fruit','column','library'):run('perf_age')
if 'parcel' in args and key=='fruit':run('perf_wrap')
if 'bearers' in args and key in ('main8','servants'):run('perf_bearers')
if key=='column' and 'stones' in args:run('perf_stones')
if 'imprint' in args and key=='library':run('perf_imprint')
if key=='terrace' and 'pavgaze' in args:
 run('perf_look')
 run('perf_age')
if 'eastclock' in args:run('perf_eastclock')
if key in ('terrace','park','pool') and 'oldstone' in args:run('perf_pavstone')
if 'waterlens' in args:run('perf_poolcam')
if 'petiole' in args:run('perf_pooldetails')
if 'oilcoat' in args:run('perf_poolbirds')
if 'swimdepth' in args:run('perf_depth')
if 'barbs' in args:run('perf_barbs')
if 'range22' in args:run('perf_lensrange')
if 'gardenview' in args:run('perf_gardenview')
if 'check' in args:run('perf_occlusion')
if 'master' in args:
 S.cycles.adaptive_min_samples=10;S.cycles.adaptive_threshold=.026
 S.cycles.texture_limit_render='4096'
 S.cycles.transparent_max_bounces=12
if 'street' in args:
 S.render.motion_blur_shutter=.454
 S.cycles.texture_limit_render='2048'
 S.cycles.adaptive_threshold=.033 if 'master' in args else .066
 S.cycles.adaptive_min_samples=9 if 'master' in args else 3
if 'budget2k' in args:
 S.cycles.texture_limit_render='2048'
 S.cycles.denoising_use_gpu=False
if 'budget1k' in args:
 S.cycles.texture_limit_render='1024'
 S.cycles.denoising_use_gpu=False
if 'splitcache' in args:
 S.render.use_persistent_data=False
if 'cropface' in args:
 S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=3;S.cycles.denoising_use_gpu=False
 S.render.use_border=True;S.render.use_crop_to_border=True
 S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=(.405,.767,.272,.99) if key=='fruit' else (.204,.624,.214,.97)
 S.cycles.texture_limit_render='1024'
 S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.055
if 'cropface' in args and 'base' in args:raise ValueError('camera')
for i in ([] if 'audit' in args else range(1,take[2]+1) if frames=='all' else [int(k) for k in frames.split(',')]):
 file=out/('%04d.png'%i)
 if file.exists():continue
 S.frame_set(origin+i-1);S.camera=cam
 S.render.filepath=str(file)
 b.ops.render.render(write_still=True)
 note('PERF',key,i)
note('DONE')
