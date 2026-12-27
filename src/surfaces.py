# Rebuild the first version's finish schedules with real-world UV coordinates.
def surface(name,tint,key,size=2,weight=.69,rough=(.34,.71),normal=.4,proj='FLAT'):
 t=Shader(name,tint);t.pbr(key,size,tint,weight,rough,normal,proj);return t.m
def grain(name,color,rough=.4,wear=.27,axis=(1,1,1)):
 t=Shader(name,color,rough);p=t.tex();v=t.vec('MULTIPLY',p,axis)
 a=t.noise(v,5,4,.66,.32);u=t.remap(a,.15,.82,.32,1.41)
 r=t.noise(p,1.8,5,.6);f=t.remap(r,.26,.81,.58,1.57)
 t.set('Base Color',t.mix(1,color,t.op('MULTIPLY',u,f),'MULTIPLY'));t.set('Roughness',t.remap(a,.23,.7,max(.1,rough-.14),rough+.13))
 t.bump(t.noise(v,37,3,.61),wear,.0017)
 return t.m
def glaze(name,color):
 t=Shader(name,color,.29)
 p=t.tex();a=t.noise(p,2.03,5,.56)
 v=t.add('NewGeometry').outputs['Random Per Island']
 g=t.op('MULTIPLY',t.remap(a,.16,.82,.47,1.44),t.remap(v,.05,.9,.76,1.27))
 t.set('Base Color',t.mix(1,color,g,'MULTIPLY'));t.set('Coat Weight',.35)
 t.set('Coat Roughness',.21);t.set('Roughness',t.remap(a,.25,.7,.18,.43))
 t.bump(t.noise(p,43,4),.26,.0012)
 return t.m
def plaster(name,tint):
 t=Shader(name,tint);d=t.pbr('red_plaster_weathered',4.6,tint,.68,(.5,.86),.61)
 p=t.pos();h=t.split(p)[2];x=t.noise(p,.68,4,.52)
 k=t.op('ADD',h,t.op('MULTIPLY',x,2.38))
 t.set('Base Color',t.mix(t.remap(k,1.32,2.68,.75,0,True),d,'463c2d'))
 return t.m
def grit(name,c,r=.5):
 t=Shader(name,c,r)
 v=t.tex();no=t.noise(v,1.3,4);u=t.noise(v,8.2,4)
 w=t.op('MULTIPLY',t.remap(no,.21,.81,.45,1.47),t.remap(u,.25,.72,.66,1.18))
 t.set('Base Color',t.mix(1,c,w,'MULTIPLY'));t.set('Roughness',t.remap(u,.21,.78,r-.15,r+.11))
 t.bump(t.noise(v,27,3),.53,.008);return t.m
def lacquer(name,c):
 t=Shader(name,c,.4);q=t.tex();p=t.vec('MULTIPLY',q,(6,6,.53))
 wood=t.noise(p,8.7,5,.72,.29);a=t.noise(q,2.1,5,.63)
 pigment=t.mix(t.remap(a,.23,.8,0,.64),c,'461510')
 d=t.mix(1,pigment,t.remap(wood,.25,.75,.72,1.16),'MULTIPLY')
 h=t.noise(q,6,6,.55)
 wear=t.remap(h,.636,.72,0,.68,True);t.set('Base Color',t.mix(wear,d,'9c6239'))
 t.set('Roughness',t.remap(a,.16,.79,.23,.54));t.set('Coat Weight',.145);t.set('Coat Roughness',.31);t.bump(wood,.22,.00165)
 return t.m
def pavers(name,h='636461',garden=False):
 t=Shader(name,h)
 d=t.pbr('granite_tile_02',1.68,h,.57,None,.48)
 p=t.pos();x,y,z=t.split(p)
 p1=t.vec('MULTIPLY',p,(1.1,.71,1));v=t.noise(p1,.71,4,.64)
 if not garden:
  k=t.op('MINIMUM',t.op('ABSOLUTE',t.op('ADD',y,91)),t.op('ABSOLUTE',t.op('ADD',y,175)))
  v=t.op('ADD',v,t.remap(k,7.1,10.3,.38,0,True))
 fac=t.remap(v,.37,.542,1,0,True)
 w=t.op('MULTIPLY',t.add('NewGeometry').outputs['Random Per Island'],.29)
 pigment=t.mix(1,d,t.op('ADD',w,.82),'MULTIPLY')
 t.set('Base Color',t.mix(t.op('MULTIPLY',fac,.57),pigment,'242826'))
 t.set('Roughness',t.remap(v,.34,.586,.122,.67,True))
 t.set('Coat Weight',t.op('MULTIPLY',fac,.66));t.set('Coat Roughness',.077)
 return t.m
