import bpy as b,pathlib,numpy as np,json
root=pathlib.Path(__file__).resolve().parents[1]
s=b.context.scene;D=b.data
with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'))as (a,ld):ld.objects=['V5 · 58 · 捧卷过廊']
o=ld.objects[0];s.collection.objects.link(o);s.collection.objects.link(o.parent)
rig=next(t for t in o.instance_collection.objects if t.type=='ARMATURE')
take=next(v for v in json.loads((root/'records/takes.json').read_bytes())if v[0]=='column')
print(take[:5],o.parent.name)
for f in range(0,96,2):
 s.frame_set(take[3]+f)
 def loc(n):return rig.pose.bones[n].head
 def fmt(v):return ','.join('%d'%round(k*1000)for k in v)
 def point(n):return fmt(o.matrix_world@loc(n))
 print(f+1,fmt(o.matrix_world.translation),fmt(loc('Hips')),fmt(loc('Chest')),fmt(loc('Shin.L')),fmt(loc('Shin.R')),point('Foot.L'),point('Foot.R'),flush=True)
print(o.matrix_world)
for n in rig.data.bones:print(n.name,fmt(n.head_local),fmt(n.tail_local))
