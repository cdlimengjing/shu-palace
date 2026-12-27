"""Drizzle, terrace overflow, drip tiles, advected valley vapour, steam and birds."""
R.seed(91604)
group('20｜风雨')
def life(o,start,end):
 # A 0.43-frame shutter fits between these half-frame switches. A longer handle
 # would reveal the next shot's crowds and atmosphere for two frames before the cut.
 pads= (.68,.38) if start in (1,133,241,361,481,625,769,865,937,1009,1129,1249) or o.name.startswith(('行路','飞过庭墙','翼根','飞羽','晨岚','细雨','炊烟')) else (3.,2.)
 v1,v2=pads
 for frame,hide in [(start-v1,True),(start-v2,False),(end+v2,False),(end+v1,True)]:
  o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=frame)
 return o
def linear(o):
 ad=o.animation_data
 if ad and ad.action:
  for layer in ad.action.layers:
   for strip in layer.strips:
    cb=strip.channelbag(ad.action_slot)
    if cb:
     for fc in cb.fcurves:
      if fc.data_path in ['location','rotation_euler','scale']:
       for key in fc.keyframe_points:key.interpolation='LINEAR'
def refractive_drop():
 t=Shader('檐泉 · 折光','b4c7cb',.053)
 t.set('Transmission Weight',.976);t.set('IOR',1.333)
 t.set('Emission Color',(.175,.212,.234,1));t.set('Emission Strength',.245)
 t.set('Coat Weight',.22);t.set('Coat Roughness',.028)
 return t.m
bead=refractive_drop()
def rain_mat():
 t=Shader('细雨 · 天光','ccd1ce',.16)
 sky=t.add('Emission');sky.inputs[0].default_value=(.886,.923,.967,1);sky.inputs[1].default_value=2.62
 tr=t.add('BsdfTransparent');a=t.add('MixShader')
 v=t.add('ObjectInfo').outputs['Color']
 amount=t.split(v)[0]
 t.connect(a.inputs[0],amount);t.connect(a.inputs[1],tr.outputs[0]);t.connect(a.inputs[2],sky.outputs[0]);t.connect(t.out.inputs[0],a.outputs[0])
 return t.m
mistdrop=rain_mat()
def salt(m,loc,velocity,rad):
 # Tiny nearly ballistic droplets. A short elongated core keeps subpixel drops stable at the film shutter.
 v=V(velocity).normalized()
 d,e=basis(v);d*=rad;e*=rad
 v*=rad*U(11.61,19.7)
 x=V(loc);k=len(m.v)
 m.v.extend([tuple(x+j) for j in [d,e,-d,-e,v,-v]])
 for j in range(4):
  m.poly((k+j,k+(j+1)%4,k+4),mistdrop,True);m.poly((k+(j+1)%4,k+j,k+5),mistdrop,True)
def rainfall():
 # The linked C++ solver supplies measurements per drop. Subdivide by speed for batched transform motion.
 pop=np.loadtxt(root/'records/shower.csv',delimiter=',',skiprows=1)
 def shower(label,first,last,x,y,z,w,d,h,copies,intensity):
  note('shower',label)
  dt=(last-first+4)/24
  for j in range(18):
   dots=pop[(pop[:,4]>=1.5+j*.33)&(pop[:,4]<1.83+j*.33)]
   if not len(dots):continue
   velocity=V((dots[:,5].mean(),dots[:,6].mean(),-dots[:,4].mean()))
   M=Mesh()
   for k in range(copies):
    p,q,r=U(0,1),U(0,1),U(0,1)
    for a,b,c,dia,speed,vx,vy in dots:
     zz=(h+dt*speed)*((c+r)%1)
     salt(M,(w*((a+p)%1-.5),d*((b+q)%1-.5),zz),(vx,vy,-speed),dia*U(.887,1.52))
   start=V((x,y,z))-V((velocity.x*.5*dt,velocity.y*.5*dt,0))
   o=M.finish('细雨 · '+label)
   o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False
   o.color=(intensity*U(.91,1.59),.8,.8,1)
   put(o,first-2,tuple(start));put(o,last+2,tuple(start+velocity*dt))
   linear(o);life(o,first,last)
 for item in [
  ('南街',1,132,40,-242.31,.06,24,7.44,8,5,.245),
  ('桥东',241,360,24,-226,-2.59,31,27,12,7,.269),
  ('三桥',361,480,1,-209,.54,25,28,19,6,.282),
  ('庭中',481,768,0,-57,.04,54,42,21,9,.238),
  ('中庭西',625,768,-24,-34,.05,33,25,16,5,.207),
  ('檐外',769,864,-13.82,-20.95,3.37,17.6,4.18,24,2,.329),
  ('回池',1009,1128,156.75,GN+154.69,-.236,22.11,14.427,9,2,.198),
  ('石桥',1129,1248,143.51,GN+155.117,-.213,22.04,17.52,10,2,.139)]:
  shower(*item)
