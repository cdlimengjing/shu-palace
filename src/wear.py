"""Material response of different built surfaces after the shower.
Long-wave colour, short-wave grain and capillary stains use physical object scale."""
def tabletop():
 for name in ('CY | Suanzhi','CY | Lacquer edge','CY | Dark hardwood'):
  m=D.materials.get(name)
  if m is None:continue
  t,old=alter(m)
  uv=t.tex('UV');p=t.pos();x,y,z=t.split(p)
  a=t.noise(t.vec('MULTIPLY',p,(1.28,12.4,8.22)),6.8,5,.643,.59)
  grain0=t.noise(t.vec('MULTIPLY',p,(1.41,17.4,7.12)),21.6,3,.581,.247)
  grain=t.op('MULTIPLY',t.remap(grain0,.21,.74,.711,1.19),t.remap(a,.211,.77,.431,1.437))
  where=t.vec('ADD',uv,t.combine(.091,t.op('MULTIPLY',.022,t.noise(p,2.34,3,.52,.168))))
  q=t.vec('MULTIPLY',where,(.612,1.074,1))
  colour=t.img('rosewood_veneer_02',q)
  base=t.mix(.195,'4d2f20' if 'Dark' not in name else '35231a',colour)
  pigment=t.mix(1,base,grain,'MULTIPLY')
  waterline=t.vec('DISTANCE',t.combine(x,y),t.combine(2.061,-6.089))
  dust=t.noise(t.vec('MULTIPLY',p,(1.37,.811,1.27)),32,5,.672,.062)
  ring=t.op('ABSOLUTE',t.op('SUBTRACT',waterline,.0718))
  stain=t.op('MULTIPLY',t.remap(ring,.0006,.0031,.247,.0,True),t.remap(dust,.321,.718))
  t.set('Base Color',t.mix(stain,pigment,'b19373'))
  t.set('Roughness',t.remap(a,.179,.709,.39,.676))
  t.set('Coat Weight',.061);t.set('Specular IOR Level',.286)
  t.bump(t.img('rosewood_veneer_02',q,'disp'),.214,.0012,t.bump(grain0,.29,.000641))
def glaze_age():
 for m in list(D.materials):
  if not m.name.startswith(('莲瓣瓦','积釉','边垄','瓦垄','勾头','暗碧','孔雀绿琉璃','脊瓦','彩作','望板','青枋','鎏金','铜泛金','旋彩','朱漆')):continue
  t,old=alter(m);c=old('Base Color');p=t.pos();x,y,z=t.split(p)
  handmade=m.name.startswith(('莲瓣瓦','积釉','边垄','勾头','瓦垄','孔雀绿琉璃','暗碧'))
  direct=t.add('NewGeometry')
  nz=t.split(direct.outputs['True Normal'])[2]
  vertical=t.vec('MULTIPLY',p,(9.71,9.71,1.77))
  blotch=t.noise(p,4.67,5,.642,.62)
  settle=t.noise(vertical,1.297,5,.71,.172)
  grit=t.noise(p,74.223,3.21,.637,.17)
  oxidation=t.op('MULTIPLY',t.remap(blotch,.45,.696,.071,.771,True),t.remap(settle,.229,.682,.173,.782))
  coarse=t.op('ADD',t.op('MULTIPLY',settle,.451),t.op('MULTIPLY_ADD',grit,.32,t.op('MULTIPLY',blotch,.229)))
  worn=t.remap(coarse,.623 if handmade else .602,.673,.0,.942,True)
  dark=t.mix(oxidation,c,'393425' if handmade else '412c1a')
  oldclay=t.mix(t.remap(grit,.32,.749,.072,.759),'67492f' if handmade else '53371f','ac835a')
  if m.name.startswith(('彩作','望板','青枋','旋彩')):
   # Chipping in the gesso follows short lengthwise fibres in the substrate.
   grain=t.noise(t.vec('MULTIPLY',p,(.71,4.9,17.34)),8.135,4,.662,.394)
   gouge=t.remap(t.op('ADD',t.op('MULTIPLY',grain,.562),t.op('MULTIPLY',settle,.438)),.577,.665,.0,.931,True)
   worn=t.op('MAXIMUM',worn,gouge)
   dark=t.mix(1,dark,t.remap(grain,.23,.819,.626,1.153),'MULTIPLY')
  if m.name.startswith(('莲瓣瓦','积釉')):
   fired=t.noise(t.vec('MULTIPLY',p,(1.41,1.19,.5)),28.33,4,.636,.234)
   worn=t.op('MAXIMUM',worn,t.remap(fired,.628,.736,.0,.82,True))
   dark=t.mix(1,dark,t.remap(fired,.163,.714,.377,1.21),'MULTIPLY')
  pat=t.mix(worn,dark,oldclay)
  exposure=t.remap(nz,.01,.978,.115,.884)
  dust=t.op('MULTIPLY',exposure,t.remap(coarse,.42,.654,.0,.485))
  pat=t.mix(dust,pat,'69604a')
  pin=t.noise(p,182,3,.627)
  t.set('Base Color',t.mix(1,pat,t.remap(pin,.16,.76,.573,1.16),'MULTIPLY'))
  t.set('Specular IOR Level',.293 if handmade else .243)
  t.set('Roughness',t.op('MAXIMUM',old('Roughness'),t.remap(coarse,.32,.704,.275 if handmade else .413,.726)))
  t.set('Coat Weight',t.remap(worn,.17,.781,.173 if handmade else .051,.0))
  normal=t.bs.inputs['Normal'].links
  oa=normal[0].from_socket if normal else None
  edge=t.bump(t.op('SUBTRACT',1,worn),.392,.00267 if handmade else .0036,oa)
  t.bump(grit,.19,.0014,edge)
 # Fine retained muck at the junction of dry wood and the ceramic cover.
 for m in list(D.materials):
  if m.name not in ['朴树皮','老树皮','青篾','篾条','棕绳','粗皮','箨','蒸饼']:continue
  t,old=alter(m);p=t.tex()
  a=t.noise(p,21,4,.68,.48);g=t.noise(p,473,3,.667,.149)
  t.set('Specular IOR Level',.213);t.set('Roughness',t.remap(a,.17,.79,.432,.798))
  t.set('Base Color',t.mix(1,old('Base Color'),t.op('MULTIPLY',t.remap(a,.18,.79,.536,1.227),t.remap(g,.139,.82,.586,1.215)),'MULTIPLY'))
  t.bump(g,.31,.00173)
tabletop();glaze_age()
