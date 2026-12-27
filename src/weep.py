"""Repair over-exposed flat caps of the five axial posterns and keep damp seams
open to the eye. Rake end grain and catch broken rather than mirror reflections."""
def cap_gates():
 import collections
 R.seed(710117);mat=D.materials
 group('46c｜后寝 · 檐廊格扇')
 M=Mesh();baked=[]
 for k,tone in enumerate(['304543','253c38','344649','344b49','2d3b3e']):
  t=Shader('过院 · 窑色 '+str(k),tone,.494)
  p=t.pos();n=t.noise(p,6.67,3.45,.621,.75)
  t.set('Base Color',t.mix(1.,tone,t.remap(n,.235,.69,.494,1.241),'MULTIPLY'))
  t.set('Roughness',t.remap(n,.211,.691,.384,.614))
  t.set('Coat Weight',.191);t.set('Coat Roughness',.235)
  t.bump(t.noise(p,37.336,2.66,.73,.12),.414,.00335);baked.append(t.m)
 h=D.objects['萧墙 · 宫墙与御河驳岸'];me=h.data;k=len(me.materials);me.materials.append(baked[1]);cnt=0
 for f in me.polygons:
  if me.materials[f.material_index].name!='孔雀绿琉璃':continue
  p=h.matrix_world@f.center
  if abs(p.x)<6 and 4.9<p.z<6.16 and any(abs(p.y-y)<2.6 for y in (58,132,200,279,344)):
   f.material_index=k;cnt+=1
 for y in [58,132,200,279,344]:
  for s in [-1,1]:
   for i in range(50):
    x=(i-24.5)*.205+U(-.0041,.0041)
    for j in range(7):
     d=j*.295
     def pt(a):return (x+U(-.002,.002),y+(a+.021)*s,6.143-.605*a+U(-.0031,.0031))
     M.rod(pt(d),pt(d+.319),U(.054,.061),pick(baked),8,.068)
    M.rod((x,y+s*2.053,4.904),(x,y+2.222*s,4.849),.075,pick(baked),11,.084)
    M.rod((x,y+2.221*s,4.848),(x,y+2.237*s,4.843),.059,baked[-1],9)
   for x in [-5.,5.]:M.rod((x,y+2.144*s,4.989),(x,y,6.233),.136,baked[0],9)
  for j in range(43):
   x=-5.212+j*.244
   M.rod((x,y,6.386),(x+.255,y,6.383),.119,pick(baked),9,.127)
 o=M.finish('寝门 · 五门压瓦与勾头',uv=True);me.update();note('CAPPED',cnt,len(M.f))
 # Remove the perfectly horizontal, opaque-looking pools. Refill with the
 # refractive behaviour of the market's water in conjunction with the new stone.
 obj0=D.objects.get('丹墀 · 局部浅洼')
 if obj0:
  surface=D.objects['南街 · 浅洼雨水'].data.materials[0].copy();surface.name='丹墀 · 水膜'
  obj0.data.materials[0]=surface;obj0.location.z-=.00038
  t=Shader('',tree=surface.node_tree)
  blend=next((n for n in t.nt.nodes if n.type=='MIX_SHADER'),None)
  if blend:
   old=blend.inputs[0].links[0].from_socket
   p=t.pos();silt=t.noise(t.vec('MULTIPLY',p,(1.,2.83,.117)),2.347,4.35,.64,.23)
   t.connect(blend.inputs[0],t.op('MULTIPLY',old,t.remap(silt,.338,.623,.06,.828,True)))
   for n in t.nt.nodes:
    if n.type=='BSDF_TRANSPARENT':n.inputs['Color'].default_value=(.958,.952,.941,1)
 # Reflect rain blown into the outer 1.2m of the gallery. Keep raised thresholds dry.
 mat0=mat['旧条石 · 承运殿 · 前廊石']
 for n in mat0.node_tree.nodes:
  if n.type=='MAP_RANGE' and abs(n.inputs[1].default_value-12.8)<.001:
   for i,a in enumerate((12.35,16.226,.186,.958)):n.inputs[i+1].default_value=a
 # Tint the saturated collar below the shaft differently from the old red finish.
 for m in mat:
  if not m.name.startswith('外廊积尘 · ') or not m.name.endswith('朱漆'):continue
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  p=t.pos();z=t.split(p)[2];n=t.noise(p,11.91,4,.69,.343)
  low=t.remap(z,3.941 if '承运殿' in m.name else .211,4.12 if '承运殿' in m.name else .617,.746,0.)
  old=t.bs.inputs['Base Color'].links[0].from_socket
  t.set('Base Color',t.mix(low,old,t.mix(t.remap(n,.28,.61),'291c11','784b33')))
cap_gates()