def eaves():
 # Coordinate convention is the same as tile_roof in temple.py: the triangular lip ends
 # at t=-.008. Drop elongation first grows under the lip, then the released mass accelerates.
 m=Mesh();m.lathe((0,0,0),[(.0021,-.011),(.0061,-.009),(.0086,-.004),(.009,.0),(.0078,.005),(.0041,.012),(.0015,.016)],bead,10)
 proto=m.finish('汇水 · 滴')
 data=[]
 def falling(x,y,z,start,height,rad=1,v0=.18,mode='檐'):
  end=(sqrt(v0*v0+2*9.81*height)-v0)/9.81
  dro=instance(proto,(x,y,z),name=mode)
  # Time samples include formation, necking and detachment.
  for k,r,zz in [(-11,.06,.003),(-5,.56,-.003),(-2,.84,-.006),(-.7,.93,-.009)]:
   put(dro,start+k,(x,y,z+zz),None,(rad*r,rad*r,rad*r*1.19))
  for j in range(10):
   t=end*j/9
   drop=(v0*t+4.905*t*t)
   put(dro,start+24*t,(x-.12*t*t,y-.104*t,z-.012-drop),None,(rad,rad,rad*(1.043+1.93*t)))
  life(dro,start-11,start+24*end-.4)
  put(dro,start+24*end+.034,scale=.0001)
  data.append([mode,round(start,3),round(start+24*end,3),round(x,4),round(y,4),round(z,4)])
 for kind,x,y,w,d,z,h,first,last,flank,quality in [('承运殿',0,0,72.72,36.72,14.836,5.7,769,864,(-21.8,-5.36),1),('池心榭',155,170+GN,14.544,11.544,5.009,3.392,1009,1130,(-6.59,6.59),1)]:
  count=round(w/(.222 if quality else .295))
  for j in range(count):
   u=w*((j+.5)/count-.5)
   if not flank[0]<u<flank[1]:continue
   t=-.008;rel=abs(u)*2/w
   zz=z+h*(.621*t+.379*t*t+.034*rel**3+.15*(1-t)**2*rel**6)-.156
   yy=y-(1-t)*d/2
   if kind=='承运殿':
    xx=u-w/count*.5;rel0=abs(xx)*2/w;t0=-.004
    zz=z+h*(.621*t0+.379*t0*t0+.034*rel0**3+.15*(1-t0)**2*rel0**6)+.022-.188
    yy=y-(1-t0)*d/2-.118
   f=first+U(-18,11)
   if kind=='池心榭' and U(0,1)<.67:continue
   while f<last+5:
    size=U(.517,.925) if kind=='承运殿' else U(.401,.68)
    if kind=='承运殿' and -17.45<u<-15.49:
     size*=1.21
     if j%4==0:
      # Short, necking rivulets gather at three low tile lips. They detach under gravity.
      for i1 in range(1,5):
       falling(x+u-.001*i1,yy+.0006*i1,zz-.0007*i1,f+.61*i1,zz-3.37,size*(.89-.065*i1),.24)
    falling(x+u,yy,zz,f,zz-(3.37 if kind=='承运殿' else .04),size)
    if U(0,1)<.28:falling(x+u+.002,yy-.003,zz,f+U(1.38,3.61),zz-(3.37 if kind=='承运殿' else .04),U(.261,.443))
    f+=U(7.41,19.2) if -17.62<u<-15.13 else U(12.31,39.87)
 # A few larger drops off the edge of the cloth awning.
 for x in [41.78,44.93,46.58,47.8,48.38]:
  for j in range(4):
   falling(x,-247.648,2.334,6+j*31+U(-4,6),2.301,U(.32,.73),.12,'篷边')
 # Wet ledges and drainage spouts along the terrace; final impacts are coupled to the offline ripple solver.
 m=Mesh()
 for x in [149.143,152.361,158.824,163.987]:
  m.box(x,162.084,.101,.241,.529,.061,oldstone)
  for s in [-1,1]:
   m.box(x+s*.106,162.081,.159,.047,.532,.122,oldstone)
   m.box(x+s*.116,161.884,.093,.069,.087,.11,slate)
  m.box(x,162.013,.132,.143,.326,.008,bead)
 m.finish('临池 · 泄水',(0,GN,0),uv=True,bev=.006)
 for impact,x,y in json.loads((root/'records/droplets.json').read_text()):
  f=960+impact
  if 1005<=f<=1251:falling(x,y+GN+.028,.119,f-6.48,.358,U(.43,.86),.07,'阶水')
 kill(proto)
 (root/'records/overflow.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
def vapor(name,p,w,d,h,power,wind,speed,lightcol,stem=.19,turn=.5,kind='steam'):
 # This is a closed 3D volume. World-space currents shear with altitude; density vanishes at all six sides.
 t=Shader(name,'eeeeed');vol=t.add('VolumeScatter')
 t.connect(t.out.inputs[1],vol.outputs[0]);t.nt.links.remove(t.out.inputs[0].links[0])
 vol.inputs['Color'].default_value=col(lightcol);vol.inputs['Anisotropy'].default_value=.29
 x,y,z=t.split(t.tex('Generated'))
 add=lambda a,b:t.op('ADD',a,b)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 def sq(a):return mul(a,a)
 drift=t.value('frame*%.7f'%(speed/24))
 v=t.combine(mul(x,1.21),mul(y,1.13),sub(mul(z,2.3),drift))
 u=t.noise(v,2.87,2.544 if kind=='steam' else 1.81,.58,.22 if kind=='steam' else .0)
 turbulence=t.noise(v,5.24,2,.57,.193)
 sx=add(add(sub(x,.5),mul(wind,sub(z,.51))),mul(sub(u,.5),add(.09,mul(turn,z))))
 sy=add(sub(y,.481),mul(sub(turbulence,.5),add(.128,mul(.38,z))))
 width=add(stem,mul(.205,z))
 nr=t.op('DIVIDE',add(sq(sx),sq(sy)),sq(width))
 core=t.remap(nr,.006,1,1,0,True)
 clamped=t.remap(t.op('MAXIMUM',t.op('ABSOLUTE',sub(x,.5)),t.op('ABSOLUTE',sub(y,.5))),.37,.5,1,0,True)
 inlet=t.remap(z,0,.038,0,1,True);escape=t.remap(z,.093,1,1,0,True)
 fluid=t.remap(add(mul(u,.79),mul(turbulence,.21)),.285,.74,.0,1,True)
 density=mul(mul(mul(mul(mul(core,escape),inlet),fluid),clamped),power)
 t.connect(vol.inputs['Density'],density)
 # Steam catches light from the courtyard. It contributes no extra directional light to the set.
 if kind=='steam':
  combo=t.add('AddShader');source=t.add('Emission')
  source.inputs[0].default_value=(1,.879,.766,1)
  t.connect(source.inputs[1],mul(density,.17));t.connect(combo.inputs[0],vol.outputs[0]);t.connect(combo.inputs[1],source.outputs[0])
  t.connect(t.out.inputs[1],combo.outputs[0])
 m=Mesh();m.box(0,0,h*.5,w,d,h,t.m)
 o=m.finish(name,(p[0]-wind*.51*w,p[1],p[2]))
 o.visible_shadow=False
 o.visible_diffuse=False;o.visible_glossy=kind=='steam';o.visible_transmission=False
 return o
def airfields():
 group('21｜云气与炊烟')
 for i,(x,y,z,w,h) in enumerate([(45.854,-248.17,1.27,.76,1.68),(46.514,-248.17,1.18,.58,1.146),(25.25,-248.129,1.25,.91,1.77)]):
  life(vapor('蒸气 · %d'%i,(x,y,z),w,w,h,6.72,.38,.696,(.975,.946,.9),.169,.846),1,133)
 life(vapor('盏上薄汽',(2.21,-6.07,4.293),.168,.131,.291,3.771,.064,.413,(.884,.864,.853),.22,.95),929,1014)
 for i in range(13):
  x=pick([-1,1])*U(30,631);y=U(-331,465)
  if abs(x)<470 and y>-421:x=pick([-1,1])*U(486,816)
  h=U(18,39);w=U(17,39)
  o=vapor('炊烟 %d'%i,(x,y,U(3.6,6.72)),w,w*.68,h,U(.026,.07),.54,U(.061,.132),(.81,.808,.766),.075,.389,'smoke')
  life(o,133,240);life(o,1249,1440)
 for i,(x,y,z,w,d,h,power) in enumerate([(-156,57,2,458,259,41,.0036),(216,223,3,477,274,48,.0043),(-28,632,5,1262,413,73,.0066),(-368,-169,1.45,462,231,36,.0041),(465,-110,2.7,548,343,43,.00426),(169,179+GN,-.158,98,64,3.23,.0091)]):
  o=vapor('晨岚 %d'%i,(x,y,z),w,d,h,power,.126,.029,(.815,.863,.909),.46,.13,'fog')
  if i==5:life(o,1008,1250)
  elif i in [0,3,4]:kill(o)
  else:
   life(o,133,240)
   life(o,1249,1440)
def clearair():
 # Direct air extinction uses an analytic, homogeneous absorbing/emitting slab.
 # Its source function is the overcast ambient radiance. The upper boundary admits
 # solar light above the haze. This is evaluated per ray, before denoising.
 S.render.use_compositing=False;S.render.film_transparent=False
 S.view_layers[0].use_pass_mist=False;S.view_layers[0].use_pass_environment=False
 if 'clear' in args:return
 t=Shader('成都平原 · 空气','dcb775');t.nt.links.remove(t.out.inputs[0].links[0])
 vol=t.add('VolumeAbsorption');vol.inputs[0].default_value=(.0,.0,.0,1)
 strength=.00039
 vol.inputs['Density'].default_value=strength
 a=t.add('Emission');a.inputs[0].default_value=(.58,.666,.739,1);a.inputs[1].default_value=strength
 both=t.add('AddShader');t.connect(both.inputs[0],vol.outputs[0]);t.connect(both.inputs[1],a.outputs[0]);t.connect(t.out.inputs[1],both.outputs[0])
 if hasattr(t.m.cycles,'homogeneous_volume'):t.m.cycles.homogeneous_volume=True
 m=Mesh();m.box(0,0,142,10660,10660,302,t.m);o=m.finish('大气 · 高度带')
 o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;o.visible_transmission=False
rainfall();eaves()
clearair()
if 'nofog' not in args:airfields()
