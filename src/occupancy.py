"""One-metre work raster for coarse roof clearance. It is not a photographic backplate."""
def cast_roofs():
 W,H=1146,1232
 garden=np.zeros((H,W),np.uint8)
 def rect(a,b,c,d,leave=0):
  a=max(0,floor(a+573-leave));b=min(W,ceil(b+573+leave))
  c=max(0,floor(c+490-leave));d=min(H,ceil(d+490+leave))
  if b>a and d>c:garden[c:d,a:b]=1
 b.context.view_layer.update()
 cols={o:col.name[:2] for col in D.collections for o in col.objects}
 for o in S.objects:
  if o.type!='MESH':continue
  code=cols.get(o,'')
  if code in ['02','04'] and o.name!='回池 · 水道与桥':
   vs=[o.matrix_world@V(x) for x in o.bound_box]
   xs,ys,zs=zip(*vs)
   rect(min(xs),max(xs),min(ys),max(ys),.13)
  if code in ('15','27','08','18') and o.name.startswith(('萧墙','联阁','过街檐下','沿河木铺','里巷','曲渠','礼仪庭')):
   m=o.data
   vs=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',vs);vs=vs.reshape((-1,3))
   n=len(m.polygons)
   centers=np.empty(n*3,np.float32);m.polygons.foreach_get('center',centers)
   normals=np.empty(n*3,np.float32);m.polygons.foreach_get('normal',normals)
   ids=np.nonzero((centers[2::3]>1.58)&(np.abs(normals[2::3])>.37))[0]
   for idx in ids:
    q=vs[list(m.polygons[int(idx)].vertices)]
    a1,c1,_=q.min(0);b1,d1,_=q.max(0)
    rect(float(a1),float(b1),float(c1),float(d1),.097)
 def occ(x,y):
  return (-573<=x<573 and -490<=y<742) and garden[int(y+490),int(x+573)]
 return occ
treeblock=cast_roofs()
