"""Additional independent B-camera stills from the delivered street file."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
assert not list(D.libraries)
assert not [i.name for i in D.images if i.users and not i.packed_file and i.source not in ('GENERATED','VIEWER')]
gpu()
arm=D.objects['卖梨人 · 全身骨架']
out=root/'work/triposr/v3Cuff'
S.render.resolution_percentage=100
S.render.use_motion_blur=False
S.render.use_persistent_data=True
S.cycles.samples=24
S.cycles.adaptive_min_samples=12
S.cycles.adaptive_threshold=.026
S.render.image_settings.file_format='PNG'
cam=obj('特写',D.cameras.new('近景'))
cam.data.clip_start=.025;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
S.camera=cam
for f,n,xyz,bias,focus,lens,aperture,w,h in [
 (125,'welcome',(.42,-2.261,.541),(-.165,-.08,.391),(.02,-.159,.642),60.,7.1,1920,1280),
 (74,'portrait',(.535,-1.19,.635),(.066,-.056,.555),(.051,-.144,.651),81.,6.5,1600,1800)]:
 if f!=125:continue
 S.frame_set(f)
 hip=arm.pose.bones['Hips'].head
 def world(p):return arm.matrix_world@(hip+V(p))
 loc=world(xyz);target=world(bias)
 cam.location=loc;cam.rotation_mode="QUATERNION";cam.rotation_quaternion=(target-loc).to_track_quat("-Z","Y")
 cam.data.dof.aperture_fstop=aperture
 cam.data.dof.focus_distance=(world(focus)-loc).dot((target-loc).normalized())
 cam.data.lens=lens
 S.render.resolution_x=w;S.render.resolution_y=h
 S.render.filepath=str(out/(n+'.png'))
 b.ops.render.render(write_still=True)
S.camera=D.objects['全身 · 跟随']
from bpy_extras.object_utils import world_to_camera_view
bounds=[]
for i in range(1,145):
 S.frame_set(i)
 for d in ['.L','.R']:
  pt=arm.matrix_world@arm.pose.bones['Hand'+d].head
  S.render.resolution_y=1080
  pp=world_to_camera_view(S,S.camera,pt)
  bounds.append((1920*pp.x,1080*(1-pp.y)))
note('RANGE',np.min(bounds,axis=0),np.max(bounds,axis=0))
if 'range' in sys.argv:sys.exit(0)
S.render.use_motion_blur=True;S.cycles.samples=20;S.cycles.adaptive_min_samples=8
S.render.use_border=True;S.render.use_crop_to_border=True
S.render.border_min_x=512/1920;S.render.border_max_x=1344/1920
S.render.border_min_y=1-768/1080;S.render.border_max_y=1-352/1080
for i in range(1,145):
 S.frame_set(i)
 S.render.filepath=str(out/f'{i:04d}.png')
 b.ops.render.render(write_still=True)
