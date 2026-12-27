from pathlib import Path
import math,json,sys
import bpy as b, bmesh, numpy as np
from mathutils import Vector as V,Matrix as M
root=Path(__file__).resolve().parents[1]
w=root/'work/walk6';source=root/'work/triposr/v5Final'
dest=root/'阶段交付/人物试镜·梨摊/Tripo-H3.5'
b.ops.wm.open_mainfile(filepath=str(w/'base.blend'))
s=b.context.scene;D=b.data;C=b.context
b.context.preferences.filepaths.save_version=0
s.frame_start=1;s.frame_end=144;s.render.fps=24
obj=C.object
mesh=obj.data
def pts(me):
 p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel());return p
def sm(a,l,r):
 u=np.clip((a-l)/(r-l),0,1);return u*u*(3-2*u)
# Trim on a plane inside the woven cuff, then fit the cut edge to the original sleeve lining.
bm=bmesh.new();bm.from_mesh(mesh)
remove=[]
for pt in bm.verts:
 x,y,z=pt.co
 if abs(x)>.31 and .535*(abs(x)-.46)+.845*(.888-z)>-.036:remove.append(pt)
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(mesh);bm.free();mesh.update()
p=pts(mesh).astype(float);x,y,z=p.T.copy();a=abs(x);sign=np.sign(x)
q=.535*(a-.46)+.845*(.888-z);lat=.845*(a-.46)+.535*(z-.888)
end=sm(q,-.178,-.065)*sm(a,.272,.349)
dep=y-np.interp(q,[-.17,-.10,-.04],[.003,-.012,-.027])
lat+=.012
rad=np.hypot(lat,dep)
r=1+sm(q,-.14,-.066)*(.0505/np.maximum(rad,.0001)-1)
p[:,0]+=end*(sign*(.46+.845*lat*r+.535*q)-x)
p[:,1]+=end*(-.011-.116*q+dep*r-y)
p[:,2]+=end*(.888+.535*lat*r-.845*q-z)
# Align the ankle and toe pivot with the fifth-version skeleton.
p[:,1]-=.056*sm(z,.54,.16)
p[:,0]-=.004*sign*sm(z,.53,.2)
p[:,2]=np.where(z<.02,np.interp(z,[0,.004,.02],[.0005,.0015,.02]),p[:,2])
# Slight clearance at the side slits and thighs.
p[:,0]-=.010*sign*sm(a,.14,.212)*sm(z,.55,.69)*sm(z,1.,.75)
mesh.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel())
mesh.update()
# Import the actor hierarchy and its linked actions, leaving the street set out.
with D.libraries.load(str(source/'行步.blend'),link=False) as (ls,ld):
 ld.objects=list(ls.objects)
arm=next(o for o in ld.objects if o and o.name=='卖梨人 · 全身骨架')
old=[arm,*arm.children_recursive]
def collection(name):
 c=D.collections.new(name);s.collection.children.link(c);return c
left=collection('01  第五版 · 街前迎客')
right=collection('02  H3.5 · 同步行步')
for ob in old:left.objects.link(ob)
arm.matrix_world=M.Identity(4)
arm.data.pose_position='POSE'
rig=arm.copy();rig.name='H3.5 · 步行骨架';rig.data=arm.data.copy()
right.objects.link(rig)
for ob in old:
 if ob.name.startswith(('手 · 五指','腕与衬袖')):
  twin=ob.copy();twin.parent=rig;right.objects.link(twin)
for coll in list(obj.users_collection):coll.objects.unlink(obj)
right.objects.link(obj)
obj.name='梨摊主 · 交领衣与全身';obj.parent=rig
# Smooth skinning in anatomical zones. Keep cloth between thighs from pinning to either knee.
armwt=sm(a,.145+.18*sm(z,1.16,.9),.244+.13*sm(z,1.16,.9))*sm(z,.7,.862)
armwt=np.where((a>.29)&(z>.819),1.,armwt)
armwt*=sm(z,1.407,1.31)
ew=sm(.84*(1.106-z)+.54*(a-.327),-.105,.091)
leg=sm(z,.898,.635)*(1-.32*sm(abs(y),.088,.159)*sm(z,.595,.665)*sm(z,.86,.735))
knee=sm(z,.607,.373);shoe=sm(z,.189,.096)
split=sm(x,-.018-.117*sm(z,.601,.681),.018+.117*sm(z,.601,.681))
core=(1-armwt)*(1-leg)
spine=sm(z,.947,1.137);chest=sm(z,1.058,1.224);head=sm(z,1.36,1.465)
W={'Hips':core*(1-spine),'Spine':core*spine*(1-chest),'Chest':core*spine*chest*(1-head),'Head':core*head}
for side,suf in [(1,'.L'),(-1,'.R')]:
 l=leg*(1-armwt)*(split if side==1 else 1-split)
 W['Thigh'+suf]=l*(1-knee);W['Shin'+suf]=l*knee*(1-shoe);W['Foot'+suf]=l*knee*shoe
 u=armwt*(side==sign)
 clav=sm(z,1.19,1.326)*sm(a,.075,.187)*sm(a,.3,.2)*(side==sign)
 part=W['Chest']*clav*.57
 W['Chest']-=part
 W['Clavicle'+suf]=part+u*(1-ew)*clav*.61
 W['UpperArm'+suf]=u*(1-ew)*(1-clav*.61);W['Forearm'+suf]=u*ew
