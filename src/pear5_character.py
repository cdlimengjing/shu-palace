"""Anatomical corrections in rest millimetres. Bind the corrective shapes to the skin, lashes and facial hair together."""
def update_portrait():
 rng=np.random.default_rng(5356)
 def ga(v):return np.exp(-v*v)
 def shader(n):
  t=Shader('',tree=D.materials[n].node_tree);t.bs=next(x for x in t.nt.nodes if x.type=='BSDF_PRINCIPLED');return t
 def feed(t,n):return t.bs.inputs[n].links[0].from_socket
 def recede(a):
  x,y,z=a.T
  return (1.45+8.8*ga((abs(x)-45)/13.7)+.96*np.sin(.194*x+.87)+.47*np.sin(.48*x)+1.08*np.tanh(x/25))*smooth(-y,19,65)*smooth(z,21,49)*(1-smooth(z,67,103))
 def groom(o):
  d=o.data;cur=o.type=='CURVES'
  vals=d.attributes['position'].data if cur else d.vertices; prop='vector' if cur else 'co'
  raw=np.empty(len(vals)*3,'f');vals.foreach_get(prop,raw);A=raw.reshape(-1,3)*1000.
  x,y,z=A.T
  shift=recede(A)
  ang=shift/96.;c=np.cos(ang);s=np.sin(ang)
  # Rotate along skull meridian, then break up silhouettes in coherent, small tufts.
  yy=y-6.;zz=z-9.;y[:]=6.+yy*c+zz*s;z[:]=9.-yy*s+zz*c
  if cur:
   count=len(d.curves);L=len(d.curves[0].points)
   arr=A.reshape(count,L,3);tt=np.linspace(0,1,L)[None,:]
   strand=rng.uniform(-np.pi,np.pi,(count,1))
   wh=o.name.startswith('发 · 绕髻')
   if wh:
    axis=np.array([0.,sin(.418),cos(.418)]);mid=A.mean(0)
    k=arr-mid;k/=np.maximum(1e-4,np.linalg.norm(k,axis=2,keepdims=True))
    dl=.91+.76*np.sin(10*tt+strand)+rng.gamma(1.46,.57,(count,1))
    arr+=k*(dl*np.sin(tt*pi)**.78)[:,:,None]
   elif L in (42,14,24):
    origin=arr[:,0,:]
    field=smooth(-origin[:,1:2],6,58)*smooth(origin[:,2:3],13,48)
    scattered=rng.normal(.32,.68,(count,1))
    if L==14:scattered+=rng.uniform(.4,4.6,(count,1))
    amount=field*scattered*(1-smooth(tt,.0,.27 if L==42 else .88))
    arr[:,:,2]-=amount;arr[:,:,1]-=.52*amount
    arr[:,:,0]+=field*np.sin(6.6*tt+strand)*np.sin(pi*tt)*(.86 if L==14 else 1.5)
   radius=d.attributes['radius'].data;rr=np.empty(len(radius),'f');radius.foreach_get('value',rr)
   rr.reshape(count,L)[:]*=rng.uniform(.61,1.24,(count,1))*(1.15 if wh else 1.)
   radius.foreach_set('value',rr)
  vals.foreach_set(prop,np.ascontiguousarray(A*.001,'f').ravel())
 for ob in live:
  if ob.name.startswith(('发 ·','刘记 · 梳发')):groom(ob)
 edge=face.data.attributes['发缘'].data
 base=getpts(face)*1000.;vv=np.empty(base.size,'f');edge.foreach_get('vector',vv)
 vv.reshape(-1,3)[:,0]-=.127*recede(base)
 edge.foreach_set('vector',vv)
 hair=shader('发 · 黑棕与鬓霜');hair.set('Specular IOR Level',.052);hair.set('Sheen Weight',.019)
 hair.set('Roughness',hair.op('ADD',feed(hair,'Roughness'),.064))
 cap=shader('发 · 内层');cap.set('Roughness',.686);cap.set('Specular IOR Level',.095)
 t=shader('肤 · 颧与颈')
 anchor=t.add('Attribute');anchor.attribute_name='真皮 · 原位';p=anchor.outputs['Vector']
 # Measured in object space: warm cheeks, small broken pigment flecks, oily bridge, soft peach fuzz.
 x,y,z=base.T;front=smooth(-y,33,81)
 h=lambda a,c,w,d:front*ga((abs(x)-a)/w)*ga((z-c)/d)
 flush=h(42,-26,21,15)+.57*h(8,-38,12,10)+.18*h(23,28,33,18)
 sun=h(43,-19,23,17)+.45*h(24,28,26,23)
 pore=.91*h(24,-28,21,21)+.53*h(4,17,32,28)+.28*h(18,-78,29,24)
 av(face,'颧色与油脂',np.stack([flush,sun,pore],1))
 a=t.add('Attribute');a.attribute_name='颧色与油脂';red,mottling,zone=t.split(a.outputs['Vector'])
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 skin=feed(t,'Base Color');cloud=t.noise(p,183,3.24,.63,.346)
 freckles=t.remap(t.noise(p,334,2.1,.55,.31),.647,.757,0,1,True)
 skin=t.mix(mul(red,t.remap(cloud,.24,.68,.039,.159)),skin,'9d432b')
 skin=t.mix(mul(mottling,mul(freckles,.50)),skin,'6b3826')
 v=t.add('TexVoronoi');v.feature='F1';v.inputs['Scale'].default_value=1793.
 t.connect(v.inputs['Vector'],t.vec('MULTIPLY',p,(1.,1.,.84)))
 pits=t.remap(v.outputs['Distance'],.047,.344,0,1,True)
 t.set('Base Color',t.mix(.69,skin,t.remap(pits,0.,1.,.885,1.),'MULTIPLY'))
 bump=t.add('Bump');t.connect(bump.inputs['Normal'],feed(t,'Normal'));t.connect(bump.inputs['Height'],pits)
 t.connect(bump.inputs['Strength'],t.op('ADD',.13,mul(.28,zone)));bump.inputs['Distance'].default_value=.000093
 t.set('Normal',bump.outputs[0]);t.set('Roughness',t.op('MAXIMUM',.318,t.op('SUBTRACT',feed(t,'Roughness'),mul(.057,zone))))
 t.set('Subsurface Weight',.251);t.set('Subsurface Scale',.00131);t.set('Sheen Weight',.023)
 iris=shader('目 · 赭褐虹膜与泪膜')
 iris.set('Coat Roughness',.054);iris.set('Specular IOR Level',.31)
 iris.set('Base Color',iris.mix(.72,feed(iris,'Base Color'),(1.26,1.17,1.11,1.),'MULTIPLY'))
 # Smile: cheek compression precedes lip stretch. Blink timing and brows differ on each side.
 for ob in live:
  if ob.type!='MESH' or not ob.data.shape_keys:continue
  p0=getpts(ob);x,y,z=(p0*1000.).T;front=smooth(-y,35,75);sg=np.tanh(x/8.)
  def H(a,c,w,d):return front*ga((abs(x)-a)/w)*ga((z-c)/d)
  def addkey(name,dx,dy,dz,curve):
   key=ob.shape_key_add(name=name,from_mix=False)
   pts=p0+.001*np.stack(np.broadcast_arrays(dx,dy,dz),1)
   key.data.foreach_set('co',np.ascontiguousarray(pts,'f').ravel())
   for f in range(-1,147):
    key.value=min(1.,max(.0,curve(f)));key.keyframe_insert(data_path='value',frame=f)
  side=np.tanh(x/9.)
  for sign,code in [(1,'左'),(-1,'右')]:
   w=.5*(1+sign*side)
   rise=H(41,-22,17,12)*w
   corner=H(25,-64,10,9)*w
   crease=H(18-.46*(z+40),-55,4.7,14)*w
   outside=H(44,-8,12,5)*w
   addkey('颧肌 · '+code,.63*sg*rise,-1.23*rise+.72*crease-.49*outside,.91*rise+.47*outside,
    lambda f:.21*pulse(f,84+sign,8)+(.78+.14*sign)*pulse(f,124+sign,14)+.13*sm(f,117,131))
   addkey('提唇 · '+code,sign*1.35*corner,.53*corner+.32*crease,1.28*corner+.28*crease,
    lambda f:.21*pulse(f,82-sign,8)+(.82-.12*sign)*(sm(f,109-sign,123-2*sign)-.84*sm(f,127+sign,149)))
   arch=H(24,15,19,8)*w
   addkey('挑眉 · '+code,-sg*.31*arch,-.41*arch,1.72*arch,
    lambda f:(.57+.32*sign)*pulse(f,68+sign*2,5.9)+(.51-.32*sign)*pulse(f,113-sign*2,7))
  low=H(6,-83,27,17);lip=H(6,-72,17,5);wing=H(18,-66,12,9)
  addkey('松颌 · 欲言',-.47*sg*wing,.7*low-.33*lip,-1.73*low-.83*lip,
    lambda f:.23*pulse(f,26,16)+.45*pulse(f,69,6)+.82*pulse(f,112,5)+.22*pulse(f,131,5))
  addkey('抿唇 · 过渡',-1.42*sg*wing,-.68*wing,.49*lip,
    lambda f:.42*pulse(f,31,8)+.82*pulse(f,98,6)+.33*pulse(f,144,6))
update_portrait()
