from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
out=root/'work/triposr'/args[0];out.mkdir(exist_ok=True)
unit=D.objects['面部 · 新骨相']
arm=D.objects['卖梨人 · 全身骨架']
gpu()
S.render.use_motion_blur=False;S.render.use_persistent_data=True
S.cycles.samples=24;S.cycles.adaptive_min_samples=9
S.render.resolution_percentage=100;S.render.resolution_x=832;S.render.resolution_y=960
cam=obj('面部校形',D.cameras.new('面部校形'))
S.camera=cam;cam.data.lens=82.;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=10.
for f,angle,tag in [(36,0,'front'),(36,58,'side'),(128,12,'smile')]:
 S.frame_set(f)
 a=unit.matrix_world;mid=a@V((0.,-.042,-.031))
 cam.location=mid+a.to_quaternion()@V((.742*sin(radians(angle)),-.742*cos(radians(angle)),.021))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(mid-cam.location).to_track_quat('-Z','Y')
 cam.data.dof.focus_distance=.691
 S.render.filepath=str(out/(tag+'.png'))
 b.ops.render.render(write_still=True)
