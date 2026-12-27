"""Transfer a single procedural tree from the same C++ buffer as the Blender forest.
No substitutions: only the global rotation, stage scale and labels are new."""
from pathlib import Path
import numpy as np,json,gzip,cv2,hashlib
root=Path(__file__).resolve().parents[1]
out=root/'work/modelshow'
raw=root/'assets/canopy.bin'
meta=json.loads((root/'records/canopy.json').read_bytes())
assert hashlib.sha256(raw.read_bytes()).hexdigest()==meta['sha256']
with raw.open('rb') as f:
 magic,n=np.fromfile(f,'<i4',2);assert magic==0x53483032 and n==40
 for i in range(7):
  idx,tier,kind,nv,nf,nl,nt=[int(v) for v in np.fromfile(f,'<i4',7)]
  v=np.fromfile(f,'<f4',nv*4).reshape((-1,4));l=np.fromfile(f,'<i4',nf*5).reshape((-1,5))
assert [nv,nf,nl,nt]==meta['variants'][idx][1:]
verts=v[:,:3].copy();bias=np.clip(verts[:,2]/4.75,0.,1.)
verts[:,0]*=1.0+.097*bias;verts[:,1]*=1.0+.084*bias;verts[:,2]*=1.04
size=0;chunks=[];meshes=[];nodes=[]
def blob(arr):
 global size
 a=arr.tobytes();q=(-len(a))%4;s=size
 chunks.append(a+b'\x00'*q);size+=len(a)+q
 return [s,arr.size]
for j in np.unique(l[:,4]):
 j=int(j)
 part=l[l[:,4]==j,:4]
 # Order leaves by the height of the branch. Reveal real pieces in sequence.
 part=part[np.argsort(verts[part[:,0],2],kind='stable')]
 vi,it=np.unique(part,return_inverse=True);it=it.reshape(-1,4)
 v=verts[vi];trim=it[:,2]!=it[:,3]
 t=np.stack([it[:,[0,1,2]],it[:,[2,3,0]]],1).reshape(-1,3)
 t=t[(t[:,0]!=t[:,1])&(t[:,0]!=t[:,2])]
 e=np.stack([it[:,[0,1]],it[:,[1,2]],it[:,[2,3]],it[:,[3,0]]],1).reshape(-1,2)
 e=e[e[:,0]!=e[:,1]]
 lo=v.min(0);span=np.maximum(v.max(0)-lo,1.e-7)
 dt='<u2' if len(v)<65535 else '<u4'
 p=np.clip(np.rint((v-lo)*65535/span),0,65535).astype('<u2')
 lab='树干' if j==0 else '分枝' if j==1 else '末梢' if j==2 else '叶幕'+str(j-2)
 mesh=dict(lo=lo.tolist(),span=span.tolist(),v=blob(p),t=blob(t.astype(dt)),e=blob(e.astype(dt)),wide=dt=='<u4',raw=len(t),polys=len(part),name=lab)
 nodes.append(dict(g=len(meshes),m=np.eye(4).flatten().tolist(),level=j,c=7,n=lab));meshes.append(mesh)
pack=gzip.compress(b''.join(chunks),compresslevel=4,mtime=0)
(out/'tree.bin.gz').write_bytes(pack)
d=json.loads((out/'pieces.json').read_bytes())
d['tree']=dict(frame=0,lo=verts.min(0).tolist(),hi=verts.max(0).tolist(),nodes=nodes,meshes=meshes,sourceTriangles=sum(x['raw'] for x in meshes),previewTriangles=sum(x['raw'] for x in meshes),bytes=size)
(out/'pieces.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
c=cv2.VideoCapture(str(root/'阶段交付/锦城雨歇·150秒阶段版.mp4'))
c.set(1,2952);ok,fr=c.read();assert ok;c.release()
cv2.imencode('.jpg',cv2.resize(fr,(1600,900),interpolation=cv2.INTER_AREA),[1,94])[1].tofile(str(out/'tree.jpg'))
print(idx,nt,nl,len(pack),np.bincount(l[:,4]))
