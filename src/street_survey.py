"""Check transformed shop hardware, actors, ground and real anchor coordinates."""
for o in sorted(S.objects,key=lambda o:o.name):
 if o.type!='MESH' or not o.name.startswith(('市招木匾','檐下布幌','沿河木铺','南街 · 补','南街 · 浅','市面铺石','石表 · 桥南','石狮 · 桥南','金水河外 · 驰道','三桥 · 错缝','层土 · 分区','路沟与道牙','宮垣 · 内外城及三桥','三桥细部','过街檐下')):continue
 v=np.array([list(o.matrix_world@V(v)) for v in o.bound_box])
 note('SURVEY',o.name, np.round(v.min(0),4),np.round(v.max(0),4),[s.name for s in o.data.materials],len(o.data.polygons))
 if o.name.startswith('檐下布幌'):
  a=np.array([list(o.matrix_world@v.co) for v in o.data.vertices[:1207]])
  note('AWNING FRONT',a[-71],a[-1])
if 'skip' in args:
 note('MATERIALS',' | '.join(s.name for s in D.materials))
