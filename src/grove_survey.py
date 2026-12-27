"""Orthographic footprint survey in metres for growing trees against the rebuilt set."""
from pathlib import Path
import sys,collections
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
S.frame_set(1063);C.view_layer.update()
out=[];info=[];types=collections.Counter();pond=[];old=[];keys={}
def triangle(o):
 me=o.data;mw=o.matrix_world
 p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel())
 a=np.array(mw,dtype='f');p=p@a[:3,:3].T+a[:3,3]
 t=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',t.ravel())
 ids=np.empty(len(t),'i');me.loop_triangles.foreach_get('material_index',ids)
 tri=p[t];lo=tri.min(axis=1);hi=tri.max(axis=1)
 return tri,ids,lo,hi
cats={obj:group.name[:2] for group in D.collections for obj in group.objects}
for o in S.objects:
 if o.type!='MESH' or o.hide_render or o not in cats:continue
 g=cats[o];n=o.name
 if not o.data.polygons:continue
 pos=o.matrix_world.translation
 pts=np.array([(o.matrix_world@V(x))[:] for x in o.bound_box])
 x,y,z=pts.min(0);u,v,w=pts.max(0)
 if x>472 or u< -472 or y>663 or v< -426:continue
 if g in ('16','37','41','44','46') and n.startswith(('庭中樟','小乔木','岸柳','庭阴','落木黄','侧柏','庭植 · 近樟','庭植 · 香樟','庭植 · 侧柏','庭植 · 柿','庭植 · 树')):
  if -474<pos.x<474 and -430<pos.y<669:
   old.append([n,round(pos.x,3),round(pos.y,3),round(w-z,2),o.data.name])
   keys[o.data.name]=[len(o.data.polygons),round(u-x,2),round(v-y,2),round(w-z,2),o.data.users]
  continue
 if g in ('17','26','47') and x<=187 and u>=123 and y<=296 and v>=254 and w>=-.294:
  if not n.startswith(('苑 · 细萍','苑 · 漂枝','回水','汀上')):pond.append([n,round(x,3),round(y,3),round(z,3),round(u,3),round(v,3),round(w,3)])
  continue
 if g not in ('01','02','03','04','08','10','11','12','14','15','18','23','24','27','28','34','36','37','38','40','41','44','46'):continue
 if n.startswith(('寝殿 · 瓦垄','街市 · 瓦垄','飞过','飞羽','行路','落英','缠枝','细雨','檐下蒸','庭植','庭下','庭阴','迎门','荷面','白釉','庑侧','花台','庭菊','城南 · 辙痕','东街 · 过客')):continue
 if any(q in n for q in (' · 木柱',' · 滴水',' · 瓦垄',' · 飞檐',' · 吻脊')):continue
 if g=='14' and n.startswith('川西合院') and len(o.data.polygons)>6000:continue
 if g in ('41','44','46') and not n.startswith(('庭墙','寝院','内府','额枋','廊亭','后殿','重门')):continue
 if g=='37' and not n.startswith(('后殿','坊园','内廷')):continue
 if g=='24' and not n.startswith(('路沟','金水河外','三桥','市面')):continue
 if max(u-x,v-y)<1.2 and w<1.8:continue
 if len(o.data.polygons)>165000:
  note('SKIP_LARGE',n,len(o.data.polygons));continue
 tri,ids,lo,hi=triangle(o)
 keep=(lo[:,0]<472)&(hi[:,0]>-472)&(lo[:,1]<665)&(hi[:,1]>-429)&(hi[:,2]>-.179)
 if not np.any(keep):continue
 tri=tri[keep];ids=ids[keep]
 info.append([g,n,len(tri),*np.round([x,y,z,u,v,w],2).tolist(),[m.name if m else 'na' for m in o.data.materials]])
 out.append((tri,ids,len(info)-1))
 counts=collections.Counter(ids.tolist())
 for i,v0 in counts.items():types[info[-1][-1][i] if i<len(info[-1][-1]) else 'na']+=v0
np.savez_compressed(root/'work/terrain.npz',tri=np.concatenate([t for t,i,j in out]),ids=np.concatenate([i for t,i,j in out]),ob=np.concatenate([np.full(len(i),j,'i') for t,i,j in out]))
(root/'work/terrain.json').write_text(json.dumps(dict(objects=info,materials=types,water=pond,old=old,treeType=keys),ensure_ascii=False),encoding='utf8')
note('SITES',len(info),len(old),len(pond),len(keys),sum(len(t) for t,i,j in out))
