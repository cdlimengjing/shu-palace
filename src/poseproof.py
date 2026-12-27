"""Reduced CPU lightbox for actor contacts, without a second GPU process.
Only test prints are affected. The full camera and delivery scene are not modified."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
dest,key,ids,width,spp=args[:5]
cup=key=='terrace'
n=1009 if cup else 628
if len(args)>5:
 for file in args[5:]:run(file)
S.timeline_markers.clear();S.camera=D.objects['镜 · '+key]
S.render.threads_mode='FIXED';S.render.threads=6
S.cycles.device='CPU';S.cycles.samples=int(spp);S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.denoising_use_gpu=False
S.render.resolution_x=int(width);S.render.resolution_y=int(width)*9//16;S.render.resolution_percentage=100
S.render.use_simplify=True;S.cycles.texture_limit_render='512';S.render.use_motion_blur=False
S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.max_bounces=3
S.render.use_persistent_data=True
keep=0
for co in D.collections:
 for ob in co.objects:
  if ob.type=='LIGHT':
   if ob.name.startswith(('榭下','门洞','书阁','沿河')):ob.hide_render=not(cup and ob.name.startswith('榭下'))
   continue
  if ob.type!='MESH':continue
  if cup:visible=co.name.startswith('19d') or ob.name.startswith(('池心榭','榭内茶桌','榭地 ·','回池 · 水道','回字水池 · 随风'))
  else:visible=co.name.startswith('43') or ob.name.startswith(('丹墀 · 青石','丹墀 · 局部','丹墀 · 土床')) or co.name.startswith('41') and hypot(ob.location.x+34,ob.location.y+47)<6
  if ob.name.startswith(('云底','天幕','阳光')):visible=True
  if not visible and not ob.hide_render:ob.hide_render=True
  if visible:keep+=1
note('POSE',keep)
for i in [int(v) for v in ids.split(',')]:
 S.frame_set(n+i-1)
 S.render.filepath=str(root/'work'/dest/('%04d.png'%i))
 b.ops.render.render(write_still=True);note('POSED',i)
