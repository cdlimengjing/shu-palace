"""Section through the great hall at desk, eye and lintel levels, in metres."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
S.frame_set(814)
kinds={o:g.name[:3].rstrip('｜') for g in D.collections for o in g.objects}
out={};names={}
for ob in S.objects:
 if ob.type!='MESH':continue
 g=kinds.get(ob,'');n=ob.name
 if g[:2] not in ('02','03','23','08','10','35','49','33','41','42','19','17','16','37','48'):continue
 a=np.asarray(ob.matrix_world);p=a[:3,3]
 bb=np.asarray(ob.bound_box)@a[:3,:3].T+p
 x,y,z=bb.min(0);u,v,w=bb.max(0)
 if not (x<11 and u>-53 and y<38 and v>-22 and w>.06 and z<8.5):continue
 me=ob.data
 co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
 pts=co@a[:3,:3].astype('f').T+p.astype('f')
 tri=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',tri.ravel())
 face=pts[tri];mi=np.empty(len(tri),'i');me.loop_triangles.foreach_get('material_index',mi)
 l=face.min(1);r=face.max(1)
 sel=(l[:,0]<10)&(r[:,0]>-53)&(l[:,1]<38)&(r[:,1]>-22)&(l[:,2]<8.6)
 if not sel.any():continue
 k=str(len(out)//2)
 out[k]=face[sel];out[k+'m']=mi[sel]
 names[k]=[g,n,[m.name for m in me.materials if m],*bb.min(0).round(3).tolist(),*bb.max(0).round(3).tolist()]
np.savez_compressed(root/'work/chamber.npz',**out)
(root/'work/chamber.json').write_text(json.dumps(names,ensure_ascii=False),encoding='utf-8')
for i in (700,746,767,812,849,888,925):
 S.frame_set(i);o=D.objects['58 · 捧卷过廊']
 print(i,o.matrix_world.translation[:],o.rotation_euler[:])
print('CHAMBER',len(names),sum(len(q) for q in out.values())//2)
