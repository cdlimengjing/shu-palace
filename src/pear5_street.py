"""Light street unit. Reuse the complete V5 crowd instances at their original world coordinates."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:];work=root/'work/cast5';out=work/args[0];out.mkdir(exist_ok=True)
arm=D.objects['卖梨人 · 全身骨架'];b.data.batch_remove(ids=[arm,*arm.children_recursive])
S.timeline_markers.clear()
index=json.loads((work/'roles.json').read_bytes());hidden=set(json.loads((work/'removed.json').read_bytes()))
data=json.loads((work/'cast.json').read_bytes());parents={o[0]:o[2]for o in data}
wanted=set();roots=set()
for k,x,*_ in index:
 if k[:2] in ['01','02','05','06','07','08','09'] and k[2:5]==' · ':
  wanted.add(x);roots.add(k)
for n in parents:
 if n in hidden:continue
 p=n
 while p:
  if p in roots:wanted.add(n);break
  p=parents.get(p)
note('REQUEST',len(wanted),roots)
with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'),link=False) as (a,d):
 d.objects=sorted(wanted)
for o in d.objects:
 if o:S.collection.objects.link(o)
for ob in d.objects:
 if ob and ob.instance_collection:
  for a in list(ob.instance_collection.objects):
   if a.type=='CURVES':ob.instance_collection.objects.unlink(a)
   if a.type=='MESH':
    for m in a.modifiers:
     if m.type=='SUBSURF':m.render_levels=0
assert sum(1 for c in D.collections for o in c.objects if o.name.startswith('袖中 · 腕骨'))==14
cam=obj('新街 · 跟拍',D.cameras.new('穿行'));S.camera=cam
cam.data.lens=54;cam.data.clip_start=.06;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=6.7
for f in range(1,142):
 t=(f-1)/132
 pos=V((43.7-2.3*t,-236.9-.83*t,1.57+.046*t))
 target=V((40.21+.84*t,-246.39,1.015))
 put(cam,f,tuple(pos),(target-pos).to_track_quat('-Z','Y'));cam.data.dof.focus_distance=(pos-target).length;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
gpu()
S.render.resolution_x=int(args[1]);S.render.resolution_y=int(args[1])*9//16
S.cycles.samples=int(args[2]);S.cycles.adaptive_min_samples=4;S.cycles.adaptive_threshold=.056
S.cycles.diffuse_bounces=2;S.cycles.max_bounces=4
S.render.use_motion_blur='all' in args;S.render.use_simplify=True;S.render.simplify_subdivision_render=1;S.render.use_persistent_data=True
S.cycles.texture_limit_render='1024';S.cycles.use_denoising=True
S.render.image_settings.compression=8;S.render.motion_blur_shutter=.24
if 'all' in args:
 S.frame_start=45;S.frame_end=140;S.frame_set(96)
 S.render.filepath='//渲染/'
 S.name='第五版 · 梨摊交错'
 C.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/'阶段交付/锦城雨歇·第五版群像/南街交错·试镜.blend'),compress=True,copy=True,relative_remap=True)
for f in (range(45,141) if 'all' in args else map(int,args[3:])):
 S.frame_set(f)
 note('CAMERA',f,cam.location)
 S.render.filepath=str(out/f'{f:04d}.png')
 b.ops.render.render(write_still=True)
