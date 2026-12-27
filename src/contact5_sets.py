from pathlib import Path
import bpy as b, json
root=Path(__file__).resolve().parents[1]
items={}
for k in ('servants','column','main8','library','side','terrace','courtyard','market','fruitwide'):
 with b.data.libraries.load(str(root/'work/performance'/(k+'.blend'))) as (a,d):
  items[k]=list(a.objects)
 print(k,len(items[k]),flush=True)
(root/'work/repair5/sets.json').write_text(json.dumps(items,ensure_ascii=False),encoding='utf8')
