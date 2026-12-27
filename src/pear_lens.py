"""Blender 5.3 · actor in the merchant's blocking, plus clinical and character cameras."""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
outdir,task,w,spp=args[:4];w=int(w)
atlas=root/'work/likeness'
out=atlas/outdir
out.mkdir(parents=True,exist_ok=True)
from pear_form import head_shape,frontpx,sidepx,step,gauss
key='fruit'
basic='cage' in args
if basic:
 b.ops.wm.read_factory_settings(use_empty=True)
 S=C.scene
 S.world=D.worlds.new('散射')
 group('梨摊')
 head=obj('头部根')
else:
 head=D.objects['面 · 果摊主人']
 S.timeline_markers.clear()
 take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
 cam=S.camera
 for tag in ('tailored','countenance','wrinkles','turnback','parcel','cutcloth','elbow','gathers'):
  if tag not in args:args.append(tag)
 for s in ('motion','surface','direct','cloth','shoulders','portray','woven','wrap'):
  run('perf_'+s)
 for ob in [head,*head.children_recursive]:
  if ob.type=='MESH':ob.hide_render=True;ob.hide_set(True)
 group('梨摊 · 新面')
if not basic and 'scan' in args:
 def pos3(v):return tuple(round(n,4) for n in v)
 for j in (1,9,15,23,33,40,47,51,54,60,74,84,96):
  S.frame_set(j+17)
  m=head.matrix_world
  pear=D.objects['梨三枚 · 包纸'].matrix_world
  shopper=D.objects['面 · 问价'].matrix_world
  note('POS',j,'eye',pos3(m@V((.031,-.088,0.))),'knot',pos3(m@V((.0,.059,.148))),'pkg',pos3(pear@V((.0,0.,.109))),'buyer',pos3(shopper.translation),'cam',pos3(m@V((.353,-.936,.035))),'poi',pos3(m@V((.012,-.034,-.025))))
 actor=D.objects['05 · 果摊主人']
 for o in [actor,*actor.children_recursive]:note('ROLE',o.name,o.parent.name if o.parent else '-',o.type, tuple(round(i,3) for i in o.dimensions),o.hide_render)
 for i in D.images:note('TEX',i.name,i.filepath,bool(i.packed_file),i.users)
 note('STAGE', len(D.objects),len(D.meshes),len(D.libraries))
 raise SystemExit(0)
S.render.engine='CYCLES';gpu()
S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=10
S.cycles.samples=int(spp);S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.adaptive_min_samples=min(16,int(spp));S.cycles.adaptive_threshold=.016
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=15;S.render.fps=24
S.render.use_persistent_data=True;S.render.use_motion_blur='blur' in args;S.render.motion_blur_shutter=.40
S.render.use_simplify=True;S.cycles.texture_limit_render='2048'
def write_frame(stem):
 S.render.filepath=str(out/(stem+'.png'))
 note('START',stem)
 b.ops.render.render(write_still=True)
 note('FINISH',stem)
def locate(ob,loc,target):
 ob.location=loc
 ob.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
def polish(o,level):
 m=o.modifiers.new('曲面','SUBSURF');m.levels=min(1,level);m.render_levels=level
def data3(me,name,vals):
 att=me.attributes.new(name,'FLOAT_VECTOR','POINT')
 att.data.foreach_set('vector',np.ascontiguousarray(vals,'f').ravel())
def rigkey(ob,nm,pts,values,lo=0.,hi=1.):
 k=ob.shape_key_add(name=nm,from_mix=False);k.slider_min=lo;k.slider_max=hi
 k.data.foreach_set('co',np.ascontiguousarray(pts,'f').ravel())
 for frame,v in values:
  k.value=v;k.keyframe_insert(data_path='value',frame=frame)
 return k
def pts0(ob):
 p=np.empty(len(ob.data.vertices)*3,'f');ob.data.vertices.foreach_get('co',p);return p.reshape(-1,3)
def light_studio():
 S.world.color=(.055,.052,.044)
 light('纸窗',(-.475,-.43,.323),(0,-.07,0),10.75,.48,(1.,.839,.704))
 light('布面',(.528,-.461,.106),(0,-.064,-.021),4.4,.72,(.756,.859,1.))
 light('后檐',(.089,.492,.358),(0,.021,.043),8.2,.435,(1.,.833,.604))
 key=light('街面',(-.365,-.721,.045),(0,-.083,0),.74,.22,(.89,.927,1.))
 key.data.shape='RECTANGLE';key.data.size_y=.085
sceneunit=obj('面部 · 新骨相',parent=head)
if basic:light_studio()
elif 'skiprim' not in args:
 window=light('街巷 · 檐下回光',(38.96,-248.994,2.287),(39.76,-248.479,1.617),12.41,.577,(1.,.864,.726))
 window.data.shape='RECTANGLE';window.data.size_y=.86
 window.data.specular_factor=.69
 window.data.diffuse_factor=.44
# Differentiable rest surfaces in mm. Blender objects use metres.
P,F,rings,eyes=head_shape()
if not basic and 'measure' in args:
 core=D.objects['交领短袍.002']
 for h in [18,42,59,69,82,97,110]:
  S.frame_set(h);mat=np.array(core.matrix_world.inverted()@sceneunit.matrix_world)
  print('REG',h,np.round(mat[:3,:3],3),'eye',np.round(mat[:3,3]*1000.,1),'base',np.round((mat[:3,3]*1000.+mat[:3,:3]@[0,12,-147]),2))
 raise SystemExit(0)
def create_head():
 global skin,mask_ear,face
 if 'white' in args:skin=material('瓷土','b9ab99',.588)
 else:run('pear_skin')
 face=meshobj('刘记 · 梨摊主人',P*.001,F,[skin],smooth=True,parent=sceneunit)
 polish(face,2)
 if 'white' not in args:
  skin_channels(face)
 face['拓扑']='MPFB CC0 · 面部及耳廓四边环线，依两张原创参照调整'
 if 'white' in args:
  for c in eyes:
   M=Mesh();M.ball(c*.001,(.01441,.01345,.01345),skin,48,32);M.finish('眼球',parent=sceneunit)
 else:run('pear_look')
 if not basic:run('pear_neck')
 if 'hair' in args:run('pear_hair')
 if 'beard' in args:run('pear_roots')
create_head()
if basic:
 camera=obj('肖像镜头',D.cameras.new('标尺'))
 camera.data.type='ORTHO';camera.data.ortho_scale=.307 if 'hair' in args else .268
 S.camera=camera
 S.render.resolution_x=w;S.render.resolution_y=int(w*1.25)
 for m in task.split(','):
  a=radians(float(m))
  target=(0.,-.012,.009 if 'hair' in args else -.005)
  if 'close' in args:target=(0.,-.082,-.022);camera.data.ortho_scale=.175
  locate(camera,V(target)+V((sin(a),-cos(a),.0)),target)
  S.frame_set(97)
  write_frame('view'+m)
else:run('pear_print')
note('DONE')

