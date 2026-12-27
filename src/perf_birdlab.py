"""Close inspection under the same sky with only the birds and a plain
water reference. This CPU crop is not a source for either delivered film."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
out=root/'work/performance'/args[0]/'pool';out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True);S=C.scene
with D.libraries.load(str(root/'work/performance/rehearsal_pool.blend'),link=False) as (a,d):
 d.worlds=a.worlds
 d.collections=[n for n in a.collections if n.startswith('51｜')]
 d.objects=['10｜回池芙蓉']
S.world=d.worlds[0]
for g in d.collections:S.collection.children.link(g)
cam=d.objects[0];S.collection.objects.link(cam);S.camera=cam;C.view_layer.update()
cam.animation_data_clear();cam.data.animation_data_clear()
cam.data.shift_x=cam.data.shift_y=0.;cam.data.sensor_width=36.;cam.data.sensor_fit='HORIZONTAL';cam.data.clip_start=.038
cam.data.dof.use_dof=True;cam.data.dof.focus_object=None;cam.data.dof.aperture_blades=9;cam.data.dof.aperture_fstop=4.46
cam.data.lens=48.3
track=json.loads((root/'work/performance/waterline/pool/dolly.json').read_bytes())['track']
for f,*v in track:
 p,q=V(v[:3]),V(v[3:6])
 put(cam,f,tuple(p),(q-p).normalized().to_track_quat('-Z','Y'))
 cam.data.dof.focus_distance=v[6];cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
water=Shader('样片 · 水平面','283029',.236);water.set('IOR',1.334)
o=Mesh();o.box(162,262,-.30,28,30,.1,water.m)
o.finish('样片 · 截面',col=S.collection)
key='pool'
S.frame_set(1068)
run('perf_poolbirds')
if 'barbs' in args:run('perf_barbs')
S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=3
S.cycles.denoising_use_gpu=False;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.render.resolution_x=2560;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.render.use_simplify=True;S.cycles.texture_limit_render='1024'
S.render.use_border=True;S.render.use_crop_to_border=True
S.render.border_min_x=.28125;S.render.border_max_x=.6640625;S.render.border_min_y=.222224;S.render.border_max_y=.644445
S.render.use_persistent_data=True;S.render.use_motion_blur=True;S.render.motion_blur_shutter=.39
S.cycles.samples=11;S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.044
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
for fr in (int(k) for k in args[1].split(',')):
 S.frame_set(1008+fr)
 S.render.filepath=str(out/('%04d.png'%fr));b.ops.render.render(write_still=True)
 note('CHECK',fr)
note('DONE')
