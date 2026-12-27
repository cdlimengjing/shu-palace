import sys,json, numpy as np
if 'export' in sys.argv:import bpy as b
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'work/triposr/v4Final'
if 'bpy' in sys.modules and 'export' in sys.argv:
 arm=b.data.objects['卖梨人 · 全身骨架'];scene=b.context.scene;values=[]
 for side in ['L','R']:
  for md in b.data.objects['手 · 五指.'+side].modifiers:md.show_viewport=False
 for f in range(1,145):
  scene.frame_set(f);dg=b.context.evaluated_depsgraph_get()
  for side in ['L','R']:
   o=b.data.objects['手 · 五指.'+side].evaluated_get(dg)
   pts=np.empty((1749,3),'f');o.data.vertices.foreach_get('co',pts.ravel())
   m=np.asarray(arm.matrix_world.inverted()@o.matrix_world)
   values.append((pts@m[:3,:3].T+m[:3,3])[:,[0,2,1]]*[1,1,-1])
 np.array(values,'<f4').tofile(out/'hands-blender.bin')
else:
 from scipy.spatial import cKDTree
 v1,v2=[np.fromfile(out/('hands-'+src+'.bin'),'<f4').reshape(288,1749,3)for src in ('blender','three')]
 errs=[max(cKDTree(a).query(b)[0].max(),cKDTree(b).query(a)[0].max())for a,b in zip(v1,v2)]
 res=dict(frames=144,vertices_per_hand=1749,locations=v1.size//3,max_gap_mm=max(errs)*1000,peak_frame=int(np.argmax(errs)//2)+1)
 print(res)
 (out/'wrist-check.json').write_text(json.dumps(res,indent=2))
