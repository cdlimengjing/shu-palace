assert 'skip' in args
cam=S.camera;cam.animation_data_clear();cam.data.animation_data_clear()
for f,p,q,lens in [(8,(17.801,-254.381,1.995),(12.51,-248.98,2.11),36),(67,(14.683,-252.057,2.467),(12.523,-249.251,2.701),44),(112,(12.55,-254.638,1.57),(12.52,-249.0,2.11),28)]:
 cam.location=p;point(cam,q);cam.data.lens=lens;cam.data.dof.focus_distance=(V(p)-V(q)).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
