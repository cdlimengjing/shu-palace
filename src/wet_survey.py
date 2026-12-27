from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
S.frame_set(1327)
for o in S.objects:
 if o.name.startswith('58 · 捧卷') or o.name.startswith('61 · ') or o.name.startswith('75 · ') or o.name.startswith('01 · 挑菜'):
  print(o.name,[(a.name,round(a.location.z,2)) for a in o.children])
 if o.type!='MESH':continue
 a=np.array(o.matrix_world);pts=np.array(o.bound_box)@a[:3,:3].T+a[:3,3]
 x,y,z=pts.min(0);u,v,w=pts.max(0)
 if x>6 or u<-6 or y>135 or v<129 or w<3.5:continue
 if w>51 and z<-.4:continue
 m=o.data;verts=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',verts.ravel())
 verts=verts@a[:3,:3].T+a[:3,3]
 ok=(np.abs(verts[:,0])<7)&(np.abs(verts[:,1]-132)<3.3)&(verts[:,2]>3.412)
 if not ok.sum():continue
 print(o.name,x,y,z,u,v,w,[c.name for c in m.materials])
 for p in m.polygons:
  if len(p.vertices)!=4:continue
  coords=verts[list(p.vertices)]
  if abs(coords[:,0].mean())<5 and abs(coords[:,1].mean()-132)<3 and 3.92<coords[:,2].mean()<8 and np.ptp(coords[:,0])>4 and np.ptp(coords[:,1])>.24:
   print('SLOPE',p.index,m.materials[p.material_index].name,np.round(coords.min(0),3),np.round(coords.max(0),3))
print('DECK',[(i.name,i.get('after-rain')) for i in D.objects['甬道 · 宫苑铺装'].data.materials])
for n in ['承运殿 · 十一间','端礼门','承运门','池心榭','宫垣 · 内外城及三桥']:
 if D.objects.get(n):print(n,[m.name for m in D.objects[n].data.materials])
