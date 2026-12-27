"""Measured, shape-keyed quadrupeds and barnyard birds. Animal coordinates are
+x muzzle, +y left, +z up. Rigid attachments inherit the exact head, spine,
foot and jaw transforms. No billboards, meshes or sounds from external models."""
from mathutils.bvhtree import BVHTree
import collections
R.seed(127072)
Zaxis=V((0,0,1));Xaxis=V((1,0,0));Yaxis=V((0,1,0))
def RX(a):return Matrix.Rotation(a,3,'X')
def RY(a):return Matrix.Rotation(a,3,'Y')
def RZ(a):return Matrix.Rotation(a,3,'Z')
def umix(a,b,t):return a+(b-a)*t
def sat(t):return min(1.,max(0.,t))
def smooth(x):
 x=sat(x);return x*x*(3-2*x)
def swell(t,a,w):return exp(-((t-a)/w)**2)
def catmull(pts,steps=3):
 """Interpolate anatomical landmarks. The section can include radii and inclination."""
 for j in range(len(pts)-1):
  a,b,c,d=[pts[min(len(pts)-1,max(0,j+k))] for k in (-1,0,1,2)]
  for q in range(steps):
   u=q/steps
   yield tuple(b0+.5*u*((c0-a0)+u*((2*a0-5*b0+4*c0-d0)+u*(-a0+3*b0-3*c0+d0))) for a0,b0,c0,d0 in zip(a,b,c,d))
 yield tuple(pts[-1])
def hp(n,ref=None):return D.materials.get(n) or D.materials[ref]
def fur(name,dark,light,velvet=.243,rough=.529,freq=(.73,1.94,2.7),spec=.231,pale=None):
 t=Shader(name,dark,rough)
 v=t.tex('Generated');a,b,c=t.split(v)
 s=t.vec('MULTIPLY',v,freq)
 patches=t.noise(v,4.26,5,.585,.447)
 fine=t.noise(s,132,2.64,.615,.17)
 coarse=t.noise(s,22.83,3.79,.637,.21)
 pigment=t.mix(t.remap(patches,.245,.822),dark,light)
 if pale:
  cover=t.op('ADD',c,t.op('MULTIPLY',t.op('SUBTRACT',patches,.5),.195))
  pigment=t.mix(t.remap(cover,.012,.313,.817,0,True),pigment,pale)
 pigment=t.mix(1,pigment,t.remap(fine,.207,.816,.367,1.657),'MULTIPLY')
 pigment=t.mix(1,pigment,t.remap(coarse,.181,.813,.414,1.292),'MULTIPLY')
 t.set('Base Color',pigment);t.set('Specular IOR Level',spec)
 t.set('Roughness',t.remap(coarse,.29,.751,rough*.81,min(.94,rough*1.27)))
 t.set('Sheen Weight',velvet);t.set('Sheen Tint',col(light))
 t.bump(fine,.246,.00081,t.bump(coarse,.123,.00192))
 return t.m
bay=fur('驮马 · 赤骝','341e14','874636',pale='977151')
darkbay=fur('驮马 · 肘肩','392118','78402b')
sorrel=fur('驮马 · 额颊','392116','95513c',pale='55331f')
sable=fur('驮马 · 乌膝','140f0d','41271c',.222,.517,(3.41,4.92,1.05))
mane=fur('马鬃 · 栗黑','100e0b','2f2219',.136,.482,(2.13,2.33,.47))
tips=fur('马鬃 · 赭尖','211711','543c2c',.141,.523,(3.94,4.83,.94))
cream=fur('驮马 · 白章','997e63','d1bc96',.175)
hide=fur('耕牛 · 栗褐','603f2a','b48a56',.213,.644,pale='ad8659')
hide2=fur('耕牛 · 耳颊','473627','a27549',.143,.621)
hide3=fur('耕牛 · 顶毛','5e412d','cca76e',.387,.671,(3.5,3.6,.73))
muzzle=fur('鼻镜 · 青褐','232020','58463b',.051,.329,(1.,1.,1.),.364)
hoof=fur('蹄 · 角质','26211b','605246',.067,.426,(4.68,3.44,.241),.261)
horn=fur('牛角 · 旧黄','716344','c0ae89',.042,.474,(1,2,1),.314)
inside=fur('耳内 · 暗赭','41241f','935047',.187,.682)
shadow=material('鼻孔 · 凹暗','0c0a09',.672)
eye_wet=Shader('眼眸 · 茶晶','2b1b0d',.169);eye_wet.set('Coat Weight',.896);eye_wet.set('Coat Roughness',.099)
iris=eye_wet.m;pupil=material('眼睛 · 玄','080604',.127)
lash=material('眼睑 · 乌','1c1411',.582)
harness=fur('笼头 · 老皮','311f11','654825',.073,.545)
strap=fur('绑索 · 棕麻','6e4b2c','c09c69',.22,.641)
bronze_herd=material('马具 · 旧铜','97734b',.423,.572)
twist=hp('棕绳');rush=hp('青篾')
straw=hp('篾条')
cord=hp('织边')
def ellipse(M,sections,mat,n=32,mids=3,shape=None,cap=True):
 """x,y,z centre, left radius, dorsoventral radius, pitch, roll.
 At pitch=pi/2 rings run down the vertical. Winding follows the tangent."""
 offset=len(M.v)
 for i,row in enumerate(catmull(sections,mids)):
  x,y,z,w,d,tilt=row[:6];roll=row[6] if len(row)>6 else 0
  p=V((x,y,z));R0=RY(tilt)@RX(roll);l=R0@Yaxis;v=R0@Zaxis
  k=len(M.v)
  for j,a in enumerate(arange(n)):
   q=p+l*max(.0006,w)*cos(a)+v*max(.0006,d)*sin(a)
   if shape:q=shape(q,p,a)
   M.v.append(tuple(q))
  if i:M.bridge(k-n,k,n,mat(p) if callable(mat) else mat,True)
 if cap:
  for k0,back in [(offset,True),(k,False)]:
   ids=list(range(k0,k0+n))
   centre=sum((V(M.v[z]) for z in ids),V((0,0,0)))/n
   s=len(M.v);M.v.append(tuple(centre))
   for j in range(n):
    a=ids[j-1];b=ids[j]
    M.poly((b,a,s) if back else (a,b,s),mat(centre) if callable(mat) else mat,True)
