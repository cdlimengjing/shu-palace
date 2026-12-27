import bpy as b, sys, pathlib, numpy as np
from mathutils import Vector as V
s=b.context.scene;w=pathlib.Path(__file__).resolve().parents[1]/'work/walk6'
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.render.use_persistent_data=True
s.cycles.samples=6
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
folder=w/'step';folder.mkdir(exist_ok=True)
track=s.camera;cam=track.copy();cam.animation_data_clear();s.collection.objects.link(cam);s.camera=cam
old=b.data.objects['卖梨人 · 全身骨架'];new=b.data.objects['H3.5 · 步行骨架']
for i in list(dict.fromkeys([26,5,50,*range(72)])):
 path=folder/f'{i:04d}.jpg'
 if path.exists():continue
 feet=i<72
 f=(8 if feet else 72)+(i if feet else i-72)*.5
 s.frame_set(int(f),subframe=f%1.)
 scale=2.08 if feet else 2.67
 old.location.x=-scale/4;new.location.x=scale/4
 cam.data.ortho_scale=scale
 cam.location=track.location.copy();cam.location.z=.80 if feet else 1.53
 target=cam.location.copy()
 target.y+=7.1
 target.z=.44 if feet else 1.137
 if not feet:cam.location.x-=.081;target.x-=.081
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(path)
 b.ops.render.render(write_still=True)

