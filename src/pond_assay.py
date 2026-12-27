"""Small local water test bed. Load just the physical water and the camera
from the working scene, and compute the complete replacement menagerie."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=['skip']
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
with D.libraries.load(str(root/'JinCheng-Rstep.blend'),link=False,relative=False) as (a,d):
 d.objects=[n for n in a.objects if n in ('回字水池 · 随风','10｜回池芙蓉','回池 · 分券与水底') or n.startswith(('水畔 · 漂叶','苑 · 含苞','苑 · 风翻','苑 · 余荷','浅水 ·','荷面 ·','水上残叶','落水枝','回池 · 浮萍'))]
 d.worlds=list(a.worlds)
for ob in d.objects:S.collection.objects.link(ob)
S.world=d.worlds[0]
S.camera=D.objects['10｜回池芙蓉'];group('51｜回池 · 双凫')
C.view_layer.update()
for im in D.images:
 if im.source=='SEQUENCE':
  im.filepath=str(root/'water'/('R0001.png' if im.name.startswith('R') else 'wakes/Q0001.png'))
C.preferences.filepaths.save_version=0
# resolve through // paths for the same layout as the full set
b.ops.wm.save_as_mainfile(filepath=str(root/'JinCheng-Rassay.blend'),compress=True)
run('schooling')
note('WATER WORKING',len(S.objects))
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.denoising_use_gpu=False;S.render.threads_mode='FIXED';S.render.threads=3
S.cycles.use_denoising=True;S.cycles.samples=8;S.cycles.max_bounces=5
S.cycles.diffuse_bounces=1;S.cycles.transparent_max_bounces=7
S.render.resolution_x=880;S.render.resolution_y=495;S.render.resolution_percentage=100
S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX'
for frame in (1009,1030,1054,1069,1085):
 S.frame_set(frame);S.render.filepath=str(root/'work/groupQA'/('%04d.png'%(frame-1008)))
 b.ops.render.render(write_still=True);note('SOURCE',frame)
