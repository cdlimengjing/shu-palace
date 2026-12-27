from pathlib import Path
import math,sys,numpy as np,bpy as b,bmesh
root=Path(__file__).resolve().parents[1]
src=root/'src'; dst=root/'阶段交付/六代群像'
work=root/'work/cast6/ind';D=b.data;C=b.context;s=C.scene
names=['梨摊主','饼摊掌柜','脚夫','门卫','文吏','侍女']
def sm(a,l,r):
 v=np.clip((a-l)/(r-l),0,1);return v*v*(3-2*v)
def coords(m):
 p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());return p.astype(float)
def vec(m,name,arr):
 a=m.attributes.new(name,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(arr,'f').ravel())
def bind(i):
 with D.libraries.load(str(work/f'raw{i}.blend')) as (a,d):d.objects=['raw'+str(i)]
 o=d.objects[0];m=o.data
 s.collection.objects.link(o);C.view_layer.objects.active=o
 shoulder,wrist,neck,hem,foot,yshift,table=spec[i]
 # Match the centre of each arm to its elbow and wrist socket before skinning.
 bm=bmesh.new();bm.from_mesh(m)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if (abs(v.co.x)>wrist and v.co.z>.84) or v.co.z<([0,.146,.137,.151,.151,.094][i]) or (i==5 and v.co.z<.163 and abs(v.co.x)<.105 and abs(v.co.y)<.107)],context='VERTS')
 bm.to_mesh(m);bm.free();m.update()
 p=coords(m);x,y,z=p.T.copy();a=abs(x);side=np.sign(x)
 xx,yy,zz=np.array(table).T
 dz=z-np.interp(a,xx,zz);dy=y-np.interp(a,xx,yy)
 mask=sm(a,shoulder-.083,shoulder+.086)*sm(z,1.015,1.115)
 if i==1:mask=sm(a,shoulder-.074,shoulder+.093)*sm(z,.82,1.02)
 extent=np.clip((a-shoulder)/(wrist-shoulder),-.25,1)
 base=.182+.018*(i==1)
 px=base+(.439-base)*extent
 pz=1.334-.412*extent
 r=np.hypot(dz,dy)
 gain=1.+sm(extent,.72,1.)*(.053/np.maximum(r,.012)-1)
 if i==1:gain*=1-.14*sm(extent,.05,.47)*sm(extent,.97,.8)
 # Keep the arm forward of the seam as it folds down.
 p[:,0]=x*(1-mask)+side*(px+.838*dz*gain+.020*np.sin(np.pi*extent))*mask
 p[:,1]=(y+yshift)*(1-mask)+(dy*gain-.010*extent)*mask
 p[:,2]=(z+(1.402-neck)*sm(z,.85,neck)*sm(z,neck+.38,neck))*(1-mask)+(pz+.54*dz*gain)*mask
 # Centre shoes on the contact pivots without pulling the entire robe inward.
 shoe_region=sm(z,hem+.04,hem-.095)
 p[:,0]+=np.tanh(x/.105)*(.164-foot)*shoe_region
 if i!=5:
  t=sm(z,.345,.166)
  p[:,0]=(1-t)*p[:,0]+t*side*(.151+(a-[0,.203,.173,.203,.181][i])*[0,.805,1,.76,.58][i])
  p[:,1]=(1-t)*p[:,1]+t*(y-[0,.057,.036,.042,.034][i])*.88
 if i in (3,4,5):p[:,1]-=.028*sm(z,.81,.45)*sm(z,hem-.095,hem-.04)*sm(-y,.025,.13)
 if i==1:p[:,0]*=1-.12*sm(z,.2,.4)*sm(z,1.35,1.20)*(1-mask)
 if i==5:p[:,2]+=.018*sm(z,.31,.16)
 m.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel());m.update()
 ax,ay,az=p.T
 armwt=sm(a,shoulder-.054,shoulder+.076)*sm(z,1.008 if i!=1 else .82,1.109 if i!=1 else 1.015)
 ew=sm(extent,.33,.72)
 leg=sm(az,.92,.634)*(1-armwt)
 if i in (3,4,5):leg*=1-.15*sm(z,hem-.09,hem+.01)*sm(z,.77,.56)
 knee=sm(az,.596,.377);shoe=sm(az,.18,.092)
 cloth=sm(z,hem-.102,hem-.045)*sm(z,.932,.758)
 width=.014+cloth*(.41 if i in (3,4,5) else .16)
 split=sm(ax,-width,width)
 core=1-armwt-leg
 spine=sm(az,.959,1.145);chest=sm(az,1.062,1.222);head=sm(az,1.345,1.447)
 W={'Hips':core*(1-spine),'Spine':core*spine*(1-chest),'Chest':core*spine*chest*(1-head),'Head':core*head}
 for j,suf in [(1,'.L'),(-1,'.R')]:
  l=leg*(split if j==1 else 1-split)
  W['Thigh'+suf]=l*(1-knee);W['Shin'+suf]=l*knee*(1-shoe);W['Foot'+suf]=l*knee*shoe
  u=armwt*(side==j)
  clav=sm(az,1.19,1.326)*sm(a,.075,.187)*sm(a,.3,.2)*(side==j)
  part=W['Chest']*clav*.57;W['Chest']-=part
  W['Clavicle'+suf]=part+u*(1-ew)*clav*.61
  W['UpperArm'+suf]=u*(1-ew)*(1-clav*.61);W['Forearm'+suf]=u*ew
 assert np.max(abs(sum(W.values())-1))<.0001
 for name,values in W.items():
  g=o.vertex_groups.new(name=name)
  bins=np.rint(values*500).astype(int);ix=np.argsort(bins);unique,first=np.unique(bins[ix],return_index=True)
  for weight,group in zip(unique,np.split(ix,first[1:])):
   if weight:g.add(group.tolist(),float(weight)/500,'REPLACE')
 mat=m.materials[0];mat.name=names[i]+' · 素织'
 bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.79
 bs.inputs['Specular IOR Level'].default_value=.25
 coat=sm(az,.2,.34)*sm(az,1.427,1.337)*(1-armwt*sm(extent,.42,.55)*(i in [1,2]))
 vec(m,'cloth',np.repeat(coat[:,None],3,1));vec(m,'dye',np.ones_like(p))
 o.name='六代·近'+str(i);o.data.name=names[i]+'独立网格';o['独立原型']=names[i]
 return boots(o,i)
