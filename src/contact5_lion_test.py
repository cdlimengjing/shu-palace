"""Run in Blender background with no render engine. Load only relevant crossing participants."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
rows=json.loads((root/'work/cast5/roles.json').read_bytes())
selected={x[1] for x in rows if x[0].startswith(tuple('%02d · '%n for n in (*range(16,29),*range(34,42),*range(115,125))))}
with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'),link=False,relative=False) as (a,d):
 d.objects=[name for name in a.objects if name in selected or name.startswith(('油伞 · 三十二骨','换重 · ','布包','掌.')) or name=='镜 · lion']
for source_item in d.objects:
 if source_item.name not in S.objects:S.collection.objects.link(source_item)
 if source_item.parent and source_item.parent.name not in S.objects:S.collection.objects.link(source_item.parent)
S.timeline_markers.clear()
S.camera=D.objects['镜 · lion']
C.view_layer.update()
run('contact5_lion_cast')
g=C.evaluated_depsgraph_get()
from bpy_extras.object_utils import world_to_camera_view
for f in [8,67,127]:
 S.frame_set(f)
 for o in list(lion_people.values())+[D.objects[x] for x in selected if x.startswith('V5 · 1') and len(x.split(' · ')[1])==3]:
  pos=o.matrix_world@V((0,0,1.52))
  a=world_to_camera_view(S,S.camera,pos)
  note('ACTOR',f,o.name,'%.3f %.3f'%(pos.x,pos.y),int(a.x*1920),int((1-a.y)*1080),[x.name for x in o.parent.children_recursive if x.name.startswith(('油伞','布包'))])
if '--' in sys.argv and 'check' in sys.argv:run('contact5_lion_probe')
note('DONE')