def rope_loop(m,centre,normal,r,width,mat):
 a,b=basis(normal);m.tube([V(centre)+r*(a*cos(t)+b*sin(t)) for t in arange(24)+[0]],width,mat,7,False)
def capture(name,parent,frames,generate,sub=0):
 """One morph target per sampled state. A linear time track preserves exact
 foot contact and does not interpolate across different topology."""
 f0=frames[0];m=generate(f0)
 o=m.finish(name,parent=parent)
 k=o.shape_key_add(name='起式');sk=o.data.shape_keys;sk.use_relative=False
 k.interpolation='KEY_LINEAR'
 # Blender stores absolute sample times 0,10,20,...; no Python handler in the film.
 sk.eval_time=0;sk.keyframe_insert(data_path='eval_time',frame=f0)
 prev=0
 for j,f in enumerate(frames[1:],1):
  data=generate(f)
  assert len(data.v)==len(m.v) and len(data.f)==len(m.f) and len(data.m)==len(m.m),(name,f)
  k=o.shape_key_add(name='录 %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',np.asarray(data.v,'f').ravel())
  assert k.frame>prev
  prev=k.frame;sk.eval_time=k.frame
  if f==frames[-1] or f-frames[j-1]!=frames[1]-frames[0] or frames[j+1]-f!=frames[1]-frames[0]:
   sk.keyframe_insert(data_path='eval_time',frame=f)
 for lay in sk.animation_data.action.layers:
  for st in lay.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
 if sub:
  sm=o.modifiers.new('皮下滑移','SUBSURF');sm.levels=sm.render_levels=sub
 return o
def hkeys(o,frames,pose):
 prev=None
 for f in frames:
  loc,rot=pose(f)
  if isinstance(rot,Matrix):rot=rot.to_euler()
  elif not isinstance(rot,Euler):rot=Euler(rot)
  if prev is not None:rot.make_compatible(prev)
  put(o,f,tuple(loc),rot);prev=rot.copy()
 return o
def get_bed(name):
 ob=D.objects[name];me=ob.data
 tr=BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
 def top(x,y,guess=0.018):
  out=tr.ray_cast(V((x,y,.159)),V((0,0,-1)),.243)
  return max(.006,out[0].z) if out[0] else guess
 return top
road_datum=get_bed('金水河外 · 驰道')
def west_z(x,y):
 # A hoof cannot fall into the gap at a single seam. Sample the footring
 # and the frog. Retain contact with the upper support across the joint.
 if '凿边与滞水' not in D.objects['金水河外 · 驰道'].data.attributes:
  return road_datum(x,y)
 values=[road_datum(x,y)]+[road_datum(x+.058*cos(a),y+.048*sin(a)) for a in arange(9)]
 return sorted(values)[-2]
