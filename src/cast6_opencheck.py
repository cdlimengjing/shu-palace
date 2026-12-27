import bpy as b, json, numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1]
plan=json.loads((w/'work/cast6/city/plan.json').read_text('utf8'))
rows=json.loads((w/'work/cast5/roles.json').read_text('utf8'))
print(type(rows),str(rows)[:145],flush=True)
crowd=dict((r[0],r[2]) for r in rows if r[0] in plan['actors'])
crowd.update((q['name'],q['rig'])for q in plan['route'] if q['name'] in plan['actors'])
assert len(crowd)==81
cols=sorted(set(crowd.values()))
with b.data.libraries.load(str(w/'锦城雨歇·第五版群像·分色.blend'))as (src,ld):
 assert set(cols)<=set(src.collections)
 ld.collections=cols[:]
s=b.context.scene;rigs={}
for k,c in zip(cols,ld.collections):
 r=next(o for o in c.objects if o.type=='ARMATURE')
 s.collection.objects.link(r)
 rigs[k]=r
log={k:[] for k in cols}
for f in range(1347,1372):
 s.frame_set(f)
 for k,r in rigs.items():log[k].append([*r.pose.bones['Foot.R'].head,*r.pose.bones['Foot.L'].head])
out={n:np.ptp(log[k],axis=0).round(5).tolist()for n,k in crowd.items()}
(w/'work/cast6/city/ankles.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print(len(out),np.min(list(out.values()),axis=0))
assert all(d[1]>.22 and d[4]>.22 for d in out.values())
with b.data.libraries.load(str(w/'阶段交付/六代群像/平地试走·动作库.blend')) as (src,ld):ld.actions=list(src.actions)
assert len(ld.actions)==22 and all(a['角色位']for a in ld.actions)
print('QA passed',flush=True)