assert np.max(abs(sum(W.values())-1))<.0001
for name,values in W.items():
 g=obj.vertex_groups.new(name=name)
 bins=np.rint(values*500).astype(int);ix=np.argsort(bins);unique,first=np.unique(bins[ix],return_index=True)
 for weight,group in zip(unique,np.split(ix,first[1:])):
  if weight:g.add(group.tolist(),float(weight)/500,'REPLACE')
md=obj.modifiers.new('步行 · 保持体积','ARMATURE');md.object=rig;md.use_deform_preserve_volume=True
# Sash and hem follow the hips with a small delayed oscillation.
obj.shape_key_add(name='静止')
for j,label in [(1,'左摆'),(-1,'右摆')]:
 key=obj.shape_key_add(name=label,from_mix=False);key.slider_min=-1
 v=p.copy();mask=sm(z,.93,.68)*sm(z,.614,.66)*sm(x*j,-.021,.18)*(1-armwt)
 v[:,1]+=mask*.010;v[:,2]+=mask*.007*np.sin(23*x);v[:,0]+=j*mask*.005
 key.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
 ref=D.objects['TripoSR · 交领衫裤与布鞋'].data.shape_keys.key_blocks['随步 · '+('.L' if j==1 else '.R')]
 for f in range(1,145):
  s.frame_set(f);key.value=ref.value;key.keyframe_insert('value',frame=f)
# Time the lid and cheek changes to the earlier performance.
def morph(label,xyz,fun):
 key=obj.shape_key_add(name=label,from_mix=False)
 key.data.foreach_set('co',np.ascontiguousarray(xyz,'f').ravel())
 for f in range(1,145):
  key.value=float(fun(f));key.keyframe_insert('value',frame=f)
def pulse(f,c,l,r):return math.exp(-((f-c)/(l if f<c else r))**2)
v=p.copy()
dx=abs(x+.002)-.033
dz=z-1.575-.09*dx
lid=sm(abs(dx),.012,.022)*sm(-y,.088,.106)
v[:,2]+=lid*np.interp(dz,[-.021,-.007,.0065,.019],[0,.0049,-.0064,0])
v[:,1]-=lid*sm(abs(dz),.006,.015)*.0004
morph('迎客 · 眨眼',v,lambda f:sum(pulse(f,c,1.08,1.74) for c in (34,94,139)))
v=p.copy()
corner=np.exp(-((a-.027)/.017)**2-((z-1.51)/.020)**2)*sm(-y,.076,.098)
v[:,2]+=corner*.0033;v[:,0]+=sign*corner*.0021
morph('迎客 · 微笑',v,lambda f:.26*pulse(f,78,10,9)+.94*pulse(f,124,13,22))
v=p.copy()
ribs=sm(a,.192,.095)*np.exp(-((z-1.204)/.125)**2)
v[:,1]+=ribs*y*.026;v[:,2]+=ribs*.0026
morph('呼吸',v,lambda f:.5+.5*math.sin(f*.105))
# Turn the original uneven street into a flat, neutral test surface.
tracks={(e['side'],e['frame']):e for e in json.loads((source/'track.json').read_bytes())}
mid=[]
for f in range(1,145):
 s.frame_set(f)
 mid.append(np.array(arm.pose.bones['Hips'].head))
bias=np.convolve(np.pad([t[2] for t in mid],(5,5),mode='edge'),np.ones(11)/11,'valid')
guide=np.array([np.average(mid[max(0,i-7):i+8],axis=0) for i in range(len(mid))])
guide[:7]=np.array(mid[:7])*.85+guide[:7]*.15
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=3.625
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.cycles.samples=6;s.cycles.max_bounces=3;s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=True;s.cycles_curves.subdivisions=0
D.orphans_purge(do_recursive=True)
for ob in list(s.objects):
 if ob.type=='LIGHT':D.objects.remove(ob,do_unlink=True)
