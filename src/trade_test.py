"""Test lenses on the workbench only. The production camera is never touched."""
assert 'skip' in args and key=='tradeProof'
cam=S.camera;cam.animation_data_clear();cam.data.animation_data_clear()
for f,p,q,lens in [
 (1,(51.956,-245.451,1.711),(49.685,-247.302,1.952),55),
 (50,(37.44,-245.27,1.788),(36.10,-247.29,1.982),50),
 (99,(35.11,-249.037,2.08),(36.02,-249.30,2.31),45),
 (120,(37.2,-249.039,2.09),(36.03,-249.30,2.31),51)]:
 cam.location=p;point(cam,q);cam.data.lens=lens;cam.data.dof.focus_distance=(V(p)-V(q)).length
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
