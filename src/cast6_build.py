"""Create six related, articulated bodies. Z is height, negative Y is forward. Do not shift the cuff or sole."""
import bpy as b, numpy as np, pathlib,sys,math,json
from math import sin,cos,pi,tau
from mathutils import Vector as V, Matrix
root=pathlib.Path(__file__).resolve().parents[1]
dst=root/'阶段交付/六代群像';dst.mkdir(exist_ok=True)
work=root/'work/cast6';D=b.data;C=b.context;s=C.scene
C.preferences.filepaths.save_version=0
base=D.objects['梨摊主 · 交领衣与全身'];arm=base.parent
with D.libraries.load(str(work/'lod.blend'))as (src,ld):ld.objects=list(src.objects)
names=['梨摊主','饼摊掌柜','脚夫','门卫','文吏','侍女']
# height bias, upper arm width, belly, upper chest, cheek, jaw, nose projection
params=[(0,0,0,0,0,0,0),(-.063,.12,.315,.16,.13,.173,.001),(.048,-.055,-.113,-.068,-.078,-.087,.006),(.022,.108,.04,.16,.045,.112,.003),(-.014,-.044,-.035,-.054,-.032,-.03,.004),(-.078,-.123,-.108,-.123,-.055,-.16,-.008)]
colors=[(1,1,1),(.48,.228,.126),(.128,.265,.353),(.32,.058,.045),(.066,.181,.195),(.46,.79,.69)]
def sm(q,l,r):
 v=np.clip((q-l)/(r-l),0,1);return v*v*(3-2*v)
def position(pts):
 v=np.empty((len(pts),3),'f');pts.foreach_get('co',v.ravel());return v
def vec(me,name,values):
 a=me.attributes.new(name,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.ascontiguousarray(values,'f').ravel())
def shape(o,i):
 h,armw,belly,ch,cheek,jaw,nose=params[i]
 m=o.data;p=position(m.vertices);x,y,z=p.T.copy();a=abs(x)
 u=sm(z,.54,.91)*sm(z,1.46,1.324)
 shoulder=sm(z,1.02,1.31)
 sleeve=sm(a,.193+.155*sm(z,1.20,.93),.285+.137*sm(z,1.20,.93))
 mask=sm(a,.383,.21)*sm(z,.422,.822)
 head=sm(z,1.363,1.469);chin=sm(z,1.558,1.467)
 face=head*sm(-y,.025,.094)
 eye=np.exp(-((a-.035)/.023)**2-((z-1.575)/.013)**2)
 waist=np.exp(-((z-1.019)/.149)**2)
 q=p.copy()
 q[:,0]+=x*(mask*u*(belly*waist+ch*shoulder*.91)+head*(cheek*(1-chin)+jaw*chin)*sm(z,1.69,1.60))
 q[:,1]+=y*(mask*u*(belly*waist+ch*shoulder)+armw*sleeve*sm(a,.424,.315))
 q[:,1]-=belly*.085*waist*sm(-y,0,.09)*mask
 q[:,2]+=h*sm(z,.62,1.46)*sm(a,.408,.182)
 q[:,1]-=face*(nose*np.exp(-(x/.019)**2-((z-1.538)/.026)**2)+.004*chin*jaw*6)
 q[:,2]+=face*((z-1.555)*[0,-.074,.095,-.024,.052,-.066][i]+eye*(a-.036)*[0,-.071,.03,.096,-.09,.135][i])
 q[:,0]+=x*face*eye*[0,-.049,.042,-.015,.02,.065][i]
 if i in (1,2,3,4):
  cap=sm(z,1.579,1.62)*sm(y,-.101,-.057)
  q[:,0]*=1-cap*.19;q[:,1]*=1-cap*.15
 if i==4:
  q[:,1]-=.033*sm(z,1.17,1.56)
  fold=sm(z,.55,.644)*sm(z,.9,.676)*sm(np.hypot(x,y),.088,.14)
  q[:,2]-=.055*fold
 if i==5:
  q[:,1]-=.014*sm(-y,.04,.102)*np.exp(-((z-1.211)/.072)**2)*mask
  q[:,2]+=.004*chin*face*sm(z,1.45,1.49)
  q[:,0]-=.12*x*chin*head
  q[:,1]+=.006*face*np.exp(-((z-1.592)/.017)**2)
  q[:,2]+=eye*face*.32*(z-1.575)
  q[:,1]-=.005*face*np.exp(-((z-1.549)/.019)**2-((a-.039)/.027)**2)
  q[:,0]-=.10*x*face*np.exp(-((z-1.537)/.024)**2-(a/.022)**2)
  q[:,1]+=.004*face*chin
  q[:,0]+=x*.17*sm(z,1.65,1.709)
 if i in (1,3,4):q[:,2]-=.077*sm(z,1.65,1.766)
 if i==5:
  shrink=sm(z,.335 if i==4 else .137,.437 if i==4 else .21)*sm(z,.669,.617)
  q[:,0]+=(np.sign(x)*.082-x)*shrink*.72
  q[:,1]*=1-.6*shrink
 if i==5:q[:,0]-=.018*np.sign(x)*sm(z,.128,.26)*sm(z,.71,.56)*sm(a,.095,.154)
 assert np.max(abs(p[z<.1]-q[z<.1]))<1e-5
 if m.shape_keys:
  m.shape_keys.animation_data_clear()
  for k in m.shape_keys.key_blocks:
   k.data.foreach_set('co',np.ascontiguousarray(position(k.data)+(q-p),'f').ravel());k.value=0.
 m.vertices.foreach_set('co',q.ravel())
 coat=sm(z,.615,.674)*sm(z,1.455,1.421)
 coat*=1-sm(z,1.31,1.398)*sm(a,.094,.035)*sm(-y,.04,.095)
 tint=1+coat[:,None]*(np.array(colors[i])-1)
 tint+=sm(z,.13,.24)[:,None]*sm(z,.665,.578)[:,None]*(np.array([(0,0,0),(.27,.01,-.18),(-.245,-.286,-.255),(-.4,-.426,-.46),(-.11,-.11,-.22),(0,.03,.01)][i]))
 tint+=face[:,None]*np.array([(0,0,0),(-.026,-.10,-.13),(-.23,-.27,-.32),(-.12,-.17,-.18),(-.1,-.114,-.106),(.095,.076,.067)][i])
 add=np.zeros_like(q)
 beard=sm(-y,.066,.094)*sm(z,1.539,1.525)*sm(z,1.44,1.469)*sm(a,.061,.042)
 hair=np.maximum(sm(z,1.616,1.666),head*sm(y,-.083,-.024)*sm(z,1.48,1.567))
 if i==4:add+=np.maximum(hair,beard*.78)[:,None]*np.array([.108,.099,.085])
 if i in (3,5):tint-=hair[:,None]*.42
 if i==5:
  lip=np.exp(-((z-1.502)/.0069)**2-((a)/.024)**6)*sm(-y,.089,.111)
  r=beard*(1-lip)*.91
  tint*=1-r[:,None]
  add+=r[:,None]*np.array([.706,.39,.273])
  tint+=lip[:,None]*np.array([.15,-.39,-.32])
  brow=face*np.exp(-((z-1.59)/.008)**2-((a-.033)/.023)**4)
  add+=brow[:,None]*np.array([.109,.061,.041])
 vec(m,'cloth',np.repeat(coat[:,None],3,1))
 vec(m,'dye',tint);vec(m,'lift',add);m.update()
