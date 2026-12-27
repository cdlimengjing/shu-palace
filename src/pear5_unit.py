"""Mount V5 casts onto local shot sets, preserving the existing camera, light and physical props."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key,frames,w,spp=args[:4];w=int(w)
work=root/'work/cast5';out=work/'sets'/key;out.mkdir(parents=True,exist_ok=True)
assert Path(D.filepath).stem in {key,key+'wide'}
rows=json.loads((work/'roles.json').read_bytes());hidden=set(json.loads((work/'removed.json').read_bytes()))
old={o.name:o for o in S.objects}
show=[]
for o in old.values():
 if o.name in hidden:
  o.animation_data_clear();o.hide_viewport=True;o.hide_render=True
for name,inst,col,a,z,speed,rate,lod in rows:
 if name not in old:continue
 if key=='column' and name!='58 · 捧卷过廊':continue
 if key=='library' and name!='西次间 · 58 · 捧卷过廊':continue
 if key=='main8' and name[:2] not in ('59','60'):continue
 if key=='servants' and name[:2] not in ('61','62'):continue
 if key=='courtyard' and name not in json.loads((work/'projection.json').read_bytes())[key]['candidates']:continue
 show.append(inst)
note('MOUNT',key,len(show),show[:10])
assert show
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
S.render.use_persistent_data=True;S.render.use_motion_blur='all' in args;S.render.motion_blur_shutter=.23
S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.render.resolution_percentage=100
S.render.use_simplify=True;S.cycles.texture_limit_render='1024';S.render.simplify_subdivision_render=1
S.cycles.samples=int(spp);S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.052
S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
S.render.image_settings.file_format='PNG';S.render.image_settings.compression=11;S.render.image_settings.color_mode='RGB'
for i in (range(1,take[2]+1) if frames=='all' else [int(k) for k in frames.split(',')]):
 S.frame_set(origin+i-1);S.camera=cam
 S.render.filepath=str(out/('%04d.png'%i))
 b.ops.render.render(write_still=True)
 note('PRINT',key,i,cam.name)
note('DONE')
