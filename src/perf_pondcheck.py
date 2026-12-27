"""Close-up continuity. Shadows and simulation are left out of the fit checks.
Read the animated ducks, the collision radii, the stems and the stone bed."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
raw=(src/'paper_rain.py').read_text('utf8')
exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],globals())
key='pool'
out=root/'work/performance'
if 'new' in args:run('perf_pooldetails')
def visible(o):return np.array([o.matrix_world@V(v) for v in o.bound_box])
S.frame_set(1009)
bed=D.objects['苑 · 沉砂卵石与藻']
plants=[o for o in S.objects if o.name.startswith(('苑 · 风翻荷叶','苑 · 含苞','苑 · 余荷')) and o.location.y<257.4 and 162.<o.location.x<166.]
for o in plants:
 p=visible(o)
 note('STOCK',o.name,len(o.data.vertices),np.round(p.min(0),3),np.round(p.max(0),3),len(o.data.shape_keys.key_blocks))
 if '风翻' in o.name:
  ids=[k for k in o.data.polygons if o.data.materials[k.material_index].name.startswith('藕梗')]
  vs=sorted({i for k in ids for i in k.vertices})
  a=np.array([o.data.vertices[i].co[:] for i in vs]).reshape(-1,4,6,3).mean(axis=2)
  note('STEMS',np.round(np.array(o.location)+a[:,-1],4).tolist())
  for m in o.data.materials:note('SHADING',m.name,len(m.node_tree.nodes))
for m in bed.data.materials:
 if m.name.startswith('水下'):note('BED',m.name,len(m.node_tree.nodes))
p=np.array([v.co[:] for v in bed.data.vertices])
note('EXTENTS',p.min(0),p.max(0))
for i,name in enumerate(['麻羽 · 觅食','青首 · 随波','游凫 · 雌02','游凫 · 雌03','游凫 · 雄04','游凫 · 雌05','游凫 · 雄06']):
 ob=D.objects[name];h=next(x for x in ob.children if x.name.startswith('凫首'))
 ls=[]
 for f in range(1048,1132):
  pos=at(h,f)@V((.098,0,-.035))
  if pos.z<-.119:ls.append((f,round(pos.z+.25,4)))
 note('DIP',i,ls)
if 'audit' in args:
 from mathutils.bvhtree import BVHTree
 def geom(o,graph):
  ob=o.evaluated_get(graph);m=ob.to_mesh()
  p=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',p)
  x=np.array(ob.matrix_world)
  v=p.reshape(-1,3)@x[:3,:3].T+x[:3,3]
  tree=BVHTree.FromPolygons(v.tolist(),[q.vertices[:] for q in m.polygons])
  ob.to_mesh_clear()
  return tree
 hits=[]
 fish=[o for o in S.objects if o.name.startswith('池鱼 · 1群')]
 assert len(fish)==10
 for f in range(1009,1054):
  S.frame_set(f);g=C.evaluated_depsgraph_get()
  trunks=[(o,geom(o,g)) for o in plants if o.location.x<165.]
  for obj0 in fish:
   tree=geom(obj0,g)
   for o,vs in trunks:
    clash=vs.overlap(tree)
    if clash:hits.append([f,obj0.name,o.name,len(clash)])
 note('CONTACT',len(hits),hits[:40])
 (out/('swim-audit'+('B' if 'new' in args else 'A')+'.json')).write_text(json.dumps(hits,ensure_ascii=False,indent=1))
note('DONE')
