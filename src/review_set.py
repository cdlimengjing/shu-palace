"""Verify packed scene and camera tracks. Also checks for unassigned face slots near the lens."""
from pathlib import Path
import os,sys,json,math,bpy as b,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=b.data;S=b.context.scene;root=Path(__file__).resolve().parents[1];os.chdir(root)
exec(compile((root/'src/inspect_blend.py').read_text(encoding='utf8'),'inspect_blend.py','exec'),globals())
S.frame_set(50)
issues=[]
for me in D.meshes:
 if me.users and (not len(me.materials) or any(not m for m in me.materials)):
  n=np.zeros(len(me.polygons),dtype='i');me.polygons.foreach_get('material_index',n)
  failed=[int(i) for i in np.unique(n) if i>=len(me.materials) or not me.materials[i]]
  if failed and np.isin(n,failed).any():
   issues.append([me.name,int(np.isin(n,failed).sum()),failed])
print('unassigned materials',issues[:32],len(issues),flush=True)
paths=json.loads((root/'records/extra_cameras.json').read_bytes())
shotlist=json.loads((root/'records/takes.json').read_bytes())
assert all(len(paths[key])==sz for key,l,sz,of,no,*ext in shotlist if len(ext) and ext[0] is not None)
trees=[]
for o in S.objects:
 if o.type!='MESH' or o.hide_render or o.parent or not o.users_collection:continue
 code=o.users_collection[0].name[:2]
 if not (code in ('01','02','04','08','18','22','23','25','33','34','35','36') or code=='10' and '木柱' in o.name):continue
 if o.name.startswith(('细雨','街沿','飞鸟','前殿 · 气','盏上','陶肆 · 正在','通袖','五指')):continue
 if not o.data.polygons:continue
 inv=o.matrix_world.inverted_safe()
 corners=np.array([(o.matrix_world@V(c))[:] for c in o.bound_box])
 lo,hi=corners.min(0),corners.max(0)
 ropes={}
 for key,track in paths.items():
  if not track:continue
  vs=np.array(track)[:,1:4]
  if np.any((vs.max(0)<lo-.41)|(vs.min(0)>hi+.41)):continue
  ropes[key]=track
 if not ropes:continue
 m=o.data;tree=BVHTree.FromPolygons([v.co for v in m.vertices],[t.vertices[:] for t in m.polygons])
 trees.append((o.name,tree,inv,ropes))
print('obstacle nodes',len(trees),flush=True)
checks={}
for key,track in paths.items():
 if not track:continue
 nearest=(99,None,None);sight=(999,None,None);collision=[];last=None
 for row in track:
  f=row[0];p=V(row[1:4]);direction=V(row[4:7]);end=p+direction*1.245
  for name,tree,inv,ropes in trees:
   if key not in ropes:continue
   loc=inv@p
   pt=tree.find_nearest(loc,.274)
   if pt[0] is not None:
    dist=(inv.inverted()@pt[0]-p).length
    if dist<nearest[0]:nearest=(round(dist,5),name,f)
   d=inv@end-loc
   hit=tree.ray_cast(loc,d.normalized(),d.length)
   if hit[0] is not None:
    dist=(inv.inverted()@hit[0]-p).length
    if dist<sight[0]:sight=(round(dist,5),name,f)
   if last:
    d=inv@last-loc
    if d.length>1e-6 and tree.ray_cast(loc,d.normalized(),d.length)[0] is not None:collision.append((f,name))
  last=p
 checks[key]=dict(nearest=nearest if nearest[1] else None,view=sight if sight[1] else None,crossed=collision)
 print(key,nearest,sight,len(collision),flush=True)
(root/'records/camera_test.json').write_text(json.dumps(dict(static_objects=len(trees),tracks=checks,material_issues=issues),ensure_ascii=False,indent=1),encoding='utf8')
print('CONFIRMED',len(checks),sum(map(len,(c['crossed'] for c in checks.values()))),'geometry crossings',flush=True)
del trees
exec(compile((root/'src/survey_web.py').read_text(encoding='utf8'),'survey_web.py','exec'),globals())
