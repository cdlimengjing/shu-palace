"""Mount V5 casts onto local shot sets, preserving the existing camera, light and physical props."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key,frames,w,spp=args[:4];w=int(w)
work=root/'work/cast5';out=root/'work/repair5'/args[4]/key;out.mkdir(parents=True,exist_ok=True)
if key=='craft':
 if not D.objects.get('镜 · craft'):
  with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'),link=False) as (a,d):d.objects=['镜 · craft']
  S.collection.objects.link(d.objects[0])
 S.camera=D.objects['镜 · craft']
rows=json.loads((work/'roles.json').read_bytes());hidden=set(json.loads((work/'removed.json').read_bytes()))
old={o.name:o for o in S.objects}
show=[]
for o in old.values():
 if o.name in hidden:
  o.hide_viewport=True;o.hide_render=True
  if o.animation_data and o.animation_data.action and any(fc.data_path=='hide_render' for la in o.animation_data.action.layers for st in la.strips for bag in st.channelbags for fc in bag.fcurves):o.animation_data_clear()
for name,inst,collection_name,a,z,speed,rate,lod in rows:
 if name not in old:continue
 if key=='craft' and not name.startswith('11 · '):continue
 if key=='main7' and name!='58 · 捧卷过廊':continue
 if key in ['park','pool'] and name[:2] not in ('63','64','65'):continue
 if key in ['market','fruit','bridge'] and (lod=='远' and not name.startswith('东街') or lod!='远' and not (name[0].isdigit() and 1<=int(name.split(' · ')[0])<=22 or name.startswith('115'))):continue
 if key=='side' and not (name.startswith(tuple(str(j)+' · ' for j in (*range(34,39),*range(115,125)))) and a<=241 and z>=360):
  # props can render even when their parent instance is absent
  if name.startswith(tuple(str(j)+' · ' for j in range(23,34))):
   for item in old[name].children_recursive:
    if item.type in ('MESH','CURVE','CURVES'):item.hide_render=True
  continue
 if key=='terrace' and name[:2] not in ('61','62','63','64','65'):continue
 if key=='column' and name!='58 · 捧卷过廊':continue
 if key=='library' and name!='西次间 · 58 · 捧卷过廊':continue
 if key=='main8' and name[:2] not in ('59','60'):continue
 if key=='servants' and name[:2] not in ('61','62'):continue
 if key=='courtyard' and name not in json.loads((work/'projection.json').read_bytes())[key]['candidates']:continue
 show.append(inst)
note('MOUNT',key,len(show),show[:10])
assert show or key in ('pool','park','main7')
with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'),link=False,relative=False) as (a,d):
 d.objects=show
for ob in d.objects:
 assert ob and ob.instance_collection
 S.collection.objects.link(ob)
 if ob.parent:
  srcob=old[ob['源位']]
  if ob.get('变速幅度') and ob.parent.animation_data:
   ad=srcob.animation_data_create();ad.action=ob.parent.animation_data.action;ad.action_slot_handle=ob.parent.animation_data.action_slot_handle
  ob.parent=srcob
cam=S.camera
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
origin=take[3]
S.timeline_markers.clear()
S.render.engine='CYCLES';gpu()
assert callable(col)
# Retry after a material setup failure with the original image quality.
if key in ('library','column','main7','park','pool','terrace') and 'cpu' not in args:
 args=[opt for opt in args if opt!='tight' and (opt!='flush' or key in ('pool','park','terrace'))]
S.render.use_persistent_data='flush' not in args;S.render.use_motion_blur='motion' in args;S.render.motion_blur_shutter=.23
S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.render.resolution_percentage=100
S.render.use_simplify=True;S.cycles.texture_limit_render='1024';S.render.simplify_subdivision_render=1
S.cycles.samples=int(spp);S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.052
S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=11;S.render.image_settings.color_mode='RGB'
run('contact5_block');run('contact5_probe');run('contact5_join');run('contact5_poses')
if key=='main7':
 args.append('kilndark');run('perf_roof')
if key=='library':run('perf_imprint')
if key=='column':run('perf_stones')
if key in ('park','pool','terrace'):
 run('perf_pavstone')
 if key=='pool':
  run('perf_poolcam');run('perf_pooldetails')
  if 'ducktake' in args:run('perf_poolbirds')
  run('perf_depth')
  if 'ducktake' in args:run('perf_barbs')
 if key in ('pool','park'):run('perf_gardenview')
if 'cpu' in args:S.cycles.device='CPU';S.cycles.denoising_use_gpu=False
if 'tight' in args:S.cycles.texture_limit_render='512';S.cycles.denoising_use_gpu=False
S.render.image_settings.color_depth='8'
for i in (range(1,take[2]+1) if frames=='all' else [int(k) for k in frames.split(',')]):
 file=out/('%04d.png'%i)
 if file.is_file() and file.stat().st_size>20000 and file.read_bytes()[-8:]==b'IEND\xaeB\x60\x82':continue
 S.frame_set(origin+i-1);S.camera=cam;fit_wrists(i);measure_contact(i)
 if 'measure' in args:continue
 S.render.filepath=str(out/('%04d.png'%i))
 b.ops.render.render(write_still=True)
 note('PRINT',key,i,cam.name)
note('DONE')
