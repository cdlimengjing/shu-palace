"""Only the actual pavers, shoes and character rig. No GPU or scene rendering."""
from pathlib import Path
import bpy as b, json,sys, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
D=b.data; C=b.context; S=C.scene
key=sys.argv[-1] if '--' in sys.argv else 'side'
assert key in ('side','servants')
garden=key=='servants'
start=1129 if garden else 241
path=root/'work/repair5/grounded'/key;path.mkdir(parents=True,exist_ok=True)
prefix=('61 · ','62 · ') if garden else ('34 · ','35 · ','36 · ')
def info(*a):print(*a,flush=True)
def pick(file,match):
 with D.libraries.load(str(root/file),link=False,relative=False) as (a,d):
  d.objects=[name for name in a.objects if match(name)]
 for x in d.objects:S.collection.objects.link(x)
 return d.objects
tag='回池 · 水道与桥' if garden else '三桥 · 错缝桥面'
surface=pick('work/performance/'+key+'.blend',lambda n:n==tag)[0]
units=pick('锦城雨歇·第五版群像·分色.blend',lambda n:n.startswith(tuple('V5 · '+x for x in prefix)))
assert len(units)==len(prefix)
for actor in units:
 if actor.parent and actor.parent.name not in S.objects:S.collection.objects.link(actor.parent)
info('instances',[(o.name,o.parent.name)for o in units])
cv=C.evaluated_depsgraph_get()
env=surface.evaluated_get(cv)
m=env.data
xyz=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',xyz.ravel())
T=np.array(env.matrix_world);v=xyz@T[:3,:3].T+T[:3,3]
tris=np.empty((len(m.loop_triangles),3),np.int32)
m.loop_triangles.foreach_get('vertices',tris.ravel())
active=(v[:,0]>15.)&(v[:,0]<21.)&(v[:,1]>-235.5)&(v[:,1]<-215)
t=tris if garden else tris[active[tris].any(axis=1)]
ids,compact=np.unique(t.ravel(),return_inverse=True)
deck=BVHTree.FromPolygons(v[ids].tolist(),compact.reshape((-1,3)).tolist(),all_triangles=True)
info('paving',m.name,len(tris),len(t),v[ids].min(0),v[ids].max(0))
parts={u['源位']:{x.get('v5part'):x for x in u.instance_collection.objects} for u in units}
def apply(tracks):
 for name,f,bone,loc in tracks:
  p=parts[name]['卖梨人 · 全身骨架'].pose.bones[bone]
  p.location=loc
  p.keyframe_insert(data_path='location',frame=f)
def scan(check):
 measured=[];moves=[];bad=[]
 for i in range(1,121):
  f=i+start-1
  S.frame_set(f)
  g=C.evaluated_depsgraph_get()
  for a in units:
   actor=a['源位'];items=parts[actor]
   rootM=a.evaluated_get(g).matrix_world
   rig=items['卖梨人 · 全身骨架'].evaluated_get(g)
   if check:
    body=items['TripoSR · 交领衫裤与布鞋'].evaluated_get(g)
    M=np.array(rootM@body.matrix_world)
    arr=np.empty((len(body.data.vertices),3),'f')
    body.data.vertices.foreach_get('co',arr.ravel())
    pts=arr@M[:3,:3].T+M[:3,3]
    tr=np.empty((len(body.data.loop_triangles),3),np.int32)
    body.data.loop_triangles.foreach_get('vertices',tr.ravel())
    tree=BVHTree.FromPolygons(pts.tolist(),tr.tolist(),all_triangles=True)
    intersect=deck.overlap(tree)
    if intersect:bad.append([actor,i,'garment',len(intersect)])
   delta=[]
   for side in ['.L','.R']:
    shoe=items['布鞋 · 层底'+side].evaluated_get(g)
    M=np.array(rootM@shoe.matrix_world)
    arr=np.empty((len(shoe.data.vertices),3),'f')
    shoe.data.vertices.foreach_get('co',arr.ravel())
    pts=arr@M[:3,:3].T+M[:3,3]
    bottom=pts[-162:-108]
    center=bottom.mean(0)
    pts2=np.vstack([bottom,center,center+.42*(bottom[::3]-center),center+.79*(bottom[::2]-center)])
    dist=[]
    for p in pts2:
     hit=deck.ray_cast(V(p)+V((0,0,.24)),V((0,0,-1)),.6)[0]
     if hit is not None:dist.append(float(p[2]-hit[2]))
    if len(dist)<48:bad.append([actor,i,side,len(dist),center.tolist()])
    d=min(dist) if dist else .0
    delta.append(d)
    if not check:
     bone=rig.pose.bones['Foot'+side];rest=bone.bone
     rel=rootM@rig.matrix_world@bone.parent.matrix@rest.parent.matrix_local.inverted()@rest.matrix_local
     moves.append([actor,f,'Foot'+side,bone.location.copy(),rel.to_3x3().inverted()@V((0,0,1.)),d])
    else:
     tr=np.empty((len(shoe.data.loop_triangles),3),np.int32)
     shoe.data.loop_triangles.foreach_get('vertices',tr.ravel())
     tree=BVHTree.FromPolygons(pts.tolist(),tr.tolist(),all_triangles=True)
     intersect=deck.overlap(tree)
     if intersect:bad.append([actor,i,side,'shoe',len(intersect)])
   measured.append([i,actor,*delta])
 for role in parts:
  x=np.array([row[2:] for row in measured if row[1]==role])
  if check:assert x.min()>.0014 and x.min(1).max()<.002, (role,x.min(),x.min(1).max())
  info('corrected' if check else 'original',role,'mm min',round(x.min()*1000,3),'max lower',round(x.min(1).max()*1000,3),'max swing',round(x.max()*1000,2),'through',int((x<0.).sum()),'airborne',int((x.min(1)>.006).sum()))
 info('bad',len(bad),bad[:6])
 (path/('after.json' if check else 'before.json')).write_text(json.dumps(dict(measured=measured,bad=bad),ensure_ascii=False),encoding='utf8')
 return moves,bad
moves,bad=scan(False)
assert not bad and len(moves)==240*len(parts)
# Seat whichever sole bears the weight. Preserve the lifted foot and
# soften isolated height spikes only during the free swing.
moved=[];heights={(name,f,bone):d for name,f,bone,loc,up,d in moves}
for name,f,bone,loc,up,d in moves:
 ease=max(0.,min(1.,(d-.009)/.014))
 ease=ease*ease*(3.-2*ease)
 avg=.58*d+.21*sum(heights.get((name,f+t,bone),d) for t in (-1,1))
 correction=.00165*(1.-ease)+ease*avg-d
 moved.append([name,f,bone,list(loc+up*correction)])
moves=moved
apply(moves)
_,bad=scan(True)
assert not bad
(path/'moves.json').write_text(json.dumps(moves,ensure_ascii=False),encoding='utf8')
info('COMPLETE',len(moves))
