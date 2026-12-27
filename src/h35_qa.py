from pathlib import Path
import bpy as b, numpy as np, json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
w=Path(__file__).resolve().parents[1]/'work/walk6'
s=b.context.scene;db=b.data.objects
obj=db['梨摊主 · 交领衣与全身'];rig=obj.parent;orig=db['卖梨人 · 全身骨架']
hands=[o for o in rig.children if o.name.startswith('手 · 五指')]
def arr(me):
 a=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',a.ravel());return a
v=arr(obj.data);idx=np.where((v[:,2]<1.05)&(v[:,2]>.53)&(abs(v[:,0])<.255))[0]
faces=np.empty(len(obj.data.polygons)*3,'i');obj.data.polygons.foreach_get('vertices',faces);faces=faces.reshape(-1,3)
mapidx=np.full(len(v),-1);mapidx[idx]=np.arange(len(idx))
faces=mapidx[faces];faces=faces[(faces>=0).all(1)].tolist()
stat=[];tr={(t['frame'],t['side']):t for t in json.loads((w.parent/'triposr/v5Final/track.json').read_bytes())}
for f in range(1,145):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 a=arr(obj.evaluated_get(dg).data)
 feet=[]
 for j in [-1,1]:
  k=(v[:,2]<.065)&(v[:,0]*j>0)
  bottom=float(a[k,2].min())+rig.location.z
  feet.append([round(bottom*1000,2),tr[f,j]['swing']])
 hand=[]
 if f>=1:
  tree=BVHTree.FromPolygons(a[idx].tolist(),faces,all_triangles=True)
  for ob in hands:
   mat=rig.matrix_world.inverted()@ob.matrix_world
   points=[mat@V(p) for p in arr(ob.evaluated_get(dg).data)[:]]
   signed=[]
   for pt in points:
    if pt.z>1.02:continue
    closest,norm,_,dist=tree.find_nearest(pt)
    if dist<.027:signed.append((pt-closest).dot(norm))
   hand.append([ob.parent_bone,round(min(signed,default=.027)*1000,2)])
 main=[(rig.pose.bones[k].head-orig.pose.bones[k].head).length for k in ('Head','Hips','Hand.L','Hand.R')]
 stat.append(dict(frame=f,feet=feet,hand=hand,err=max(main),hip=list(rig.pose.bones['Hips'].head)))
 if f%24==0:print(f,stat[-1],flush=True)
(w/'audit.json').write_text(json.dumps(stat))
print('PLANT',min(h for d in stat for h,t in d['feet'] if t==0),max(h for d in stat for h,t in d['feet'] if t==0),'HAND',sorted((h,d['frame'],k)for d in stat for k,h in d['hand'])[:16],'SYNC',max(d['err']for d in stat))



