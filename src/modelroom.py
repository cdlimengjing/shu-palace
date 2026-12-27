"""Inspect only the practicals for close-up lighting and animation fitting."""
for ob in S.objects:
 if ob.name.startswith(('03 · 蒸饼','05 · 果摊','11 · 陶肆','06 · 问价','63 · 榭下','69 ·','21 ·','63 ·','40 ·','112 ·','109 ·')) or ob.name.endswith(('扫花','捧卷过廊')) and ob.type=='EMPTY':
  note('ACTOR',ob.name)
  for child in ob.children_recursive:
   if child.type!='MESH':continue
   me=child.data
   if child.name.startswith(('通袖','领','交领','五指','面','掌','腕','手指','眉梢')):
    note(child.name,me.users,[m.name for m in me.materials],len(me.vertices),[md.name for md in child.modifiers],len(me.shape_keys.key_blocks) if me.shape_keys else 0)
 if ob.name.startswith(('市肆 · 笼中蒸饼','陶肆 · ','窑口 ·','菜市 · ','食摊','青梨','摊头 · ','所择','手指','果肆 · ','food_')):
  note(ob.name,[m.name for m in ob.data.materials],len(ob.data.vertices),[md.name for md in ob.modifiers])
