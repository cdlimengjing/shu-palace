"""Calibrate visible cornea, gesture and sight line in actor space."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'

b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 names=a.objects
 note('FIND',len(names),[n for n in names if n.startswith(('梳发','市衣','眉','近景','束','通袖','交领','头','须','云隙','目光','过','梨','腕','上身','纱','面 · ','沿河 · 街','光','雨光','指','掌','颈','背','下颌','领'))][:120])
 d.objects=[name for name in names if name.startswith((actor,'换重 · '+actor,'面 · '+actor[5:],'面 · 问价','梨三枚','梳发 · 果摊主人','梳发 · 捧卷过廊','通袖 · ','交领','衣裾','镜 · '+key,'目光 · '+actor,'雨光入棚','沿河 · 街光','云隙东光'))]
 d.worlds=[n for n in a.worlds if '天青' in n]
for ob in list(D.objects):S.collection.objects.link(ob)
C.view_layer.update()
for ob in D.objects[actor].children_recursive:
 note('OB',ob.name,ob.parent.name,ob.hide_render,(len(ob.data.vertices),[mat.name for mat in ob.data.materials],[(m.type,getattr(m,'render_levels','')) for m in ob.modifiers]) if ob.type=='MESH' else '-')
note('WORLD',[w.name for w in d.worlds])
