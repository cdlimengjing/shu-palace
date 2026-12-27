"""Close-focus changes to the near-shore plants, silt, reflected light
and birds. Leave flock, shoal, water solver and the audio clock unaltered."""
def close_to_water():
 rng=random.Random(1612245)
 def layer(m):
  nt=m.node_tree;t=Shader('',tree=nt);t.bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
  def old(name):
   p=t.bs.inputs[name]
   if p.is_linked:return p.links[0].from_socket
   if name=='Normal':return None
   return p.default_value[:] if hasattr(p.default_value,'__len__') else p.default_value
  return t,old
 def sedges():
  lotus=D.objects['苑 · 风翻荷叶.012'];me=lotus.data
  # The fourth petiole crossed two swimming fish on twelve samples.
  # Move its attachment and its roots with the blade. Keep the whole
  # rosette in every wind shape. No fish or solved wake needs retiming.
  ids=sorted({i for p in me.polygons if me.materials[p.material_index].name.startswith('藕梗') for i in p.vertices})
  starts=np.array(ids).reshape(-1,24)[:,0].tolist()+[len(me.vertices)]
  assert len(starts)==6
  offsets=[(.027,.027,.0),(.054,.028,.012),(.007,-.009,0.),(-.031,-.052,.018),(.0,.0,.004)]
  delta=np.zeros((len(me.vertices),3),'f')
  for i,q in enumerate(offsets):
   delta[starts[i]:starts[i+1]]=q
  for d in [me.vertices]+[k.data for k in me.shape_keys.key_blocks]:
   a=np.empty(3*len(d),'f');d.foreach_get('co',a);a+=delta.ravel()
   d.foreach_set('co',a)
  me.update()
  # Rooted leaves can retain a small quantity of recent rainfall at their
  # depressed centres. Existing simulated droplets move with the leaf skin.
  for m in list(D.materials):
   if not m.name.startswith(('荷面 · ','荷脉 · ','莲衣 · ')):continue
   t,old=layer(m)
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   p=t.tex()
   fine=t.noise(p,313.,4.46,.67,.392)
   film=t.noise(p,54.46,4.24,.637,.417)
   stain=t.noise(p,7.77,3.8,.65,.395)
   dot=add(mul(stain,.336),add(mul(film,.423),mul(fine,.241)))
   spot=t.remap(dot,.603,.705,0.,.857,True)
   if m.name.startswith('莲衣'):
    tint=t.mix(t.remap(film,.438,.683,.012,.175),old('Base Color'),'cd8762')
    t.set('Base Color',t.mix(1.,tint,t.remap(fine,.292,.734,.892,1.119),'MULTIPLY'))
    t.set('Coat Weight',t.remap(film,.241,.75,.026,.172))
    t.set('Coat Roughness',t.remap(stain,.28,.74,.123,.375))
   else:
    base=t.mix(spot,old('Base Color'),'625133')
    stain0=t.mix(t.remap(stain,.221,.601,.0,.331),base,'646937')
    t.set('Base Color',t.mix(1.,stain0,t.remap(dot,.328,.714,.697,1.188),'MULTIPLY'))
    wash=t.remap(film,.411,.683,.03,.551,True)
    t.set('Coat Weight',wash);t.set('Coat Roughness',t.remap(fine,.293,.693,.091,.249))
    t.bump(add(mul(fine,.384),mul(spot,-.653)),.332,.000632,old('Normal'))
  # Round gravel, crushed flakes and silt are separate depths. The green film
  # depends on relief and exposure. Old smooth mounds catch very little light.
  bed=D.objects['苑 · 沉砂卵石与藻']
  for m in bed.data.materials:
   if not m.name.startswith('水下碎石'):continue
   t,old=layer(m);x=t.pos()
   n=t.split(t.add('NewGeometry').outputs['True Normal'])[2]
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   coarse=t.noise(x,9.17,4.35,.657,.67)
   wash=t.noise(x,38.2,5.08,.729,.398)
   grain=t.noise(x,241.5,4.96,.736,.357)
   patch=add(mul(.404,coarse),add(mul(.428,wash),mul(.168,grain)))
   moss=t.remap(add(patch,mul(n,.083)),.493,.71,.011,.881,True)
   coat=t.mix(moss,old('Base Color'),t.mix(t.remap(wash,.26,.778),'36391f','707041'))
   mid=t.mix(t.remap(patch,.255,.409,.516,0.),coat,'382d21')
   t.set('Base Color',t.mix(1.,mid,t.remap(grain,.251,.769,.414,1.589),'MULTIPLY'))
   t.bump(add(mul(grain,.42),mul(patch,.641)),.454,.00311,old('Normal'))
  dust=Mesh()
  palette=[D.materials['水下碎石 · '+str(i)] for i in range(7)]
  for i in range(965):
   a=rng.random()*tau;r=sqrt(rng.random())*1.694
   x,y=163.86+r*cos(a),255.982+.75*r*sin(a)
   z=-.852+.013*sin(9.1*x+1.4*y)+.0053*sin(24.379*y)
   r=.0021+.015*pow(rng.random(),2.3)
   dust.ball((x,y,z),(r,.737*r,.419*r),rng.choice(palette),7,4,Euler((.39*cos(a),.21*sin(a),rng.random()*tau)).to_matrix())
  dust.finish('池底 · 浅滩积砂',col=bed.users_collection[0])
  for m in list(D.materials):
   if not m.name.startswith(('池鱼 · 青鲫','池鱼 · 铁青','池鱼 · 竹金','池鱼 · 丹鳞','池鱼 · 银灰')):continue
   t,old=layer(m);p=t.tex()
   x,y,z=t.split(p)
   # Flank scales catch the sky briefly as the spine turns. Avoid self emission.
   vor=t.add('TexVoronoi');vor.voronoi_dimensions='3D';vor.feature='DISTANCE_TO_EDGE'
   t.connect(vor.inputs['Vector'],t.vec('MULTIPLY',p,(.869,1.04,1.35)));vor.inputs['Scale'].default_value=31.5
   vor.inputs['Randomness'].default_value=.467
   d=vor.outputs['Distance']
   edge=t.remap(d,.021,.083,.814,.0,True)
   c=t.mix(t.op('MULTIPLY',edge,.192),old('Base Color'),'432913')
   t.set('Base Color',t.mix(1.,c,t.remap(z,-.081,.11,1.21,.915),'MULTIPLY'))
   t.set('Coat Weight',t.remap(d,.017,.24,.125,.318))
   t.set('Coat Roughness',t.remap(d,.01,.231,.322,.209))
   t.bump(d,.24,.00037,old('Normal'))
  note('ROSETTES',len(offsets),'BED',len(dust.f))
 sedges()
close_to_water()
