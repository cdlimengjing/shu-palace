import bpy as b,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'work/flipbook'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
prefix=('回字水池 · 随风','回池 · 分券与水底','回池 · 水道与桥','池心榭','榭下 · ','水榭 · ','旧石 · ','水上 · ','承运殿','承運殿','三出跳','望板 · 木钉与椽头','缠枝勾头 · 窑口','檐下 · ','髹额 · ','额枋','檐.','瓦口','随椽','丹墀','宮垣 · 内外城及三桥','石狮 · ','石表 · ','桥南 · ','萧墙 ·','棂星门','端礼门','三桥','金水河外 · ')
cams={'bracket':'镜 · bracket','park':'镜 · park','main7':'07｜雨落檐前','main6':'06｜承运殿','lion':'镜 · lion'}
with b.data.libraries.load(str(root/'JinCheng-Rcounter.blend'),link=False,relative=False) as (lib,dst):
 dst.objects=[x for x in lib.objects if x.startswith(prefix) or x in cams.values()]
for o in list(b.data.objects):
 if o.name not in s.objects:s.collection.objects.link(o)
 if o.type=='CAMERA':o.data.dof.use_dof=False
print('loaded',len(s.objects),flush=True)
r=s.render;r.engine='BLENDER_WORKBENCH';r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100;r.film_transparent=False
s.display.render_aa='8'
z=s.display.shading;z.light='STUDIO';z.color_type='SINGLE';z.single_color=(.77,.733,.633)
z.show_cavity=True;z.cavity_type='BOTH';z.curvature_ridge_factor=1.3;z.curvature_valley_factor=1.4
z.show_object_outline=True;z.object_outline_color=(.125,.095,.065)
z.show_shadows=True;z.shadow_intensity=.42
s.world=b.data.worlds.new('ivory');s.world.color=(.82,.805,.74);z.background_type='WORLD'
s.view_settings.view_transform='Standard'
r.image_settings.file_format='JPEG';r.image_settings.quality=98
clock={r[0]:r[3] for r in json.loads((root/'records/takes.json').read_text('utf8'))}
for arg in sys.argv[sys.argv.index('--')+1:]:
 name,start,end=arg.split(',')
 if cams[name] not in s.objects:print('Missing',name);continue
 s.camera=s.objects[cams[name]]
 for f in range(int(start),int(end)):
  file=out/('pass_'+name+'_'+str(f)+'.jpg')
  if file.exists():continue
  s.frame_set(clock[name]+f);r.filepath=str(file)
  b.ops.render.render(write_still=True)
