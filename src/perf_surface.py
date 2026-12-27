"""Close light and contact refinements on already rigged characters."""
def surface():
 from mathutils.bvhtree import BVHTree
 def read(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2*t)
 def bind(m):
  t=Shader('',tree=m.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  sl=t.bs.inputs['Base Color']
  return t,sl.links[0].from_socket if sl.links else sl.default_value[:]
 pref='西次间 · ' if key=='library' else ''
 def grip():
  src=np.load(root/'work/performance/grip.npz')
  board=D.objects[pref+'所捧 · 书函与手卷']
  hands=[D.objects[pref+'卷底 · 承托 '+s] for s in ('左','右')]
  for palm,side in zip(hands,['left','right']):
   if palm.data.users>1:palm.data=palm.data.copy()
   me=palm.data
   assert len(me.vertices)==len(src[side])
   send(me.vertices,src[side]);me.update()
   m=me.materials[0].copy();me.materials[0]=m
   t,colr=bind(m);pt=t.tex()
   fine=t.noise(pt,784,3.8,.635,.37);blot=t.noise(pt,105.,4.7,.67,.24)
   t.set('Base Color',t.mix(t.remap(blot,.22,.71,.12,.43),colr,'a76b4e'))
   t.bump(fine,.31,.000294);t.set('Roughness',.53)
   t.set('Subsurface Weight',.21);t.set('Subsurface Scale',.00191)
  S.frame_set(810)
  g=C.evaluated_depsgraph_get()
  def check(o):
   ob=o.evaluated_get(g);me=ob.to_mesh()
   p=[v.co[:] for v in me.vertices]
   tree=BVHTree.FromPolygons(p,[f.vertices[:] for f in me.polygons])
   ob.to_mesh_clear()
   return tree,np.array(p)
  cases=[check(o)[0] for o in [board]+[o for o in board.children if o not in hands]]
  for palm in hands:
   tree,p=check(palm)
   hit=[len(tree.overlap(case)) for case in cases]
   gaps=-(p[(np.abs(p[:,0])<.135)&(np.abs(p[:,1])<.101),2]+.0655)
   note('GRIP',palm.name,hit,'min mm',round(float(gaps.min()*1000),4),'supported',int(np.sum(gaps<.00115)))
   if 'strict' in args:assert not any(hit) and 0<gaps.min()<.0012 and (gaps<.0012).sum()>15
 def face(name,age=0):
  ob=D.objects.get(pref+'面 · '+name)
  if not ob or ob.name not in S.objects or not ob.data.shape_keys:return
  me=ob.data
  keys=me.shape_keys.key_blocks
  p=read(keys[0].data);x,y,z=p.T;ax=np.abs(x)
  mark=np.zeros(len(p),'i')
  for f in me.polygons:
   m=me.materials[f.material_index].name
   for i,word in enumerate(['面色','唇色','眼白','虹膜','乌纱','布匹','发根','鬓发'],1):
    if word in m:mark[list(f.vertices)]=i;break
  shift=np.zeros_like(p)
  face=(mark==1)|(mark==2)
  def patch(u,v,sx,sz):
   return smooth((-.03-y)/.036)*np.exp(-((ax-u)/sx)**2-((z-v)/sz)**2)*face
  if name=='果摊主人':
   # Relax the resting convergence a fraction of a millimetre.
   shift[:,0]+=(mark==4)*(.00061*np.sign(x)+.00031)
   shift[:,2]-=(mark==4)*.00023
  if name=='捧卷过廊':
   # Clear hair from the cap's six stitched gores. Lower lip of headband follows the forehead.
   cap=(mark==5)|(mark==6)
   u=cap*smooth((-.027-y)/.04)*smooth((.162-z)/.1)
   shift[:,1]-=.0107*u
   shift[:,0]+=.0027*u*np.sign(x)
   shift[:,2]+=.0013*u*np.sin(x*63.)
   hair=(mark==7)|(mark==8)
   shift[:,1]+=.0048*hair*smooth((z-.024)/.03)*smooth((-.05-y)/.025)
   # Cover exposed strands, preserving those at temples, eyebrows and sideburns.
   for child in ob.children:
    if child.type!='MESH' or not child.name.startswith((pref+'梳发',pref+'近景 · 发际')):continue
    h=read(child.data.vertices)
    h[:,1]+=.0064*smooth((h[:,2]-.026)/.021)*smooth((-.046-h[:,1])/.032)
    send(child.data.vertices,h);child.data.update()
  # Nose, philtrum, lower lid and mandibular volume. Keep corrections common to every blink.
  flare=patch(.013,-.047,.008,.008)
  socket=patch(.031,-.010,.021,.006)
  lids=patch(.030,-.006,.018,.004)
  furrow=patch(.026,-.074,.009,.014)
  cheek=patch(.049,-.038,.017,.024)
  temple=patch(.057,.014,.017,.019)
  shift[:,0]+=np.sign(x)*(.00131*flare+.00143*cheek+.00048*patch(.02,-.073,.007,.006))
  shift[:,1]+=(.00107+.00053*age)*socket-.00086*lids+.00112*furrow+.0014*temple-.00096*cheek
  shift[:,1]+=.00118*patch(.009,-.051,.004,.0028)+.00103*patch(.0,-.061,.003,.006)
  shift[:,2]+=.00094*patch(.011,-.048,.006,.003)+.00085*patch(.022,-.076,.007,.004)*(1+.43*np.sign(x))
  for d in [me.vertices]+[k.data for k in keys]:send(d,read(d)+shift)
  me.update()
  for i,m in enumerate(list(me.materials)):
   if '神色' not in m.name and not (name=='捧卷过廊' and m.name.startswith('布匹')):continue
   mod=m.copy();me.materials[i]=mod
   t,old=bind(mod);pt=t.tex();vx,vy,vz=t.split(pt);xx=t.op('ABSOLUTE',vx)
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   sub=lambda a,b:t.op('SUBTRACT',a,b)
   sq=lambda a:mul(a,a)
   front=t.remap(vy,-.048,-.083,0.,1.,True)
   def zone(u,v,sx,sz):
    return mul(front,t.remap(add(sq(mul(sub(xx,u),1/sx)),sq(mul(sub(vz,v),1/sz))),0.,1.,1.,0.,True))
   def tint(base,fac,hue):return t.mix(fac,base,hue)
   if '眼白' in m.name:
    t.set('Base Color',t.mix(.49,old,'ad9985'));t.set('Roughness',.224);t.set('Coat Weight',.66)
   elif '虹膜' in m.name:
    t.set('Coat Weight',.94);t.set('Coat Roughness',.086);t.set('Roughness',.159)
   elif '唇色' in m.name:
    flute=t.noise(t.vec('MULTIPLY',pt,(1,.72,.26)),779,3.2,.655,.46)
    color=t.mix(t.remap(vz,-.0815,-.073),'ac6954' if age else 'b86e59','764135')
    t.set('Base Color',t.mix(t.remap(flute,.21,.76,.35,.76),old,color))
    t.set('Subsurface Weight',.12);t.set('Roughness',.432);t.bump(flute,.28,.000208)
   elif '面色' in m.name:
    pores=t.noise(pt,921,3.2,.71,.29)
    grain=t.noise(pt,126.,4.1,.68,.67)
    fade=t.noise(pt,41.,3.8,.67,.24)
    nose=zone(.011,-.051,.0068,.004)
    lid=zone(.032,-.0085,.023,.007)
    hot=zone(.012,-.038,.013,.014)
    cheeks=zone(.043,-.032,.028,.022)
    air=zone(.037,-.055,.024,.021)
    jaw=zone(.02,-.1,.039,.018)
    line=add(.0183,mul(sub(-.048,vz),.394))
    fold=mul(zone(.026,-.064,.018,.026),t.remap(t.op('ABSOLUTE',sub(xx,line)),.00046,.0037,1.,0.,True))
    # Wisps of colour variation and lower-lid creases, never painted in screen coordinates.
    base=t.mix(.203 if not age else .26,old,t.mix(t.remap(fade,.29,.71),'704933' if age else '885a42','be8a69' if age else 'cf996e'))
    base=tint(base,mul(lid,.29+.155*age),'5f3b2d')
    base=tint(base,mul(nose,.867),'2b1915')
    base=tint(base,mul(hot,.164),'a85845')
    base=tint(base,mul(air,.153+.087*age),'785638')
    base=tint(base,mul(fold,.174+.236*age),'593324')
    base=tint(base,mul(jaw,.22+.18*age),'52423b')
    base=tint(base,mul(mul(cheeks,t.remap(grain,.608,.739)),.53),'66361f')
    base=t.mix(1.,base,t.remap(pores,.22,.766,.859,1.108),'MULTIPLY')
    t.set('Base Color',base);t.set('Subsurface Weight',.133);t.set('Subsurface Scale',.00187)
    t.set('Roughness',sub(t.remap(grain,.212,.72,.437,.625),mul(hot,.129)))
    t.set('Specular IOR Level',.375)
    t.bump(sub(pores,mul(fold,4.4)),.36,.00031)
   elif m.name.startswith('布匹'):
    t.set('Base Color',t.mix(.49,old,'383128'));t.set('Roughness',.782)
  note('SKIN',name,len(me.vertices))
 if key=='column':grip();face('捧卷过廊')
 if key=='fruit':face('果摊主人',1);face('问价')
 if key=='stove':face('蒸饼摊主')
 if key=='market':face('青衫伞客')
 if key=='courtyard':face('扫花径')
 if key=='terrace':face('榭下奉茶')
 if key=='main8':face('殿内候茶')
 if key=='library':
  if 'countenance' in args:
   model=D.objects['西次间 · 面 · 捧卷过廊']
   if not any('虹膜' in m.name for m in model.data.materials):
    # This duplicate was made before the portrait pass. Apply precisely the
    # corresponding corridor materials to the chamber's local copy.
    art=(root/'src/portraits.py').read_text('utf8')
    art=art.replace("  head=D.objects.get('面 · '+name)","  if name!='捧卷过廊':continue\n  head=D.objects.get('西次间 · 面 · '+name)")
    exec(compile(art,'portrait of book bearer','exec'),globals().copy())
  grip();face('捧卷过廊')
surface()
