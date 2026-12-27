"""A local Cycles fitting stage. Use the actual animated head, sleeves, hands,
package and two camera tracks. Restrict changes to named experimental flags.
The lamps and floor are a test rig. Full-set tests follow on the master scene."""
"""Calibrate visible cornea, gesture and sight line in actor space."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'

b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 names=[n for n in a.objects if n.startswith((actor,'换重 · '+actor,'面 · '+actor[5:],'面 · 问价','梨三枚','五指 · 捧梨','市衣 · 交领右衽 05','腕与里袖.008','腕与里袖.009','梳发 · 果摊主人','梳发 · 捧卷过廊','通袖 · 右.004','通袖 · 左.004','交领短袍.002','衣裾.004','镜 · '+key,'目光 · '+actor,'雨光入棚','沿河 · 街光','云隙东光'))]
 d.objects=names
 d.worlds=[n for n in a.worlds if '天青' in n]
for ob in list(D.objects):S.collection.objects.link(ob)
C.view_layer.update()
for ob in list(S.objects):
 if ob.type=='MESH' and ob not in D.objects[actor].children_recursive:ob.hide_render=True
S.world=d.worlds[0]
S.camera=cam=D.objects['镜 · '+key]
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
out=root/'work/performance'/args[1]/key
out.mkdir(parents=True,exist_ok=True)
S.timeline_markers.clear()
S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=3;S.cycles.denoising_use_gpu=False
S.render.resolution_x=int(args[3]);S.render.resolution_y=int(args[3])*9//16;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=1;S.cycles.samples=int(args[4]);S.cycles.use_denoising=True
S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
S.render.use_persistent_data=True
S.render.use_border=True;S.render.use_crop_to_border=True
S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=(.294,.814,.11,1.)
if 'face' in args:S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=(.404,.724,.402,1.)
if 'eyes' in args:S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=(.468,.677,.50,.876)
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=11;S.render.fps=24
S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.035
S.render.use_motion_blur='blur' in args;S.render.motion_blur_shutter=.417
for tag in ('tailored','countenance','wrinkles','turnback','parcel'):
 if tag not in args:args.append(tag)
run('perf_motion')
run('perf_surface')
run('perf_direct')
run('perf_cloth')
run('perf_shoulders')
if 'portray' in args:run('perf_portray')
run('perf_look')
if 'realface' in args:run('perf_realface')
run('perf_age')
if 'woven' in args:run('perf_woven')
if 'strands' in args:run('perf_strands')
run('perf_wrap')
H=D.objects['面 · 果摊主人']
Robe=D.objects['通裁 · '+actor]
def pos(ref):
 p=np.empty(3*len(ref),'f');ref.foreach_get('co',p);return p.reshape(-1,3)
if 'survey' in args:
 S.frame_set(take[3]+79);C.view_layer.update()
 obs=[D.objects[actor],*D.objects[actor].children_recursive]
 for o in obs:
  if o.hide_render:continue
  note('ACTOR',o.name,o.parent.name if o.parent else '',tuple(round(x,4) for x in o.location),tuple(round(x,5) for x in o.scale),len(o.data.vertices) if o.type=='MESH' else 0)
 for t in (H,Robe,Robe.parent,D.objects['市衣 · 交领右衽 05']):
  q=t.data
  note('MATS',t.name, [m.name for m in q.materials], [(k.name,k.frame) for k in list(q.shape_keys.key_blocks)[:4]] if q.shape_keys else '-')
  indices=np.full(len(q.vertices),-1)
  for face in q.polygons:indices[list(face.vertices)]=face.material_index
  points=pos(q.vertices)
  data=dict(idx=indices,basis=points)
  if t==Robe or t==Robe.parent:
   data['tris']=np.array([f.vertices[:] for f in q.polygons if len(f.vertices)==4])
  if t==Robe.parent:
   data['faceidx']=np.array([f.material_index for f in q.polygons if len(f.vertices)==4])
  if q.shape_keys:
   for j,k in enumerate(q.shape_keys.key_blocks):
    if t==H or j in (0,1,7,30,44,66,79,91,95):data['key'+str(j)]=pos(k.data)
  edges=np.empty(len(q.edges)*2,'i');q.edges.foreach_get('vertices',edges)
  data['edges']=edges.reshape(-1,2)
  np.savez(out/(t.name+'.npz'),**data)
 note('HEAD',[(k.name,round(k.value,4)) for k in H.data.shape_keys.key_blocks])
 note('LIGHT',[(o.name,round(o.data.energy,2)) for o in S.objects if o.type=='LIGHT'])
if 'hemtest' in args:run('perf_hemview')
if 'testonly' in args:sys.exit(0)
group('试光用件')
# A small neutral shop surround to approximate reflected light and the awning.
boards=material('试光 · 旧杉','382417',.71);floor=material('试光 · 石板','4b4741',.84)
M=Mesh()
M.box(39.2,-250.01,1.53,7.85,.117,4.38,boards)
M.box(39.,-248.,-.089,9.45,8.,.171,floor)
M.box(40.21,-249.47,2.994,10.,3.812,.132,boards)
M.finish('棚架与背板')
for token in args[2].split(','):
 frame=int(token)
 S.frame_set(take[3]+frame-1)
 S.camera=cam
 note('FRAME',frame,tuple(round(x,5) for x in H.matrix_world.translation))
 S.render.filepath=str(out/('%04d.png'%frame))
 b.ops.render.render(write_still=True)
note('FINISHED',args[1])