def light(loc,energy,size,color):
 b.ops.object.light_add(type='AREA',location=loc);l=C.object;l.data.energy=energy;l.data.size=size;l.data.color=color
 l.rotation_euler=(V((-.15,0,1.07))-l.location).to_track_quat('-Z','Y').to_euler()
light((-2.5,-3.6,4.7),465,4.5,(1,.9,.78))
light((3.1,-2.8,3.8),245,4,(.77,.87,1))
light((0,2.4,3.5),345,3,(1,.88,.72))
ground=next(ob for ob in s.objects if ob.type=='MESH' and ob.parent is None and len(ob.data.vertices)==4)
ground.data.materials[0].diffuse_color=(.11,.125,.133,1)
mat=ground.data.materials[0]
if not mat.node_tree:mat.use_nodes=True
nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Roughness'].default_value=.94
bs.inputs['Specular IOR Level'].default_value=.17
def node(typ):return nt.nodes.new('ShaderNode'+typ)
def feed(pin,val):
 if isinstance(val,b.types.NodeSocket):nt.links.new(val,pin)
 else:pin.default_value=val
def calc(op,x,y):
 n=node('Math');n.operation=op;feed(n.inputs[0],x);feed(n.inputs[1],y);return n.outputs[0]
tex=node('TexCoord').outputs['Object']
sep=node('SeparateXYZ');feed(sep.inputs[0],tex)
noise=node('TexNoise');feed(noise.inputs[0],tex);noise.inputs['Scale'].default_value=12
val=calc('MULTIPLY',noise.outputs[0],.024)
for axis in [0,1]:
 dist=calc('ABSOLUTE',calc('PINGPONG',sep.outputs[axis],.4),0)
 val=calc('ADD',val,calc('MULTIPLY',calc('LESS_THAN',dist,.0015),.016))
color=node('VectorMath');color.operation='ADD';feed(color.inputs[0],(.053,.068,.071));feed(color.inputs[1],val);feed(bs.inputs['Base Color'],color.outputs[0])
s.world.color=(.195,.214,.24)
arm.location.x=-.90625;rig.location.x=.90625
arm.location.z=rig.location.z=-.042
# Both arms point to identical motion; adjust each lifted foot for that model's sole.
rig.animation_data.action=arm.animation_data.action.copy()
def mesh_pts(o):return pts(o.data).astype(float)
oldp=mesh_pts(D.objects['TripoSR · 交领衫裤与布鞋'])
audit={}
for actor,verts in [(arm,oldp),(rig,p)]:
 for j,d in [(-1,'.R'),(1,'.L')]:
  sole=verts[(verts[:,0]*j>0)&(verts[:,2]<.05)]
  if actor==arm:sole=np.vstack([sole,mesh_pts(D.objects['布鞋 · 层底'+d])])
  pb=actor.pose.bones['Foot'+d]
  inv=pb.bone.matrix_local.inverted()
  profile=[]
  for f in range(1,145):
   s.frame_set(f)
   m=pb.matrix@inv
   low=np.min(sole@np.array(m[2][:3]))+m[2][3]+actor.location.z
   e=tracks[j,f];swing=e['swing']
   height=max(0.,(.021*math.sin(math.pi*swing)**.94+.0038*math.sin(2*math.pi*swing)+.0215*math.sin(math.pi*swing)**2*math.exp(-((swing-.687)/.112)**2))*(1-.39*sm(e['event'],4,7)))
   delta=height-low
   pb.location+=(pb.matrix.to_3x3()@pb.rotation_quaternion.to_matrix().inverted()).inverted()@V((0,0,delta))
   pb.keyframe_insert('location',frame=f)
   profile.append((f,float(low),float(height)))
  audit[actor.name+d]=profile
for f,c in enumerate(guide,1):
 cam.location=(c[0]+.019,c[1]-7.1,1.43)
 cam.rotation_euler=(V((c[0]+.019,c[1],.878))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=f)
s['说明']='左右共用第五版迎客的步态，脚底按各自鞋型调至水平地面。右侧 H3.5 保留原手及袖口。'
s['步态来源']='Fukuchi, Fukuchi & Duarte, WBDS 31C / 31S, CC BY 4.0, https://doi.org/10.6084/m9.figshare.5722711.v6 · phase aligned and adapted for turns and contact'
s.frame_set(18)
s.render.filepath='//动作序列/'
for a0 in (rig,arm):a0.show_in_front=False
for screen in D.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='TEXTURE'
b.ops.object.select_all(action='DESELECT');C.view_layer.objects.active=rig;rig.select_set(True)
print('BOUND',len(mesh.vertices),len(mesh.polygons),len(rig.pose.bones),flush=True)
(w/'feet.json').write_text(json.dumps(audit))
b.ops.wm.save_as_mainfile(filepath=str(dest/'两版同步行走.blend'),compress=True)

