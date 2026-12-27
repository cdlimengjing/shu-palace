"""Separate weathering of the immersed seats and the deck masonry. All faces
are local to the bridge. Every course has a different point of bonding."""
def pier_stone():
 R.seed(177476)
 group('57｜金水河 · 行水漂叶')
 # The normal stone shader keeps its metric UV, chipped edges, washes from
 # the upper structure. Add silt stains and capillary rise relative to water.
 bank=[]
 for j in range(4):
  mater=D.materials['阶石'].copy();mater.name='金水 · 浸岸旧石 '+str(j)
  t=Shader('',tree=mater.node_tree)
  t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def sock(name):
   v=t.bs.inputs[name];return v.links[0].from_socket if v.is_linked else v.default_value
  add=lambda a,c:t.op('ADD',a,c)
  mul=lambda a,c:t.op('MULTIPLY',a,c)
  p=t.pos();x,y,z=t.split(p);base=sock('Base Color')
  thin=t.noise(t.vec('MULTIPLY',p,(1.91,1.79,.343)),3.826,5,.68,.41)
  crust=t.noise(p,13.1,4.97,.661,.48)
  pits=t.noise(p,79.4,2.981,.62,.55);pock=t.remap(pits,.631,.772,0.,.963,True)
  damp=t.noise(t.vec('MULTIPLY',p,(.686,.837,1.31)),2.066,6,.655,.81)
  local=add(add(z,2.6),add(mul(.71,t.op('SUBTRACT',damp,.5)),mul(.43,t.op('SUBTRACT',thin,.46))))
  w=t.remap(add(local,mul(.264,crust)),.15,.442,1.,0.,True)
  bio=t.remap(add(local,mul(.317,crust)),.514,1.09,.97,.0,True)
  mostly=mul(bio,t.remap(add(thin,mul(.36,pits)),.385,.773,.09,1.,True))
  tint=t.remap(add(mul(.76,crust),mul(.24,damp)),.223,.751,.46,1.34)
  c=t.mix(1,base,[.763,.671,.904,.823][j],'MULTIPLY')
  c=t.mix(pock,c,'574b37')
  c=t.mix(mostly,c,t.mix(1,t.mix(t.remap(damp,.278,.719),'373622','62633c'),tint,'MULTIPLY'))
  c=t.mix(w,c,t.mix(1,'28322a',tint,'MULTIPLY'))
  # The high-water mark and the current waterline are distinct.
  h=add(z,mul(.159,t.op('SUBTRACT',crust,.5)))
  c=t.mix(t.remap(h,-2.577,-2.46,.754,0,True),c,'151a12')
  strand=mul(t.remap(thin,.55,.748,.0,.61,True),t.remap(damp,.38,.628,.12,.686,True))
  t.set('Base Color',t.mix(strand,c,'332f25'))
  t.set('Roughness',t.op('SUBTRACT',t.remap(pits,.232,.81,.475,.816),mul(.32,w)))
  t.bump(pits,.21,.0031,t.bump(crust,.417,.0093,sock('Normal')))
  bank.append(mater)
 br=D.objects['桥腹 · 分券与水下基底']
 for i,m in enumerate(br.data.materials):
  if m.name in ('岸石 · 苔衣','阶石','石栏'):br.data.materials[i]=bank[1 if m.name=='岸石 · 苔衣' else 3 if m.name=='阶石' else 2]
 # Cover the old vertical mortar slot with coursed backing to the new face.
 # Small rise toward the arch axis keeps the wall hand-laid.
 M=Mesh()
 def block(x,y0,y1,z0,z1,face,s,k):
  c=pick(bank);slope=U(-.009,.009)
  end0=z0+.007;end1=z1-.006
  low=y0+.0047;high=y1-.0047
  cham=U(.014,.042)
  p=[(low+cham,end0),(high-cham,end0),(high,end0+cham*.644),(high-U(0,.006),end1-cham),(high-.024,end1),(low+.021,end1),(low,end1-.036),(low,end0+cham*.71)]
  y=(y0+y1)*.5;z=(z0+z1)*.5
  contour=[]
  for i,(_y,_z) in enumerate(p):
   a,c0=p[(i+1)%len(p)]
   m=ceil(hypot(a-_y,c0-_z)/.083)
   for j in range(m):
    t=j/m
    contour.append((_y+t*(a-_y)+U(-.0049,.0049),_z+t*(c0-_z)+U(-.0048,.0048)+slope*(_y-y)))
  if s<0:contour.reverse()
  n=len(contour);start=len(M.v)
  for layer,(d,off) in enumerate([(-.013,0.),(face-.021,0.),(face-.004,.065),(face,.32),(face,.67)]):
   for i,(a,b) in enumerate(contour):
    rough=U(-.004,.004) if layer==2 else U(-.0028,.0028)
    if layer in (1,2) and U(0,1)<.134:rough-=U(.005,.027)
    q=a+(y-a)*off;r=b+(z-b)*off
    M.v.append((x+s*(d+rough+.003*cos(21*q-12*r)),q,r))
   if layer:M.bridge(start+(layer-1)*n,start+layer*n,n,c,layer>2)
  ctr=len(M.v);M.v.append((x+s*(face+.001),y,z))
  for j in range(n):M.poly((start+4*n+j,start+4*n+(j+1)%n,ctr),c,True)
 for dx,h in [(-18.,3.55),(0.,4.5),(18.,3.55)]:
  for sg in [-1,1]:
   x=dx+sg*h
   for y in (-228.35,-215.65):
    breaks=[-2.831,-2.369,-2.004,-1.561,-1.205,-.816,-.441,.054,.438]
    for i,(q,v) in enumerate(zip(breaks,breaks[1:])):
     w=.759 if i<5 else .759-.006*(i-5)
     band=[y-w,y+U(-.387,.29),y+w] if i%3!=2 else [y-w,y-.348,y+.232,y+w]
     for a,c in zip(band,band[1:]):block(x,a,c,q,v,U(.177,.203),sg,i)
 o=M.finish('桥脚 · 承石与浸线',uv=True)
 note('SPRINGERS',len(M.f))
pier_stone()
