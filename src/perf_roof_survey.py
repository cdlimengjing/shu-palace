"""Dry inspection of the old backing behind the high-resolution hung clay."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
with D.libraries.load(str(root/'work/performance/main7.blend'),link=False,relative=False) as (a,d):
 names=[n for n in a.objects if '承运殿' in n and ('滴水' in n or '檐' in n or '瓦' in n or '木钉' in n) or '瓦唇' in n or '茶褐微迹' in n or '望板 · 木钉' in n]
 note('NAMES',names[:18])
 d.objects=[name for name in names if '瓦垄' not in name]
for o in d.objects:S.collection.objects.link(o)
S.frame_set(810)
for o in d.objects:
 if not o or o.type!='MESH':continue
 data=o.data
 x=np.empty(len(data.vertices)*3,'f');data.vertices.foreach_get('co',x);a=x.reshape(-1,3)
 T=np.asarray(o.matrix_world);b=a@T[:3,:3].T+T[:3,3]
 note(o.name,o.hide_render,np.round((b.min(axis=0),b.max(axis=0)),3).tolist(),len(b),[m.name for m in data.materials][:16])
 x,y,z=b.T
 candidates=np.where((x>-17.8)&(x<-16.59)&(y<-18.37)&(z>14.1)&(z<15.07))[0]
 if len(candidates):
  note('sample',len(candidates),np.round((b[candidates].min(axis=0),b[candidates].max(axis=0)),3).tolist())
  if '滴水' in o.name:
   q=set(candidates)
   faces=[p for p in data.polygons if p.vertices[0] in q and len(p.vertices)==5]
   for f in faces[:2]:
    note(f.index,'face',np.round(b[list(f.vertices)],4).tolist(),data.materials[f.material_index].name)
   note('faces',len(faces))
  if '木钉' in o.name:note('range',np.round(b[candidates][:6],3).tolist())
