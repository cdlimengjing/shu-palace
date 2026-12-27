import bpy as b, math, json, pathlib
from mathutils import Vector as V,Matrix as M
p=pathlib.Path(__file__).resolve().parents[1]
out=p/'阶段交付/人物试镜·梨摊/Tripo-H3.5'
s=b.context.scene
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
b.ops.import_scene.gltf(filepath=str(out/'梨摊主·H3.5.glb'),merge_vertices=False)
actor=next(o for o in s.objects if o.type=='MESH')
actor.name='梨摊主 · Tripo H3.5'
actor.matrix_world=M.Rotation(-math.pi/2,4,'Z')@M.Scale(1.76,4)@actor.matrix_world
b.context.view_layer.update()
print('MESH',len(actor.data.polygons),len(actor.data.vertices),actor.dimensions[:],[(im.name,im.size[:]) for im in b.data.images],flush=True)
import numpy as np
mesh=actor.data
pos=np.empty((len(mesh.vertices),3),np.float32)
mesh.vertices.foreach_get('co',pos.ravel())
m=np.asarray(actor.matrix_world,dtype=float)
world=pos@m[:3,:3].T+m[:3,3]
x,y,z=world.T
for sign in (-1,1):
 idx=(x*sign>0)&(z<.255)
 h=z[idx];d=y[idx]
 t=np.clip((.255-h)/.166,0,1)
 slope=np.interp(d,[-.14,-.12,-.10,-.08,-.06,-.04,-.02,0,.02,.04,.06,.08,.10,.12,.14],[0,0,.0013,.0036,.0062,.0091,.012,.0152,.0183,.021,.0223,.0236,.0258,.0287,.031])
 h=h-slope
 h-=h.min()
 z[idx]+=t*t*(3-2*t)*(h-z[idx])
 print("Sole",sign,[round(float(z[idx&(abs(y-v)<.025)].min()),6) for v in [-.11,-.04,.01,.095]],flush=True)
mesh.vertices.foreach_set('co',np.ascontiguousarray((world-m[:3,3])@np.linalg.inv(m[:3,:3]).T,dtype='f').ravel())
mesh.update()
del pos,world,x,y,z
b.context.preferences.filepaths.save_version=0
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.render.use_persistent_data=True
pr=b.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'
pr.refresh_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
if any(d.use for d in pr.devices):s.cycles.device='GPU'
s.world=b.data.worlds.new('天光')
s.world.color=(.115,.143,.17)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def point(o,target):
 o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,energy,color,size in [((-1.7,-2.0,2.9),165,(1,.89,.76),2.1),((1.8,-1.7,1.8),80,(.74,.87,1),2.2),((1,1.4,2.6),210,(1,.85,.66),1.3)]:
 b.ops.object.light_add(type='AREA',location=pos)
 l=b.context.object;l.data.energy=energy;l.data.color=color;l.data.shape='DISK';l.data.size=size
 point(l,(0,0,1.1))
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0002))
floor=b.context.object
mat=b.data.materials.new('地面')
mat.diffuse_color=(.075,.088,.093,1)
floor.data.materials.append(mat)
b.ops.object.camera_add()
cam=b.context.object;s.camera=cam
cam.data.type='ORTHO'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
def shot(name,yaw,h,scale,w=800,y=1200,offset=0):
 a=math.radians(yaw)
 cam.location=(math.sin(a)*4,-math.cos(a)*4+offset,h+.19)
 point(cam,(0,offset,h))
 cam.data.ortho_scale=scale
 s.render.resolution_x=w;s.render.resolution_y=y
 s.render.filepath=str(out/(name+'.png'))
 if name=='正面':
  b.ops.object.select_all(action='DESELECT')
  actor.select_set(True);b.context.view_layer.objects.active=actor
  b.ops.wm.save_as_mainfile(filepath=str(out/'梨摊主·静态试镜.blend'),compress=True)
 b.ops.render.render(write_still=True)
shot('正面',0,.88,1.97)
shot('侧面',90,.88,1.97)
shot('背面',180,.88,1.97)




shot('近景',32,1.534,.524,960,1040,-.018)
shot('侧脸',-82,1.534,.524,960,1040,-.018)
shot('衣褶',-25,1.058,1.25,1400,1050)
work=p/'work'/'h35turn'
work.mkdir(exist_ok=True)
out=work
s.cycles.samples=4
for i in range(144):
 shot('%04d'%i,360*i/144,.88,2.01,720,1080)

