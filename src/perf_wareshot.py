"""Dry run only the eave meshes. No full-res lights, city or GPU needed."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
for ob in list(S.objects):kill(ob)
with D.libraries.load(str(root/'work/performance/main7.blend'),link=False,relative=False) as (a,d):
 note('scene',a.worlds,a.lights[:25])
 d.objects=[name for name in a.objects if name.startswith(('07｜雨落檐前','缠枝勾头 · 窑口','承运殿 · 十一间 · 下 · 滴水','承运殿 · 十一间 · 下 · 飞檐','望板 · 木钉与椽头','檐前天光','檐珠 · 天井反光','午后','雲光','云光','瓦唇 · 细珠','滴水 · 茶褐微迹','檐.','日光','天隙','隙光','日照','雨后 · 日'))]
 d.worlds=[n for n in a.worlds]
 d.materials=[name for name in a.materials if name.startswith('檐泉 · 折光')]
for o in d.objects:S.collection.objects.link(o)
S.world=d.worlds[0]
S.frame_set(810)
S.camera=D.objects['07｜雨落檐前']
cam=S.camera
for o in S.objects:
 if o.type=='LIGHT':note('LAMP',o.name,o.hide_render,o.data.type)
note('CAM',cam.location,cam.data.lens,cam.data.dof.focus_object)
out=root/'work/performance/bench/main7';out.mkdir(exist_ok=True,parents=True)
args=['weather','master','kilndark']
run('perf_roof')

S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=3;S.cycles.denoising_use_gpu=False
S.render.resolution_x=944;S.render.resolution_y=531;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.samples=10;S.cycles.use_denoising=True
S.render.filepath=str(out/'dryrun.png')
b.ops.render.render(write_still=True)
