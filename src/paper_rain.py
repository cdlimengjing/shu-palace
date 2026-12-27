"""Rain on waxed paper and textiles. Sample the actual scalloped umbrella
hem in motion. Water released from it inherits the frame's linear and angular
velocity, then follows gravity in world space. Units metres, seconds, 24 fps."""
def wet_rims():
 rng=random.Random(60377);rnd=rng.uniform
 def smooth(u):
  u=min(1.,max(0.,u));return u*u*(3.-2*u)
 def sheet(me,index,radius,serial):
  original=me.materials[index]
  m=original.copy();m.name='雨伞 · 旧纸 '+str(serial);me.materials[index]=m
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  p=t.tex();x,y,z=t.split(p)
  mul=lambda a,b:t.op('MULTIPLY',a,b);sub=lambda a,b:t.op('SUBTRACT',a,b);add=lambda a,b:t.op('ADD',a,b)
  a=t.op('ARCTAN2',y,x);r=t.op('DIVIDE',t.op('SQRT',add(mul(x,x),mul(y,y))),radius)
  warp=t.noise(p,16.1,4,.629,.763);swirl=t.noise(p,44.7,4,.644,.463)
  angle=add(mul(a,32),mul(sub(warp,.5),1.91))
  lines=t.op('COSINE',angle)
  dark=t.remap(lines,.718,.986,.0,.84,True)
  folds=t.remap(lines,-.886,.967,0.,1.,True)
  fibres=t.noise(t.combine(mul(a,14.9),r,z),17.8,4.1,.644,.168)
  veins=t.remap(fibres,.494,.724,.0,.663)
  wet=t.remap(add(r,mul(sub(warp,.5),.237)),.743,.981,.0,1,True)
  spot=t.remap(add(mul(warp,.711),mul(swirl,.287)),.527,.682,.0,1,True)
  damp=add(mul(wet,.38),mul(spot,.47))
  base=t.bs.inputs['Base Color'].links[0].from_socket
  shade=t.mix(mul(.391,folds),base,'8c6641')
  shade=t.mix(mul(.547,damp),shade,'6e4b29')
  shade=t.mix(add(mul(dark,.357),mul(veins,.094)),shade,'583b22')
  # A glued strip follows each rib underneath the continuous oiled sheet.
  overlap=t.remap(lines,.862,.996,.0,.493,True)
  age=t.remap(t.noise(t.vec('MULTIPLY',p,(.86,.86,2.36)),5.515,4.34,.73,.482),.401,.671,.0,1.,True)
  tide=t.remap(add(r,mul(sub(swirl,.5),.041)),.92,.98,.0,.489,True)
  shade=t.mix(mul(.608,overlap),shade,'4e3621')
  shade=t.mix(mul(age,.267),shade,'7f5736')
  shade=t.mix(tide,shade,'48301e')
  shade=t.mix(1,shade,t.remap(fibres,.181,.784,.826,1.098),'MULTIPLY')
  t.set('Base Color',shade);t.set('Roughness',sub(.592,mul(damp,.33)));t.set('Coat Weight',add(.238,mul(wet,.47)))
  t.set('Coat Roughness',t.remap(swirl,.216,.762,.116,.244));t.bump(add(mul(veins,.39),add(mul(swirl,.48),mul(folds,.791))),.53,.00128)
  for nd in t.nt.nodes:
   if nd.type=='BSDF_TRANSLUCENT':t.connect(nd.inputs[0],shade)
 def underside(cane,panels,serial):
  me=cane.data
  mats=list(me.materials);assert '篾条' in mats[0].name or '熏竹' in mats[0].name
  # Ribs and ties run under the paper. Remove the protruding centre by
  # displacing the entire supporting rib, leaving the actual paper unchanged.
  ids={i for f in me.polygons if f.material_index in (0,1) for i in f.vertices}
  for i in ids:
   v=me.vertices[i]
   r=hypot(v.co.x,v.co.y)
   if (v.co.z>.591 and r>.019) or r>.117:v.co.z-=.00872-.00172*min(1.,r/.591)
  # Keep the end of each stretcher inside the rib, underneath the sheet.
  rods={i for f in me.polygons if f.material_index==2 for i in f.vertices}
  for i in rods:
   v=me.vertices[i];rad=hypot(v.co.x,v.co.y)
   if .265<rad<.77*np.linalg.norm(panels[0,-1,0,:2]):v.co.z-=.00862
  for i,token,shade in [(2,'包边','815a38'),(0,'篾骨','815021'),(4,'伞帽','563521')]:
   m=mats[i].copy();me.materials[i]=m;m.name='雨伞 · '+token+' '+str(serial)
   t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   p=t.tex();a=t.noise(p,45,6,.675,.161)
   b1=t.bs.inputs['Base Color'];base=b1.links[0].from_socket if b1.is_linked else b1.default_value[:]
   p1=t.mix(.719 if i!=0 else .317,base,shade)
   t.set('Base Color',t.mix(1,p1,t.remap(a,.21,.739,.531,1.237),'MULTIPLY'))
   t.set('Roughness',t.remap(a,.213,.747,.251,.523))
   t.bump(a,.286,.000613)
  me.update()
  if serial not in (2,36):return
  # Sizing and paper lap at the seam. A continuous folded hem follows the
  # actual irregular edge. Reinforce the central ferrule with twine.
  tape=me.materials[2];thread=me.materials[1];ferrule=me.materials[4]
  M=Mesh()
  for i,arr in enumerate(panels):
   line=[V(p) for p in arr[:,0]]
   M.tube([p+V((0,0,.00039)) for p in line],.00094,tape,6)
   row=[]
   for k,p0 in enumerate(arr[-1]):
    p=V(p0)
    row.append([p.lerp(V(arr[-2,k]),.167)+V((0,0,.0004)),p+V((0,0,.00152)),p-V((0,0,.00228))])
   M.grid(row,tape,True)
   if i%2:
    for l in range(4):
     u=.072+.0071*l;v=V(arr[-1,0]).lerp(V(arr[-2,0]),u)
     tangent=(V(arr[-1,1])-V(arr[-1,0])).normalized()
     M.tube([v+V((0,0,.0048*sin(a)-.0032))+tangent*.0056*cos(a) for a in np.linspace(.0,tau,14)],.00058,thread,5)
  M.lathe((0,0,.837),[(.0245,-.017),(.026,.003),(.025,.008),(.0189,.02),(.0172,.053),(.0165,.061),(.0126,.064),(.003,.0651)],ferrule,27)
  path=[]
  for a in np.linspace(.0,tau*8,219):
   h=.862+.00249*a/tau
   r=.01994-.085*(h-.862)
   path.append((r*cos(a),r*sin(a),h))
  M.tube(path,.00114,thread,5)
  M.finish('伞面 · 贴缝包边 '+str(serial),parent=cane)
 def cloth(ob,a,b,top,level,number):
  slot=ob.data.materials
  for i,src in enumerate(list(slot)):
   if not src.name.startswith('布匹 ·'):continue
   m=src.copy();slot[i]=m;m.name='衣上雨 · '+str(number)+' '+src.name
   t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   def raw(key):
    q=t.bs.inputs[key]
    if q.is_linked:return q.links[0].from_socket
    return q.default_value[:] if key=='Base Color' else q.default_value
   p=t.tex();x,y,z=t.split(p)
   mul=lambda a,b:t.op('MULTIPLY',a,b);add=lambda a,b:t.op('ADD',a,b)
   patch=t.noise(t.vec('MULTIPLY',p,(1,1,.717)),18.94,5,.618,.51)
   mark=t.noise(p,167.,3,.621,.338);veil=t.noise(p,36.933,4,.616,.351)
   height=add(z,mul(add(patch,-.5),.088));splash=t.remap(mark,.664,.72,.0,1.,True)
   wet=t.remap(height,a,b,0.,1.,True) if top else t.remap(height,a,b,1.,0.,True)
   mask=mul(level,add(mul(wet,t.remap(veil,.216,.654,.346,.81)),mul(splash,.188)))
   output_tint='69513d' if not top else '464137'
   colour=t.mix(1,raw('Base Color'),add(1.,mul(-.752,mask)),'MULTIPLY')
   t.set('Base Color',t.mix(mul(.053 if top else .14,mul(splash,wet)),colour,output_tint))
   t.set('Roughness',t.op('MAXIMUM',.411,add(raw('Roughness'),mul(-.225,mask))))
   t.set('Coat Weight',mul(mask,.131));t.set('Coat Roughness',.333)
 def curves(ob):
  a=ob.animation_data
  return {(c.data_path,c.array_index):c for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves} if a and a.action else {}
 tracks={}
 def at(o,t):
  if not o:return Matrix.Identity(4)
  if o not in tracks:tracks[o]=curves(o)
  def v(s):
   return [tracks[o][s,i].evaluate(t) if (s,i) in tracks[o] else x for i,x in enumerate(getattr(o,s))]
  q=Quaternion(v('rotation_quaternion')) if o.rotation_mode=='QUATERNION' else Euler(v('rotation_euler')).to_quaternion()
  return at(o.parent,t)@o.matrix_parent_inverse@Matrix.LocRotScale(V(v('location')),q.normalized(),V(v('scale')))
 cast=json.loads((root/'records/cast.json').read_bytes())
 droplet=D.materials['檐泉 · 折光']
 events=[];worn=0;spots=0
 for number in (1,2,7,8,9,10,17,22,23,27,30,34,35,36):
  item=cast[number-1];owner=D.objects.get('%02d · %s'%(number,item['name']))
  if not owner or owner.name not in S.objects:continue
  group(owner.users_collection[0].name)
  for ob in owner.children_recursive:
   if ob.name.startswith('衣裾'):
    bottom=min(v.co.z for v in ob.data.vertices)
    cloth(ob,bottom+.007,bottom+rnd(.064,.132),False,.966 if bottom<-.44 else .36,number);worn+=1
   elif ob.name.startswith('交领'):
    cloth(ob,.365,.53,True,.215 if item['prop']=='umbrella' else .785,number)
  if item['prop']!='umbrella':continue
  cane=next(o for o in owner.children_recursive if o.name.startswith('油伞'))
  me=cane.data;assert me.users==1
  index=next(i for i,m in enumerate(me.materials) if '油纸伞' in m.name)
  pts=sorted({i for f in me.polygons if f.material_index==index for i in f.vertices})
  assert len(pts)==32*15*5
  panels=np.array([list(me.vertices[j].co) for j in pts]).reshape(32,15,5,3)
  row=panels[:,-1,:,:]
  radius=float(np.linalg.norm(row[:,:,:2],axis=2).mean())
  assert .49<radius<.75
  underside(cane,panels,number)
  sheet(me,index,radius,number)
  if number not in (2,36):continue
  # Liquid lenses at the seam, small pearls on the upper face and
  # stranded drops hanging beneath the reinforced outer cord.
  M=Mesh()
  for i in range(32):
   edge=V(row[i,2])
   for j in range(rng.randint(1,4)):
    size=rnd(.00104,.00214)
    t=rnd(.26,3.71);k=int(t)
    p=V(row[i,k]).lerp(V(row[i,k+1]),t-k)-V((0,0,.0018))
    M.ball(p,(size,size,size*rnd(1.31,1.91)),droplet,7,4);spots+=1
   for j in range(rng.randint(7,20)):
    q=panels[i];s=14*sqrt(rnd(.036,.999));t=rnd(.01,3.99)
    k=int(s);l=int(t)
    a=V(q[k,l]).lerp(V(q[k,l+1]),t-l)
    b0=V(q[k+1,l]).lerp(V(q[k+1,l+1]),t-l)
    p=a.lerp(b0,s-k)+V((0,0,.00013));r=rnd(.00048,.00191)
    M.ball(p,(r,r,.711*r),droplet,6,4);spots+=1
  M.finish('伞面 · 沾雨 '+str(number),parent=cane)
  # Smaller drops that leave the moving rim have a finite falling lifetime,
  # terminating above the pavement. Selection favours lower sectors in world Z.
  base=item['first'];last=133 if number==2 else 361
  piece=Mesh();piece.ball((0,0,0),1.,droplet,8,6)
  prototype=piece.finish('伞缘 · 滴水母型');mesh=prototype.data
  count=0;f=base-rng.randint(3,8)
  while f<last+3:
   f+=rng.choice([1,1,2,2,3,3,4]);Q=at(cane,f)
   candidates=[Q@V(a) for a in row[:,2]]
   low=min(p.z for p in candidates)
   weights=[.017+exp(-(p.z-low)/.063) for p in candidates]
   num=rng.choices(range(32),weights=weights,k=1)[0]
   tip=V(row[num,2])-V((0,0,.0047))
   init=Q@tip
   vel=(at(cane,f+.25)@tip-at(cane,f-.25)@tip)*48.
   vel+=V((rnd(-.063,.076),rnd(-.063,.076),rnd(-.223,-.086)))
   grav=V((.128,-.207,-9.80665));r=rnd(.00139,.00289)
   obj0=instance(mesh,(0,0,0),name='伞缘 · 放珠 '+str(number))
   def size(scale,stretch):
    return (scale*r/sqrt(stretch),scale*r/sqrt(stretch),scale*r*stretch)
   for df,k in ((-3,.00001),(-2,.51),(-1,.844),(0,1.)):
    put(obj0,f+df,tuple(at(cane,f+df)@tip),scale=size(k,1.56+.24*df))
   floor=.566 if number==36 else .028
   for u in range(1,24):
    dt=u/24.;q=init+vel*dt+grav*(.5*dt*dt)
    if q.z<=floor:
     put(obj0,f+u,tuple(q),scale=(.0000001,)*3);break
    put(obj0,f+u,tuple(q),scale=size(1,1.08+.307*exp(-4*dt)*cos(16.*dt)))
   for curve in curves(obj0).values():
    for key in curve.keyframe_points:key.interpolation='LINEAR'
   count+=1
   events.append(dict(owner=number,edge=num,release=f,impact=f+u,sourceZ=round(init.z,5),drop_mm=round(r*2000,2),velocity=[round(v,4) for v in vel],aboveLowest=round(init.z-low,4)))
  kill(prototype)
  note('RIM WATER',number,radius,count)
 note('WET ROBES',worn,'drops',len(events),'pearls',spots)
 if worn==14:
  (root/'records/umbrella-rain.json').write_text(json.dumps(dict(events=events,wetRobes=worn,pearls=spots),indent=1))
wet_rims()
