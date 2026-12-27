from mathutils.bvhtree import BVHTree
out=root/'work/repair5/lion-qa'
out.mkdir(parents=True,exist_ok=True)
args=['measure']
run('contact5_lion_hands')
def test():
 def mesh(t,M):
  m=t.data
  pts=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',pts.ravel())
  T=np.asarray(M);v=pts@T[:3,:3].T+T[:3,3]
  tr=np.empty((len(m.loop_triangles),3),np.int32)
  m.loop_triangles.foreach_get('vertices',tr.ravel())
  return BVHTree.FromPolygons(v.tolist(),tr.tolist(),all_triangles=True),v,tr
 names=('发 · 盘髻','刘记 · 梨摊主人','发 · 束髻底层','布 · 挽发','TripoSR','腕与衬袖')
 old=D.objects['V5 · 122 · 桥畔横街']
 lids={n:next(x for x in a.parent.children_recursive if x.name.startswith('油伞')) for n,a in lion_people.items() if n in (17,22,23,27)}
 hits=[];prior=[];tested=0
 for i in ([1,38,60,92,118,120] if 'sample' in sys.argv else range(1,121)):
  S.frame_set(i+7);fit_wrists(i);measure_contact(i)
  g=C.evaluated_depsgraph_get()
  for uid,shade in lids.items():
   t=shade.evaluated_get(g)
   umbrella,vs,tr=mesh(t,Matrix.Identity(4))
   inv=t.matrix_world.inverted()
   for num,a in {**lion_people,122:old}.items():
    T=inv@a.evaluated_get(g).matrix_world
    if T.translation.xy.length>1.3:continue
    for p in a.instance_collection.objects:
     if p.type!='MESH' or p.hide_render or not p.get('v5part','').startswith(names):continue
     body=p.evaluated_get(g)
     tree,points,tri=mesh(body,T@body.matrix_world)
     tested+=1
     overlaps=umbrella.overlap(tree)
     if not overlaps:continue
     intersect=points[tri[[k for j,k in overlaps]].ravel()]
     hit=[i,uid,num,p.get('v5part'),len(overlaps),float(intersect[:,2].max())]
     if num==122:prior.append(hit)
     else:hits.append(hit)
  if i%20==0:note('CHECK',i,tested,len(prior),len(hits),hits[-3:])
 note('UMBRELLA AUDIT',tested,len(prior),len(hits),prior[-3:],hits[-3:])
 (out/'crowd.json').write_text(json.dumps(dict(prior=prior,hits=hits,tested=tested),ensure_ascii=False),encoding='utf8')
test()
