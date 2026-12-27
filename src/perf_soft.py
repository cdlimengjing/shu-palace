"""Shadow modelling for the pond, the human face, and used tea utensils."""
def soften():
 def shader(material):
  t=Shader('',tree=material.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def old(k):
   q=t.bs.inputs[k]
   if q.is_linked:return q.links[0].from_socket
   a=q.default_value
   return a[:] if hasattr(a,'__len__') else a
  return t,old
 def lamp(label,p,target,power,dims,color):
  n=D.lights.new(label,'AREA');n.shape='RECTANGLE';n.size,n.size_y=dims;n.energy=power;n.color=color
  n.specular_factor=.44
  o=D.objects.new(label,n);S.collection.objects.link(o)
  o.location=p;o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
 if key=='servants':
  # Sky seen in the western part of the pond. Soft fill below the paper shade.
  lamp('西池 · 水光反照',(143.4,260.9,1.58),(147.1,259.74,2.77),20.4 if 'quiet' in args else 272.,(6.32,2.41),(.773,.886,1.))
  lamp('北岸 · 暖石漫射',(146.2,264.5,2.88),(147.12,259.48,2.57),15.1 if 'quiet' in args else 131.,(3.21,2.51),(1.,.823,.65))
  a=D.objects['61 · 过桥归榭'];group(a.users_collection[0].name)
  if 'quiet' in args:
   receiver=D.collections.new('伞内 · 纸面透光')
   for o in a.children_recursive:
    if o.type=='MESH' and not o.name.startswith(('油伞','履','衣纹 · shin','衣裾')):receiver.objects.link(o)
   lamp('伞内 · 纸透柔光',(144.3,261.91,3.54),(147.11,260.71,2.95),41.8,(4.71,2.1),(1.,.839,.73))
   D.objects['伞内 · 纸透柔光'].light_linking.receiver_collection=receiver
  cane=next(o for o in a.children_recursive if o.name.startswith('油伞'))
  if cane.data.users>1:cane.data=cane.data.copy()
  slot=next(i for i,m in enumerate(cane.data.materials) if '油纸伞' in m.name)
  mat=cane.data.materials[slot].copy();cane.data.materials[slot]=mat
  t,old=shader(mat)
  pt=t.tex();x,y,z=t.split(pt);r=t.vec('LENGTH',t.combine(x,y,0.))
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  fibre=t.noise(pt,169.,3.31,.679,.514)
  grain=t.noise(pt,27.28,5.86,.634,.345)
  rain=t.noise(t.vec('MULTIPLY',pt,(1.,1.,.441)),54.,3.1,.71,.24)
  gloss=t.remap(add(mul(.39,rain),mul(.61,grain)),.269,.759,.057,.477)
  shade=t.mix(t.remap(grain,.21,.79,.07,.61),old('Base Color'),'88422d')
  t.set('Base Color',t.mix(1.,shade,t.remap(fibre,.19,.741,.74,1.11),'MULTIPLY'))
  t.set('Roughness',t.remap(grain,.22,.77,.641,.368))
  t.set('Coat Weight',gloss);t.set('Coat Roughness',t.remap(rain,.24,.71,.286,.463));t.bump(fibre,.24,.00049)
  # A few collected drops along the actual moving ribs. Free flight for a subset.
  point_ids=sorted({j for face in cane.data.polygons if face.material_index==slot for j in face.vertices})
  rim=np.array([list(cane.data.vertices[i].co) for i in point_ids]).reshape(32,15,5,3)[:,-1]
  mat=D.materials.get('檐泉 · 折光')
  if mat is None:
   g=Shader('桥上 · 水珠','d4d8cc',.061);g.set('Transmission Weight',.873);g.set('IOR',1.334);mat=g.m
  rand=random.Random(384293)
  M=Mesh();drops=[]
  for i in range(32):
   for j in range(rand.randint(1,3)):
    pos=V(rim[i,rand.randint(1,3)])-V((0,0,.0021))
    w=rand.uniform(.00074,.00264)
    M.ball(pos,(w,w,1.54*w),mat,7,5)
   if i%2:continue
   drops.append((rand.randint(1129,1246),V(rim[i,rand.randint(1,3)])-V((0,0,.0037))))
  M.finish('桥上 · 伞沿珠',parent=cane)
  raw=(root/'src/paper_rain.py').read_text('utf8')
  ns=globals().copy();exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
  at=ns['at']
  for f,tap in drops:
   m=Mesh();m.ball((0,0,0),(1,1,1),mat,7,4);o=m.finish('桥上 · 伞沿雨滴')
   r=rand.uniform(.0018,.0037)
   for j in [-5,-4,-3,-2,-1,0]:
    h=.05+.95*(j+5)/5
    p=at(cane,f+j)@tap
    put(o,f+j,tuple(p-V((0,0,r*h*.58))),scale=(r*h,r*h,1.53*r*h))
   v=24*(p-at(cane,f-1)@tap)
   for j in range(1,15):
    h=j/24
    q=p+v*h+V((.097*h*h,-.021*h*h,-4.903*h*h))
    size=1. if j<12 else max(.0001,(14-j)*.45)
    put(o,f+j,tuple(q),scale=(r*size,r*size,1.058*r*size))
  note('POND FILL',len(drops))
 if key!='terrace':return
 actor=D.objects['63 · 榭下奉茶']
 group(actor.users_collection[0].name)
 face=D.objects['面 · 榭下奉茶']
 me=face.data
 p=np.asarray([v.co[:] for v in me.vertices])
 x,y,z=p.T;h=np.abs(x)
 def soft(v):
  a=np.clip(v,0.,1.);return a*a*(3.-2.*a)
 def gate(u,v,dx,dz):
  return np.exp(-((h-u)/dx)**2-((z-v)/dz)**2)*soft((-.058-y)/.022)
 shift=np.zeros_like(p)
 shift[:,2]-=.00162*np.tanh((z+.06858)/.0021)*gate(0,-.0686,.022,.0107)
 shift[:,2]+=.00144*gate(.0198,-.069,.008,.008)*(1.+.26*np.sign(x))
 shift[:,1]+=.00083*gate(0.,-.061,.018,.012)
 shift[:,0]-=.00168*np.sign(x)*gate(.059,-.074,.020,.023)
 shift[:,1]-=.00092*gate(.041,-.028,.018,.021)
 shift[:,0]+=.00048*np.sign(x)*gate(.018,-.044,.006,.008)
 for data in [me.vertices]+[k.data for k in me.shape_keys.key_blocks]:
  arr=np.empty(len(data)*3,'f');data.foreach_get('co',arr)
  arr+=shift.ravel()
  data.foreach_set('co',arr)
 me.update()
 for i,base in enumerate(list(me.materials)):
  if '神色' not in base.name:continue
  t,old=shader(base)
  if '唇色' in base.name:t.set('Base Color',t.mix(.344,old('Base Color'),'96544a'))
  if '面色' in base.name:
   pt=t.tex();a0,b0,c0=t.split(pt)
   blot=t.noise(pt,77.,5.63,.697,.225)
   shade=t.mix(t.remap(blot,.22,.68,.022,.156),old('Base Color'),'b1886c')
   t.set('Base Color',shade)
   t.set('Roughness',t.remap(blot,.214,.717,.434,.584))
 # The nose bridge shadows an otherwise unbroken facial highlight.
 lamp('榭下 · 池光',(151.11,271.09,1.39),(152.71,272.,1.36),4.47,(.918,.629),(.718,.848,1.))
 # Finely grained clay. A little polish remains on the grip knob and handle.
 tray=next(o for o in actor.children if o.name.startswith('茶盘'))
 table=D.objects['水榭 · 置茶小案']
 ware=next(o for o in tray.children if o.name.startswith('榭下 · 沏茶'))
 t,old=shader(ware.data.materials[0]);pt=t.tex();u,v,z=t.split(pt)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 ab=lambda a:t.op('ABSOLUTE',a)
 far=t.noise(pt,192.1,4.71,.679,.225)
 dust=t.noise(pt,936.,3.91,.714,.382)
 hit=t.remap(add(mul(.68,far),mul(.32,dust)),.593,.753,.0,.63,True)
 pot=t.mix(.34,old('Base Color'),t.mix(t.remap(far,.19,.741),'522e20','955639'))
 pot=t.mix(hit,pot,'351d16')
 t.set('Base Color',t.mix(1.,pot,t.remap(dust,.22,.71,.769,1.15),'MULTIPLY'))
 t.set('Roughness',t.remap(far,.19,.76,.648,.457))
 t.set('Coat Weight',t.remap(z,.119,.162,.015,.096))
 t.set('Coat Roughness',t.remap(dust,.29,.715,.441,.375))
 t.set('Specular IOR Level',.316)
 t.bump(add(mul(hit,-.48),mul(dust,.76)),.35,.00032,old('Normal'))
 # Rings from a small wet foot, end-grain abrasion, seams and old rubs on the rails.
 for o in (tray,table):
  istray=o==tray
  for i,base in enumerate(list(o.data.materials)):
   if len(base.name)==0 or not base.node_tree:continue
   n=base.copy();o.data.materials[i]=n
   t,old=shader(n);p=t.tex();x,y,z=t.split(p)
   longitudinal=t.vec('MULTIPLY',p,(.091,1.,1.47))
   fibres=t.noise(longitudinal,492.,4.26,.651,.471)
   grout=t.noise(t.vec('MULTIPLY',p,(.327,1.,1.11)),119.,4.41,.701,.347)
   blemish=t.noise(p,23.,4.151,.694,.574)
   scuff=t.remap(add(mul(.503,grout),mul(.497,blemish)),.52,.762,.012,.76)
   width,depth=(.2165,.135) if istray else (.4465,.2065)
   damp=t.remap(sub(width,ab(x)),.001,.031,.89,.0)
   damp=t.op('MAXIMUM',damp,t.remap(sub(depth,ab(y)),.001,.018,.91,.0))
   rub=mul(damp,t.remap(add(mul(blemish,.38),mul(fibres,.62)),.461,.713,.0,.897))
   marks=0.
   rings=[(.1331,-.027,.0231),(-.138,.004,.0249),(.013,.029,.041)] if istray else [(.275,.048,.036),(-.302,-.012,.045),(-.285,-.029,.026)]
   for cx,cy,radius in rings:
    r=t.vec('LENGTH',t.combine(sub(x,cx),sub(y,cy),0.))
    ring=t.remap(ab(sub(r,radius)),.00025,.00261,.477,.0,True)
    marks=add(marks,mul(ring,t.remap(grout,.21,.671,.059,.99)))
   marks=mul(marks,t.remap(z,.006,.009) if istray else t.remap(z,.789,.799))
   c0=t.mix(1.,old('Base Color'),t.remap(fibres,.19,.761,.649,1.193),'MULTIPLY')
   c0=t.mix(mul(.41,scuff),c0,'382013')
   c0=t.mix(marks,c0,'341f14')
   t.set('Base Color',t.mix(rub,c0,'98683e'))
   t.set('Roughness',t.mix(.57,old('Roughness'),t.remap(grout,.234,.762,.358,.64)))
   t.bump(add(mul(fibres,.416),mul(scuff,-.341)),.287,.000581,old('Normal') if t.bs.inputs['Normal'].is_linked else None)
 note('LACQUER',tray.name,table.name)
soften()
