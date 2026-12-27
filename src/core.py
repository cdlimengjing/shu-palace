"""锦城雨歇 / Blender 5.3. Units are metres; look north along +Y."""
from math import *
from mathutils import Vector as V, Matrix, Euler, Quaternion
from pathlib import Path
import os,sys,time,bpy as b,bmesh,numpy as np,random,mathutils,gzip,json
D=b.data
S=b.context.scene
C=b.context
root=Path(__file__).resolve().parents[1]
os.chdir(root)
# The garden's local frame has been shifted ten ripple tiles north, near the
# latitude of the excavated terrace. Keep the wave solver in its local frame.
GN=105.
R=random.Random(160012)
U=R.uniform
pick=R.choice
def note(*args):print('SHU',round(time.perf_counter()-t0,2),*args,flush=True)
t0=time.perf_counter()
def group(name,parent=None):
 global G
 G=D.collections.get(name)
 if not G:
  G=D.collections.new(name); (parent or S.collection).children.link(G)
 return G
group('08｜营造')
def obj(name,mesh=None,pos=(0,0,0),angle=0,scale=1,parent=None,col=None):
 o=D.objects.new(name,mesh);(col or G).objects.link(o)
 if parent is not None:o.parent=parent
 o.location=pos
 if isinstance(angle,Quaternion):o.rotation_mode='QUATERNION';o.rotation_quaternion=angle
 elif isinstance(angle,(tuple,Euler,list)):o.rotation_euler=angle
 elif angle:o.rotation_euler.z=angle
 if isinstance(scale,(int,float,np.number)):o.scale=(float(scale),)*3
 else:o.scale=scale
 if not mesh:o.empty_display_size=.12
 return o
def instance(proto,pos,angle=0,scale=1,parent=None,name=None):
 o=obj(name or proto.name.split('.')[0],proto.data if isinstance(proto,b.types.Object) else proto,pos,angle,scale,parent)
 return o
def kill(o):D.objects.remove(o,do_unlink=True)
def drive(o,prop,expression,i=None):
 f=o.driver_add(prop,i) if i!=None else o.driver_add(prop)
 f.driver.expression=expression
 return f
def put(o,f,loc=None,rot=None,scale=None):
 if loc!=None:o.location=loc;o.keyframe_insert(data_path='location',frame=f)
 if rot!=None:
  if isinstance(rot,Quaternion):o.rotation_mode='QUATERNION';o.rotation_quaternion=rot;o.keyframe_insert(data_path='rotation_quaternion',frame=f)
  else:o.rotation_euler=rot;o.keyframe_insert(data_path='rotation_euler',frame=f)
 if scale!=None:o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale;o.keyframe_insert(data_path='scale',frame=f)
def arange(n):return [tau*i/n for i in range(n)]
def basis(z):
 z=V(z).normalized()
 a=z.cross(V((0,0,1)) if abs(z.z)<.95 else V((0,1,0))).normalized()
 return a,z.cross(a)
def bevel(o,width=.01,steps=2,angle=.57):
 md=o.modifiers.new('木石收角','BEVEL');md.width=width;md.segments=steps;md.limit_method='ANGLE';md.angle_limit=angle;md.harden_normals=True
 md.use_clamp_overlap=False
 return o
def uvbox(me):
 n=len(me.loops)
 if not n:return
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape((-1,3))
 idx=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',idx)
 norm=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',norm)
 cnt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',cnt)
 axes=np.repeat(np.abs(norm.reshape(-1,3)).argmax(1),cnt)
 uv=np.empty((n,2),np.float32);uv[:,0]=np.where(axes==0,v[idx,1],v[idx,0]);uv[:,1]=np.where(axes==2,v[idx,1],v[idx,2])
 lyr=me.uv_layers.new(name='米制展开');lyr.data.foreach_set('uv',uv.ravel())
