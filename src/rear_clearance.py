"""Vertical ray survey of the actual solid buildings in the four inner courts.
Exclude atmospheric geometry and planting. Origins and surface heights in metres."""
from mathutils.bvhtree import BVHTree
def survey_rear(report=False):
 C.view_layer.update()
 blocks=[]
 groups={o:col.name[:2] for col in D.collections for o in col.objects}
 for ob in S.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  grp=groups.get(ob,'')
  if grp not in ('01','02','03','04','07','08','10','11','12','14','15','23','24','27','36','37') and not ob.name.startswith(('宮垣','宫垣','承运殿 · 十一间','寝殿','后寝','存心殿','圜殿','配殿','萧墙')):continue
  if grp=='37' and not ob.name.startswith(('后殿','坊园')):continue
  if grp=='14' and '川西合院' in ob.name:continue
  if any(a in ob.name for a in ('滴水','木柱','吻脊','瓦垄','飞檐','飞过','飞羽','烟霭')):continue
  a=ob.matrix_world.copy()
  box=np.array([(a@V(p))[:] for p in ob.bound_box])
  low=box.min(axis=0);high=box.max(axis=0)
  if low[0]>54 or high[0]<-54 or low[1]>365 or high[1]<18 or high[2]<-.21:continue
  me=ob.data
  if not len(me.polygons):continue
  if report:note('STRUCTURE',ob.name,grp,len(me.polygons),low.round(1).tolist(),high.round(1).tolist())
  tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
  blocks.append((low,high,a,a.inverted(),tree,ob.name))
 def height(x,y,ceiling=40):
  hits=[]
  for lo,hi,mt,inv,tree,name in blocks:
   if not lo[0]<=x<=hi[0] or not lo[1]<=y<=hi[1]:continue
   q=inv@V((x,y,ceiling));d=inv.to_3x3()@V((0,0,-1))
   p=tree.ray_cast(q,d.normalized())[0]
   if p is not None:hits.append(((mt@p).z,name))
  return max(hits,default=(-9.,'void'))
 note('STRUCTURES',len(blocks))
 return height
if 'report-rear' in args:
 assess=survey_rear(True)
 out=[['y','x','h','object']]
 for y in range(22,359):
  row=''
  for x in range(-51,52):
   z,ob=assess(x,y)
   row+=(' ' if z<-.3 else '.' if z<.09 else '+' if z<.45 else 'b' if z<1.96 else '#' if z<7 else '@')
   out.append([y,x,round(z,3),ob])
  if not y%2:print('PLAN',str(y).rjust(3),row)
 (root/'work/rear_grid.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
