import bpy as b, sys, pathlib, numpy as np
from mathutils import Vector as V
s=b.context.scene;w=pathlib.Path(__file__).resolve().parents[1]/'work/walk6'
args=sys.argv[sys.argv.index('--')+1:]
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.render.use_persistent_data=True
s.cycles.samples=6
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
folder=w/args[0];folder.mkdir(exist_ok=True)
for f in ([int(t) for t in args[1:]] or range(1,145)):
 path=folder/f'{f:04d}.jpg'
 if path.exists():continue
 s.frame_set(f)
 s.render.filepath=str(path)
 b.ops.render.render(write_still=True)
