from pathlib import Path
import bpy as b,json,sys,re
D=b.data;root=Path(__file__).resolve().parents[1];work=root/'work/cast5'
def candidate(o):
 return o.name.startswith(('行路 · 衣','内廷 · 远行','东街 · 过客','临铺 · 交易','重殿 · 守门','重殿 · 提盒','重殿 · 传话','重殿 · 捧卷','重殿 · 随从','后殿廊下 · 候值','后殿廊下 · 递送','后殿廊下 · 随侍'))
row={o[0]:o for o in json.loads((work/'cast.json').read_bytes())}
roots=[o for o in D.objects if o.type=='EMPTY' and re.match(r'^((西次间|门里) · )?\d{2,3} · ',o.name) and row[o.name][4]>4]
far=[o for o in D.objects if candidate(o)]
print('COUNT',len(roots),len(far),flush=True)
objs=set(roots+far)
def include(o):
 q=o
 while q:
  if q in roots:return True
  q=q.parent
 return False
for o in D.objects:
 if include(o):objs.add(o)
print('SUBSET',len(objs),flush=True)
for o in objs:
 o['savedname']=o.name
D.libraries.write(str(work/'source.blend'),objs,compress=True)
print('PACKED')
