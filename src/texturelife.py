"""Give the close faces small gaze changes, asymmetry, fine hair at the brow and
corneal reflections. Use local coordinates so the surface moves with the head."""
def eyes_and_lips():
 from mathutils.bvhtree import BVHTree
 R.seed(8377)
 def shader(m):
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  i=t.bs.inputs[0];return t,i.links[0].from_socket if i.links else i.default_value[:]
 # Creases and pigmentation show up selectively. Avoid coarse bump maps around the mouth.
 for m in D.materials:
  if m.name.startswith('面色 ·'):
   t,ori=shader(m)
   p=t.tex();x,y,z=t.split(p);x=t.op('ABSOLUTE',x)
   def ellipse(ax,az,w,h):
    xx=t.op('DIVIDE',t.op('SUBTRACT',x,ax),w);zz=t.op('DIVIDE',t.op('SUBTRACT',z,az),h)
    return t.remap(t.op('ADD',t.op('MULTIPLY',xx,xx),t.op('MULTIPLY',zz,zz)),.0,1.,1,.0,True)
   near=t.remap(y,-.043,-.071,0.,1.,True)
   eye=ellipse(.032,.0007,.027,.015)
   nose=ellipse(.0,-.038,.016,.014);cheek=ellipse(.047,-.028,.029,.031)
   texture=t.noise(p,92.5,5,.662,.194);pores=t.noise(p,314.7,4,.612,.917)
   patch=t.remap(texture,.109,.851,.002,.562)
   c=t.mix(t.op('MULTIPLY',near,t.op('MULTIPLY',eye,.477)),ori,'67392b')
   c=t.mix(t.op('MULTIPLY',near,t.op('MULTIPLY',t.op('ADD',cheek,nose),patch)),c,'aa5a47')
   s=t.remap(pores,.604,.799,0,.468)
   c=t.mix(t.op('MULTIPLY',s,cheek),c,'643422')
   t.set('Base Color',t.mix(1,c,t.remap(texture,.103,.817,.726,1.233),'MULTIPLY'))
   t.set('Roughness',t.mix(eye,t.remap(texture,.214,.771,.337,.662),.471))
   t.set('Subsurface Weight',.187)
  elif m.name.startswith('唇色 · '):
   t,ori=shader(m);p=t.tex();x,y,z=t.split(p)
   groove=t.noise(t.vec('MULTIPLY',p,(4,1,.67)),97.17,4,.66,.13)
   t.set('Base Color',t.mix(1,ori,t.remap(groove,.326,.764,.713,1.142),'MULTIPLY'))
   t.set('Roughness',t.remap(groove,.21,.74,.36,.554));t.bump(groove,.352,.00028)
  elif m.name in ('瞳','白睛'):
   t,ori=shader(m);t.set('Coat Weight',.536);t.set('Coat Roughness',.079);t.set('Specular IOR Level',.539)
   if m.name=='白睛':t.set('Base Color',t.mix(.386,ori,'d9cab6'));t.set('Roughness',.224)
   else:t.set('Roughness',.111)
 # Distinct actors, different rhythms and focus targets. The eye subtly leads the head.
 features=['蒸饼摊主','果摊主人','问价','榭下奉茶','后随侍女','青衫伞客','捧卷过廊','挑菜入市','殿内侍立','殿内候茶','临水停步']
 for o in list(S.objects):
  if not o.name.startswith('面 · ') or not any(k in o.name for k in features):continue
  me=o.data
  if not me.shape_keys:continue
  p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
  x,y,z=p.T;refs={'skin':[],'eye':set(),'lash':set()}
  for f in me.polygons:
   nm=me.materials[f.material_index].name
   if nm.startswith(('面色','唇色')):refs['skin'].append(tuple(f.vertices))
   elif nm=='瞳':refs['eye'].update(f.vertices)
   elif nm=='眉睫':refs['lash'].update(f.vertices)
  globe=list(refs['eye'])
  if not globe:continue
  tree=BVHTree.FromPolygons(p,refs['skin'])
  group(o.users_collection[0].name)
  M=Mesh()
  # Follow the skull under both eyebrows with short individually tapered hairs.
  for side in [-1,1]:
   idx=[i for i in globe if x[i]*side>0]
   px,py,pz=p[idx].mean(0)
   for k in range(116):
    t=U(.02,.997);w=sin(pi*t)**.53
    ax=px+side*(t-.406)*.0421;az=.01443+.00508*sin(t*pi)-.00286*t+U(-.00414,.00233)*w
    start=tree.ray_cast((ax,-.21,az),(0,1,0),.317)[0]
    if start is None:continue
    dx=side*U(.00139,.00514);dz=U(.00265,.00536)*(1-.928*t)-.00121*t
    end=tree.ray_cast((ax+dx,-.21,az+dz),(0,1,0),.317)[0]
    if end is None:continue
    M.tube([start+V((0,-.000289,0)),start.lerp(end,.557)+V((.0,-.000924,.000253)),end+V((0,-.000541,0))],[.000232,.000281,.000044],mat('鬓发 · '+str(pick([0,1,2,4]))),4)
   # Patch the stair-steps at the temples with uneven locks that curve down to the ear.
   for i in range(44):
    u=U(.392,1.611);v=U(.379,1.422)
    ax=.0724*side*sin(u);ay=.019-.109*cos(u);az=.037+.013*cos(u)+U(-.011,.011)
    init=V((ax,ay,az));d=V((side*.006,.019,.018))
    strand=[]
    for j in range(12):
     w=j/11
     d=V((side*sin(u-.169*w)*cos(.32+.726*w),-cos(u-.169*w)*cos(.32+.726*w),sin(.32+.726*w)))
     h=tree.ray_cast(V((.0,.016,.018))+d*.29,-d,.26)[0]
     if h is not None:strand.append(h+d*(.00127+.00132*sin(w*pi)))
    if len(strand)>8:M.tube(strand,[.000151+.000216*sin(pi*j/len(strand)) for j in range(len(strand))],mat('鬓发 · 1'),4,False)
  hair=M.finish('眉梢与鬓角 · '+o.name[4:]);hair.parent=o
  # Move irises by 1 to 2 mm within the open part of the sclera. The eyelid geometry covers the pupil at blinks.
  k=o.shape_key_add(name='视线跟随',from_mix=False);q=p.copy()
  q[globe,0]+=.00182;q[globe,2]-=.00135;q[globe,1]+=.000106
  k.data.foreach_set('co',q.ravel());k.slider_min=-1.0
  initial=1011 if any(v in o.name for v in ['水','榭','随侍']) else 759 if '卷' in o.name or '殿' in o.name else 247 if '伞' in o.name else 4
  if '果摊' in o.name:timings=[(1,-.264),(23,-.392),(27,.751),(45,.773),(49,.429),(65,.648),(70,-.556),(93,-.611),(96,-.294),(128,-.247)]
  else:timings=[(initial+i*19+U(-6,8),U(-.731,.881)) for i in range(12)]
  last=0.
  for f,u in timings:
   k.value=last;k.keyframe_insert(data_path='value',frame=f-2.764)
   k.value=u;k.keyframe_insert(data_path='value',frame=f);last=u
 # Let pale exterior light register as a soft moving catchlight, from the direction of the street.
 for name,p,target,size,power in [('沿河 · 街光入眼',(39.36,-246.52,1.92),(39.8,-248.67,1.625),.39,2.21),('沿河 · 街光入眼南',(46.886,-247.349,2.617),(46.191,-249.21,1.438),.26,2.83),('榭下 · 波光',(150.91,270.498,1.729),(152.708,271.849,1.419),.316,1.32)]:
  light(name,p,target,power,size,(.912,.946,1))
eyes_and_lips()