stall_z=get_bed('南街 · 补凿条石')
herd_log=dict(rate=24,heading='west along the outer street',marks=[],clock='source frame',motion={},bird=[],harness={})
def hoof_mesh(ox=False):
 M=Mesh()
 for s in (-1,1) if ox else (0,):
  cy=.027*s;wid=.0287 if ox else .057
  rings=[(.001,.021,.071,1),(.009,.02,.071,1.041),(.044,.01,.059,.963),(.067,.004,.053,.831),(.078,0,.044,.722)]
  for j,(z,x,r,w) in enumerate(rings):
   b=len(M.v)
   for a in arange(24):
    p=cos(a);q=sin(a)
    M.v.append((x+r*p+.003*cos(3*a),cy+wid*w*q*(1+.12*p)+.056*s*x,z+.009*p*j/4))
   if j:M.bridge(b-24,b,24,hoof if j<4 else sable,True)
   else:M.poly(tuple(range(b,b+24))[::-1],hoof)
  M.poly(tuple(range(b,b+24)),sable)
 return M
def follower_tail(parent,ox,origin,frames):
 rng=random.Random(1952 if ox else 8654)
 hairs=[]
 for i in range(37 if ox else 69):
  a=2.3999*i;r=(.94*rng.random()+.059)**.57
  hairs.append((r*cos(a),r*sin(a),rng.uniform(.876,1.076),rng.uniform(-.044,.044),rng.uniform(.61,1.126)))
 def tail(f):
  m=Mesh();t=f/24
  lash=(.492*swell(t,1.74,.197)-.316*swell(t,2.083,.285)+.283*swell(t,4.846,.29)) if ox else (-.332*swell(t,1.18,.216)+.265*swell(t,1.57,.236)+.231*swell(t,3.976,.196))
  def pos(u):
   sway=sin(t*3.74-u*2.92)*.076+(.023 if ox else .089)*sin(t*5.28-1.16*u)
   return V(origin)+V((-.127*(1-exp(-5*u))-.154*u**1.5-.042*sin(4.66*t-4*u)*u,-.013+.021*cos(3.5*u)+u**1.72*(sway+lash),-u*(.891 if ox else .984)+(.2*lash**2+.027*cos(t*3.147))*u**3))
  end=.86 if ox else .429
  m.tube([pos(u) for u in np.linspace(0,end,12)],np.linspace(.051,.021,12),hide2 if ox else mane,13)
  for j,(a,b,amp,r,s) in enumerate(hairs):
   ps=[]
   for v in np.linspace(0,1,10):
    u=(.665+v*.337 if ox else v)*amp
    w=(.016+.043*sin(pi*v)**.72) if ox else (.03+.061*sin(pi*v*.838)**1.27)
    ps.append(pos(u)+V((w*a+r*v,w*b+v*.026*sin(4.89*u+2.9*a+t*3.),.021*b)))
   m.tube(ps,np.linspace(.0091*s,.00053,10),tips if j%7==3 else mane,4,False)
  return m
 capture('耕牛 · 拂蝇' if ox else '驮马 · 尾鬃',parent,frames,tail)
def harness_morph(parent,frames,start,end,name,droop=.16,diam=.008):
 # Hanging rope, parameterised by arc length. Solve sinh(u)/u on a bounded
 # interval, then recover the horizontal offset for unequal end heights.
 ends={f:(V(start(f)),V(end(f))) for f in frames}
 rest=max((p-q).length for p,q in ends.values())+.0178
 stats=[]
 def path(f):
  p,q=ends[f]
  x=q-p;x.z=0.;d=x.length;delta=q.z-p.z
  assert d>.08
  lo=1.e-7;hi=9.
  K=sqrt(rest*rest-delta*delta)/d
  for j in range(40):
   u=(lo+hi)*.5
   if sinh(u)/u>K:hi=u
   else:lo=u
  a=d/(2*u);m=d*.5-a*atanh(delta/rest);s0=a*sinh(-m/a)
  ps=[]
  x=x.normalized()
  for frac in np.linspace(0.,1.,41):
   ss=s0+rest*frac
   r=m+a*asinh(ss/a)
   h=sqrt(a*a+ss*ss)-sqrt(a*a+s0*s0)
   ps.append(p+x*r+Zaxis*h)
  stats.append((sum((q-p).length for p,q in zip(ps,ps[1:])),max((ps[0]-p).length,(ps[-1]-q).length),min(q.z for q in ps)))
  m=Mesh();m.tube(ps,diam,twist,8)
  # Two helical outer yarns run at the same arc-length speed.
  for side in [-1,1]:
   m.tube([q+(Zaxis.cross(x)*sin(j*2.653)+Zaxis*cos(j*2.653))*diam*side*.746 for j,q in enumerate(ps)],diam*.332,strap,4)
  return m
 ob=capture(name,parent,frames,path)
 err=max(abs(rest-r[0]) for r in stats)
 assert err<.00071 and max(r[1] for r in stats)<.000044
 herd_log.setdefault('lines',{})[name]=dict(rest=round(rest,6),discreteLengthError_mm=round(err*1000,4),endpointError_mm=round(max(r[1] for r in stats)*1000,5),min_z=round(min(r[2] for r in stats),4))
 note('ROPE',name,herd_log['lines'][name])
 return ob
