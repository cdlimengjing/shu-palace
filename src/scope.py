import bpy as b,os
from mathutils import Vector
from collections import Counter
D=b.data;sc=b.context.scene
sc.frame_set(1009)
for o in sc.objects:
 if o.type!='MESH':continue
 if o.name in ('回池 · 水道与桥','池心榭','池心榭 · 木柱') or ('奉茶' in o.name or (o.parent and o.parent.name.startswith('63 ·'))):
  print('OBJ',o.name,len(o.data.polygons),[m.name for m in o.data.materials if m],[(a.type,a.name) for a in o.modifiers],tuple(round(v,3) for v in o.matrix_world.translation))
  if o.name=='回池 · 水道与桥':
   me=o.data
   count=Counter()
   for f in me.polygons:
    c=o.matrix_world@f.center
    if abs(c[0]-152)<2.1 and abs(c[1]-272)<1.25 and abs(c[2])<.51:
     count[me.materials[f.material_index].name]+=1
     if f.normal.z>.8:print('top',f.index,tuple(round(x,3) for x in c),round(f.area,3),me.materials[f.material_index].name,[tuple(round(q,4) for q in o.matrix_world@me.vertices[v].co) for v in f.vertices[:10]])
   print(count)
print('on-axis scan')
dep=b.context.evaluated_depsgraph_get()
for k in [(152.4,271.5,1),(151.98,273.4,1),(154.1,274.1,1),(153.84,272.96,1),(150.78,274.2,1),(151.11,273.45,.42),(151.1,272.7,.45)]:
 ok,loc,normal,idx,o,m=sc.ray_cast(dep,k,(0,0,-1))
 if ok:print('ray',k,tuple(loc),o.name,idx,o.data.materials[o.data.polygons[idx].material_index].name if idx<len(o.data.polygons) else '-')
for a in [1,26,61,89,120]:
 sc.frame_set(1008+a)
 cam=D.objects['镜 · terrace']
 for u in [.38,.44,.48,.56]:
  q=cam.matrix_world.to_quaternion()@Vector((u*36,0,-cam.data.lens))
  ok,loc,n,idx,o,m=sc.ray_cast(dep,cam.matrix_world.translation,q.normalized())
  if ok:print('pillar',a,u,o.name,tuple(round(v,4) for v in loc),o.data.materials[o.data.polygons[idx].material_index].name if idx<len(o.data.polygons) else '-')
print(b.app.version_string)
