"""Inspect joins on the original set. Save occupied footprints, not a screen-space mask."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
S.frame_set(1066)
cats={o:g.name[:3].rstrip('｜') for g in D.collections for o in g.objects}
data={};roofs=[];stems=[];tags={}
with (root/'work/bank_mesh.log').open('w',encoding='utf-8') as f:
 for ob in S.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  g=cats.get(ob,'');n=ob.name
  if not g[:2] in ('01','02','03','04','08','10','11','12','13','14','15','16','17','23','33','36','37','41','44','46','47','49','50'):continue
  a=np.asarray(ob.matrix_world);p=a[:3,3]
  if g[:2] in ('16','37','44','41','46','50') and n.startswith(('庭中樟','小乔木','岸柳','庭阴','落木黄','侧柏','庭植 · 近樟','庭植 · 香樟','庭植 · 侧柏','庭植 · 柿','庭植 · 树','垂柳','杂林')):
   stems.append([n,g,*np.round(p,3).tolist(),*np.round(ob.scale[:],3).tolist(),ob.data.name]);continue
  if n.startswith(('修竹','野草','灌木','蒲苇','树兜','曲水 · 蒲','阴地','林间','晨霭','路泥','飞过','荷面','落英','行路','庭植')):continue
  bb=np.asarray(ob.bound_box)@a[:3,:3].T+p
  x,y,z=low=bb.min(0);u,v,w=top=bb.max(0)
  if min(u-x,v-y)<.05 or max(abs(x),abs(y))>7000:continue
  loc=[round(k,3) for k in [x,y,z,u,v,w]]
  near=(x< -14 and u>-32 and y<14 and v>-9 and w>3 and z<10) or (x<166 and u>139 and y<290 and v>259 and w>-.3) or g[:2] in ('33','23') or n.startswith(('苑 · 余荷','苑 · 含苞','苑 · 风翻'))
  me=ob.data
  if near and not n.startswith(('风荷','回池 · 碎','水畔 · ','晨雾','浅水 ·','庭下','野蕨','岸草 ·','泛影','轩外','塘边 ·','苑 · 细萍')):
   print(g,n,len(me.polygons),list(map(float,loc)),[m.name for m in me.materials if m],file=f)
  if g[:2] not in ('14','13','37','04','03','10','46','08','15') or not len(me.polygons):continue
  if g[:2] in ('13','14','37') and (n.startswith(('川西合院','里巷','城外稻畦','坊园','城郊','民居','内廷','村舍')) or w>2 and w<58) and min(u-x,v-y)>1.9:
   tags[n.split('.')[0]]=tags.get(n.split('.')[0],0)+1
   if g[:2]=='13':continue
   co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
   pts=co@a[:3,:3].astype('f').T+p.astype('f')
   t=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',t.ravel())
   tri=pts[t]
   up=tri[:,:,2].min(1)>2.02
   xyz=tri[up,:,:2]
   if len(xyz):
    widths=np.ptp(xyz,axis=1)
    big=(widths[:,0]>.95)&(widths[:,1]>.95)
    if big.any():roofs.append(xyz[big])
print('villages',tags,len(stems),sum(map(len,roofs)),flush=True)
np.savez_compressed(root/'work/far-terrain.npz',tri=np.concatenate(roofs))
(root/'work/all-stems.json').write_text(json.dumps(stems,ensure_ascii=False),encoding='utf-8')
print('volumes',[o.name for o in S.objects if o.type=='MESH' and any(v in o.name for v in ['薄雾','云隙','远雾','低雾'])][:18])
print('schools',[(node.name, [i.default_value for i in node.inputs if not i.is_linked][:3]) for node in S.compositing_node_group.nodes if node.type=='MATH'])
