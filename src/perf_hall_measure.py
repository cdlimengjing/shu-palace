from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
from mathutils.bvhtree import BVHTree
for o in D.collections['33｜西次间书具'].objects:
 if o.type=='MESH' and not o.name.startswith('西次间 · '):note(o.name,len(o.data.vertices),[m.name for m in o.data.materials][:8])
with D.libraries.load(str(root/'work/performance/main8.blend'),link=False,relative=False) as (a,d):
 d.objects=[name for name in a.objects if name.startswith(('前殿 · 屏座书案','丹陛 · ','榻下 · ','前殿 · 门内','屏座 · 级','宝座 · 座基')) and not D.objects.get(name)]
for o in d.objects:S.collection.objects.link(o)
S.frame_set(886)
q=D.objects.get('前殿 · 屏座书案')
if q:
 bvh=BVHTree.FromPolygons([q.matrix_world@v.co for v in q.data.vertices],[f.vertices[:] for f in q.data.polygons])
 for x,y in [(-2.31,i*.15) for i in range(-1,18)]:
  hit=bvh.ray_cast((x,y,4.35),(0,0,-1),1.3)[0]
  note('DAIS',round(y,3),hit.z if hit else '-')
def verts(ob):
 v=np.empty(3*len(ob.data.vertices),'f');ob.data.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
for prefix in ('59 ·','60 ·','62 ·'):
 a=next(o for o in S.objects if o.type=='EMPTY' and o.name.startswith(prefix))
 for f in ([865,916] if prefix!='62 ·' else [1143]):
  S.frame_set(f)
  tray=next((o for o in a.children_recursive if o.name.startswith('茶盘')),None)
  note(a.name,f,tuple(a.matrix_world.translation[:]))
  for o in a.children_recursive:
   if not o.name.startswith(('履','掌','茶盘','腕与里袖','面 · ','交领')):continue
   world=o.matrix_world
   T=np.array(tray.matrix_world.inverted()@world if tray is not None else world)
   v=verts(o)
   p=v@T[:3,:3].T+T[:3,3]
   note('PART',o.name,len(v),o.data.name,'bds',p.min(0).round(4),p.max(0).round(4),'origin',T[:3,3].round(4))
   if tray and o==tray:note('BASE',np.round(np.array(world),4).tolist(),[m.name for m in o.data.materials])
