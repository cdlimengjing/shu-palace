"""Bake and audit a walk-only action library independent of cast mesh identity."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
rows=json.loads(D.texts['五代·roles.json'].as_string())
assert len(rows)==1059
run('cast6_stride')
dst=root/'阶段交付/六代群像'
motions=set()
for name,inst,coll,lo,hi,speed,rate,lod in rows:
 ob=D.objects[inst]
 if not ob.get('试走迁移'):continue
 rig=next(r for r in ob.instance_collection.objects if r.type=='ARMATURE')
 act=rig.animation_data.action
 assert act not in motions
 act.name='试走 · '+name
 act['角色位']=name
 act['步态来源']='H3.5 / WBDS 31C + 31S, C. Fukuchi, R. Fukuchi and M. Duarte, CC BY 4.0 doi:10.6084/m9.figshare.5722711.v6'
 motions.add(act)
 for suf in ('.L','.R'):
  cs=[c for l in act.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==rig.animation_data.action_slot_handle for c in bag.fcurves if c.data_path=='pose.bones["Foot'+suf+'"].rotation_quaternion']
  assert len(cs)==4 and all(len(c.keyframe_points)==hi-lo+1 for c in cs)
  q=np.array([[p.co.y for p in c.keyframe_points] for c in cs]).T
  assert abs(np.linalg.norm(q,axis=1)-1).max()<.0001
  assert (q[1:]*q[:-1]).sum(1).min()>.83
note('WALKS',len(motions))
assert motions
D.libraries.write(str(dst/'平地试走·动作库.blend'),motions,fake_user=True,compress=True)
