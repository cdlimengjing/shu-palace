"""Camera-independent clearance test on the limit surface of the new grip."""
from pathlib import Path
import sys, numpy as np,bpy as b
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
source=(root/'src/ceramics.py').read_text(encoding='utf8')
ns={'root':root}
exec(source[:source.index('def potter():')].replace('ids].copy(),faces','ids].copy(),faces,joints'),ns)
rest,faces,joints=ns['potter_hand']()
sys.path.insert(0,str(root/'src'))
from closed_grip import knit_hand
points,w,idx=knit_hand(rest,joints)
m=b.data.meshes.new('m');m.from_pydata(points.tolist(),[],faces);m.update()
o=b.data.objects.new('test',m);b.context.scene.collection.objects.link(o)
mod=o.modifiers.new('real','SUBSURF');mod.levels=2
def verify(p):
 m.vertices.foreach_set('co',np.asarray(p*.001,'f').ravel());m.update();b.context.view_layer.update()
 sub=o.evaluated_get(b.context.evaluated_depsgraph_get()).data
 vv=np.empty((len(sub.vertices),3),'f');sub.vertices.foreach_get('co',vv.ravel())
 vv*=1000;rx=np.linalg.norm(vv[:,:2],axis=1);dist=rx-np.interp(vv[:,2],[-102,47],[16.,15.])
 faces2=[tuple(f.vertices) for f in sub.polygons]
 tree=BVHTree.FromPolygons(vv,faces2)
 col=[(a,j) for a,j in tree.overlap(tree) if a<j and not set(faces2[a]).intersection(faces2[j])]
 gap=[float(np.min(dist[abs(vv[:,2]-z)<8])) for z in [28,8,-11,-29]]
 q=np.array([vv[list(faces2[i])].mean(0) for i,j in col]).reshape(-1,3)
 return len(q),[(len(u),np.round(u.mean(0),1).tolist()) for u in (q[q[:,0]<0],q[q[:,0]>=0]) if len(u)],float(dist.min()),vv[np.argmin(dist)].round(1),np.round(gap,3)
for zadd in (0.,):
 for dx in (0.,):
  z=points*1000
  z[:,2]+=zadd*(idx==1)*np.clip((-rest[:,1]-.062)/.042,0,1)
  z[:,0]-=dx*(idx==0)*np.clip((-rest[:,0]-.017)/.033,0,1)**1.4
  r=np.linalg.norm(z[:,:2],axis=1)
  z[:,:2]*=np.maximum(1,(np.interp(z[:,2],[-102,47],[16.,15.])+.0) /r)[:,None]
  num,groups,minimum,where,gaps=verify(z)
  print('check',zadd,dx,num,groups,round(minimum,3),where,gaps,flush=True)
