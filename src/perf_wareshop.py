"""Dry run only the eave meshes. No full-res lights, city or GPU needed."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
with D.libraries.load(str(root/'work/performance/main7.blend'),link=False,relative=False) as (a,d):
 d.objects=[name for name in a.objects if name.startswith(('缠枝勾头 · 窑口','承运殿 · 十一间 · 下 · 滴水','承运殿 · 十一间 · 下 · 飞檐','望板 · 木钉与椽头'))]
 d.materials=[name for name in a.materials if name.startswith('檐泉 · 折光')]
for o in d.objects:S.collection.objects.link(o)
S.frame_set(810)
out=root/'work/performance/bench/main7';out.mkdir(exist_ok=True,parents=True)
args=['weather','master','kilndark']
run('perf_roof')
parts=[o for o in S.objects if o.name.startswith('水流 · 莲瓣滴水')]
unique=set(o.data for o in parts)
for me in unique:
 bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
 assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
 v=bm.calc_volume(signed=True);bm.free()
 assert .0002<v<.001,v
 note('VARIANT',me.name,len(me.vertices),'clay cc',round(v*1e6,2))
note('TEST WATER',len(parts),len(unique))