def boots(o,i):
 shoe=base.copy();shoe.data=base.data.copy();shoe.modifiers.clear();shoe.parent=None;shoe.matrix_world.identity();shoe.shape_key_clear()
 s.collection.objects.link(shoe)
 bm=bmesh.new();bm.from_mesh(shoe.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>(.237 if i==5 else .205)],context='VERTS')
 bm.to_mesh(shoe.data);bm.free();shoe.data.update()
 b.ops.object.select_all(action='DESELECT')
 o.select_set(True);shoe.select_set(True);C.view_layer.objects.active=o;b.ops.object.join()
 return o
spec={
 1:(.271,.543,1.30,.411,.197,-.024,[(.20,.04,1.22),(.32,.048,1.155),(.43,.033,1.10),(.50,.025,1.08),(.543,-.011,1.035)]),
 2:(.198,.61,1.484,.63,.171,-.027,[(.18,.065,1.371),(.36,.03,1.354),(.473,.021,1.365),(.531,-.01,1.383),(.61,-.052,1.40)]),
 4:(.22,.616,1.414,.31,.184,-.012,[(.20,.04,1.29),(.34,.035,1.252),(.45,0,1.221),(.55,-.043,1.205),(.616,-.09,1.20)]),
 5:(.17,.570,1.391,.158,.060,.012,[(.17,.005,1.284),(.30,.006,1.241),(.45,.007,1.229),(.57,.011,1.247)]),
 3:(.216,.600,1.467,.472,.178,-.02,[(.19,.06,1.332),(.32,.055,1.31),(.475,.025,1.285),(.56,-.02,1.279),(.6,-.032,1.293)])}
def morph(o):
 m=o.data;p=coords(m);x,y,z=p.T
 o.shape_key_add(name='静止')
 for j,label in [(1,'左摆'),(-1,'右摆'),(0,'呼吸')]:
  k=o.shape_key_add(name=label,from_mix=False);k.slider_min=-1
  v=p.copy()
  if j:
   motion=sm(z,.94,.47)*sm(z,hemline-.015,hemline+.06)*sm(j*x,-.04,.17)
   v[:,1]+=motion*.011;v[:,0]+=motion*j*.006
  else:
   v[:,1]+=sm(abs(x),.22,.13)*np.exp(-((z-1.21)/.15)**2)*y*.023
  k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
 o.data.update()
def reduced(o,level,target):
 q=o.copy();q.data=o.data.copy();s.collection.objects.link(q);C.view_layer.objects.active=q
 q.name='六代·'+level+str(i);q.data.name=names[i]+' · '+level
 m=q.modifiers.new('精简','DECIMATE');m.ratio=target/len(q.data.polygons);m.use_collapse_triangulate=True
 b.ops.object.modifier_apply(modifier=m.name)
 return q
base=D.objects['梨摊主 · 交领衣与全身'];arm=base.parent
keys=['六代·近0','六代·中0','六代·远0','袖手·中','袖手·远']
with D.libraries.load(str(work.parent/'actors.blend')) as (ls,ld):ld.objects=keys[:]
lib=set(ld.objects);near=[(D.objects[keys[0]],None)]
for i in range(1,6):
 o=bind(i)
 for level,target in [('中',28500),('远',3550)]:
  q=reduced(o,level,target);lib.add(q);s.collection.objects.unlink(q)
 hemline=spec[i][3]
 morph(o);s.collection.objects.unlink(o)
 near.append((o,None));lib.add(o)
 print('BOUND',i,o.name,len(o.data.vertices),flush=True)
D.libraries.write(str(work/'actors.blend'),lib,fake_user=True,compress=True)
C.preferences.filepaths.save_version=0
stage=(src/'cast6_stage.py').read_text('utf8').replace('六人同台·同步试走.blend','独立六人·试走母版.blend').replace('六种体貌','六个独立 Tripo 人物').replace('for f in (62,24,128):','for f in (62,24,128,12,39):')
exec(compile(stage,'stage','exec'))