mat=base.data.materials[0].copy();mat.name='交领 · 靛染与素麻'
nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
last=bs.inputs['Base Color'].links[0].from_socket
for att,op in [('dye','MULTIPLY'),('lift','ADD')]:
 node=nt.nodes.new('ShaderNodeAttribute');node.attribute_name=att
 mix=nt.nodes.new('ShaderNodeVectorMath');mix.operation=op
 nt.links.new(last,mix.inputs[0]);nt.links.new(node.outputs['Vector'],mix.inputs[1]);last=mix.outputs[0]
nt.links.new(last,bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.79
def fabric(name,col):
 t=D.materials.new(name);t.use_nodes=True;t.diffuse_color=(*col,1)
 nt=t.node_tree;f=nt.nodes.get('Principled BSDF');f.inputs['Roughness'].default_value=.83
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=63
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(*(np.array(col)*.48),1);mix.inputs[2].default_value=(*(np.array(col)*1.6),1)
 nt.links.new(tex.outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],f.inputs[0])
 return t
cloth=[fabric(n,c) for n,c in [('青黑布',(.013,.019,.023)),('栗褐巾',(.075,.041,.025)),('旧铜',(.39,.219,.078)),('靛青下裳',(.029,.073,.105)),('旧绿袍',(.022,.056,.055)),('褚红巾',(.155,.033,.024)),('灰麻',(.26,.205,.157))]]
def extra(i,lod):
 if i==0:return
 vs=[];fs=[];ms=[];wt=[]
 h=params[i][0]
 def lathe(rows,material,wave=0,skirt=False,offset=0):
  n=96 if lod=='近' else 48 if lod=='中' else 24
  start=len(vs)
  for j,(z,rx,ry,cy)in enumerate(rows):
   for k in range(n):
    a=tau*k/n;rad=1+wave*(sin(19*a+.32*j)+.42*cos(29*a-.137*j)+.71*sin(5*a))
    x=rx*sin(a)*rad;y=cy-ry*cos(a)*rad
    t=z+(0 if skirt else h)
    t+=.004*sin(3*a+z*28)+.002*cos(5*a+z*14)
    if not skirt:
     t-=.017*(1-cos(a))*.5
     if i==4:y-=.033
    else:t+=.006*sin(7*a+.76*j)
    vs.append((x+offset,y,t))
    if not skirt:wt.append({'Head':1})
    else:
     knee=float(sm(z,.569,.374));leg=float(sm(z,.904,.676))
     d=float(sm(x,-.168,.168));weights={'Hips':1-leg}
     for side,r in [('.L',d),('.R',1-d)]:
      weights['Thigh'+side]=leg*r*(1-knee);weights['Shin'+side]=leg*r*knee
     wt.append(weights)
    if j:
     a0=start+n*(j-1)+k;a1=start+n*(j-1)+(k+1)%n
     fs.append([a0,a1,a1+n,a0+n]);ms.append(material[j-1] if isinstance(material,list)else material)
 if i in (1,3,4):
  top=[0,1.739,0,1.765,1.793][i];c=1 if i==1 else 0
  lathe([(1.613,.091,.119,-.001),(1.618,.104,.137,-.002),(1.625,.106,.139,-.002),(1.63,.105,.14,-.002),(1.644,.106,.14,0),(1.648,.103,.139,0),(1.66,.102,.133,0),(1.697,.098,.121,.011),(top-.015,.087 if i==4 else .06,.096,.027),(top,.079 if i==4 else .034,.078 if i==4 else .051,.032),(top+.002,.001,.001,.034)],[c,c,c,5 if i==3 else c,c,c,c,c,c,c],.009)
  if i==3:lathe([(1.625,.006,.003,-.144),(1.633,.01,.004,-.144),(1.642,.006,.003,-.144),(1.643,.0001,.0001,-.144)],2)
 if i==2:lathe([(1.601,.094,.121,-.003),(1.609,.101,.136,-.003),(1.618,.098,.134,-.003),(1.621,.101,.137,-.003),(1.636,.098,.133,-.003),(1.639,.094,.121,-.003)],6,.01)
 if i==5:
  for k in (-1,1):
   lathe([(1.638,.01,.026,.057),(1.655,.039,.061,.057),(1.687,.044,.058,.055),(1.703,.036,.042,.055),(1.711,.002,.003,.055)],0,.035,False,k*.074)
   lathe([(1.661,.006,.011,-.003),(1.668,.011,.014,-.003),(1.681,.008,.01,-.003),(1.684,.001,.001,-.003)],2,.03,False,k*.096)
 if i==5:
  c=3 if i==5 else 4;z=.158 if i==5 else .346
  lathe([(z,.224,.214,0),(z+.013,.214,.218,0),(z+.02,.214,.217,0),(z+.035,.213,.216,0),(.51,.185,.16,0),(.595,.171,.133,0),(.642,.155,.103,0),(.702,.125,.069,0),(.773,.098,.053,0)],[c,6 if i==5 else 0,c,c,c,c,c,c],.038,True)
 m=D.meshes.new('巾裳');m.from_pydata(vs,[],fs,shade_flat=False)
 for t in cloth:m.materials.append(t)
 m.polygons.foreach_set('material_index',np.array(ms,'i'))
 o=D.objects.new('配饰',m)
 for k in set().union(*wt):
  g=o.vertex_groups.new(name=k)
  for j,d in enumerate(wt):
   if d.get(k,0)>.0001:g.add([j],d[k],'REPLACE')
 return o
lib=set();near=[]
for level in ['远','中','近']:
 if level!='近':lib.add(D.objects['袖手·'+level])
 for i,name in enumerate(names):
  source=base if level=='近' else D.objects['坯·'+level]
  o=source.copy();o.data=source.data.copy();o.parent=None;o.modifiers.clear()
  o.name='六代·'+level+str(i);o.data.name=name+'·'+level
  if i==5:
   import bmesh
   bm=bmesh.new();bm.from_mesh(o.data)
   bmesh.ops.delete(bm,geom=[v for v in bm.verts if (.426 if i==4 else .226)<v.co.z<.619],context='VERTS')
   bm.to_mesh(o.data);bm.free()
  shape(o,i);o.data.materials[0]=mat
  acc=extra(i,level)
  if acc:acc.name='巾裳·'+level+str(i);lib.add(acc)
  if level=='近':near.append((o,acc))
  lib.add(o)
  print('READY',o.name,len(o.data.vertices),flush=True)
D.libraries.write(str(work/'actors.blend'),lib,fake_user=True,compress=True)
print('SAVED LIB',flush=True)
exec(compile((root/'src/cast6_stage.py').read_text('utf8'),'stage','exec'))
