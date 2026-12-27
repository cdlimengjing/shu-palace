"""Stage review. Sample original local meshes from the working Blender master.
The small orbit viewer uses spatial clustering for dense objects only.
It is a presentation file. It never writes back into the production scene."""
import bpy as b, json, gzip, math, sys, numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/'work/modelshow'
master=root/'JinCheng-Rcounter.blend'
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
def log(*a): print('EXHIBIT',*a,flush=True)
prefix=('承运殿 · 十一间','承运殿 · 青绿','三出跳 · 斗栱','额枋 · 缠枝','髹额 · ','承運殿 · 南面题额','缠枝勾头 · 窑口','桥南 · 青石狮 东','石狮 · 桥南.001','桥南 · 须弥座卷草与仰覆莲 东','陶肆 · 正在','五指 · 承碗','凫身','凫颈','凫眼','凫首','凫 · ','麻羽 · 觅食','跗 · ','青首 · 随波')
with b.data.libraries.load(str(master),link=False,relative=False) as (lib,dst):
 dst.objects=[x for x in lib.objects if x.startswith(prefix)]
for o in list(b.data.objects):
 if not o.name in S.objects: S.collection.objects.link(o)
S.frame_set(667)
D=b.data
log(len(S.objects),'source objects')
for o in sorted(S.objects,key=lambda o:o.name):
 if o.type=='MESH' and not o.name.startswith(('凫','三出跳','缠枝勾头')):
  log(o.name,len(o.data.polygons),o.parent.name if o.parent else '',[round(x,2) for x in o.matrix_world.translation])
def keep(o):
 name=o.name;p=o.matrix_world.translation
 if o.type!='MESH':return
 if name.startswith('承运殿 · 十一间'):
  return ('hall',2 if '上 ·' in name else 1 if '下 ·' in name else 0,1 if '瓦垄' in name or '飞檐' in name else 2 if '吻脊' in name else 0)
 if name.startswith('三出跳') and abs(p.x)<35 and abs(p.y)<17:return ('hall',1 if p.z<16 else 2,3)
 if name.startswith('髹额 · '):
  return ('tablet',0 if '压边' in name else 1 if '缠枝' in name else 2,0 if '压边' in name else 2)
 if name.startswith('缠枝勾头 · 窑口') and -17.79<p.x<-16.8:return ('eave',0,1)
 if name.startswith('桥南 · 青石狮 东'):return ('lion',2,4)
 if name.startswith('石狮 · 桥南.001'):return ('lion',0,4)
 if name.startswith('桥南 · 须弥座卷草与仰覆莲 东'):return ('lion',1,4)
 if name.startswith('陶肆 · 正在'):return ('craft',0,5)
 if name.startswith('五指 · 承碗'):return ('craft',1,6)
 if name.startswith('凫'):
  q=o
  while q.parent:q=q.parent
  if q.name.startswith('麻羽 · 觅食'):return ('duck',0 if '身' in name else 2 if ('蹼' in name or '跗' in name) else 1,7)
groups={};ids={};maps={};index={}
for ob in sorted(S.objects,key=lambda x:x.name):
 tag=keep(ob)
 if tag is not None:groups.setdefault(tag[0],[]).append((ob,*tag[1:]))
