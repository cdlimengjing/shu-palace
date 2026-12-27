"""Locate the model's true waterline at the three crossings, in metric world space."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
b.ops.wm.read_factory_settings(use_empty=True); S=C.scene
with D.libraries.load(str(root/'JinCheng-Rroom.blend'),link=False,relative=False) as (a,d):
 names=('宮垣','桥腹 ·','萧墙 ·','金水河 ·','水上残叶','河 ·','沿岸','岸畔','三桥细部','03｜金水三桥','石栏','岸草 · 交错')
 d.objects=[n for n in a.objects if n.startswith(names)]
 (root/'work/river-object-index.json').write_text(json.dumps(dict(objects=list(a.objects),collections=list(a.collections),materials=list(a.materials)),ensure_ascii=False),encoding='utf8')
for o in d.objects:S.collection.objects.link(o)
S.frame_set(241);C.view_layer.update()
from collections import Counter
parts=[];drift=[];info=Counter()
for o in sorted(S.objects,key=lambda o:o.name):
 if o.type!='MESH':continue
 x,y,z=o.matrix_world.translation
 if o.name.startswith(('水上残叶','河 ·')):
  if z< -1:drift.append([o.name,x,y,z,o.rotation_euler.z,max(V(v.co).length for v in o.data.vertices)])
  continue
 me=o.data
 info[o.name.split('.')[0]]+=1
 if info[o.name.split('.')[0]]==1:note(o.name,len(me.vertices),[m.name for m in me.materials][:35],tuple(o.location))
 if o.name.startswith('金水河'):continue
 count=0
 for face in me.polygons:
  pts=[o.matrix_world@me.vertices[i].co for i in face.vertices]
  if not min(p.z for p in pts)<-2.6013<max(p.z for p in pts):continue
  isec=[]
  for a,c in zip(pts,pts[1:]+pts[:1]):
   if (a.z< -2.6013)!=(c.z< -2.6013):
    q=a.lerp(c,(-2.6013-a.z)/(c.z-a.z));isec.append([round(q.x,5),round(q.y,5)])
  if any(-241.8<p[1]<-202.2 and -55<p[0]<56 for p in isec):
   parts.append([o.name,me.materials[face.material_index].name,isec]);count+=1
 if count:note(o.name,'sections',count)
note('FLOATS',len(drift),'sections',len(parts),info)
(root/'work/river-line.json').write_text(json.dumps(dict(lines=parts,drift=drift),ensure_ascii=False),encoding='utf8')
