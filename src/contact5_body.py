"""Use the evaluated instance in full: check the sleeves, sash, hair and torso against the held load."""
def body_contact(i):
 g=C.evaluated_depsgraph_get()
 h,prop,actor,fore,axis,wrist=checks[-1 if 'lead' in args else 0]
 P=prop.evaluated_get(g);inv=P.matrix_world.inverted()
 def positions(o,M):
  m=o.data
  p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
  T=np.asarray(M);return p@T[:3,:3].T+T[:3,3]
 def tree(o,v,clip=None):
  fs=[q.vertices[:] for q in o.data.polygons]
  return BVHTree.FromPolygons(v.tolist(),fs)
 X=positions(P,Matrix.Identity(4))
 board=tree(P,X);low=X.min(0);high=X.max(0)
 hits={}
 for obj0 in actor.instance_collection.objects:
  if obj0.type!='MESH' or obj0.hide_render:continue
  name=obj0.get('v5part',obj0.name)
  if i==1:note('BODY PART',name,len(obj0.data.vertices))
  skin=obj0.evaluated_get(g)
  M=inv@actor.evaluated_get(g).matrix_world@skin.matrix_world
  v=positions(skin,M)
  if not np.any(((v>=low)&(v<=high)).all(1)):continue
  data=tree(skin,v)
  pairs=board.overlap(data)
  if pairs:
   q=v[list({a for j,n in pairs for a in skin.data.polygons[n].vertices})]
   hits[name]=[len(pairs),q.min(0).round(4).tolist(),q.max(0).round(4).tolist()]
 if hits:note('BODY CLASH',i,hits)
 with (out/'body.jsonl').open('a',encoding='utf8') as fp:fp.write(json.dumps([i,hits],ensure_ascii=False)+'\n')
