"""One articulated TripoSR street vendor, world units metres, Blender 5.3."""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
from pear_form import step,gauss
args=sys.argv[sys.argv.index('--')+1:]
outdir,task,w,spp=args[:4];w=int(w)
base=root/'work/triposr';out=base/outdir;out.mkdir(exist_ok=True,parents=True)
S.frame_set(101)
S.timeline_markers.clear()
S.frame_start=1;S.frame_end=144;S.name='卖梨人 · 行步'
S.render.engine='CYCLES';S.render.fps=24
S.cycles.samples=int(spp);S.cycles.max_bounces=6;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=2
S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_min_samples=min(int(spp),8);S.cycles.adaptive_threshold=.026
S.render.use_motion_blur='blur' in args;S.render.motion_blur_shutter=.33
S.render.use_persistent_data=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.resolution_percentage=100;S.render.resolution_x=w;S.render.resolution_y=w*9//16
gpu();S.cycles.denoiser='OPTIX';S.cycles.denoising_use_gpu=True
S.cycles_curves.subdivisions=1
def getpts(o):
 p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p);return p.reshape(-1,3)
def av(o,name,vals):
 att=o.data.attributes.new(name,'FLOAT_VECTOR','POINT')
 att.data.foreach_set('vector',np.ascontiguousarray(vals,'f').ravel())
def smooth(x,a,b):return step((x-a)/(b-a))
def sm(x,a,b):
 t=min(1.,max(0.,(x-a)/(b-a)));return t*t*(3.-2.*t)
def pulse(f,a,w):return exp(-((f-a)/w)**2)
def Rz(a):return Matrix.Rotation(a,4,'Z')
def Rx(a):return Matrix.Rotation(a,4,'X')
def Ry(a):return Matrix.Rotation(a,4,'Y')
def T(a):return Matrix.Translation(a)
def rotate(a,b):return V(a).rotation_difference(V(b)).to_matrix().to_4x4()
# The facial carrier and rooted filaments stay in local head space.
sceneunit=D.objects['面部 · 新骨相']
face=D.objects['刘记 · 梨摊主人']
live={sceneunit,*sceneunit.children_recursive}
sceneunit.parent=None;sceneunit.matrix_world=Matrix.Identity(4)
D.batch_remove(ids=[o for o in D.objects if o not in live])
S.world=D.worlds.new('天光 · 巷');S.world.color=(.092,.1,.11)
g=group('01   眉眼与表情')
for o in live:
 for coll in list(o.users_collection):coll.objects.unlink(o)
 g.objects.link(o)
for coll in list(D.collections):
 if coll!=g:D.collections.remove(coll)
for tx in list(D.texts):D.texts.remove(tx)
D.orphans_purge(do_recursive=True)
S.frame_set(1)
BASE=V((0.,-.031,1.555))
neck=V((0.,.002,1.406))
def relink_face():
 # Relax the chin, suppress the previous counter-specific throat bridge.
 for ob in live:
  if ob.name.startswith('眸'):
   ob.animation_data_clear()
   ob.rotation_euler=(0,0,0)
  if ob.type!='MESH' or not ob.data.shape_keys:continue
  k=ob.data.shape_keys;k.animation_data_clear()
  for block in list(k.key_blocks)[1:][::-1]:
   if block.name.startswith('领内'):ob.shape_key_remove(block)
   else:block.value=0.
 coords=getpts(face)
 x,y,z=coords.T
 mask=smooth(-z,.102,.164)*smooth(y,-.088,-.03)
 theta=np.arctan2(x,-y+.018)
 dst=np.stack([.0528*np.sin(theta),.009-.0539*np.cos(theta),z-.051],axis=1)
 offset=(dst-coords)*mask[:,None]
 for block in [face.data.vertices]+[k.data for k in face.data.shape_keys.key_blocks]:
  r=np.empty(coords.size,'f');block.foreach_get('co',r)
  block.foreach_set('co',np.ascontiguousarray(r.reshape(-1,3)+offset,'f').ravel())
 face.data.update()
 sceneunit.location=BASE
