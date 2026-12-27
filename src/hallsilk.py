"""Layered furnishing in the lateral bays. Silk hanging lanterns provide
reflected light under the tall trusses, daylight remains the principal source."""
def hall_silk():
 group('56｜承运殿内陈设推演');R.seed(332173)
 mt=D.materials
 ink=mt['漆木 · 烟褐'];gild=mt['暗金 · 销金'];copper=mt['铜泛金'];dark=mt['镂铜 · 氧化']
 cord=mt['绫缎 · 丝绳'];vermilion=mt['绫缎 · 绛罗'];night=mt['绫缎 · 青地'];sun=mt['绫缎 · 秋香']
 walnut=mt['暖阁 · 宝座 · 牙板'];horn=mt['牛角']
 # Dust accumulates in lacquered recesses. Inside the hall it is less saturated
 # and less directional than the rain-washed timber beyond the doors.
 for matname,amt,shadow in [('嵌碧',.284,'233124'),('心板',.271,'371b11'),('铜泛金',.211,'624327'),('雕屏 · 旧金箔',.193,'867445'),('暗金 · 销金',.273,'746031'),('CY | Chair brocade',.252,'b99454'),('CY | Runner',.24,'6d261a')]:
  m=mt.get(matname)
  if not m or not m.node_tree:continue
  t=Shader('',tree=m.node_tree)
  t.bs=next((a for a in t.nt.nodes if a.type=='BSDF_PRINCIPLED'),None)
  if t.bs is None:continue
  c=t.bs.inputs['Base Color'];v=c.links[0].from_socket if c.is_linked else tuple(c.default_value)
  p=t.pos();noise=t.noise(p,6.143,5,.637,.456)
  fleck=t.noise(p,85.8,4,.739,.569);thin=t.noise(p,468.791,3.13,.671,.244)
  pat=t.op('ADD',t.op('MULTIPLY',noise,.61),t.op('MULTIPLY',fleck,.39))
  base=t.mix(t.remap(pat,.191,.683,.037,amt),v,shadow)
  t.set('Base Color',t.mix(1,base,t.remap(t.op('MULTIPLY',thin,fleck),.051,.579,.597,1.173),'MULTIPLY'))
  old=t.bs.inputs['Normal'];u=old.links[0].from_socket if old.is_linked else None
  t.bump(fleck,.146,.00173,u)
 # A pair of tall gathered drapes and the shadowed silk returns behind them.
 M=Mesh()
 for sign in [-1,1]:
  for j in [0,1]:
   x0=sign*(7.812+.749*j)
   def cloth(u,t,d=0):
    width=1.337+.296*j-.883*exp(-((t-.375)*3.996)**2)
    edge=sign*(.337*exp(-((t-.399)*3.24)**2)+.038*sin(t*5.36+j))
    return (x0+(u-.5)*width+edge,5.628+.128*sin(u*31.634+j*1.51+.439*cos(7*t)+.344*sin(u*16.6))+.043*sin(58.13*u+t)+.318*j-d,4.117+7.614*t+.078*sin(11.6*u+j*1.36)*(1-t)**6)
   M.grid([[cloth(u,t)for u in np.linspace(0,1,113)] for t in np.linspace(0,1,72)],vermilion if j==0 else night,True)
   for u in [.012,.984]:
    M.grid([[cloth(u+.019*s,t,.004) for s in (-1,0,1)]for t in np.linspace(0,1,85)],sun,True)
   for k in range(4):
    M.tube([cloth(t,.371+.0026*k+.004*sin(pi*t),.012)for t in np.linspace(0.,1.,106)],.008,cord,6)
   if not j:
    x,y,z=cloth(.506,.376,.086)
    M.tube([(x+.046*sin(pi*t),y+.044*t,z-.336*t)for t in np.linspace(0,1,21)],.0121,cord,7)
    M.ball((x,y,z-.339),.059,ink,17)
    M.lathe((x,y,z-.51),[(.052,0),(.073,.018),(.047,.086),(.031,.111)],gild,21)
    for k in range(53):
     a=tau*k/53;n=U(.411,.619)
     M.tube([(x+.048*cos(a)*(1+.46*t)+.021*sin(2.41*t),y+.055*sin(a)*(1+.28*t),z-.507-t*n)for t in np.linspace(0,1,8)],.0061,sun if k%5 else cord,6,False)
 M.finish('殿侧 · 素绫高幔与金线绦',uv=True)
 # Faceted, oiled paper screens with actual wood frames and semi-translucent silk.
 t=Shader('宫灯 · 夹纱','c79a59',.772)
 p=t.tex();v=t.noise(t.vec('MULTIPLY',p,(2.6,4.1,.796)),247.,2.63,.626,.31)
 c=t.mix(t.remap(v,.23,.717),'ac7437','edcf91');t.set('Base Color',c)
 t.set('Emission Color',t.mix(t.remap(v,.216,.726),'b45e1a','ffbc6d'));t.set('Emission Strength',.446)
 tr=t.add('BsdfTranslucent');t.connect(tr.inputs[0],c)
 mix=t.add('MixShader');mix.inputs[0].default_value=.43;t.connect(mix.inputs[1],t.bs.outputs[0]);t.connect(mix.inputs[2],tr.outputs[0]);t.connect(t.out.inputs[0],mix.outputs[0])
 t.bump(v,.251,.000436);silk=t.m
 for side in [-1,1]:
  M=Mesh();x=6.927*side;y=4.678;z=6.266
  def F(a,d,h):return (x+d*cos(a),y+d*sin(a),z+h)
  # Octagonal hanging lantern. The hanging member continues to the timberwork.
  M.rod((x,y,z+1.116),(x,y,13.178),.0135,ink,9)
  M.lathe((x,y,z),[(.047,-.168),(.104,-.095),(.174,-.089),(.247,-.021),(.357,.017),(.351,.057),(.281,.099)],walnut,8,sm=False)
  M.lathe((x,y,z),[(.314,.831),(.336,.872),(.433,.91),(.436,.932),(.366,.946),(.209,1.113),(.126,1.157),(.094,1.164),(.041,1.224)],ink,8,sm=False)
  for d,h,dr in [(.351,.051,.012),(.359,.019,.015),(.419,.913,.012),(.135,1.166,.016)]:
   M.lathe((x,y,z),[(d,h),(d,h+dr)],copper,8,cap=False,sm=False)
  for k in range(8):
   a=k*tau/8;b1=a+tau/8
   M.face([F(a,.317,.078),F(b1,.317,.078),F(b1,.317,.864),F(a,.317,.864)],silk)
   M.rod(F(a,.32,.041),F(a,.32,.891),.0187,walnut,9)
   M.rod(F(a,.433,.941),F(a,.121,1.186),.0106,gild,7)
   for h in (.103,.134,.214,.745,.808,.838):M.rod(F(a,.326,h),F(b1,.326,h),.0074,ink,7)
   for ss in [-1,1]:
    p=V(F(a,.325,.0));q=V(F(b1,.325,.0));hz=.223 if ss==-1 else .733
    for j in range(3):
     t=(j+.5)/3
     M.tube([p.lerp(q,t+u*(.14 if j==1 else .118))+V((0,0,hz-ss*.081*(1-u*u)))for u in np.linspace(-1,1,13)],.0069,walnut,5)
   if k%2==1:
    p=V(F(a,.351,.0));M.rod(p,p-V((0,0,.216)),.0061,cord,6)
    M.ball(p-V((0,0,.224)),.037,gild,14)
    for j in range(25):
     b1=tau*j/25;h=U(.279,.366)
     M.tube([p+V((t*.027*cos(b1),t*.027*sin(b1),-.216-h*t))for t in np.linspace(0,1,9)],.00312,vermilion if j%6 else sun,6)
  M.finish('殿侧 · 八面夹纱灯',uv=True)
  light('殿内 · 纱灯',(x,y,z+.449),(x,y-.13,z),6.1,.134,(1.,.565,.211),'POINT')
  light('殿内 · 彩帛微光',(x+.583*side,y+.472,z+.437),(x+.972*side,y+.974,z+.072),6.48,.645,(1.,.645,.331))
 # A few incense plumes pass between moving highlights, with curling filaments
 # driven by convection. The volume itself is not an opaque curved mesh.
 for side in (-1,1):
  x=2.022*side;y=4.957;z=5.472
  t=Shader('炉烟 · 空庭 '+str(side),'909589',.891);t.nt.links.remove(t.out.inputs[0].links[0])
  p=t.tex('Generated');a,b1,c=t.split(p)
  def add(x,y):return t.op('ADD',x,y)
  def mul(x,y):return t.op('MULTIPLY',x,y)
  def sq(x):return mul(x,x)
  # source coordinates anchored at the lid, rise at 0.27 m/s
  v=t.value('frame*0.00794');q=t.combine(mul(a,2.74),mul(b1,2.74),mul(add(c,mul(v,-1.)),4.87))
  n=t.noise(q,1.41,3.732,.613,.26)
  f=t.noise(q,2.71,4.217,.642,.23,2.61)
  blur=t.noise(q,4.419,3.196,.663,.342)
  X=add(add(a,-.5),mul(add(.031,mul(c,.721)),add(n,-.5)))
  Y=add(add(b1,-.5),mul(add(.021,mul(c,.797)),add(f,-.5)))
  inv=t.op('DIVIDE',1.,add(.023,mul(.086,c)))
  distance=mul(t.op('SQRT',add(sq(X),sq(Y))),inv)
  plume=mul(t.remap(distance,.013,1.812,1.,0.,True),t.remap(c,.097,.927,1.,0.,True))
  plume=mul(plume,t.remap(blur,.172,.698,.146,1.142))
  vol=t.add('VolumeScatter');t.connect(vol.inputs['Density'],mul(plume,2.731));vol.inputs['Color'].default_value=col('d6dbd1')
  vol.inputs['Anisotropy'].default_value=.22;t.connect(t.out.inputs['Volume'],vol.outputs[0])
  M=Mesh();M.box(0,0,.782,.792,.734,1.594,t.m)
  a=M.finish('绕炉 · 轻烟',pos=(x,y,z));a.display_type='WIRE'
 # Replace a flat beam of orange with light from a broader, colder window.
 for n,amount,clr in [('窗牖返光',.828,(1.,.768,.57)),('烛台回光',.718,(1.,.664,.362)),('厅内柔光',.931,(.835,.917,1.))]:
  if D.objects.get(n):
   a=D.objects[n].data;a.energy*=amount;a.color=clr
 light('殿内 · 东次间纸壁返照',(4.033,2.03,7.511),(0,5.762,5.9),127,2.61,(.855,.904,1.))
 note('CEREMONIAL TEXTILES',len(G.objects))
hall_silk()
