"""Tea insert. Expand in tea_scene after the hand solve. Two moving vessel frames.
First circular slosh mode J1(k r), k R = 1.841... below the pinned meniscus."""
def infused(ctx):
 import numpy as np
 world=ctx['world'];tray=ctx['tray'];owner=ctx['owner'];ware=ctx['ware']
 begin=ctx['begin'];keyblock=ctx['keyblock'];sm=ctx['sm'];hill=ctx['hill']
 grid=np.arange(1004,1135)
 # Keep the source motion differentiable when converting to accelerations.
 def lowpass(a):
  x=np.pad(a,((2,2),(0,0)),mode='edge')
  return sum(p*x[i:i+len(a)] for i,p in enumerate([1.,4.,6.,4.,1.]))/16.
 def heightfield(x0,y0,r,level,seed):
  T=np.array([np.asarray(world(tray,int(f))) for f in grid])
  p=lowpass(T[:,:3,3]+T[:,:3,:3]@np.array([x0,y0,level+.0095]))
  acceleration=lowpass(np.gradient(np.gradient(p,axis=0),axis=0))*576.
  gravity=np.einsum('tij,ti->tj',T[:,:3,:3],np.array([0,0,-9.80665])-acceleration)
  forcing=-gravity[:,:2]/gravity[:,2,None]
  scale=owner.scale.x
  k=1.841183781/(scale*r);depth=(level-.024)*scale
  omega=sqrt(9.80665*k*tanh(k*depth))
  response=forcing[0].copy();vel=np.zeros(2);history=[]
  for i,f in enumerate(grid):
   if i:
    for s in range(10):
     a=(s+.5)/10
     target=forcing[i]*a+forcing[i-1]*(1.-a)
     vel+=((target-response)*omega**2-2*.112*omega*vel)/240.
     response+=vel/240.
   history.append(response.copy())
  return np.stack(history),omega
 tea=Shader('奉茗 · 浅琥珀','c39046',.047)
 tea.set('IOR',1.334);tea.set('Transmission Weight',.778)
 tea.set('Coat Weight',.16);tea.set('Coat Roughness',.038)
 vol=tea.add('VolumeAbsorption');vol.inputs[0].default_value=col('e1a44f')
 vol.inputs[1].default_value=16.8;tea.connect(tea.out.inputs[1],vol.outputs[0])
 lightfoam=Shader('奉茗 · 茶沫','dec890',.116);lightfoam.set('Coat Weight',.31)
 def inner(z):
  return np.interp(z,[.023,.026,.039,.054,.070],[.019,.032,.042,.046,.048])
 def cup(x0,y0,level,seed):
  R=np.random.default_rng(seed)
  outer=inner(level)
  slopes,omega=heightfield(x0,y0,outer,level,seed)
  # Follow the wall when the meniscus climbs. Surface rings are wound inwards.
  n=76
  angle=np.arange(n)*tau/n;cx=np.cos(angle);sy=np.sin(angle)
  rows=22
  r=np.linspace(1.,.007,rows)[:,None]
  q=r*1.841183781
  def bessel(x):return x*.5-x**3/16+x**5/384-x**7/18432+x**9/1474560
  radial=bessel(q)/bessel(1.841183781)
  meniscus=.00114*np.exp((r-1.)*33.)-.000021
  sheets=[];peak=0.;last=0.
  for f,slope in zip(grid,slopes):
   jitter=(cx*slope[0]+sy*slope[1])*outer*radial
   # Secondary circular wave from the deceleration of the tray feet as they settle.
   tau0=max(0.,(f-1086)/24.)
   pulse=.00062*exp(-3.3*tau0)*sin(2*pi*4.29*tau0) if tau0>0 else 0
   dz=jitter+meniscus+pulse*(np.cos(r*6.86+.17)-.15)
   wall=inner(dz[0]+level)+.00013
   rr=r*(outer+(wall-outer)*r**2.87)
   xx=cx*rr;yy=sy*rr;zz=level+dz
   peak=max(peak,float(dz.max()))
   if f>=1126:last=max(last,float(abs(jitter).max()))
   pts=np.stack([xx,yy,zz],axis=2).reshape(-1,3)
   sheets.append(pts)
  # Bottom, smooth sidewall and surface are one closed refractive shell.
  assert level+peak<.0678 and last<.00047,(level,peak,last)
  m=Mesh()
  m.lathe((0,0,0),[(.017,.02336),(.0318,.026),(.04193,.039),(.04493,.050)],tea.m,n,cap=False)
  m.poly(tuple(range(n))[::-1],tea.m)
  count=len(m.v)
  m.v+=sheets[0].tolist()
  for i in range(rows):
   m.bridge(count+(i-1)*n,count+i*n,n,tea.m,True)
  m.poly(tuple(range(len(m.v)-n,len(m.v))),tea.m,True)
  ob=m.finish('奉茗 · 杯中茶',pos=(x0,y0,.0095),parent=tray)
  begin(ob)
  arr=np.empty(len(ob.data.vertices)*3,'f');ob.data.vertices.foreach_get('co',arr);arr=arr.reshape(-1,3)
  for f,sheet in zip(grid,sheets):
   arr[count:]=sheet;keyblock(ob,int(f),arr)
  # Pin a few tiny bubbles to a quiet arc near the meniscus.
  m=Mesh();parts=[]
  for j in range(13):
   a=R.normal(.18 if x0>0 else 2.67,.31)
   radius=R.uniform(.00022,.00074)
   r0=R.uniform(.907,.978)
   p=outer*r0*np.array([cos(a),sin(a)])
   parts.append((len(m.v),a,r0))
   m.ball((p[0],p[1],level-.00008),(radius,radius,.65*radius),lightfoam.m,8,4)
  froth=m.finish('奉茗 · 杯沿细沫',pos=(x0,y0,.0095),parent=tray)
  begin(froth);p=np.array(m.v)
  for f,sheet in zip(grid,sheets):
   q=p.copy()
   for idx,a,r0 in parts:
    band=int(np.round((1-r0)*(rows-1)));az=int(np.round(n*(a%tau)/tau))%n
    q[idx:idx+24,2]+=sheet[band*n+az,2]-level
   keyblock(froth,int(f),q)
  note('TEA WAVES',x0,round(float(omega/tau),3),'Hz','peak mm',round(peak*1000,3),'residual mm',round(last*1000,4))
  return slopes
 data={}
 for j,x0 in enumerate([-.141,.14]):
  data[j]=cup(x0,-.008,.0547+.00118*j,1786+63*j).tolist()
 (out/'slosh.json').write_text(json.dumps(data))
 def vapor(i,origin,xyz,strength):
  t=Shader('奉茗 · 檐风轻气 '+str(i))
  t.nt.links.remove(t.out.inputs[0].links[0])
  sc=t.add('VolumeScatter');sc.inputs['Color'].default_value=(.94,.97,.99,1);sc.inputs['Anisotropy'].default_value=.215
  emission=t.add('Emission');emission.inputs[0].default_value=(.898,.887,.835,1)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  sq=lambda a:mul(a,a)
  x,y,z=t.split(t.tex('Generated'))
  time=t.value('frame*0.041666666667-'+str(41.+i*.659))
  p=t.combine(mul(x,.92),mul(y,.75),sub(mul(z,1.43),mul(time,.648)))
  n=t.noise(p,3.98,3.4,.652,.44)
  n2=t.noise(t.vec('ADD',p,(.76,1.37,2.0)),3.79,3.6,.623,.39)
  detail=t.noise(t.vec('ADD',p,(1.075,.18,2.38)),9.64,3.66,.645,.517)
  curl=add(.094,mul(z,.428))
  ax=add(sub(sub(x,.374),mul(.196,z)),mul(sub(n,.496),curl))
  ay=add(sub(y,.485),mul(sub(n2,.5),curl))
  rad=add(sq(ax),sq(ay))
  radius=add(.117 if i!=2 else .073,mul(z,.127))
  fade=t.remap(rad,.0,sq(radius),1.,0.,True)
  bounds=mul(t.remap(z,.0,.077,0.,1.,True),t.remap(z,.12,.934,1.,0.,True))
  texture=t.remap(add(mul(n,.77),mul(detail,.23)),.382,.637,.032,1.,True)
  power=mul(mul(fade,bounds),mul(texture,strength))
  t.connect(sc.inputs['Density'],power);t.connect(emission.inputs[1],mul(power,.095))
  mix=t.add('AddShader');t.connect(mix.inputs[0],sc.outputs[0]);t.connect(mix.inputs[1],emission.outputs[0]);t.connect(t.out.inputs[1],mix.outputs[0])
  m=Mesh();m.box((.5-.374)*xyz[0],0.,xyz[2]*.5,*xyz,t.m)
  m.finish('奉茗 · 余温',pos=origin,parent=tray)
 if 'warm' in args:
  vapor(0,(-.141,-.008,.0638),(.165,.162,.204),3.62)
  vapor(1,(.14,-.008,.0641),(.172,.159,.219),4.15)
  vapor(2,(-.119,-.071,.138),(.109,.12,.151),2.71)
 # Anisotropic wear, rubbed side rails, irregular glaze. Avoid camera-space overlays.
 for ob in ([tray] if 'glaze' in args else [ware,tray]):
  for i,base in enumerate(list(ob.data.materials)):
   if ob==tray and i>1 or ob==ware and i not in (0,3):continue
   m=base.copy();ob.data.materials[i]=m
   t=Shader('',tree=m.node_tree)
   t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   old=t.bs.inputs['Base Color'];color=old.links[0].from_socket if old.links else old.default_value[:]
   pt=t.tex();pt0=t.vec('MULTIPLY',pt,(.32,1.33,1.77) if ob==tray else (1.,1.,1.86))
   fine=t.noise(pt0,519.,3.1,.683,.26)
   wash=t.noise(pt0,67.,4.5,.65,.36)
   if ob==ware:
    t.set('Base Color',t.mix(1.,color,t.remap(wash,.228,.713,.76,1.087),'MULTIPLY'))
    t.set('Roughness',t.remap(wash,.31,.694,.235,.355))
    t.set('Coat Weight',.399);t.set('Coat Roughness',.192)
    t.bump(fine,.193,.000093)
   else:
    t.set('Base Color',t.mix(1.,color,t.remap(wash,.241,.694,.67,1.207),'MULTIPLY'))
    t.set('Roughness',t.remap(wash,.29,.74,.336,.53))
    t.bump(fine,.28,.000179)
 def lamp(label,pos,aim,power,size,rgb):
  node=D.lights.new(label,'AREA');node.energy=power;node.size=size;node.color=rgb
  ob=D.objects.new(label,node);S.collection.objects.link(ob)
  ob.location=owner.matrix_world@V(pos);target=owner.matrix_world@V(aim)
  ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 lamp('静沏 · 水面散光',(.61,-1.62,1.76),(.026,-.426,1.12),3.74,.94,(.783,.889,.951))
 lamp('静沏 · 斜入天光',(-.87,.12,1.69),(-.066,-.53,1.016),12.8,.48,(.994,.842,.64))
 # A glance from the far bridge down to the table is carried by the eyes before the head.
 face=D.objects['面 · 榭下奉茶']
 blink=face.data.shape_keys.key_blocks.get('眨眼')
 if blink:
  for f,v in [(1017,0),(1021,.13),(1022,.94),(1023,.71),(1025,.07),(1028,0),(1039,.0),(1043,.14),(1044,.89),(1045,.94),(1046,.48),(1048,.01),(1054,0)]:
   blink.value=v;blink.keyframe_insert(data_path='value',frame=f)
 if 'teadetail' not in args:return
 cam.animation_data_clear();cam.data.animation_data_clear()
 cam.data.lens=59.6;cam.data.shift_x=cam.data.shift_y=0
 cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5.1
 cam.data.dof.focus_object=None;cam.data.dof.aperture_blades=9
 cam.data.clip_start=.035
 # Camera starts high enough to see into the cups and comes to rest with the tray.
 for f in range(1045,1134):
  u=(f-1060)/68.;rest=sm(1060,1128,f);pause=sm(1059,1091,f)
  plane=world(owner,f)
  level=world(owner,f).inverted()@world(tray,f)
  a=level.translation
  p=plane@V((.63-.368*rest,-1.626+.019*u,1.628-.176*pause-.039*u))
  b=plane@V((.013-.018*u,-.579+.074*(1.-pause),.972+.178*(1.-pause)-.014*rest))
  close=sm(1079,1114,f)
  focal=world(tray,f)@V((.138-.148*close,-.026+.037*close,.063+.044*close))
  direction=(b-p).normalized()
  put(cam,f,tuple(p),direction.to_track_quat('-Z','Y').to_euler())
  cam.data.dof.focus_distance=(focal-p).dot(direction);cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
 note('TEA INSERT',cam.data.lens,cam.data.dof.aperture_fstop)
