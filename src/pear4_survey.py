import bpy as b
from mathutils import Vector
D=b.data;a=D.objects['卖梨人 · 全身骨架'];inv=a.matrix_world.inverted()
for o in D.objects:
 if o.name.startswith(('摊头','菜市','fruit_','眸','沿河 · 街光','铺内','雨光','街口')):
  mid=inv@o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8 if o.type=='MESH' else Vector())
  if mid.length<6:print(o.name,tuple(round(x,3)for x in mid),tuple(round(x,3)for x in o.location))
for f in [1,24,44,61,72,81,91,100,110,120,130,144]:
 b.context.scene.frame_set(f);u=inv@D.objects['面部 · 新骨相'].matrix_world
 print('HEAD',f,[round(x,3)for x in u.translation],[round(x,2)for x in u.to_euler()])
