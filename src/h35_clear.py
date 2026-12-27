import bpy as b, numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work/walk6'
obj=b.data.objects['梨摊主 · 交领衣与全身']
k=obj.shape_key_add(name='右摆 · 让指',from_mix=False)
v=np.empty((len(k.data),3),'f');k.data.foreach_get('co',v.ravel());x,y,z=v.T
m=np.exp(-((x+.227)/.064)**2-((y-.02)/.095)**2-((z-.709)/.115)**2)
v[:,0]+=.014*m
k.data.foreach_set('co',v.ravel())
for f in range(44,57):
 k.value=0. if f in (44,56) else np.exp(-((f-49.9)/2.75)**2)
 k.keyframe_insert('value',frame=f)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