for key,fr in [('hall',667),('tablet',680),('eave',816),('lion',55),('craft',53),('duck',1040)]:
 S.frame_set(fr);dg=b.context.evaluated_depsgraph_get()
 mats={};nodes=[];cache={};blocks=[];size=0;mins=[];maxs=[];rawN=0;trN=0
 for ob,layer,tone in groups[key]:
  ev=ob.evaluated_get(dg);world=np.array(ev.matrix_world,dtype='d')
  if key=='duck' and ob.name.startswith('凫身'):
   rootobj=ob.parent
   base=np.array(rootobj.matrix_world.inverted(),dtype='d')
  sig=(ob.data.name,ob.name if ob.data.shape_keys else '')
  if sig not in cache:
   me=ev.data;me.calc_loop_triangles();n=len(me.vertices);nf=len(me.loop_triangles)
   if not n or not nf:continue
   v=np.empty(n*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
   t=np.empty(nf*3,np.int32);me.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
   e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
   if ob.name.startswith('桥南 · 须弥座'):
    # The original relief mesh also decorates a stone post four metres away.
    take=v[:,1]>-251.0
    t=t[take[t].all(axis=1)];e=e[take[e].all(axis=1)]
    ren=take.cumsum()-1;t=ren[t];e=ren[e];v=v[take]
   grid={'hall':.133,'lion':.014,'tablet':.003,'craft':.0004,'duck':.0012,'eave':.00082}[key]
   if nf>76000 or key=='hall' and nf>8500 or ob.name.startswith('三出跳') and nf>430:
    if ob.name.startswith('三出跳'):grid=.052
    q=np.rint((v-v.min(0))/grid).astype('i8')
    f=(q[:,0]*100000+q[:,1])*100000+q[:,2]
    uniq,inv,k=np.unique(f,return_inverse=True,return_counts=True);inv=inv.ravel()
    w=np.array([np.bincount(inv,weights=a)/k for a in v.T],'f').T
    t=inv[t];e=inv[e];v=w
    t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    if len(t)==0:continue
    z=np.sort(t,axis=1).astype('i8')
    _,ix=np.unique((z[:,0]*len(w)+z[:,1])*len(w)+z[:,2],return_index=True)
    t=t[np.sort(ix)]
    e=np.sort(e[e[:,0]!=e[:,1]],axis=1).astype('i8')
    _,ix=np.unique(e[:,0]*len(w)+e[:,1],return_index=True);e=e[np.sort(ix)]
   lo=v.min(0);span=np.maximum(v.max(0)-lo,1.e-7)
   def blob(arr):
    global size
    start=size
    stream=arr.tobytes('C');pad=(-len(stream))%4
    blocks.append(stream+b'\x00'*pad);size+=len(stream)+pad
    return [start,arr.size]
   col=np.clip(np.rint((v-lo)*65535/span),0,65535).astype('<u2')
   dt='<u2' if len(v)<65535 else '<u4'
   mesh=dict(lo=lo.tolist(),span=span.tolist(),v=blob(col),t=blob(t.astype(dt)),e=blob(e.astype(dt)),wide=dt=='<u4',raw=nf,polys=len(me.polygons),name=ob.data.name)
   cache[sig]=len(mats)
   mats[cache[sig]]=mesh
  mesh=mats[cache[sig]]
  rawN+=mesh['raw'];trN+=mesh['t'][1]//3
  xyz=np.asarray(mesh['lo'])+np.array([[x,y,z] for x in (0,1) for y in (0,1) for z in (0,1)])*np.asarray(mesh['span'])
  corners=xyz@world[:3,:3].T+world[:3,3]
  mins.append(corners.min(0));maxs.append(corners.max(0))
  nodes.append(dict(g=cache[sig],m=world.flatten().tolist(),level=layer,c=tone,n=ob.name))
 lo=np.min(mins,axis=0);hi=np.max(maxs,axis=0)
 pack=gzip.compress(b''.join(blocks),compresslevel=4,mtime=0)
 (out/(key+'.bin.gz')).write_bytes(pack)
 index[key]=dict(frame=fr,lo=lo.tolist(),hi=hi.tolist(),nodes=nodes,meshes=list(mats.values()),sourceTriangles=rawN,previewTriangles=trN,bytes=size)
 log('PACK',key,len(nodes),rawN,trN,lo.round(3),hi.round(3),'MB',round(len(pack)/1e6,3))
 (out/'pieces.json').write_text(json.dumps(index,ensure_ascii=False),encoding='utf8')
log('DONE')
