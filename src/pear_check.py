from pathlib import Path
import bpy as b, sys, json, os
D=b.data;S=b.context.scene
base=Path(__file__).resolve().parents[1]
os.chdir(base)
folder=base/'work/likeness/inspection'
folder.mkdir(exist_ok=True,parents=True)
print('OPEN',S.name,S.frame_start,S.frame_end,S.frame_current)
assert len(D.libraries)==0
for im in D.images:
 print('IMG',im.name,im.source,im.users,im.packed_file is not None,im.size[:])
 assert im.packed_file or im.source in ('VIEWER','GENERATED') or im.users==0
actor=D.objects['刘记 · 梨摊主人']
for f in [18,46,74,90,101,113]:
 S.frame_set(f)
 print('FRAME',f,S.camera.name,actor.matrix_world.translation[:],actor.data.shape_keys.key_blocks['01 · 合睑'].value,actor.data.shape_keys.key_blocks['03 · 笑意'].value)
assert (S.frame_start,S.frame_end)==(18,113)
print('PRIMS',len(actor.data.polygons),len(actor.data.vertices))
S.frame_set(101)
pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.refresh_devices()
for dev in pref.devices:dev.use=(dev.type=='OPTIX')
S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
S.render.resolution_percentage=100
S.cycles.samples=30
if 'inspect' in sys.argv:
 for c in ('贰 · 递梨','壹 · 肖像','叁 · 全身'):
  S.camera=D.objects[c]
  S.render.resolution_x,S.render.resolution_y=(960,1200) if '全身' not in c else (800,1000)
  S.render.filepath=str(folder/(c+'.png'))
  b.ops.render.render(write_still=True)
elif 'compare' in sys.argv:
 S.timeline_markers.clear()
 S.camera=D.objects.get('镜头') or next(o for o in D.objects if o.type=='CAMERA' and not o.name.startswith('市肆'))
 print('MATCH',S.camera.name,S.camera.data.lens)
 S.frame_set(97)
 S.render.resolution_x,S.render.resolution_y=2560,1440
 S.cycles.samples=48
 S.render.filepath=str(folder/'0080.png')
 b.ops.render.render(write_still=True)
print('VERIFIED',flush=True)
