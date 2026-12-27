from pathlib import Path
import bpy as b, sys, json, os
from mathutils import Vector as V
D=b.data;S=b.context.scene;S.frame_set(75)
root=Path(__file__).resolve().parents[1]
g=b.context.evaluated_depsgraph_get()
results={}
for o in S.objects:
 if o.hide_render or o.type not in ('MESH','LIGHT'):continue
 bb=[o.matrix_world@V(x) for x in o.bound_box]
 lo=[min(q[i]for q in bb)for i in range(3)];hi=[max(q[i]for q in bb)for i in range(3)]
 if o.type=='MESH' and (lo[0]>44 or hi[0]<35 or lo[1]>-240 or hi[1]<-251 or lo[2]>3.):continue
 if o.parent and o.type!='LIGHT':continue
 results[o.name]=[list(map(lambda x:round(x,3),v)) for v in (lo,hi)]
print('NEAR',len(results))
for k,vs in results.items():print(k,*vs)
for y in [-249.,-248.,-247.,-246.,-245.,-244.,-243.,-242.,-241.]:
 heights=[]
 for x in [36.,36.5,37.,37.5,38.,38.5,39.,39.5,40.,40.5,41.,41.5,42.,42.5,43.]:
  hit,loc,n,i,ob,tf=S.ray_cast(g,V((x,y,1.92)),V((0.,0.,-1.)),distance=2.8)
  heights.append((round(loc.z,2),ob.name[:4]) if hit else 'x')
 print('ROW',y,heights)