def meshobj(name,verts,faces,mats,idx=None,smooth=None,pos=(0,0,0),angle=0,scale=1,parent=None,uv=False,bev=0,col=None):
 me=D.meshes.new(name);me.from_pydata(verts,[],faces)
 for m in mats:me.materials.append(m)
 if idx is not None:me.polygons.foreach_set('material_index',np.asarray(idx,dtype='i'))
 if smooth is not None:me.polygons.foreach_set('use_smooth',np.full(len(faces),True) if smooth is True else np.asarray(smooth,dtype='?'))
 me.update()
 if uv:uvbox(me)
 o=obj(name,me,pos,angle,scale,parent,col)
 if bev:bevel(o,bev)
 return o
Qfaces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
class Mesh:
 def __init__(self):
  self.v=[];self.f=[];self.m={};self.i=[];self.sm=[]
 def poly(self,ind,mat,sm=False):
  self.i.append(self.m.setdefault(mat,len(self.m)));self.sm.append(sm);self.f.append(ind)
 def face(self,vs,m,sm=False):
  i=len(self.v);self.v.extend(vs);self.poly(tuple(range(i,len(self.v))),m,sm)
 def block(self,vs,m):
  i=len(self.v);self.v.extend(vs)
  for a,c,d,e in Qfaces:self.poly((i+a,i+c,i+d,i+e),m)
 def box(self,x,y,z,w,d,h,m,rot=None):
  w*=.5;d*=.5;h*=.5
  if rot:
   if type(rot) in (tuple,list):rot=Euler(rot).to_matrix()
   elif isinstance(rot,(int,float)):rot=Matrix.Rotation(rot,3,'Z')
   cen=V((x,y,z));self.block([tuple(cen+rot@V((i*w,j*d,k*h))) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],m)
  else:self.block([(x-w,y-d,z-h),(x+w,y-d,z-h),(x+w,y+d,z-h),(x-w,y+d,z-h),(x-w,y-d,z+h),(x+w,y-d,z+h),(x+w,y+d,z+h),(x-w,y+d,z+h)],m)
 def beam(self,a,c,w,h,m):
  a=V(a);c=V(c);x,y=basis(c-a);x*=w*.5;y*=h*.5
  self.block([tuple(p+q) for p in (a,c) for q in (-x-y,x-y,x+y,-x+y)],m)
 def bridge(self,j,k,n,m,sm=True,close=True):
  for a in range(n if close else n-1):
   c=(a+1)%n;self.poly((j+a,j+c,k+c,k+a),m,sm)
 def tube(self,pts,rads,m,n=8,cap=True,sm=True):
  if isinstance(rads,(int,float,np.number)):rads=[rads]*len(pts)
  ps=[V(a) for a in pts];a0=len(self.v)
  for i,(p,r) in enumerate(zip(ps,rads)):
   z=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
   if not i:x,y=basis(z)
   else:
    y=z.cross(x).normalized();x=y.cross(z)
   j=len(self.v)
   self.v.extend(tuple(p+(x*cos(t)+y*sin(t))*float(r)) for t in arange(n))
   if i:self.bridge(j-n,j,n,m,sm)
  if cap:
   self.poly(tuple(range(a0,a0+n))[::-1],m);self.poly(tuple(range(j,j+n)),m)
 def rod(self,p,q,r,m,n=8,r2=None,sm=True):
  self.tube((p,q),(r,r if r2==None else r2),m,n,True,sm)
 def lathe(self,center,profile,m,n=24,rot=None,cap=True,sm=True):
  c=V(center);a0=len(self.v)
  for i,pr in enumerate(profile):
   r,z=pr[:2];k=len(self.v)
   for t in arange(n):
    d=V((r*cos(t),r*sin(t),z));self.v.append(tuple(c+(rot@d if rot else d)))
   if i:self.bridge(k-n,k,n,pr[2] if len(pr)>2 else m,sm)
  if cap:self.poly(tuple(range(a0,a0+n))[::-1],m);self.poly(tuple(range(k,k+n)),m)
 def ball(self,p,r,m,n=12,h=None,rot=None):
  x,y,z=p;a,c,d=(r,r,r) if isinstance(r,(int,float,np.number)) else r
  h=h or max(n//2,4);j=len(self.v)
  for i in range(1,h):
   u=pi*(i/h-.5);k=len(self.v)
   for t in arange(n):
    dx,dy,dz=a*cos(t)*cos(u),c*sin(t)*cos(u),d*sin(u)
    if rot:dx,dy,dz=rot@V((dx,dy,dz))
    self.v.append((x+dx,y+dy,z+dz))
   if i>1:self.bridge(k-n,k,n,m)
  v0=len(self.v);self.v.extend([tuple(V(p)+s*(rot@V((0,0,d)) if rot else V((0,0,d)))) for s in [-1,1]])
  for i in range(n):
   l=(i+1)%n;self.poly((j+l,j+i,v0),m,True);self.poly((k+i,k+l,v0+1),m,True)
 def grid(self,rows,m,sm=False,wrap=False,flip=False):
  j=len(self.v);n=len(rows[0])
  for i,row in enumerate(rows):
   k=len(self.v);self.v.extend(row)
   if i:
    if flip:self.bridge(k,k-n,n,m,sm,wrap)
    else:self.bridge(k-n,k,n,m,sm,wrap)
 def finish(self,name,*args,**kwargs):
  return meshobj(name,self.v,self.f,self.m,self.i,self.sm,*args,**kwargs)
def col(hexcode):
 if not isinstance(hexcode,str):return tuple(hexcode)+(1,)*(4-len(hexcode))
 return tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def assign(tree,inp,v):
 if isinstance(v,b.types.NodeSocket):tree.links.new(v,inp)
 else:inp.default_value=v
class Shader:
 def __init__(self,name,c='888888',rough=.52,metal=0,tree=None):
  if tree is not None:self.nt=tree;return
  self.m=m=D.materials.get(name) or D.materials.new(name)
  m.use_nodes=True;m.diffuse_color=col(c);self.nt=m.node_tree;self.nt.nodes.clear()
  self.out=self.add('OutputMaterial');self.bs=self.add('BsdfPrincipled');self.set('Base Color',col(c));self.set('Roughness',rough);self.set('Metallic',metal);self.connect(self.out.inputs[0],self.bs.outputs[0])
 def add(self,kind):
  n=self.nt.nodes.new('ShaderNode'+kind);k=len(self.nt.nodes)-1;n.location=(-220*(k//5+1),350-(k%5)*355);return n
 def connect(self,inp,value):assign(self.nt,inp,value)
 def set(self,inp,value):self.connect(self.bs.inputs[inp],value)
 def op(self,kind,*args,clamp=False):
  n=self.add('Math');n.operation=kind;n.use_clamp=clamp
  for i,a in enumerate(args):self.connect(n.inputs[i],a)
  return n.outputs[0]
 def vec(self,kind,*args):
  n=self.add('VectorMath');n.operation=kind
  for i,a in enumerate(args):self.connect(n.inputs[3 if i==1 and kind=='SCALE' else i],a)
  return n.outputs[1 if kind in ['LENGTH','DISTANCE','DOT_PRODUCT'] else 0]
 def split(self,v):
  n=self.add('SeparateXYZ');self.connect(n.inputs[0],v);return n.outputs
 def combine(self,x=0,y=0,z=0):
  n=self.add('CombineXYZ')
  for k,a in enumerate([x,y,z]):self.connect(n.inputs[k],a)
  return n.outputs[0]
 def remap(self,v,x0,x1,y0=0,y1=1,smooth=False):
  n=self.add('MapRange');n.clamp=True
  if smooth:n.interpolation_type='SMOOTHSTEP'
  for i,a in enumerate([v,x0,x1,y0,y1]):self.connect(n.inputs[i],a)
  return n.outputs[0]
 def mix(self,fac,a,c,mode='MIX'):
  n=self.add('MixRGB');n.blend_type=mode
  for i,x in enumerate([fac,a,c]):
   if i>0 and isinstance(x,(float,int)):x=(x,x,x,1)
   self.connect(n.inputs[i],col(x) if isinstance(x,str) else x)
  return n.outputs[0]
 def noise(self,v,scale=1,detail=3,rough=.57,distort=0,w=None):
  n=self.add('TexNoise')
  if w!=None:n.noise_dimensions='4D';self.connect(n.inputs['W'],w)
  self.connect(n.inputs[0],v)
  for k,r in [('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',distort)]:n.inputs[k].default_value=r
  return n.outputs[0]
 def tex(self,kind='Object'):return self.add('TexCoord').outputs[kind]
 def pos(self):return self.add('NewGeometry').outputs[0]
 def value(self,exp):
  n=self.add('Value');drive(n.outputs[0],'default_value',exp);return n.outputs[0]
 def bump(self,height,strength=.3,distance=.003,normal=None):
  n=self.add('Bump');self.connect(n.inputs['Strength'],strength);self.connect(n.inputs['Distance'],distance);self.connect(n.inputs['Height'],height)
  if normal:self.connect(n.inputs['Normal'],normal)
  self.set('Normal',n.outputs[0]);return n.outputs[0]
 def img(self,key,uv,kind='diff',project='FLAT',ext='REPEAT'):
  p=root/'assets'/key
  file=next(p.glob('*_'+kind+'_*.jpg'),None)
  if not file and kind=='diff':file=next(p.glob('*_col_*.jpg'))
  if not file:return None
  im=D.images.load(str(file),check_existing=True)
  if kind not in ['diff','col']:im.colorspace_settings.name='Non-Color'
  n=self.add('TexImage');n.image=im;n.projection=project;n.extension=ext
  if project=='BOX':n.projection_blend=.22
  self.connect(n.inputs[0],uv);return n.outputs[0]
 def pbr(self,key,size=2,tint=None,grain=.55,rough=None,normal=.5,project='FLAT',uv=None):
  uv=uv or self.tex('UV' if project=='FLAT' else 'Object')
  crd=self.vec('DIVIDE',uv,(size,)*3 if isinstance(size,(float,int)) else size)
  d=self.img(key,crd,'diff',project)
  if tint:
   g=self.add('RGBToBW');self.connect(g.inputs[0],d);g=g.outputs[0]
   a=self.remap(g,*grain,.32,1.52) if isinstance(grain,(tuple,list)) else self.remap(g,.025,.36,.22,1.85)
   d=self.mix(1,tint,a,'MULTIPLY')
   if type(grain)==float:d=self.mix(grain,tint,d)
  self.set('Base Color',d)
  if rough:
   r=self.img(key,crd,'rough',project)
   if r:self.set('Roughness',self.remap(r,.12,.95,*rough))
  if normal:
   if project=='FLAT':
    norm=self.img(key,crd,'nor_gl',project)
    if norm:
     nm=self.add('NormalMap');nm.inputs[0].default_value=normal;self.connect(nm.inputs[1],norm);self.set('Normal',nm.outputs[0])
   else:
    h=self.img(key,crd,'disp',project) or d;self.bump(h,normal,.012)
  return d
def material(*args,**kw):return Shader(*args,**kw).m
def point(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,aim,en,size,c,kind='AREA'):
 dat=D.lights.new(name,kind);dat.energy=en;dat.color=c
 if kind=='AREA':dat.shape='DISK';dat.size=size
 elif kind=='SUN':dat.angle=size
 else:dat.shadow_soft_size=size
 o=obj(name,dat,p);point(o,aim);return o
def gpu():
 try:
  pr=C.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
  for dev in pr.devices:dev.use=dev.type=='OPTIX'
  assert any(d.use for d in pr.devices)
  S.cycles.device='GPU';S.cycles.denoiser='OPTIX';S.cycles.denoising_use_gpu=True
 except Exception as x:
  print('CPU',x);S.cycles.device='CPU';S.cycles.denoiser='OPENIMAGEDENOISE'
def run(filename):
 f=root/'src'/(filename+'.py');note(filename)
 exec(compile(f.read_text(encoding='utf-8-sig'),str(f),'exec'),globals())
