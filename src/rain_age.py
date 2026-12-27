"""Gravity, capillary staining and loss of finish on materials actually exposed to weather.
The three linear channels of the C++ calculation are water, sediment and exposed substrate.
The tile is cylindrical in X and extends in world Z, even on a tilted architectural member.
"""
def rain_age():
 import hashlib
 src=root/'assets/sluice.tga'
 im=D.images.load(str(src),check_existing=True);im.colorspace_settings.name='Non-Color'
 if not im.packed_file:im.pack()
 assert im.packed_file
 sets={}
 for mm in list(D.materials):
  nm=mm.name
  kind=''
  if '营柱 · ' in nm:kind='post'
  elif nm.startswith(('题额 · 黛青','题额 · 剔红','题额 · 土朱','枋画 · ','褪赭 · 格扇','彩作 · ','旋彩','青枋','望板 · ','朱漆')):kind='beam'
  elif nm in ('灰墙','宫墙','砖砌'):kind='wall'
  elif nm in ('杉木横板','雨痕老木','老漆木','楠木','坊肆 · 风板','漆木 · 烟褐'):kind='boards'
  elif nm in ('阶石','石栏','岸石 · 苔衣','青白石 · 凿') or nm.startswith(('旧条石 · ','花基 · 砂石 ','行石 · ')):kind='stone'
  elif nm.startswith(('瓦垄 · ','勾头 · 窑青','脊瓦 · 翠褐','边垄 · 松花','筒瓦','孔雀绿琉璃','暗碧')):kind='tile'
  elif nm.startswith(('髹额 · ','题额 · 泥金','题额 · 转刀','题额 · 留金')):kind='leaf'
  if not kind or mm.get('streaked') or not mm.node_tree:continue
  pbs=next((n for n in mm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if pbs is None:continue
  t=Shader('',tree=mm.node_tree);t.bs=pbs
  def old(k):
   v=pbs.inputs[k]
   if v.is_linked:return v.links[0].from_socket
   if k=='Normal':return None
   q=v.default_value
   return q[:] if hasattr(q,'__len__') else q
  c=old('Base Color');r=old('Roughness');nr=old('Normal')
  p=t.pos();x,y,z=t.split(p)
  geo=t.add('NewGeometry');nx,ny,nz=t.split(geo.outputs['True Normal'])
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  max2=lambda a,b:t.op('MAXIMUM',a,b)
  min2=lambda a,b:t.op('MINIMUM',a,b)
  inv=lambda a:sub(1.,a)
  ab=lambda x:t.op('ABSOLUTE',x)
  phase=(sum(map(ord,nm))%355)/355
  span,h={'beam':(4.94,3.18),'post':(3.17,4.52),'stone':(4.14,3.87),'wall':(6.82,5.64),'boards':(3.21,4.31),'tile':(6.21,3.272),'leaf':(1.879,2.21)}[kind]
  # Gravity is projected onto the surface. A second slanted coordinate prevents
  # discontinuities at corners, while a shallow surface picks up horizontal wash.
  upward=t.remap(nz,.19,.87,0.,1.,True);vertical=t.remap(ab(nz),.209,.893,1.,.0,True)
  side=add(x,mul(y,.782))
  q=t.noise(p,.867,3.913,.694,.237);fine=t.noise(p,19.24,3.84,.652,.343)
  a=add(phase,mul(add(side,mul(q,.163)),1./span))
  hmap=add(z,mul(sub(y,mul(x,.371)),mul(upward,.491)))
  b0=add(mul(add(hmap,mul(fine,.012)),1./h),phase*.593)
  tex=t.add('TexImage');tex.image=im;tex.interpolation='Linear'
  t.connect(tex.inputs[0],t.combine(a,b0))
  water,silt,bare=t.split(tex.outputs[0])
  # Splash is concentrated near earth and at column shoes above the hall's stone dais.
  foot=ab(sub(z,.31))
  if kind in ('post','stone'):
   central=mul(t.remap(ab(y),17.,23.,1.,0.,True),t.remap(ab(x),34.,39.,1.,0.,True))
   foot=min2(foot,add(ab(sub(z,3.89)),mul(inv(central),6.)))
  soak=mul(t.remap(add(foot,mul(q,.335)),.41,1.37,.96,0.,True),vertical)
  age=t.remap(q,.218,.738,.413,1.,True)
  if kind=='post':
   if any(k in nm for k in ['新髹','朱砂']):age=mul(age,.692)
   elif any(k in nm for k in ['老木','深褐','露底']):age=min2(mul(age,1.255),1.)
  streak=mul(water,mul(age,vertical))
  # Top surfaces of beams receive dust, the soffits are sheltered.
  powder=mul(upward,mul(age,t.remap(fine,.163,.875,.034,.369)))
  grit=mul(silt,add(mul(age,.749),mul(soak,.336)))
  dry=mul(bare,t.remap(fine,.335,.774,.164,.932,True))
  if kind in ('beam','post','leaf','boards'):
   rel=kind=='leaf';ispost=kind=='post'
   exposed=mul(dry,min2(add(mul(age,.864),mul(soak,.847)),1.))
   relief=t.remap(exposed,.347 if ispost else .414,.642,.0,.796 if ispost else .641,True)
   if rel:relief=mul(relief,.552)
   worn=t.mix(t.remap(fine,.185,.775,.0,1.),'36231b' if not rel else '452113','a37a56' if not rel else 'a6692e')
   d=t.mix(relief,c,worn)
   d=t.mix(mul(streak,.387 if ispost else .251),d,'352219')
   d=t.mix(mul(grit,.226 if ispost else .181),d,'966c4c')
   d=t.mix(mul(soak,.362),d,'302920')
   d=t.mix(mul(powder,.517),d,'8d7860')
   if not rel:
    t.set('Specular IOR Level',.136 if ispost else .171)
    if kind=='post':t.set('Coat Weight',.0)
    t.set('Roughness',min2(.911,add(max2(r,.566 if ispost else .507),mul(relief,.262))))
   else:t.set('Roughness',min2(.79,add(r,mul(relief,.224))))
   t.bump(inv(add(mul(relief,.85),mul(streak,.284))),.477 if ispost else .37,.0048 if ispost else .0022,nr)
  else:
   stain=mul(age,mul(water,add(mul(vertical,.676),mul(upward,.272))))
   damp=mul(soak,add(mul(bare,.44),mul(grit,.455)))
   d=t.mix(mul(stain,.729 if kind=='wall' else .462),c,'443027' if kind=='wall' else '32332b')
   d=t.mix(mul(grit,.266 if kind=='wall' else .211),d,'a39076' if kind!='tile' else '796547')
   d=t.mix(mul(dry,.161 if kind=='wall' else .174),d,'a18f7a' if kind!='tile' else '725b43')
   d=t.mix(mul(damp,.876),d,'465032')
   t.bump(inv(add(mul(grit,.542),mul(dry,.715))),.481,.0041 if kind!='tile' else .0026,nr)
   if kind=='stone':
    t.set('Roughness',max2(r,t.remap(grit,.125,.683,.561,.858)))
    t.set('Specular IOR Level',.182)
  t.set('Base Color',d)
  mm['streaked']=kind
  sets.setdefault(kind,[]).append(nm)
 assert set(sets)==set(['post','leaf','wall','tile','beam','stone','boards'])
 (root/'records/sluice.json').write_text(json.dumps(dict(texture=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),counts={k:len(v) for k,v in sets.items()},materials=sets),ensure_ascii=False,indent=1),encoding='utf8')
 note('SURFACE RUNOFF',[(k,len(v)) for k,v in sets.items()])
rain_age()
