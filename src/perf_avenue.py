"""Render the reopening of the southern street as a camera-matched 3D
foreground pass. The palace, trees, water and roofs stay on the original
plate. Only displaced paving, run-off and street actors are exposed here."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
import ctypes as ct
def stat(phase):
 m=(ct.c_ulonglong*8)(64)
 mem=(ct.c_ulonglong*12)()
 mem[0]=ct.sizeof(mem)
 handle=ct.windll.kernel32.GetCurrentProcess()
 ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(handle),ct.byref(mem),ct.sizeof(mem))
 ct.windll.kernel32.GlobalMemoryStatusEx(ct.byref(m))
 note('BUDGET',phase,'free',*(round(v/(1<<30),3) for v in (m[2],m[4])),'self',*(round(v/(1<<30),3) for v in (mem[2],mem[9],mem[8])))
 return m[4]/(1<<30)
stat('start')
out=root/'work/performance'/args[0]/'street';out.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
tags=('镜 · street','云隙东光','城南 · 辙痕与补石','金水河外 · 驰道','城南 · 雨棚、货担与手车')
mats=('远巾','远人','油伞 · 远','纳底','里衣','油纸伞','远衣','府前 · 吸水砂岩','桥隙 · 渍泥砂','雨痕老木','青瓷','杉木横板','棕绳','叶脉','青篾','篾条','缝中','布匹','桥道','落叶','褐釉')
with D.libraries.load(str(root/'JinCheng-Rcounter.blend'),link=False,relative=False) as (a,d):
 d.objects=[name for name in a.objects if name.startswith(tags)]
 d.materials=[name for name in a.materials if name.startswith(mats)]
 d.images=['R0001.png']
 d.worlds=[n for n in a.worlds if '天青' in n]
for ob in d.objects:S.collection.objects.link(ob)
S.world=d.worlds[0]
S.camera=cam=D.objects['镜 · street']
S.frame_set(1251);C.view_layer.update()
for ob in d.objects:note('PASS',ob.name,len(ob.data.vertices) if ob.type=='MESH' else tuple(round(c,4) for c in ob.location))
note('MATERIALS',len(d.materials),len(D.objects),[im.name for im in d.images])
group('08｜营造')
run('market_light')
def local(fname):
 text=(src/(fname+'.py')).read_text(encoding='utf8')
 for name in ('approach-people','avenue-surface'):text=text.replace("root/'records/"+name+".json'","out/'"+name+".json'")
 if fname=='south_rain':
  # Extend under the irregular apron stones. Only the mortar used to
  # continue into both short wedges at the former change of grade.
  old='keep=((Y< -288.88)|(shoulder>apron-.85))&(Y< -259.3)'
  assert old in text
  text=text.replace(old,'keep=(Y< -252.2)&(Y> -357.)')
  text=text.replace("fill=field('城南 · 石罅填砂',any4((stone>.331)&(Y<-288.8))","fill=field('城南 · 石罅填砂',any4((stone>.331)&(Y<-288.8)&(Y>-357.))")
 if fname=='crossfolk':
  # Bind only the clocks visible from the flying camera. The complete
  # distance and speed for every person are retained from the dress run.
  a=text.index(' selected=[]');e=text.index(' def point(x,y):',a)
  text=text[:a]+""" selected=[]
 for seg in read('approach-people')['segments']:
  if seg['start']!=1249 or seg['kind']=='cart':continue
  x,y=seg['fromXY'];x2,y2=seg['toXY']
  if not (-380.<y<-252.1 and abs(x)<16.41):continue
  walk(seg['kind'],seg['id'],V((x,y,0)),V((x2,y2,0)),seg['scale'],seg['start'],seg['end'])
"""+text[e:]
  text=text.replace('  low=1000.','  if f!=1249:continue\n  low=1000.')
 exec(compile(text,fname+'.py','exec'),globals())
local('south_rain');local('crossfolk')
# A subbase is visible only in local interstices under the large paving.
mud=Mesh();mud.box(0.,-278.,-.114,38.3,58.,.175,D.materials['缝中潮土'])
mud.finish('城南 · 里层夯土',col=S.collection)
stat('set')
# Let stall ceilings cast shadows on wet mud. Where a stall blocks the
# ground the clean foreground alpha gives way to the original roof pass.
stall=D.objects['城南 · 雨棚、货担与手车']
if hasattr(stall,'is_holdout'):stall.is_holdout=True
else:
 h=D.materials.new('城南 · 前景遮挡');h.use_nodes=True;nt=h.node_tree;nt.nodes.clear()
 nt.links.new(nt.nodes.new('ShaderNodeHoldout').outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
 for a in range(len(stall.data.materials)):stall.data.materials[a]=h
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.denoising_use_gpu=False;S.render.threads_mode='FIXED';S.render.threads=int(args[3])
S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.samples=int(args[2]);S.cycles.max_bounces=4
S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
S.cycles.adaptive_min_samples=6;S.cycles.adaptive_threshold=.036
S.render.resolution_x=2560;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.render.image_settings.compression=11;S.render.film_transparent=True
S.render.use_simplify=True;S.cycles.texture_limit_render='1024'
S.render.use_motion_blur=True;S.render.motion_blur_shutter=.39
S.render.use_border=True;S.render.use_crop_to_border=False
S.render.border_min_x=.09375;S.render.border_max_x=1.;S.render.border_min_y=0.;S.render.border_max_y=.765625
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
track=json.loads((root/'records/extra_cameras.json').read_bytes())['street']
for n in (range(1,133) if args[1]=='all' else [int(k) for k in args[1].split(',')]):
 dst=out/('%04d.png'%n)
 if dst.is_file():continue
 frame=1250+n;S.frame_set(frame)
 row=track[n-1]
 assert abs(cam.data.lens-row[7])<.001 and (cam.matrix_world.translation-V(row[1:4])).length<.001
 assert (cam.matrix_world.to_quaternion()@V((0,0,-1))-V(row[4:7])).length<.001
 note('BEFORE',frame,cam.data.lens,len([o for o in S.objects if not o.hide_render]))
 S.render.filepath=str(dst);b.ops.render.render(write_still=True);note('RENDER',n)
 free=stat('render')
 if free<1.6:
  note('LOW HEADROOM: pause between frames');break
note('DONE')
