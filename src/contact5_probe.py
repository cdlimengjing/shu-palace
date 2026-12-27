"""Measure the actual subdivided hands against the carried object at exposure."""
from mathutils.bvhtree import BVHTree
def measure_contact(i):
 g=C.evaluated_depsgraph_get()
 def shape(o,world):
  a=o.evaluated_get(g);m=a.data
  xyz=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',xyz.ravel())
  T=np.asarray(world@a.matrix_world)
  v=xyz@T[:3,:3].T+T[:3,3]
  return BVHTree.FromPolygons(v.tolist(),[q.vertices[:] for q in m.polygons]),v
 for h,prop,actor,fore,axis,wrist in checks:
  inv=prop.evaluated_get(g).matrix_world.inverted()
  board,_=shape(prop,inv)
  hand,v=shape(h,inv)
  overlap=len(board.overlap(hand))
  if overlap:
   pairs=board.overlap(hand)
   m=h.evaluated_get(g).data
   verts=v[list(set(n for a0,b0 in pairs for n in m.polygons[b0].vertices))]
   note('CLASH',prop.name,len(verts),verts.min(0).round(5),verts.max(0).round(5), 'radius', round(float(np.linalg.norm(verts[:,:2],axis=1).min()),6))
  gap=min((board.find_nearest(t)[3] for t in v),default=100.)
  cuff=inv@actor.evaluated_get(g).matrix_world@fore.evaluated_get(g).matrix_world
  mid=cuff@(wrist+axis*.066)
  dist=float(np.min(np.linalg.norm(v-np.array(mid),axis=1)))
  row=dict(frame=i,hand=h.name,prop=prop.name,crossings=overlap,nearest_mm=round(1000*gap,3),sleeve_center_mm=round(1000*dist,2))
  note('CONTACT QA',row)
  extra=key=='servants' and actor.get('源位','').startswith('61 · ')
  if extra and 'measure' not in args:assert not overlap and gap<.0035,row
  with (out/('umbrella.jsonl' if extra else 'contacts.jsonl')).open('a',encoding='utf8') as fp:fp.write(json.dumps(row,ensure_ascii=False)+'\n')
  assert dist<.04,row
