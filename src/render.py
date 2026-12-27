from pathlib import Path
import sys,bpy as b,os,time,math
root=Path(__file__).resolve().parents[1];os.chdir(root)
S=b.context.scene
if 'gpu' not in globals():
 exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
if 'test' in args:args=args[args.index('test')+1:]
dest,width,samples=args[:3];width=int(width);samples=int(samples)
if 'cpu' not in args:gpu()
else:
 S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=7;S.cycles.denoising_use_gpu=False
S.render.resolution_x=width;S.render.resolution_y=width*9//16
S.render.resolution_percentage=100;S.cycles.samples=samples;S.render.use_persistent_data=True
S.cycles.adaptive_min_samples=max(2,samples//4)
if width<1700:
 S.render.use_motion_blur=False
 S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.volume_bounces=0
if 'mb' in args:S.render.use_motion_blur=True
if 'noblur' in args:S.render.use_motion_blur=False
if 'oidn' in args:S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=True
if 'cpu' in args:S.cycles.denoising_use_gpu=False
if 'raw' in args:S.render.use_compositing=False
if 'quick' in args:S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=1
folder=root/dest;folder.mkdir(exist_ok=True,parents=True)
note('GPU',S.cycles.device,S.cycles.denoiser,S.render.use_motion_blur,'CPU' if 'cpu' in args else [(d.name,d.type) for d in b.context.preferences.addons['cycles'].preferences.devices if d.use])
if 'nopol' in args:
 for m in D.materials:
  if m.name.startswith('双水'):
   tree=m.node_tree
   out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
   tree.links.new(next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').outputs[0],out.inputs[0])
   note('REFERENCE unfiltered water',m.name)
# 150s edition: the two original garden takes now include the new bank and understorey.
# Generate the same deterministic instances as extend.py without loading the unused street props.
job_starts=[int(a.split(':')[0]) for a in args[3:] if a[0].isdigit()]
extra_garden=('plainbank' not in args and ('showbank' in args or dest=='frames')
              and any(1009<=i<=1248 for i in job_starts) and D.collections.get('31｜岸边与林下') is None)
if extra_garden:
 import hashlib
 leaves=(root/'src/greenery.py').read_text(encoding='utf8')
 exec(leaves[leaves.index('def curveleaf'):leaves.index('def tree_proto')],globals())
 run('verges')
 if D.materials.get('榭地 · 砂斑青灰石') is None:run('deck')
 C.view_layer.update()
 note('BANK SHA256',{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'src/render.py',root/'src/verges.py',root/'src/deck.py',root/'src/greenery.py',root/'records/verges.json']})
if (dest=='frames' or 'showhall' in args) and any(865<=i<=936 for i in job_starts) and D.objects.get('宝座 · 织锦软垫') is None:
 import hashlib
 run('relief')
 note('HALL SHA256',hashlib.sha256((root/'src/relief.py').read_bytes()).hexdigest())
if 'fullscene' not in args:run('budget')
lastbank=None
for a in args[3:]:
 if not a[0].isdigit():continue
 for f in (range(*map(int,a.split(':'))) if ':' in a else [int(a)]):
  file=folder/f'{f:04}.png'
  if 'skip' in args and file.is_file() and file.stat().st_size>10000:continue
  start=time.perf_counter();S.frame_set(f);S.render.filepath=str(file)
  if 'fullscene' not in args:vis(f)
  if extra_garden and lastbank!=(1009<=f<=1248):
   lastbank=1009<=f<=1248
   for it in D.collections['31｜岸边与林下'].objects:
    it.hide_render=not (lastbank and 209<it.location.y<340)
  b.ops.render.render(write_still=True)
  note('FRAME',f,S.camera.name,'sec',round(time.perf_counter()-start,3),'bytes',file.stat().st_size)
note('ALL_DONE')
