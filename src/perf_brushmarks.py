"""Water on the west forecourt. The brush field is a UV-free map in the actor
frame, built once from the moving, deformed fibres near ground level."""
def aftercare(ctx):
 height=ctx['height'];actor=ctx['actor'];brush=ctx['brush'];arr=ctx['paths']
 group(actor.users_collection[0].name)
 def contactmap(lo,hi):
  w=960;h=440
  a=np.zeros((h,w),'f');ts=np.zeros_like(a)
  for t0 in range(lo,hi):
   p0,p1=arr[t0],arr[t0+1]
   m=(np.minimum(p0[:,2],p1[:,2])<.009)
   p=p0[m];q=p1[m]
   if len(p)==0:continue
   n=max(1,int(np.linalg.norm(q[:,:2]-p[:,:2],axis=1).max()/.002))
   for k in range(n):
    v=k/n;xyz=p+(q-p)*v
    x=np.array((xyz[:,0]+1.2)*400,'i');y=np.array((xyz[:,1]+1.36)*400,'i')
    r=np.clip((.009-xyz[:,2])/.0088,0,1)/max(1,n/10)**.4
    np.add.at(a,(y,x),r)
    np.add.at(ts,(y,x),r*((t0+v-lo)/(hi-lo)))
  for it in range(10):
   axis=it%2
   a=.5*a+.25*(np.roll(a,1,axis)+np.roll(a,-1,axis))
   ts=.5*ts+.25*(np.roll(ts,1,axis)+np.roll(ts,-1,axis))
  stamp=np.clip(ts/np.maximum(a,.0001),0.,1.)
  ink=1-np.exp(-a*.253)
  rgba=np.stack([ink,stamp,np.sqrt(ink),np.ones_like(a)],-1)
  im=D.images.new('扫痕 · 触水 '+str(lo),width=w,height=h,alpha=False,float_buffer=True)
  im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(np.asarray(rgba,'f').ravel());im.update()
  note('STREAK',lo,round(float(ink.max()),4),np.count_nonzero(ink>.14))
  return lo,hi,im
 maps=[contactmap(631,654),contactmap(670,695),contactmap(709,737)]
 def frost(mat,pool):
  t=Shader('',tree=mat.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def old(k):
   q=t.bs.inputs[k];return q.links[0].from_socket if q.links else q.default_value
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  coord=t.add('TexCoord');coord.object=actor
  p=coord.outputs['Object'];x,y,z=t.split(p)
  uv=t.combine(mul(add(x,1.20),1/2.40),mul(add(y,1.36),1/1.10),.0)
  age=t.value('frame')
  sweep=0.
  for lo,hi,im in maps:
   node=t.add('TexImage');node.image=im;node.interpolation='Linear';node.extension='CLIP'
   t.connect(node.inputs[0],uv)
   red,green,blue=t.split(node.outputs[0])
   after=sub(age,add(lo,mul(hi-lo,green)))
   mask=mul(blue,t.remap(after,-.086,1.26,.0,1.,True))
   mask=mul(mask,t.remap(after,1.3,25.4,1.,.452,True))
   sweep=t.op('MAXIMUM',sweep,mask)
  intensity=t.noise(t.vec('MULTIPLY',p,(.36,5.6,1)),47.,4.6,.716,.514)
  mixture=t.noise(t.vec('MULTIPLY',p,(1.,1.476,1.)),10.7,5.1,.679,.231)
  granular=t.noise(p,321.,3.42,.755,.45)
  trace=mul(sweep,t.remap(intensity,.273,.728,.277,1.14))
  if not pool:
   salt=t.remap(mixture,.26,.73,.226,.007)
   pits=t.remap(granular,.632,.779,.0,.913,True)
   var=mul(t.remap(mixture,.169,.777,.654,1.14),t.remap(granular,.254,.767,.73,1.11))
   patina=t.mix(1.,old('Base Color'),var,'MULTIPLY')
   patina=t.mix(salt,patina,'594735')
   patina=t.mix(mul(pits,.46),patina,'252721')
   t.set('Base Color',t.mix(mul(trace,.442),patina,'2f3028'))
   t.set('Roughness',t.mix(sweep,t.mix(.433,old('Roughness'),t.remap(mixture,.23,.754,.396,.827)),t.remap(intensity,.34,.672,.262,.527)))
   t.set('Coat Weight',mul(trace,.582));t.set('Coat Roughness',t.remap(intensity,.23,.67,.108,.237))
   n=old('Normal') if t.bs.inputs['Normal'].is_linked else None
   t.bump(add(mul(granular,.381),trace),.279,.00084,n)
  else:
   t.set('Roughness',t.mix(sweep,t.mix(.625,old('Roughness'),t.remap(mixture,.257,.745,.141,.287)),t.remap(intensity,.347,.695,.288,.627)))
   t.set('Transmission Weight',t.mix(sweep,.758,.467))
   n=old('Normal') if t.bs.inputs['Normal'].is_linked else None
   t.bump(add(mul(granular,.097),trace),.234,.00059,n)
  if 'wash' in args:
   # Read the conserved local water layer and its sediment map from the same
   # coordinates as the bristle solver. No projection from screen space.
   node=t.add('TexImage');node.image=field;node.extension='CLIP';node.interpolation='Linear'
   st=t.combine(mul(add(x,2.202),1./4.1),mul(add(y,2.202),1./3.916),0.)
   t.connect(node.inputs[0],st)
   wet,blocked,grit=t.split(node.outputs[0])
   local=t.remap(t.vec('LENGTH',t.combine(mul(x,.52),mul(add(y,.67),.729),0.)),.75,1.02,1.,0.,True)
   splash=t.noise(t.vec('MULTIPLY',p,(1.,1.43,.93)),27.7,5.619,.733,.287)
   film=t.remap(add(mul(wet,.77),mul(splash,.454)),.363,.816,.012,.97,True)
   film=mul(local,film)
   joint=mul(local,t.remap(blocked,.115,.85,0.,.935,True))
   hand=t.noise(t.vec('MULTIPLY',p,(.82,1.39,.69)),72.63,4.76,.69,.463)
   # Damp fine stone darkens with saturation. Broken specular reflections
   # remain in hollows, losing continuity in the raised grain.
   if not pool:
    common=t.mix(1.,old('Base Color'),t.remap(hand,.247,.763,.683,1.326),'MULTIPLY')
    dark=t.mix(mul(film,.45),common,'242a24')
    dirt=t.mix(mul(joint,.73),dark,t.mix(splash,'231f15','665134'))
    dirt=t.mix(mul(t.remap(grit,.558,.822,.0,.523,True),local),dirt,'77705b')
    t.set('Base Color',t.mix(local,old('Base Color'),dirt))
    t.set('Roughness',t.mix(film,old('Roughness'),t.remap(splash,.22,.751,.263,.342)))
    sheen=add(mul(film,.79),mul(trace,.321))
    t.set('Coat Weight',t.op('MAXIMUM',old('Coat Weight'),sheen))
    t.set('Coat Roughness',t.remap(granular,.231,.736,.094,.267))
    n=old('Normal')
    t.bump(mul(local,add(mul(grit,.319),mul(hand,.694))),.354,.00174,n)
   else:
    # Let the stone show through where a planar liquid patch crosses its rough edge.
    for blend in [n for n in t.nt.nodes if n.type=='MIX_SHADER']:
     ip=blend.inputs[0]
     if not ip.is_linked:continue
     first=blend.inputs[1].links[0].from_node.type if blend.inputs[1].is_linked else ''
     last=blend.inputs[2].links[0].from_node.type if blend.inputs[2].is_linked else ''
     if 'BSDF_TRANSPARENT' not in (first,last):continue
     src=ip.links[0].from_socket
     var=mul(film,t.remap(splash,.276,.701,.323,.876,True))
     gate=add(sub(1.,local),var)
     t.connect(ip,mul(src,gate) if first=='BSDF_TRANSPARENT' else sub(1.,mul(sub(1.,src),gate)))
    t.set('Roughness',t.mix(local,old('Roughness'),t.remap(add(mul(.68,film),mul(.38,trace)),.11,.76,.392,.114)))
    n=old('Normal')
    t.bump(mul(local,add(mul(hand,.419),mul(grit,.39))),.27,.00064,n)
 if 'wash' in args:
  filmdata=np.load(root/'work/performance/western-film.npy')
  field=D.images.new('西庑 · 石上挂水',width=1025,height=979,alpha=False,float_buffer=True)
  field.colorspace_settings.name='Non-Color';field.pixels.foreach_set(filmdata.ravel());field.update()
  note('SURVEYED WATER',field.size[:])
 touched=set()
 for name in ('丹墀 · 青石错缝','丹墀 · 局部浅洼'):
  oo=D.objects.get(name)
  if not oo:continue
  for m in list(oo.data.materials):
   if m in touched:continue
   touched.add(m);frost(m,'浅洼' in name)
 # Mud spray on the lower half of the straw.
 for i,base in enumerate(list(brush.data.materials)):
  if i in (0,1):continue
  m=base.copy();brush.data.materials[i]=m
  t=Shader('',tree=m.node_tree);t.bs=next(b0 for b0 in t.nt.nodes if b0.type=='BSDF_PRINCIPLED')
  a=t.bs.inputs['Base Color'];old=a.links[0].from_socket if a.is_linked else a.default_value[:]
  p=t.tex('Object');x,y,z=t.split(p)
  stain=t.remap(t.op('ADD',z,t.op('MULTIPLY',t.noise(p,31.7,4.2,.673,.45),.109)),.032,.246,.897,.0,True)
  t.set('Base Color',t.mix(stain,old,'523b22'))
  t.set('Roughness',t.mix(stain,.793,.352))
 # Dirty grains in slab joints and a few soft flower fragments. Wetter material clings to the pavement.
 R=random.Random(96424);U=R.uniform
 mats=[Shader('泥粒 · '+str(j),c,U(.452,.773)).m for j,c in enumerate(('523c23','392c20','4c412a','70614c','595630','836649'))]
 petals=[Shader('花残 · '+str(j),c,U(.393,.637)).m for j,c in enumerate(('b97871','d29387','bc8a7b','c7a69a','cd7f77'))]
 M=Mesh();count=0
 for i in range(4731 if 'wash' in args else 1780):
  x=U(-1.724,1.236);y=U(-1.545,-.23)
  h0=float(height(x,y));slope=max(abs(float(height(x+.008,y))-h0),abs(float(height(x,y+.008))-h0))
  if 'wash' in args:
   if slope<.00094 and (R.random()>.178 or abs(y+.81)<.153):continue
  elif slope<.0017 and (R.random()>.109 or abs(y+.81)<.176):continue
  d=U(.00048,.0045) if 'wash' in args else U(.00043,.0036)
  M.ball((x,y,h0+.00049),(d,U(.41,1.52)*d,.373*d),R.choice(mats),6,4)
  count+=1
 for j in range(23):
  x=U(-1.41,.822);y=U(-1.44,-.174)
  if abs(y+.81)<.162:continue
  if j<9:x=R.gauss(-.69,.13);y=R.gauss(-.858,.108)
  l=U(.0077,.024);a=U(0,tau);phase=U(0,tau)
  def corner(t,q):
   r=l*(.16+.84*max(0.,1-t*t)**.633)*q
   u=x+cos(a)*l*t+.665*r*sin(a);v=y+sin(a)*l*t-.665*r*cos(a)
   base=float(height(u,v))+(.0081 if j<9 else .0007)
   return u,v,base+.0027*(t**2+.762*q*q)+.00092*sin(3.92*q+2.01*t+phase)
  M.grid([[corner(t,q) for q in np.linspace(-1,1,7)] for t in np.linspace(-1,1,9)],R.choice(petals),True)
 M.finish('扫前 · 泥屑与残瓣',parent=actor)
 note('RUBBLE',count)
 # Half a dozen droplets carried on the ends of the bristles leave tangentially. 
 glass=Shader('雨后 · 帚梢水珠','bcc5ba',.063)
 glass.set('Transmission Weight',.892);glass.set('IOR',1.334);glass.set('Coat Weight',.418)
 total=0
 for lo,hi,_ in maps:
  for i in range(26):
   f=R.randint(hi-8,hi-4)
   chosen=arr[f];ix=np.flatnonzero(chosen[:,2]<.0077)
   if not len(ix):continue
   j=R.choice(ix);x,y,h0=chosen[j,:]
   z0=height(x,y)+h0+.0017
   vx,vy=np.clip((chosen[j,:2]-arr[f-1][j,:2])*24.,-1.42,1.42)
   vx=U(.492,.791)*vx;vy=U(.244,.826)*vy+U(-.253,.244)
   vz=U(.316,.951);r=U(.00061,.00187)
   m=Mesh();m.ball((0,0,0),(r,r,1.24*r),glass.m,7,5)
   o=m.finish('扫前 · 散珠',parent=actor);total+=1
   put(o,f-.76,(x,y,float(z0)),scale=.0004)
   for h in range(15):
    t=h/24;u=x+vx*t;v=y+vy*t;a=z0+vz*t-4.903*t*t
    if a<height(u,v):
     put(o,f+h,(u,v,float(height(u,v))),scale=.0004);break
    put(o,f+h,(u,v,float(a)),scale=1.)
 note('FINE DROPS',total)
