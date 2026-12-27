import bpy as b,json,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'work/cast5';p.mkdir(exist_ok=True)
data=[]
col={ob:c.name for c in b.data.collections for ob in c.objects}
from collections import Counter
cnt=Counter(o.parent for o in b.context.scene.objects)
for o in b.context.scene.objects:
 data.append([o.name,o.type,o.parent.name if o.parent else '',[col.get(o,'')],cnt[o],o.hide_render,[round(v,3) for v in o.location],len(o.data.vertices) if o.type=='MESH' else 0])
(p/(sys.argv[-1]+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
print('TOTAL',len(data))
