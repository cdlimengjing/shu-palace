"""Report stored stone islands, normals, transforms and rail line before conservation.""" 
def inspect_quay():
 from collections import Counter
 for k in ['三桥 · 错缝桥面','金水河外 · 驰道','三桥细部','宮垣 · 内外城及三桥','沿河木铺 · 1','沿河木铺 · 0','石狮 · 桥南.001']:
  o=D.objects[k];me=o.data
  xy=np.array([v.co[:] for v in me.vertices])
  face=np.array([p.center[:] for p in me.polygons])
  note(k,len(me.vertices),len(me.polygons),me.users,o.location[:],o.scale[:],list(o.modifiers),[m.name for m in me.materials],dict(Counter(p.material_index for p in me.polygons)))
  if k in ['三桥 · 错缝桥面','金水河外 · 驰道']:
   note(k,'first',np.round(xy[:25],4))
   for j in range(len(me.materials)):
    a=face[np.array([p.material_index==j for p in me.polygons])]
    if len(a)>0:note('SLOTS',j,len(a),np.min(a,0),np.max(a,0))
  if k in ['三桥细部','宮垣 · 内外城及三桥']:
   near=xy[(xy[:,0]>13)&(xy[:,0]<24)&(xy[:,1]<-209)&(xy[:,1]>-230)&(xy[:,2]>.48)]
   note('RAIL',k,Counter(near[:,0].round(3)).most_common(22),Counter(near[:,2].round(3)).most_common(22))
  if '沿河木铺' in k:
   for j,m in enumerate(me.materials):
    a=face[np.array([p.material_index==j for p in me.polygons])]
    if len(a)>0:note(k,'SHOP',j,m.name,len(a),np.min(a,0),np.max(a,0))
inspect_quay()
