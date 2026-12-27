import bpy as b, numpy as np
for o in b.data.objects['面部 · 新骨相'].children_recursive:
 d=o.data
 print(o.name,o.type,[m.name for m in d.materials] if d else [],[k.name for k in d.shape_keys.key_blocks] if d and hasattr(d,'shape_keys') and d.shape_keys else [],tuple(round(v*1000,1) for v in o.location))
 if o.type=='CURVES':print(len(d.curves),len(d.points),len(d.curves[0].points))