relink_face()
run('pear4_face')
run('pear5_character')
def side(s):return '.L' if s>0 else '.R'
group('02   步行 · 骨架')
arm=obj('卖梨人 · 全身骨架',D.armatures.new('行步 · 关节'))
C.view_layer.objects.active=arm;arm.select_set(True);arm.show_in_front=True
arm.data.display_type='STICK'
b.ops.object.mode_set(mode='EDIT')
joints={}
def bone(name,a,q,parent=None):
 o=arm.data.edit_bones.new(name);o.head=a;o.tail=q
 if parent:o.parent=arm.data.edit_bones[parent]
 joints[name]=[V(a),V(q),parent]
bone('Hips',(0,0,.907),(0,0,1.03))
thorax=V((0.,.008,1.175))
bone('Spine',(0,0,1.03),thorax,'Hips')
bone('Chest',thorax,neck,'Spine')
bone('Head',neck,BASE+V((.0,.0,.081)),'Chest')
pouch=V((.117,-.129,.977))
knot=V((-.095,-.146,.966))
for lab,pt in [('Purse',pouch),('Belt',knot)]:
 bone(lab,pt,pt+V((0.,-.015,-.111)),'Hips')
for sg in (-1,1):
 d=side(sg)
 hip=(sg*.102,0,.907);knee=(sg*.132,-.015,.491);ankle=(sg*.165,0,.077)
 bone('Thigh'+d,hip,knee,'Hips')
 bone('Shin'+d,knee,ankle,'Thigh'+d)
 bone('Foot'+d,ankle,(sg*.165,-.161,.032),'Shin'+d)
 shoulder=(sg*.19,.003,1.334);elbow=(sg*.326,.018,1.099);wrist=(sg*.46,-.011,.888)
 bone('Clavicle'+d,(.034*sg,-.011,1.343),shoulder,'Chest')
 bone('UpperArm'+d,shoulder,elbow,'Clavicle'+d)
 bone('Forearm'+d,elbow,wrist,'UpperArm'+d)
 bone('Hand'+d,wrist,(sg*.504,-.029,.727),'Forearm'+d)
b.ops.object.mode_set(mode='OBJECT')
def attach_bone(o,name,mat):
 o.parent=arm;o.parent_type='BONE';o.parent_bone=name
 bone=arm.data.bones[name]
 o.matrix_basis=(bone.matrix_local@T((0.,bone.length,0.))).inverted()@mat
attach_bone(sceneunit,'Head',T(BASE)@Matrix.Scale(1.055,4))
def skin_to(o,weights,dual=True):
 for bn,weight in weights.items():
  g=o.vertex_groups.new(name=bn)
  # Assign identical weights in groups. Quantize to 1/1000.
  ix=np.round(np.clip(weight,0.,1.)*1000).astype(int)
  order=np.argsort(ix);uq,ii=np.unique(ix[order],return_index=True)
  for n,a in zip(uq,np.split(order,ii[1:])):
   if n>0:g.add(a.tolist(),n*.001,'REPLACE')
 md=o.modifiers.new('全身骨架','ARMATURE');md.object=arm;md.use_deform_preserve_volume=dual
 o.parent=arm
def weave(name,c1,c2,scale=1.):
 t=Shader(name,c1,.713)
 p=t.tex();k=t.noise(p,43.*scale,4.7,.64,.31)
 t.set('Base Color',t.mix(t.remap(k,.211,.704),c1,c2))
 t.set('Sheen Weight',.126);t.set('Specular IOR Level',.162)
 t.bump(t.noise(p,758.*scale,3.8,.66,.23),.51,.00086)
 return t.m
group('03   TripoSR · 交领衫裤与布履')
run('pear5_tailor')
place=Matrix.Identity(4)
ground_height=None
if 'lane' in args:run('pear_lane')
run('pear5_stride')
run('pear4_apron')
run('pear5_lens')
