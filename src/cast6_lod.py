import bpy as b, pathlib
D=b.data;C=b.context;s=C.scene
path=pathlib.Path(__file__).resolve().parents[1]/'work/cast6'
base=D.objects['梨摊主 · 交领衣与全身'];arm=base.parent
arm.animation_data_clear();arm.matrix_world.identity();arm.location=(0,0,0);arm.data.pose_position='REST'
C.view_layer.update()
for level,count in [('中',28500),('远',3550)]:
 p=base.copy();p.data=base.data.copy();s.collection.objects.link(p)
 p.modifiers.clear();p.shape_key_clear();p.parent=None;p.name='坯·'+level
 C.view_layer.objects.active=p
 m=p.modifiers.new('衣褶保形','DECIMATE');m.ratio=count/len(p.data.polygons)
 b.ops.object.modifier_apply(modifier=m.name)
 print(level,len(p.data.vertices),len(p.data.polygons),flush=True)
 parts=[]
 for o in arm.children:
  if o==base:continue
  t=o.copy();t.data=o.data.copy();s.collection.objects.link(t);t.modifiers.clear();t.shape_key_clear()
  t.parent=None;t.matrix_world=o.matrix_world.copy()
  t.vertex_groups.clear();t.vertex_groups.new(name=o.parent_bone).add(list(range(len(t.data.vertices))),1,'REPLACE')
  C.view_layer.objects.active=t
  m=t.modifiers.new('保形','DECIMATE');m.ratio=min(1.,(640 if level=='中' else 120)/sum(len(x.vertices)-2 for x in t.data.polygons))
  b.ops.object.modifier_apply(modifier=m.name);parts.append(t)
 b.ops.object.select_all(action='DESELECT')
 for t in parts:t.select_set(True)
 C.view_layer.objects.active=parts[0];b.ops.object.join();parts[0].name='袖手·'+level
D.libraries.write(str(path/'lod.blend'),{D.objects[k+j] for k in ['坯·','袖手·'] for j in ('中','远')},fake_user=True,compress=True)
