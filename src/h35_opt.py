from pathlib import Path
import bpy as b,numpy as np
p=Path(__file__).resolve().parents[1]
w=p/'work/walk6'
b.ops.wm.open_mainfile(filepath=str(p/'阶段交付/人物试镜·梨摊/Tripo-H3.5/梨摊主·静态试镜.blend'))
o=b.context.object
b.ops.object.transform_apply(location=True,rotation=True,scale=True)
mesh=o.data
v=np.empty((len(mesh.vertices),3),'f')
mesh.vertices.foreach_get('co',v.ravel())
np.save(w/'orig.npy',v)
print(o.name,len(v),flush=True)
d=o.modifiers.new('精简','DECIMATE');d.ratio=.076;d.use_collapse_triangulate=True
b.ops.object.modifier_apply(modifier=d.name)
print('Simplified',len(o.data.vertices),flush=True)
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.remove_doubles(threshold=.000095);b.ops.object.mode_set(mode='OBJECT')
b.ops.object.shade_smooth()
print('Final',len(o.data.vertices),flush=True)
b.ops.wm.save_as_mainfile(filepath=str(w/'base.blend'))
