"""Layer the fish in depth for the two waterline lenses. In metres.
Each track keeps its heading, speed, tail and the x,y wake in the solver."""
def dive():
 # The larger original carp remain in the lower layer of water beneath
 # the first school. The same offsets apply on either side of the edit.
 corrections={'苑 · 水下游鱼':.125,'苑 · 水下游鱼.001':.085,
              '池鱼 · 1群02':.033,'池鱼 · 1群08':-.011,
              '池鱼 · 2群11':.064,'池鱼 · 2群13':.048,
              '池鱼 · 3群21':.029}
 for name,depth in corrections.items():
  obj=D.objects[name];assert abs(obj.delta_location.z)<.00001
  obj.delta_location.z=-depth
 # Long ribbons in the channel lean back along the bed. Bend only thin
 # water plants, with a circular arc whose tangent is vertical at the root.
 bed=D.objects['苑 · 沉砂卵石与藻'];me=bed.data
 assert bed.matrix_world==Matrix.Identity(4)
 ids=np.array(sorted({v for p in me.polygons if not me.materials[p.material_index].name.startswith('水下碎石') for v in p.vertices}),dtype=int)
 assert len(ids)>0
 coords=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',coords.ravel())
 x,y,z=coords[ids].T
 weight=np.clip((1.02-abs(x-163.34))/.364,0,1)*np.clip((.87-abs(y-255.917))/.37,0,1)
 weight=weight**2*(3.-2.*weight)
 length=np.clip(z+.843,0.,.36)
 k=.135
 shift=weight*k*(1.-np.cos(length/k))
 coords[ids,0]-=.932*shift
 coords[ids,1]+=.362*shift
 coords[ids,2]+=weight*(k*np.sin(length/k)-length)
 me.vertices.foreach_set('co',coords.ravel());me.update()
 note('FISH LAYERS',len(corrections),'REEDS',len(ids),int((weight>.01).sum()))
dive()
