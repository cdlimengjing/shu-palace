"""Paired head tests. Keep camera, pose of head, backdrop and lighting fixed."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
out=root/'work/triposr'/args[0];out.mkdir(exist_ok=True)
unit=D.objects['面部 · 新骨相']
arm=D.objects['卖梨人 · 全身骨架']
live=set([arm,*arm.children_recursive])
D.batch_remove(ids=[o for o in D.objects if o not in live])
S.world=D.worlds.new('冷灰');S.world.color=(.057,.069,.076)
D.orphans_purge(do_recursive=True)
S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=8
S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False
S.render.use_motion_blur=False;S.render.use_persistent_data=True
S.cycles.samples=24;S.cycles.adaptive_min_samples=9
S.render.resolution_percentage=100;S.render.resolution_x=960;S.render.resolution_y=1120
cam=obj('面部校形',D.cameras.new('面部校形'))
S.camera=cam;cam.data.lens=82.;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=13.
origin=(0,0,-.045)
light('天窗',(-.684,-.763,.611),origin,55.,.88,(1.,.869,.747))
light('漫反射',(.792,-.721,.126),origin,14.,1.16,(.745,.886,1.))
light('轮廓',(.394,.582,.473),origin,57.,.657,(1.,.867,.731))
light('眼神',(-.131,-.681,.087),origin,1.33,.152,(.796,.90,1.))
for f,angle,tag in [(36,0,'neutral'),(36,58,'quarter'),(128,12,'greet'),(36,-87,'profile')]:
 arm.matrix_world=Matrix.Identity(4)
 S.frame_set(f);C.view_layer.update()
 a=unit.matrix_world.copy()
 arm.matrix_world=a.inverted()@Matrix.Scale(1.055,4)
 C.view_layer.update()
 mid=V((0.,-.044,-.015))
 cam.location=mid+V((.849*sin(radians(angle)),-.849*cos(radians(angle)),.012))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(mid-cam.location).to_track_quat('-Z','Y')
 cam.data.dof.focus_distance=.795
 S.render.filepath=str(out/(tag+'.png'))
 b.ops.render.render(write_still=True)
