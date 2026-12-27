"""Attach sedges only to pockets of silt behind the masonry."""
def pier_weeds():
 R.seed(42549)
 g=group('57｜金水河 · 行水漂叶')
 old=[o for o in S.objects if o.name.startswith('蒲苇') and o.location.z< -1.5]
 M=Mesh();stones=[D.materials['金水 · 浸岸旧石 '+str(j)] for j in range(4)]
 moss=[material('青苔 · 金水 '+str(j),tone,.641) for j,tone in enumerate(['393a21','30331d','3f421d','434125','535021','262e1c'])]
 leaf=[material('生根 · 金水 '+str(j),tone,.593) for j,tone in enumerate(['556021','788137','697835','3a531c','77753b','8d873d'])]
 num=0
 for o in sorted(old,key=lambda item:item.name):
  x,y,z=o.location
  if not (-237<y< -207):continue
  # Keep plantings behind the bridge, away from the central flow.
  cy=-215.65 if y>-226 else -228.35
  reach=min((-21.77,-14.23,14.23,21.77),key=lambda q:abs(q-x))
  x=reach+copysign(U(.079,.32),reach if abs(reach)>18 else -reach)
  y=cy+U(-.342,.32)
  if reach>20 and cy<-226:
   x=21.846+U(.015,.09);y=cy+U(-.13,.121);o.scale*=U(.197,.326)
  elif reach>20:o.scale*=U(.631,.937)
  o.location=(x,y,-2.652)
  M.ball((x,y,-2.957),(.267,.391,.359),pick(stones),13,7)
  for j in range(12):
   r=U(.017,.085)
   M.ball((x+U(-.166,.159),y+U(-.215,.28),U(-2.689,-2.621)),(r,r*U(.58,1.18),r*.532),pick(stones),8,5)
  num+=1
 # Moisture favours the lower joints and water tracks below the projecting stones.
 for cy in (-228.35,-215.65):
  for j in range(29):
   y=cy+U(-.723,.724);z=pick([-2.363,-2.37,-2.00,-1.56,-1.205])
   l=U(.016,.191)*(.61 if z>-1.6 else 1.34)
   for k in range(R.randint(11,39)):
    a=U(0,pi*2);rad=U(.004,l)
    h=U(.004,.021)
    M.ball((21.733+U(-.013,.011),y+cos(a)*rad,z+sin(a)*rad*.141-h*.63),(h*.83,h*1.39,h*.919),pick(moss),6,4)
   if j%4==2 and z<-1.8:
    for k in range(R.randint(7,17)):
     p=V((21.726,y+U(-.068,.048),z));az=U(-1.27,1.27);u=V((cos(az),sin(az),0));v=V((-sin(az),cos(az),0))
     h=U(.032,.151);m=U(.0037,.0113);wiggle=U(.06,.42)
     a=[]
     for t in np.linspace(0.,1.,8):
      c=p+u*float(t*h*.641)+V((0,0,h*(.75*sin(t*2.61)-t*wiggle)))
      a.append([c+v*float(sign*m*(.009+sin(t*pi)**.626))+V((0,0,m*.441*abs(sign))) for sign in (-1,0,1)])
     M.grid(a,pick(leaf),True,False,True)
 M.v=[(x+.002*sin(53*y+16*z),y+.003*sin(84*x+71*z),z+.005*cos(36*x-25*y)) for x,y,z in M.v]
 M.finish('桥脚 · 沉泥与石缝草',uv=True)
 # Trace true sky exposure along the downward ray at each drop. The
 # material is copied so the rest of the courtyard rain is not touched.
 rainers=[o for o in S.objects if o.name.startswith('细雨 · 桥东')]
 if rainers:
  sh=rainers[0].data.materials[0].copy();sh.name='细雨 · 东桥避檐'
  t=Shader('',tree=sh.node_tree)
  selector=next(n for n in t.nt.nodes if n.type=='MIX_SHADER')
  level=selector.inputs[0].links[0].from_socket
  x,y,z=t.split(t.pos())
  ax=t.op('ABSOLUTE',t.op('ADD',x,t.op('MULTIPLY',t.op('MAXIMUM',0.,t.op('SUBTRACT',.55,z)),.12)))
  lateral=t.op('MINIMUM',t.op('SUBTRACT',ax,4.48),t.op('SUBTRACT',t.op('ABSOLUTE',t.op('SUBTRACT',ax,18.)),3.54))
  unshielded=t.op('MAXIMUM',t.remap(z,.42,.571),t.remap(lateral,-.06,.14))
  t.connect(selector.inputs[0],t.op('MULTIPLY',unshielded,level))
  for o in rainers:o.data.materials[0]=sh
 note('SEDGES',num,'of',len(old),'to lee banks')
pier_weeds()
