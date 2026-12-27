"""Two groups in a tracking camera. Retime the entire rig, including root motion and foot contacts."""
import bpy as b, sys, pathlib, numpy as np
from mathutils import Vector as V
s=b.context.scene;w=pathlib.Path(__file__).resolve().parents[1]/'work/cast6/reel';w=w.parent/'ind/reel' if 'independent' in sys.argv else w
w.mkdir(exist_ok=True)
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.render.use_persistent_data=True;s.cycles.samples=10 if 'independent' in sys.argv else 6
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.render.resolution_x=1920;s.render.resolution_y=1080
track=s.camera;cam=track.copy();cam.animation_data_clear();s.collection.objects.link(cam);s.camera=cam
rigs=sorted([p for p in s.objects if p.type=='ARMATURE'],key=lambda t:t.location.x);assert len(rigs)==6
for j,r in enumerate(rigs):
 for o in [r]+[t.data.shape_keys for t in r.children if t.data.shape_keys]:
  if not o.animation_data or not o.animation_data.action:continue
  ad=o.animation_data;slot=ad.action_slot_handle;ad.action=ad.action.copy();ad.action_slot_handle=slot
  speed=[1,.872,1.076,1.043,.902,.961][j]
  lag=[0,5,1,2,7,3][j]
  for la in ad.action.layers:
   for st in la.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for p in fc.keyframe_points:
       for t in (p.co,p.handle_left,p.handle_right):t.x=1+(t.x-1-lag)/speed
      fc.update()
 r.location.x=(j%3-1)*1.21
for part in (0,1):
 for j,r in enumerate(rigs):
  for o in r.children:o.hide_render=part!=j//3
 cam.data.ortho_scale=3.91
 for f in ([1,36,64,96] if 'proof' in sys.argv else range(1,97)):
  path=w/f'{part*96+f:04d}.jpg'
  if path.exists():continue
  s.frame_set(f)
  active=rigs[3*part:3*part+3]
  center=sum((r.matrix_world@r.pose.bones['Hips'].head for r in active),V())/3.
  cam.location=(center.x,center.y-7.1,1.45)
  cam.rotation_euler=(V((center.x,center.y,.875))-cam.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(path)
  b.ops.render.render(write_still=True)
