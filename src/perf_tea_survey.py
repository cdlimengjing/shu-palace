from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
o=D.objects['63 · 榭下奉茶']
S.frame_set(1034)
a0=np.array(o.matrix_world.translation);c=D.objects['镜 · terrace']
note('LOCAL',a0,c.matrix_world.translation,c.data.lens,c.data.dof.focus_distance,c.data.dof.aperture_fstop)
for child in o.children_recursive:
 if child.type!='MESH':continue
 data=child.data
 s=data.shape_keys
 note('ACTOR',child.name,len(data.vertices),len(data.polygons),[m.name for m in data.materials],len(s.key_blocks) if s else '-')
 if child.name.startswith('交领'):
  note('STOCK',max(data.polygons[1041].vertices),[m.type for m in child.modifiers])
  p=np.array([v.co[:] for v in data.vertices[:1092]]).reshape(21,52,3)
  note('CHEST',np.round(np.stack((p[:,:,0].max(axis=1),p[:,:,1].min(axis=1),p[:,:,2].mean(axis=1)),axis=1),3).tolist())
 if child.name.startswith('通袖'):
  note('STOCKS',[(k.name,k.frame,k.interpolation) for k in s.key_blocks[:4]],[(p.material_index,len(p.vertices)) for p in list(data.polygons)[-3:]],s.eval_time)
 if child.name.startswith('面 ·'):
  note('EXPRESSIONS',[(k.name,round(k.value,3)) for k in s.key_blocks])
if 'full' in args:
 from bpy_extras.object_utils import world_to_camera_view
 seen=set();g=C.evaluated_depsgraph_get()
 for j in range(8):
  for i in range(14):
   pt=Vec=V((1.,1.,-1.))
   ns=c.data.view_frame(scene=S)
   tx,ty=(i+.5)/14,(j+.5)/8
   v=ns[0].lerp(ns[1],1-ty).lerp(ns[3].lerp(ns[2],1-ty),1-tx)
   d=c.matrix_world.to_quaternion()@v.normalized()
   hit,where,normal,idx,thing,m=S.ray_cast(g,c.matrix_world.translation,d,distance=36.)
   if not hit or thing.name in seen or thing in o.children_recursive:continue
   seen.add(thing.name)
   note('SET',i,j,thing.name,np.round(where[:],3),len(thing.data.vertices) if thing.type=='MESH' else 0,[s.name for s in thing.data.materials][:10] if thing.type=='MESH' else '')
note('FINISHED')
