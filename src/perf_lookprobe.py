from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
for prefix in ('61 ·','62 ·','63 ·','100 ·','60 ·'):
 actor=next(o for o in S.objects if o.type=='EMPTY' and o.name.startswith(prefix))
 for o in actor.children_recursive:
  if o.type=='MESH' and o.name.startswith(('面 · ','油伞','茶案','水榭','梳发','眉梢')):
   keys=[k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
   note('OBJ',o.name,keys,[m.name for m in o.data.materials],len(o.data.vertices))
   if o.name.startswith('面 · 榭下'):
    p=np.asarray([v.co[:] for v in o.data.vertices])
    labels=np.zeros(len(p),'i')
    for f in o.data.polygons:labels[list(f.vertices)]=f.material_index
    for i,mat in enumerate(o.data.materials):
     if '唇' in mat.name or '口' in mat.name or '眉' in mat.name or '发根' in mat.name:
      z=p[labels==i];note('ZONE',mat.name,z.shape,np.round(np.percentile(z,[0,50,100],axis=0),4).tolist() if z.size else None)
    parent=o.parent
    note('PARENT',parent.name,'props',[c.name for c in actor.children if c.type=='MESH'])
    np.savez(root/'work/performance/heroine.npz',p=p,m=labels)
for f in [1129,1169,1245]:
 S.frame_set(f)
 cam=D.objects['11｜行过石桥']
 note('EYE',f,np.round(cam.matrix_world.translation[:],3))
for f in [1009,1034,1059,1070,1088,1128]:
 S.frame_set(f)
 h=D.objects['面 · 榭下奉茶']
 note('LENS',f,np.round(h.matrix_world.to_euler()[:],3),np.round(h.matrix_world.translation[:],3))
for ob in S.objects:
 if ob.name.startswith(('榭下 · ','水榭 · ','茶案','榭中','榭上','桌面')) and ob.type=='MESH':
  note('TABLE',ob.name,[m.name for m in ob.data.materials])
