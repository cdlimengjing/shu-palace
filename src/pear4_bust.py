"""Paired head tests. Keep camera, pose of head, backdrop and lighting fixed."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
out=root/'work/triposr'/args[0];out.mkdir(exist_ok=True)
unit=D.objects['面部 · 新骨相']
out=out/'faceclip';out.mkdir(exist_ok=True)
arm=D.objects['卖梨人 · 全身骨架']
live=set([arm,*arm.children_recursive])
D.batch_remove(ids=[o for o in D.objects if o not in live])
S.world=D.worlds.new('冷灰');S.world.color=(.057,.069,.076)
D.orphans_purge(do_recursive=True)
S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=8
S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False
S.render.use_motion_blur=False;S.render.use_persistent_data=True
S.cycles.samples=12;S.cycles.adaptive_min_samples=6
S.render.resolution_percentage=100;S.render.resolution_x=864;S.render.resolution_y=864
cam=obj('面部校形',D.cameras.new('面部校形'))
S.camera=cam;cam.data.lens=82.;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=13.
origin=(0,0,-.045)
light('天窗',(-.684,-.763,.611),origin,55.,.88,(1.,.869,.747))
light('漫反射',(.792,-.721,.126),origin,14.,1.16,(.745,.886,1.))
light('轮廓',(.394,.582,.473),origin,57.,.657,(1.,.867,.731))
light('眼神',(-.131,-.681,.087),origin,1.33,.152,(.796,.90,1.))
# Follow the torso, preserving head orientation and small weight shifts
# in the same inertial reference for all frames.
arm.matrix_world=Matrix.Identity(4)
track=[]
for f in range(63,145):
 S.frame_set(f);C.view_layer.update()
 track.append(unit.matrix_world.translation.copy())
cam.data.lens=79.
for f in range(73,145):
 S.frame_set(f)
 a=f-63
 anchor=sum([track[min(a+t,len(track)-1)] for t in range(-5,6)],V((0.,0.,0.)))/11.
 anchor.z=1.583
 arm.matrix_world=T0=Matrix.Translation(-anchor)
 C.view_layer.update()
 mid=V((-.016,-.026,-.036))
 cam.location=mid+V((.167,-.998,.043))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(mid-cam.location).to_track_quat('-Z','Y')
 cam.data.dof.focus_distance=(unit.matrix_world@V((.0,-.091,.0))-cam.location).dot((mid-cam.location).normalized())
 S.render.filepath=str(out/f'{f:04d}.png')
 b.ops.render.render(write_still=True)
