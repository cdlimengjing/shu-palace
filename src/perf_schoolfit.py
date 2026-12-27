"""Audit actual deformed meshes of the new schools AND the two older carp.
Only the small fish, stems and bed need to be resident. No renderer involved."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
from mathutils.bvhtree import BVHTree
from itertools import combinations
out=root/'work/performance'
with D.libraries.load(str(out/'pool.blend'),link=False) as (a,d):
 d.objects=[n for n in a.objects if n.startswith(('苑 · 水下游鱼','池鱼 · ')) or n in ('苑 · 沉砂卵石与藻','苑 · 含苞','苑 · 风翻荷叶.012','苑 · 余荷.007','苑 · 风翻荷叶','苑 · 余荷')]
for ob in d.objects:S.collection.objects.link(ob)
S.frame_set(1009)
fish=sorted([o for o in d.objects if o.name.startswith(('池鱼 · ','苑 · 水下游鱼'))],key=lambda o:o.name)
note('FISH',len(fish),[(o.name,tuple(round(x,3) for x in o.location)) for o in fish if o.name.startswith('苑')])
assert len(fish)>=28
plants=[o for o in d.objects if o.name.startswith(('苑 · 含苞','苑 · 风翻荷叶','苑 · 余荷'))]
bed=D.objects['苑 · 沉砂卵石与藻']
run('perf_pooldetails')
if 'depth' in args:run('perf_depth')
def bounds(o,g):
 ob=o.evaluated_get(g);m=ob.matrix_world
 a=np.array([m@V(c) for c in ob.bound_box],dtype=np.float64)
 return a.min(0),a.max(0)
def mesh_tree(o,g):
 ob=o.evaluated_get(g)
 return BVHTree.FromObject(ob,g) if ob.matrix_world==Matrix.Identity(4) else transformed(ob)
def transformed(ob):
 me=ob.to_mesh();me.transform(ob.matrix_world)
 v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
 me.calc_loop_triangles()
 t=np.empty((len(me.loop_triangles),3),dtype='i');me.loop_triangles.foreach_get('vertices',t.ravel())
 tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
 ob.to_mesh_clear()
 return tree
hits=[];tested=0
# The bed is rigid and is much deeper than either school.
bedTree=None;times=np.arange(1008.5,1053.,.5)
if 'shutter' in args:times=np.array([f+u for f in range(1009,1053) for u in (-.195,.0,.195)])
for sample in times:
 f=int(sample);S.frame_set(f,subframe=float(sample-f));g=C.evaluated_depsgraph_get()
 rect={o:bounds(o,g) for o in fish+plants+[bed]}
 cache={}
 def tree(o):
  global bedTree
  if o==bed:
   if bedTree is None:bedTree=mesh_tree(o,g)
   return bedTree
  if o not in cache:cache[o]=mesh_tree(o,g)
  return cache[o]
 for u,v in list(combinations(fish,2))+[(o,p) for o in fish for p in plants+[bed]]:
  if np.any(rect[u][0]>rect[v][1]) or np.any(rect[v][0]>rect[u][1]):continue
  clash=tree(u).overlap(tree(v));tested+=1
  if clash:hits.append([sample,u.name,v.name,len(clash)])
note('EXACT PAIRS',tested,'HITS',len(hits),hits[:15])
report=dict(objects=len(fish),samples=len(times),start=times[0],end=times[-1],pairs=tested,contacts=hits)
(out/('carp-fit-'+args[0]+'.json')).write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
note('DONE')
