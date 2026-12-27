import bpy as b, sys,json, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=b.data;S=b.context.scene;tag=sys.argv[-1];out=Path(__file__).resolve().parents[1]/'work/triposr'/tag
print('Libraries',[(li.name,li.users,len(li.users_id))for li in D.libraries],flush=True)
files=[im.name for im in D.images if im.users and im.source not in ['GENERATED','VIEWER'] and not im.packed_file]
print('Unpacked',files,flush=True)
arm=D.objects['卖梨人 · 全身骨架'];cloth=D.objects['TripoSR · 交领衫裤与布鞋']
assert (S.frame_start,S.frame_end,len(arm.pose.bones))==(1,144,20)
track={(row['frame'],row['side']):row for row in json.loads((out/'track.json').read_bytes())}
def verts(o):
 data=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',data)
 return data.reshape(-1,3)
ground=D.objects.get('南街 · 补凿条石')
if ground:
 bv=BVHTree.FromObject(ground,b.context.evaluated_depsgraph_get());inv=ground.matrix_world.inverted()
def height(x,y):
 if not ground:return .0
 pos=bv.ray_cast(inv@Vector((x,y,.42)),Vector((0.,0.,-1)),.6)[0]
 return (ground.matrix_world@pos).z if pos else np.nan
pose=[];groups={};samples=[];hand=[];lower=[]
complete=[]
rest=verts(cloth)
for f in range(1,145):
 S.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 a=arm.evaluated_get(dg)
 pose.append({p.name:[list(p.head),list(p.tail)]for p in a.pose.bones})
 mat=np.asarray(a.matrix_world)
 q=verts(cloth.evaluated_get(dg))
 lower.append(float(q[:,2].min()))
 for side in (-1,1):
  d='.L' if side>0 else '.R'
  rec=track[f,side]
  o=D.objects['布鞋 · 层底'+d].evaluated_get(dg);m=np.asarray(o.matrix_world)
  rad=verts(o);shoe=rad@ m[:3,:3].T+m[:3,3]
  support=(rec['swing']==0 and abs(rec['pitch'])<.0001)
  if support:
   group=groups.setdefault(rec['event'],[]);group.append((f,shoe.mean(0)))
  full=q[(rest[:,0]*side>0)&(rest[:,2]<.085)]@mat[:3,:3].T+mat[:3,3]
  sole=np.vstack([shoe,full])
  vals=[(z-height(x,y))*1000 for x,y,z in sole[sole[:,2]<.062]]
  if vals and np.isfinite(vals).any():complete.append((f,side,float(np.nanmin(vals))))
  p=shoe[np.argsort(shoe[:,2])[:100:3]]
  gap=np.array([z-height(x,y) for x,y,z in p])*1000
  if np.isfinite(gap).any():samples.append([f,side,support,float(np.nanmin(gap)),float(np.nanmedian(gap))])
  palm=D.objects['手 · 五指'+d].evaluated_get(dg)
  rel=np.linalg.inv(mat)@np.asarray(palm.matrix_world)
  pp=verts(palm)@rel[:3,:3].T+rel[:3,3]
  if f==1 and side==-1:
   selected=[tuple(poly.vertices) for poly in cloth.data.polygons if all(.593<rest[i,2]<1.07 and abs(rest[i,0])<.251 for i in poly.vertices)]
   palm_polys=[tuple(poly.vertices) for poly in D.objects['手 · 五指'+d].evaluated_get(dg).data.polygons]
   collisions=[];apronHits=[];clothHits=[]
  if side==-1:
   cloth_bv=BVHTree.FromPolygons(q.tolist(),selected)
   apron=D.objects['果行 · 围腰'].evaluated_get(dg)
   m0=np.linalg.inv(mat)@np.asarray(apron.matrix_world)
   mesh=verts(apron)@m0[:3,:3].T+m0[:3,3]
   wrap=BVHTree.FromPolygons(mesh.tolist(),[tuple(poly.vertices)for poly in apron.data.polygons])
   pairs=cloth_bv.overlap(wrap)
   if pairs:clothHits.append((f,len(pairs)))
  if wrap.overlap(BVHTree.FromPolygons(pp.tolist(),palm_polys)):apronHits.append((f,side))
  if cloth_bv.overlap(BVHTree.FromPolygons(pp.tolist(),palm_polys)):collisions.append((f,side))
  # check intersections at the outer hem, avoiding the intentional wrist seam
  target=q[(q[:,2]>.585)&(q[:,2]<.95)]
  if len(target):
   idx=np.where((np.abs(q[:,2]-.766)<.185)&(np.abs(q[:,0]-pp[:,0].mean())<.155)&(np.abs(q[:,1]-pp[:,1].mean())<.152))[0]
   if len(idx):
    from mathutils.kdtree import KDTree
    tree=KDTree(len(idx))
    for j in idx:tree.insert(q[j],int(j))
    tree.balance()
    hand.append([f,side,min(tree.find(v)[2] for v in pp[::9])*1000])
stances=[dict(step=i,begin=g[0][0],end=g[-1][0],drift_mm=float(np.linalg.norm(np.ptp([r[1][:2]for r in g],axis=0)*1000)))for i,g in sorted(groups.items())]
hips=np.array([f['Hips'][0]for f in pose])
audit=dict(hand_apron=apronHits,apron_shirt_contacts=clothHits,hand_hem_intersections=collisions,all_shoe_vertices_lowest_mm=sorted(complete,key=lambda r:r[2])[:5],frames=len(pose),packed_images=sum(bool(im.packed_file) for im in D.images),external_images=files,libraries=len(D.libraries),stances=stances,peak_drift_mm=max(g['drift_mm']for g in stances),lowest_cloth_m=min(lower),lowest_gaps_mm=sorted(samples,key=lambda r:r[3])[:5],median_stance_gap_mm=float(np.median([r[4]for r in samples if r[2]])),nearest_hands_mm=sorted(hand,key=lambda r:r[2])[:6],distance_m=float(np.linalg.norm(np.diff(hips[:,:2],axis=0),axis=1).sum()),max_rise_mm=float(1000*np.max(abs(np.diff(hips[:,2])))))
print('REPORT',audit,flush=True)
(out/'performance.json').write_text(json.dumps(pose))
(out/'contact.json').write_text(json.dumps(audit,indent=2))
if 'checkrender' in sys.argv:
 S.frame_set(82);S.render.resolution_percentage=60;S.cycles.samples=10;S.render.filepath=str(out/'check.png');b.ops.render.render(write_still=True)
