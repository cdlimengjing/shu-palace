"""Ageing and ingress at the garden pavilion. The stone courses and turned
columns are the original scene meshes. All texture fields in world metres."""
def threshold_wear():
 from mathutils.bvhtree import BVHTree
 rng=random.Random(1622171)
 u=rng.uniform;ch=rng.choice
 floor=D.objects.get('池心榭 · 手凿铺地')
 posts=D.objects.get('池心榭 · 木柱')
 assert floor and posts
 center=[(149.,270.5),(153.,270.5),(157.,270.5),(161.,270.5),(149.,279.5),(153.,279.5),(157.,279.5),(161.,279.5)]
 def layer(o,slot):
  base=o.data.materials[slot].copy();o.data.materials[slot]=base
  t=Shader('',tree=base.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def old(k):
   sl=t.bs.inputs[k]
   if sl.is_linked:return sl.links[0].from_socket
   if k=='Normal':return None
   v=sl.default_value
   return v[:] if hasattr(v,'__len__') else v
  xyz=t.pos();x,y,z=t.split(xyz)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  sq=lambda a:mul(a,a)
  mx=lambda a,b:t.op('MAXIMUM',a,b)
  mn=lambda a,b:t.op('MINIMUM',a,b)
  ab=lambda a:t.op('ABSOLUTE',a)
  ramp=lambda a,b,c,d=0.,e=1.:t.remap(a,b,c,d,e,True)
  top=t.add('NewGeometry')
  if o==posts:
   # Loss of the top coat occurs in patches, with a much narrower vertical
   # grain through the exposed heartwood. The north sides retain more paint.
   wind=t.split(top.outputs['True Normal'])[1]
   exposed=ramp(wind,.69,-.74,.34,1.)
   drip=t.noise(t.vec('MULTIPLY',xyz,(1.,1.,.112)),11.24,4.52,.62,.48)
   peel=t.noise(t.vec('MULTIPLY',xyz,(1.83,1.44,.656)),4.27,5.08,.697,.446)
   grain=t.noise(t.vec('MULTIPLY',xyz,(1.,1.,.057)),137.,4.7,.644,.436)
   rough=t.noise(xyz,46.,3.16,.68,.23)
   splash=ramp(add(z,mul(peel,.421)),.49,1.07,1.,0.)
   rub=ramp(ab(sub(add(z,mul(peel,.37)),1.44)),.14,.453,1.,0.)
   life=add(mul(drip,.29),add(mul(peel,.423),add(mul(grain,.12),mul(rough,.167))))
   loss=add(life,add(mul(.109,splash),mul(.057,rub)))
   under=mul(exposed,ramp(loss,.537,.699,.0,.874))
   raw=mul(exposed,ramp(loss,.631,.731))
   graincol=t.mix(ramp(grain,.21,.763),'38261c','745237')
   brown=t.mix(under,old('Base Color'),'643321')
   wood=t.mix(raw,brown,graincol)
   line=mul(ramp(grain,.618,.71),ramp(drip,.55,.72))
   wood=t.mix(mul(line,.68),wood,'281b16')
   clay=mul(splash,ramp(drip,.23,.724,.025,.721))
   wood=t.mix(clay,wood,'372c24')
   t.set('Base Color',t.mix(1.,wood,t.remap(peel,.242,.769,.691,1.107),'MULTIPLY'))
   t.set('Roughness',t.mix(under,old('Roughness'),t.remap(grain,.29,.727,.591,.862)))
   t.bump(sub(mul(grain,.344),add(raw,line)),.471,.00151,old('Normal'))
   return
  var=t.noise(t.vec('MULTIPLY',xyz,(.672,1.419,1.)),2.19,4.03,.674,.629)
  pores=t.noise(xyz,73.4,4.36,.71,.46)
  soil=t.noise(xyz,17.92,5.2,.715,.428)
  seams=t.tex('UV');a,b,_=t.split(seams)
  grout=mn(mn(a,b),mn(sub(1.,a),sub(1.,b)))
  edge=ramp(add(grout,mul(pores,.031)),.0175,.066,.99,0.)
  drip=mx(sub(ab(sub(x,155.)),6.52),sub(ab(sub(y,275.)),5.019))
  rain=ramp(add(drip,mul(sub(var,.51),1.81)),-1.28,.61,.138,.976)
  # Wet sand is retained in the arrises and against the eight bases far
  # longer than on an exposed tread. Keep the centre under the roof dry.
  footing=0.
  for xx,yy in center:
   d=add(sq(sub(x,xx)),sq(sub(y,yy)))
   footing=mx(footing,ramp(add(d,mul(soil,.143)),.196,.487,.926,0.))
  mottled=add(mul(var,.59),add(mul(soil,.289),mul(pores,.121)))
  heel=0.
  # A few broken sole marks continue from the entrance. No tread pattern.
  for i,(cx,cy,angle,amt) in enumerate([(149.63,269.43,1.28,.95),(149.79,269.876,1.41,.84),(149.822,270.337,1.2,.71),(150.182,270.79,.941,.67),(150.231,271.14,.636,.47),(150.69,271.429,.46,.32),(151.16,271.509,.083,.206)]):
   dx=add(sub(x,cx),mul(.042,sub(soil,.48)))
   dy=add(sub(y,cy),mul(.039,sub(pores,.51)))
   aa=add(mul(dx,cos(angle)),mul(dy,sin(angle)))
   bb=sub(mul(dy,cos(angle)),mul(dx,sin(angle)))
   ball=add(sq(mul(sub(aa,.043),13.1)),sq(mul(bb,20.36)))
   sole=add(sq(mul(add(aa,.065),19.7)),sq(mul(bb,23.161)))
   heel=mx(heel,ramp(mn(ball,sole),.026,1.312,amt,0.))
  heel=mul(heel,ramp(add(mul(soil,.693),mul(pores,.307)),.349,.653,.139,.999))
  soaked=mx(heel,mx(mul(rain,ramp(mottled,.402,.653)),mul(footing,ramp(soil,.302,.701))))
  stain=mul(mx(edge,footing),ramp(mottled,.36,.698,.05,.721))
  soilcol=t.mix(ramp(soil,.39,.632),'514132','303526')
  dry=t.mix(stain,old('Base Color'),soilcol)
  damp=t.mix(mul(soaked,.774),dry,'272b26')
  t.set('Base Color',t.mix(1.,damp,t.remap(soil,.254,.79,.702,1.14),'MULTIPLY'))
  t.set('Roughness',t.mix(soaked,old('Roughness'),t.remap(pores,.21,.76,.176,.392)))
  t.set('Coat Weight',mx(old('Coat Weight'),mul(soaked,.332)))
  t.set('Coat Roughness',t.remap(soil,.229,.771,.133,.281))
  t.bump(sub(mul(pores,.32),mul(stain,.774)),.48,.0019,old('Normal'))
 for slot,m in enumerate(list(posts.data.materials)):
  if m.name.startswith('榭柱'):layer(posts,slot)
 layer(floor,0)
 surface=BVHTree.FromPolygons([tuple(floor.matrix_world@v.co) for v in floor.data.vertices],[p.vertices[:] for p in floor.data.polygons if p.normal.z>.35])
 dyes='4a4b22 5f6434 82723e 543d21 574628 b19348 7f5226 666329'.split()
 mats=[]
 for i,h in enumerate(dyes):
  mat=Shader('池心榭 · 柳梢 '+str(i),h,.593)
  g=mat.noise(mat.pos(),104.,3.59,.66,.216)
  mat.set('Base Color',mat.mix(mat.remap(g,.26,.822,.094,.87),h,'372818'))
  mat.set('Coat Weight',.126);mat.set('Coat Roughness',.256);mats.append(mat.m)
 litter=Mesh();count=0;frags=0
 for i in range(293):
  if i%7<3:
   # Rain gathers debris where the step interrupts the wind.
   cx,cy=ch(center)
   angle=u(0,tau);r=.294+abs(rng.gauss(.096,.158))
   xx=cx+r*cos(angle);yy=cy+r*sin(angle)
  elif i%7<5:
   xx=rng.gauss(150.15,.571);yy=rng.gauss(275.13,1.531)
  elif i%7==5:
   xx=u(148.,162.);yy=rng.gauss(279.94,.362)
  else:xx=u(148.34,161.6);yy=u(269.14,280.6)
  if min(hypot(xx-x,yy-y) for x,y in center)<.307:continue
  if (xx-152.554)**2+(yy-271.94)**2<1.38:continue
  p=surface.ray_cast((xx,yy,.046),(0,0,-1),.072)[0]
  if p is None or p.z<-.009:continue
  p.z+=.00059;angle=rng.gauss(.963,.844) if i%3 else u(-pi,pi)
  d=V((cos(angle),sin(angle),0));w=V((-d.y,d.x,0))
  kind=ch(mats)
  if rng.random()<.548:
   litter.ball(p,(u(.0008,.0085),u(.00071,.004),u(.000614,.00264)),kind,6,4,Matrix.Rotation(angle,3,'Z'));frags+=1
   continue
  lance=rng.random()<.735
  length=u(.029,.079) if lance else u(.018,.049)
  width=length*(u(.073,.152) if lance else u(.283,.469))
  bend=u(-.009,.008);rise=u(.0009,.0067)
  def path(t,side):
   q=p+d*length*t+w*(width*(.013+max(.0,1-t*t)**.736)*side+bend*t*t)
   if side==0:
    g=surface.ray_cast((q.x,q.y,.058),(0,0,-1),.066)[0]
    if g is not None:q.z=max(p.z-.001,g.z+.00037)
   return q+V((0.,0.,rise*(t*t+.526*abs(side))+.00048*sin(6.7*t+.592*side)))
  litter.grid([[path(t,v) for v in (-1.,-.052,0,.079,1.)] for t in np.linspace(-1.,1.,13)],kind,True)
  litter.tube([path(t,0)+V((0,0,.0004)) for t in (-1.237,-1.,-.74,-.36,0.,.42,.84)],(.00038,.00043,.00041,.00031,.00024,.00019,.00006),mats[5],4)
  count+=1
 litter.finish('雨脚 · 阶缝与石础下的柳叶',col=floor.users_collection[0])
 assert count>37
 note('LEAVES',count,frags)
threshold_wear()
