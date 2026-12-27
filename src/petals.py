"""Close foliage in the west aisle. Retain the branch sway, connect the triangles
of each lobed leaf and the strips of each petal, and soften the thin edges."""
def finish_plant():
 targets=[o for o in D.objects if o.name.startswith('庭植 · 芙蓉') and (o.location-V((-34,-47,0))).length<7.5]
 assert targets
 seen={};mates={}
 def newmat(mat,flower):
  if mat in mates:return mates[mat]
  c=mat.copy();c.name='花间 · '+mat.name
  t=Shader('',tree=c.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  obj=t.tex()
  high=t.noise(obj,486 if flower else 375,3.4,.61,.183)
  soft=t.noise(obj,49.71 if flower else 31.93,3.42,.666,.224)
  a=t.bs.inputs['Base Color']
  prior=a.links[0].from_socket
  base=t.mix(1,prior,t.remap(soft,.164,.783,.861,1.125) if flower else t.remap(soft,.184,.786,.745,1.273),'MULTIPLY')
  surface=t.mix(t.remap(high,.553,.827,.00,.151),base,'faede2' if flower else 'aea052')
  t.set('Base Color',surface)
  t.bump(high,.102 if flower else .17,.00034)
  t.set('Roughness',t.remap(high,.241,.752,.457,.791))
  t.set('Specular IOR Level',.256 if flower else .301)
  # Edges remain sharp in silhouette. Within each island use soft normal variation.
  mates[mat]=c
  return c
 for o in targets:
  m=o.data
  if m not in seen:
   q=m.copy();q.name='庑下 · '+m.name
   assert m.shape_keys and q.shape_keys and len(q.shape_keys.key_blocks)==3
   for j,mat in enumerate(list(q.materials)):
    if mat.name.startswith(('叶脉','芙蓉')):
     q.materials[j]=newmat(mat,mat.name.startswith('芙蓉'))
   bm=bmesh.new();bm.from_mesh(q)
   cnt=len(bm.verts)
   bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000002)
   assert len(bm.verts)<cnt-2000
   bm.to_mesh(q);bm.free();q.update()
   assert len(q.shape_keys.key_blocks[0].data)==len(q.vertices)
   assert len(q.shape_keys.animation_data.drivers)==2
   t=np.empty(len(q.vertices)*3,'f');s=np.empty_like(t)
   q.shape_keys.key_blocks[0].data.foreach_get('co',t)
   q.shape_keys.key_blocks[1].data.foreach_get('co',s)
   motion=np.linalg.norm((t-s).reshape(-1,3),axis=1).max()
   assert .001<motion<.1
   seen[m]=q;note('PETAL',q.name,cnt,len(q.vertices),motion)
  o.data=seen[m]
  if (o.location-V((-35.028,-49.154,.55))).length<1.7 or o.location.z>.5:
   mod=o.modifiers.new('软化花冠','SUBSURF');mod.levels=0;mod.render_levels=1;mod.quality=3
 note('PETALS',len(targets),len(seen))
finish_plant()
