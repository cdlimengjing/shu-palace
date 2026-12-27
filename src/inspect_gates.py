"""Identify actual connected structural elements in the transverse openings before conservation."""
from mathutils.bvhtree import BVHTree
def wall_study():
 C.view_layer.update()
 site=[58,132,200,279,344]
 rows={}
 blocks={}
 for o in S.objects:
  if o.hide_render or o.type!='MESH' or not len(o.data.polygons):continue
  A=o.matrix_world.copy()
  bb=np.array([(A@V(k))[:] for k in o.bound_box])
  lo=bb.min(axis=0);hi=bb.max(axis=0)
  if hi[0]<-20.69 or lo[0]>20.69 or hi[2]<.2 or lo[2]>5.7:continue
  yy=[n for n in site if lo[1]<=n<=hi[1]]
  if not yy:continue
  me=o.data
  if me not in blocks:
   blocks[me]=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
  tr=blocks[me];inv=A.inverted_safe()
  hits=[]
  for y in yy:
   for x in (-20.6,-16.2,-12.69,-6.2,0,6.2,12.69,16.2,20.6):
    for z in (1.34,3.97,4.72,7.3):
     a=inv@V((x,y+1.7,z));dir=inv.to_3x3()@V((0,-1,0))
     p,normal,index,dist=tr.ray_cast(a,dir.normalized(),3.4*dir.length)
     if p:
      hits.append([y,x,z,round((A@p).y-y,4),me.materials[me.polygons[index].material_index].name,index])
  if hits:
   rows[o.name]=dict(group=[co.name for co in o.users_collection],size=len(me.polygons),hits=hits)
   note('INTERSECTION',o.name,[c.name for c in o.users_collection],len(hits),hits[:4])
 note('BVH',len(blocks))
 o=D.objects['甬道 · 宫苑铺装']
 note('LEGACY',o.matrix_world,o.data.users,len(o.data.vertices))
 bm=bmesh.new();bm.from_mesh(o.data)
 for u in bm.verts:u.tag=False
 geom=[]
 for u in bm.verts:
  if u.tag:continue
  Vt=[u];u.tag=True
  for q in Vt:
   for e in q.link_edges:
    v=e.other_vert(q)
    if not v.tag:v.tag=True;Vt.append(v)
  a=np.array([(o.matrix_world@v.co)[:] for v in Vt])
  zlo=a.min(axis=0);zhi=a.max(axis=0);x,y,z=(zlo+zhi)*.5
  if min(abs(y-k) for k in site)<1.01 and abs(x)<24.91:
   geom.append([len(Vt),np.round(zlo,4).tolist(),np.round(zhi,4).tolist(),o.data.materials[u.link_faces[0].material_index].name])
 note('PIECES',len(geom),geom[:8])
 bm.free()
 (root/'work/gate_legacy.json').write_text(json.dumps(dict(parts=geom,hits=rows),ensure_ascii=False),encoding='utf8')
 for nm in ('圜殿','存心殿','寝殿','后寝'):
  o=D.objects[nm]
  v=np.array([p.co[:] for p in o.data.vertices if 2.12<p.co.z<3.78])
  note('DAIS',nm,len(v),np.min(v,axis=0),np.max(v,axis=0))
wall_study()
