"""Only pull the stone floor and timber from the on-location Blender set.
The source file and the animation masters are opened for reading only."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
targets={'池心榭 · 木柱','池心榭 · 手凿铺地'}
with D.libraries.load(str(root/'work/performance/terrace.blend'),link=False,relative=False) as (a,d):
 d.objects=[k for k in a.objects if k in targets]
assert len(d.objects)==2
for o in d.objects:
 S.collection.objects.link(o)
 o.hide_render=False
C.view_layer.update()
for o in d.objects:
 note('STONE',o.name,[m.name for m in o.data.materials],o.matrix_world.translation[:])
 if len(o.data.uv_layers):
  for lyr in o.data.uv_layers:
   p=np.empty(2*len(lyr.data),'f')
   lyr.data.foreach_get('uv',p)
   note('UV',lyr.name,p.reshape(-1,2).min(axis=0),p.reshape(-1,2).max(axis=0))
for i in [61,62,63,64,65]:
 a=next((o for o in S.objects if o.name.startswith(str(i)+' · ')),None)
 if not a:continue
 note('FACING',a.name,a.location[:],a.rotation_euler[:],len(a.children_recursive))
 for o in [a]+list(a.children_recursive):
  d=o.data.shape_keys if o.type=='MESH' else None
  def info(s):
   if s is None or s.animation_data is None:return '-'
   ad=s.animation_data
   if ad.action is None:return 'driven '+str(len(ad.drivers))
   act=ad.action
   curves=act.layers[0].strips[0].channelbag(ad.action_slot).fcurves
   return str(round(act.frame_range.x))+'..'+str(round(act.frame_range.y))+' '+str(act.users)+' '+','.join(sorted(set(c.data_path for c in curves)))[:90]
  if info(o)!='-' or info(d)!='-':
   note('BODY',i,o.name,info(o),info(d))
for f in [1007,1009,1016,1034,1050,1088,1128,1141,1177,1248]:
 S.frame_set(f)
 for o in S.objects:
  if o.name.startswith(('61 · ','62 · ','63 · ','64 · ','65 · ','茶盘','面 · 榭下奉茶')):note('BLOCK',f,o.name,np.round(o.matrix_world.translation[:],4).tolist(),np.round(np.degrees(o.matrix_world.to_euler()[:]),3).tolist())
if 'render' in args:
 C.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/'work/performance/rehearsal_wood.blend'),compress=False,check_existing=False)
run('perf_pavstone')
note('FINISHED')
