"""Storm water, wind shelter, abrasion and mineral deposits, in world metres.
A broken water film uses a different normal from the rock below it. Thin runoff
is not glass geometry and does not raise the walking surface under an actor."""
def wet_weather():
 import collections
 mm=D.materials;summary=collections.defaultdict(list)
 # Existing rain drop normal sequence is shared by low relief water patches on stone.
 rain=D.images['R0001.png']
 pavers=('殿庭 · 青石','丹陛石 · 新补','桥道 · 磨蚀','缝中潮土','巷石 · 手凿','行道 · 黄泥','榭地 · 水磨青砂岩手凿面','旧条石 · ','苑囿 · 青砖铺面','苑囿 · 水痕','苑囿 · 红砂岩','阶石','青白石 · 凿','雨庭','坊肆 · 熟土','青砖铺面','石板','巷石','旧道')
 for m in list(mm):
  if m.users<1 or not m.node_tree or m.get('after-rain'):continue
  n=m.name;typ=m.get('streaked','')
  if n.startswith(pavers):typ='slabs'
  if n.startswith(('榭顶 · ','瓦垄 · 筒','檐口 · ','屋身 · 瓦','坊肆 · 板瓦')):typ='tile'
  if n.startswith(('外廊积尘 · ','坊肆 · 风板')) and not typ:typ='beam'
  if n.startswith(('苑囿 · 石栏','花砌 · ','旧柱础')):typ='stone'
  if typ not in ('tile','post','slabs','stone','wall','boards','beam'):continue
  t=Shader('',tree=m.node_tree)
  t.bs=next((n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not t.bs:continue
  def old(field):
   a=t.bs.inputs[field]
   if a.is_linked:return a.links[0].from_socket
   if field in ('Normal','Coat Normal'):return None
   c=a.default_value;return c[:] if hasattr(c,'__len__') else c
  base=old('Base Color');rough=old('Roughness');normal=old('Normal')
  p=t.pos();x,y,z=t.split(p);geo=t.add('NewGeometry');isle=geo.outputs['Random Per Island']
  nx,ny,nz=t.split(geo.outputs['True Normal'])
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  mx=lambda a,b:t.op('MAXIMUM',a,b)
  mn=lambda a,b:t.op('MINIMUM',a,b)
  ab=lambda a:t.op('ABSOLUTE',a)
  inv=lambda a:sub(1.,a)
  blend=lambda a,b,f:t.mix(f,a,b)
  times=lambda a,b:t.mix(1.,a,b,'MULTIPLY')
  ramp=lambda a,b,c,d=0.,e=1.:t.remap(a,b,c,d,e,True)
  top=ramp(nz,.194,.832)
  wall=inv(ramp(ab(nz),.2,.835))
  micro=t.noise(p,82.41,3.14,.642,.433)
  chips=t.noise(p,14.2,3.6,.682,.26)
  haze=t.noise(p,.538,3.21,.666,.393)
  # Half-widths of the covered regions beneath gates, eave and pavilion.
  def outdoor():
   if n.startswith(('巷石','行道','坊肆')):return ramp(y,-249.352,-247.562,.148,1.)
   if n.startswith(('苑','榭地')):
    a=mx(sub(ab(sub(x,155.)),6.84),sub(ab(sub(y,275.)),5.19))
    return ramp(add(a,mul(sub(haze,.52),1.746)),-1.352,.529,.22,1.)
   if n.startswith('桥道'):return 1.
   if n.startswith('旧条石') and '门下' in n:return ramp(ab(add(y,175)),8.12,11.93,.172,1.)
   if n.startswith('旧条石') and '前廊' in n:return ramp(ab(y),12.8,17.99,.09,.864)
   if n.startswith(('殿庭','丹陛','缝中')):
    gate=mn(mx(sub(ab(add(y,91)),7.25),sub(ab(x),22.9)),mx(sub(ab(add(y,175)),9.72),sub(ab(x),26.35)))
    return ramp(add(gate,mul(sub(haze,.55),1.822)),-.947,1.796,.109,1.)
   hall=mx(sub(ab(x),33.),sub(ab(y),16.085))
   a=mx(sub(ab(sub(x,155.)),6.84),sub(ab(sub(y,275.)),5.18))
   return ramp(mn(hall,a),-1.9,1.14,.074,.944)
  if typ=='slabs':
   openair=outdoor()
   # Darken coarse porous stone before adding a low-index, moving top layer.
   # The body follows micro-pitting and chisel cuts. Standing water spans the joints.
   wet=t.noise(t.vec('MULTIPLY',p,(.856,1.332,.417)),.454,4.33,.57,.696)
   grit=t.noise(t.vec('MULTIPLY',p,(.756,2.617,.664)),4.062,4.1,.693,.566)
   track=add(add(mul(wet,.704),mul(grit,.209)),add(mul(isle,.039),mul(micro,.048)))
   depth=mul(openair,ramp(track,.392,.603,.039,1.))
   exposure=mul(openair,add(.394,mul(.606,top)))
   dark=mul(exposure,add(.541,mul(depth,.365)))
   tone=base
   if n.startswith('榭地'):tone=blend(base,'625f57',.262)
   tone=times(tone,sub(1.,mul(dark,.686)))
   stone=t.mix(mul(ramp(chips,.557,.766),mul(exposure,.239)),tone,'322e22')
   t.set('Base Color',stone)
   t.set('Specular IOR Level',.315)
   t.set('Roughness',blend(rough,ramp(micro,.223,.741,.313,.548),dark))
   pocket=mul(top,ramp(depth,.352,.75))
   coat=mn(1.,add(mul(exposure,.326),mul(.946,pocket)))
   t.set('Coat IOR',1.333)
   t.set('Coat Weight',coat)
   t.set('Coat Roughness',add(.061,add(mul(.275,inv(pocket)),mul(.057,micro))))
   ripple=t.add('TexImage');ripple.image=rain;ripple.interpolation='Linear'
   u=ripple.image_user;u.frame_start=1;u.frame_duration=480;u.use_cyclic=True;u.use_auto_refresh=True
   t.connect(ripple.inputs[0],t.vec('MULTIPLY',p,(1/10.5,1/10.5,1.)))
   rnm=t.add('NormalMap');rnm.space='WORLD';t.connect(rnm.inputs[1],ripple.outputs[0]);t.connect(rnm.inputs[0],mul(pocket,.313))
   wave=t.add('Bump');wave.inputs['Strength'].default_value=.303;wave.inputs['Distance'].default_value=.00183
   t.connect(wave.inputs['Height'],grit);t.connect(wave.inputs['Normal'],rnm.outputs[0])
   rock=normal if normal else geo.outputs['Normal']
   # Integer masks never jump in time. Exposed puddles reflect sky and dark beams.
   t.set('Coat Normal',t.vec('NORMALIZE',blend(rock,wave.outputs[0],mul(.914,pocket))))
  elif typ=='tile':
   # Fired clay and glaze keep different roughness on their weather side.
   soot=t.noise(t.vec('MULTIPLY',p,(1,1,2.561)),2.834,3.62,.713,.276)
   patch=ramp(add(mul(haze,.631),mul(soot,.369)),.483,.628)
   wash=mul(top,add(.465,mul(.522,patch)))
   d=times(base,sub(.951,mul(.514,wash)))
   scar=mul(ramp(add(mul(chips,.46),mul(soot,.54)),.571,.745),mul(patch,.674))
   t.set('Base Color',blend(d,blend('32291f','797645',micro),scar))
   t.set('Coat Weight',mul(wash,.652))
   t.set('Coat IOR',1.34);t.set('Coat Roughness',ramp(soot,.319,.687,.107,.273))
   t.set('Roughness',blend(rough,.313,mul(.81,wash)))
  else:
   # Weathering follows the fibres and height of a member. Streaks are
   # narrow across the grain, long in gravity, interrupted by many dry patches.
   beam=typ in ('beam','boards')
   p0=t.vec('MULTIPLY',p,(1.89,1.95,.172) if not beam else (.67,1.743,1.59))
   run=t.noise(p0,5.136,3.87,.693,.239)
   vein=t.noise(t.vec('MULTIPLY',p,(2.73,2.98,.234)),12.57,3.45,.64,.337)
   mask=add(mul(.492,haze),add(mul(.241,run),mul(.267,chips)))
   mid=mul(ramp(ab(x),32.3,36.41,1.,0.),ramp(ab(y),15.46,20.769,1.,0.))
   foot=ab(sub(z,add(.273,mul(3.62,mid))))
   spray=mul(wall,ramp(add(foot,mul(sub(chips,.5),.52)),.131,.813,1.,0.))
   oldWood=1.0
   if typ=='post':
    if n.endswith(('新髹','朱砂')):oldWood=.46
    elif n.endswith(('退色','老木','露底')):oldWood=1.193
   if typ in ('beam','post','boards'):
    broken=add(mask,add(mul(.114,spray),mul(isle,.042)))
    scuff=mul(mn(.93,oldWood),ramp(broken,.584 if typ!='post' else .558,.638))
    lumber=blend('2b1b13','947150',ramp(add(mul(.718,vein),mul(.282,chips)),.344,.682))
    grain=blend(base,lumber,scuff)
    line=mul(ramp(add(mul(run,.738),mul(vein,.262)),.491,.709),mul(wall,.432))
    aged=blend(grain,'2f2119',line)
    aged=blend(aged,'6f5740',mul(.418,mul(top,ramp(chips,.341,.65))))
    interior=mul(ramp(mn(sub(26.,ab(x)),sub(9.99,ab(y))),.173,1.79),mid)
    aged=blend(aged,'201c15',mul(spray,.68))
    t.set('Base Color',blend(aged,base,mul(.934,interior)))
    t.set('Roughness',blend(rough,.786,mul(scuff,.736)))
    t.bump(inv(add(mul(scuff,.706),mul(vein,.294))),.471,.00345,normal)
   else:
    strip=mul(wall,ramp(add(mul(run,.741),mul(chips,.259)),.524,.697))
    dirt=mn(.748,add(mul(spray,.548),mul(strip,.403)))
    d=blend(times(base,sub(1.,mul(top,.317))),blend('35312a','57583b',chips),dirt)
    pit=mul(ramp(mask,.543,.647),ramp(micro,.351,.614))
    t.set('Base Color',blend(d,'90765c',mul(.414,pit)))
    t.set('Roughness',blend(rough,.319,mul(top,.728)))
    t.set('Coat Weight',mul(.461,top));t.set('Coat IOR',1.342);t.set('Coat Roughness',.182)
    t.bump(inv(add(mul(strip,.269),mul(pit,.546))),.358,.0065,normal)
  m['after-rain']=typ;summary[typ].append(n)
 if 'skip' not in args:(root/'records/rainfront.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),encoding='utf8')
 note('RAIN-FRONT',[(g,len(m)) for g,m in summary.items()])
wet_weather()
