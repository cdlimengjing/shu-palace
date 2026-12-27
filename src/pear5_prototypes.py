"""Create both resolutions from exactly the same bound garment and head."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
dest=root/'work/cast5';dest.mkdir(exist_ok=True)
arm=D.objects['卖梨人 · 全身骨架'];head=D.objects['面部 · 新骨相']
allparts=[arm,*arm.children_recursive]
arm.animation_data_clear();arm.matrix_world=Matrix.Identity(4)
arm.data.pose_position='REST'
for o in allparts:
 if o==arm:continue
 if o.name.startswith('眸'):
  o.animation_data_clear();o.rotation_euler=(0,0,0)
 if o.type=='MESH' and o.data.shape_keys:
  o.data.shape_keys.animation_data_clear()
  for k in o.data.shape_keys.key_blocks[1:]:k.value=.41 if k.name=='指尖内收' else 0
 for m in o.modifiers:
  if m.type in ('SUBSURF','SOLIDIFY','ARMATURE'):m.show_viewport=False
S.frame_set(1);C.view_layer.update()
for o in allparts:print('part',o.name,o.parent_bone,len(o.data.vertices) if o.type=='MESH' else 0,flush=True)
darm=arm.copy();darm.data=arm.data.copy();darm.name='V5·远景骨架';S.collection.objects.link(darm)
parts=[]
for o in allparts:
 if o.type!='MESH':continue
 k=o.name
 if not k.startswith(('TripoSR','刘记 · 梨','发 · 束髻','发 · 盘髻','右衽 · 外','手 · 五指','束腰 · 折带','布鞋 · 层底')):continue
 p=o.copy();p.data=o.data.copy();S.collection.objects.link(p);p.parent=None;p.matrix_world=o.matrix_world.copy()
 p.modifiers.clear();p.shape_key_clear()
 if o.parent_bone or o.parent==head:
  p.vertex_groups.clear()
  p.vertex_groups.new(name=o.parent_bone or 'Head').add(list(range(len(p.data.vertices))),1.,'REPLACE')
 C.view_layer.objects.active=p
 m=p.modifiers.new('同源减面','DECIMATE');m.ratio=min(1.,(1840 if k.startswith('TripoSR') else 360 if k.startswith('刘记') else 180 if '髻' in k else 120)/max(1,sum(len(q.vertices)-2 for q in p.data.polygons)))
 b.ops.object.modifier_apply(modifier=m.name)
 # Preserve simple material colors in the long lens where texture evaluation is wasted.
 for i,mat in enumerate(p.data.materials):
  n='远景·'+mat.name
  if n not in D.materials:
   a=Shader(n,('29201b' if k.startswith('发') else '9e6d50' if k.startswith('刘记') else mat.diffuse_color[:3]),.71)
  p.data.materials[i]=D.materials[n]
 parts.append(p)
b.ops.object.select_all(action='DESELECT')
for p in parts:p.select_set(True)
C.view_layer.objects.active=next(p for p in parts if p.name.startswith('TripoSR'))
b.ops.object.join()
p=C.active_object;p.name='V5·同源远景';p.parent=darm
m=p.modifiers.new('全身骨架','ARMATURE');m.object=darm;m.use_deform_preserve_volume=True
print('FAR',len(p.data.vertices),len(p.data.polygons),p.matrix_basis)
for o in allparts:
 for m in o.modifiers:m.show_viewport=True
for a in [arm,darm]:
 a.data.pose_position='POSE'
 for pb in a.pose.bones:pb.matrix_basis=Matrix.Identity(4)
for o in [*allparts,darm,p]:o['v5part']=o.name
D.libraries.write(str(dest/'母版.blend'),set([*allparts,darm,p]),fake_user=True,compress=True)
print('SUCCESS')
