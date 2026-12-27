from pathlib import Path
import bpy as b,json,collections,numpy as np
s=b.context.scene;d=b.data
rows=json.loads(s['群像分配']);r5=json.loads(d.texts['五代·roles.json'].as_string());assert len(rows)==len(r5)==1059
instances={q.get('源位'):q for q in s.objects if '六代体貌'in q}
assert len(instances)==1059
for n,kind,level,collection in rows:
 o=instances[n];assert o.instance_collection.name==collection and o['六代体貌']==kind
 rig=next(t for t in o.instance_collection.objects if t.type=='ARMATURE')
 bodies=[t for t in o.instance_collection.objects if t.get('六代部件','').startswith('六代·')]
 assert len(bodies)==1 and bodies[0].modifiers[-1].object==rig
 assert rig.animation_data.action and len(rig.pose.bones)==20
 assert bodies[0].data.attributes.get('dye') and bodies[0].data.attributes.get('cloth')
 if level=='近':assert all(fc.is_valid for fc in bodies[0].data.shape_keys.animation_data.drivers)
print('VERIFIED',len(rows),collections.Counter(r[1] for r in rows),flush=True)
for k in ('01 · 挑菜入市','05 · 果摊主人','58 · 捧卷过廊','62 · 后随侍女'):
 o=instances[k];r=next(t for t in o.instance_collection.objects if t.type=='ARMATURE');lo,hi=r.animation_data.action.frame_range
 p=[]
 for t in (lo+10,lo+18,lo+33):
  s.frame_set(int(t));p.append([*o.matrix_world.translation,*r.pose.bones['Hand.R'].head,*r.pose.bones['Foot.L'].head])
 print(k,np.ptp(p,0).round(3),flush=True)
 assert np.max(np.ptp(p,0))>.003
print('ALL PASSED',flush=True)
