"""Additional independent B-camera stills from the delivered street file."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
assert not list(D.libraries)
assert not [i.name for i in D.images if i.users and not i.packed_file and i.source not in ('GENERATED','VIEWER')]
S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=8
S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False
arm=D.objects['卖梨人 · 全身骨架']
out=root/'work/triposr/v3Final'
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