# Old and new meshes share finishes.
red=lacquer('朱漆','913023')
wall=plaster('宫墙','a44b37')
gold=grain('鎏金','c2944e',.37,.08);gold.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.73
green=glaze('孔雀绿琉璃','26594d');teal=grain('旋彩','29594c',.5)
blue=grain('青枋','172f38',.56);tile=glaze('暗碧','193938')
wood=surface('楠木','603420','medieval_wood',2,.53,(.36,.64),.4)
ebony=surface('漆木 · 烟褐','37251c','medieval_wood',2,.68,(.36,.66),.53)
stone=surface('阶石','837e72','rock_pitted_mossy',2.28,(.049,.68),(.38,.68),.56)
white=surface('石栏','a49f90','rock_pitted_mossy',1.64,(.06,.63),(.26,.65),.6)
brick=pavers('雨庭','70706c');dark=material('底缝','252323',.93)
moss=surface('苔地','596031','grass_ground',3.9,.88,(.5,.86),.68)
soil=surface('大地','64533a','brown_mud_leaves_01',3.3,.82,(.39,.71),.47)
lime=surface('灰墙','b8aa91','clay_plaster',2.4,.53,(.63,.88),.48)
bark=surface('朴树皮','43362a','chinese_hackberry_bark',1.85,.9,(.45,.91),.54)
oldstone=surface('岸石 · 苔衣','6d7157','mossy_rock',1.63,.88,(.38,.73),.8)
slate=surface('砖砌','5a5950','stone_wall_04',3.25,.82,(.5,.73),.67)
brass=material('包铜','927142',.31,.77)
iron=material('铸铁','302d28',.56,.54)
boards=surface('杉木横板','7b593e','wooden_rough_planks',2.2,.71,(.41,.7),.55)
timber=surface('雨痕老木','594334','medieval_wood',2.1,.93,(.26,.66),.72)
road=surface('巷石','665f54','grey_stone_path',3,.92,(.12,.56),.9)
grays=[grit('筒瓦'+str(i),h) for i,h in enumerate(['373c3e','434447','535550','47494a','383a39'])]
for m in list(D.materials):
 nm=m.name
 if nm.startswith('苑囿 · '):
  cc=m.diffuse_color[:]
  if '石栏' in nm:surface(nm,'a59d8d','rock_pitted_mossy',1.33,(.075,.61),(.34,.71),.5)
  if '红砂岩' in nm:surface(nm,cc,'rock_pitted_mossy',2,.93,(.45,.7),.69)
  if '青砖' in nm:pavers(nm,cc,True)
  if '水痕' in nm:surface(nm,'484033','mossy_rock',1.37,.8,(.28,.64),.5)
  if '湖石' in nm:surface(nm,cc,'mossy_rock',1.77,.89,(.4,.86),.58)
  if '苔地' in nm:surface(nm,'5c5b35','grass_ground',2,.86,(.56,.84),.76)
 if nm.startswith('CY |'):
  if any(q in nm for q in ['Lacquer edge','Dark hardwood','Suanzhi']):
   surface(nm,m.diffuse_color[:],'fine_grained_wood',(.36,.53,1),(.005,.098),(.24,.47),.28)
  if any(q in nm for q in ['Runner','damask','brocade','silk']):
   surface(nm,m.diffuse_color[:],'rough_linen',.57,(.102,.66),(.51,.76),.37)
def old_modify():
 global trees
 trees=[]
 for o in list(S.objects):
  if o.name.startswith('乔木'):trees.append((tuple(o.location),o.scale[0]))
  if o.name.startswith(('落雨','乔木','河上漂叶','府城 · 街巷')):kill(o)
 for me in list(D.meshes):
  if me.users==0:continue
  if not len(me.polygons):continue
  uvbox(me)
  # Smooth only round column sides; preserve sharp edges of blocks, ledges and cut stone.
  bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
  for e in bm.edges:
   if len(e.link_faces)==2 and abs((e.verts[0].co-e.verts[1].co).normalized().z)>.975:
    f,g=e.link_faces
    if f.material_index!=g.material_index:continue
    a=f.normal.dot(g.normal)
    if .75<a<.99993:f.smooth=True;g.smooth=True
  for e in bm.edges:
   if len(e.link_faces)==2 and e.link_faces[0].normal.dot(e.link_faces[1].normal)<.75:e.smooth=False
  bm.to_mesh(me);bm.free();me.update()
 for o in list(S.objects):
  if o.type=='MESH' and o.name.startswith(('棂星门','三桥细部')):bevel(o,.007,2)
  if o.name.startswith('前殿 · 屏座'):bevel(o,.00085,2,1.0)
old_modify()
