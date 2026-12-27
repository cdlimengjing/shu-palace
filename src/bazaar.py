"""Market dressing and a worn forecourt. All goods and fittings have real volume."""
def bazaar():
 R.seed(853126);group('34｜百货与市棚')
 M=Mesh()
 timber=mat('雨痕老木');ebony=mat('漆木 · 烟褐');wood=mat('杉木横板')
 straw=mat('篾条');rope=mat('棕绳')
 linen=mat('篷布4');white=mat('卵白釉');blue=mat('青花 · 落笔')
 dark=mat('褐釉');pot=mat('青白 · 窑火');green=mat('青瓷')
 ink=mat('油松烟','墨池');clay=mat('黛砚')
 rusty=mat('朱漆');paper=mat('皮纸')
 # Pears bed on braided straw, then nest in the contacts of the lower rows.
 for o in list(S.objects):
  if o.name.startswith('food_pears_asian_01') and (abs(o.location.x-40.045)<.31 or abs(o.location.x-31.316)<.31):kill(o)
 def wax(i,c):
  t=Shader('香梨 · '+str(i),c,.383)
  p=t.tex()
  n=t.noise(p,25,4,.55,.136);d=t.noise(p,311.,2,.61,.242)
  skin=t.mix(1,c,t.remap(n,.103,.786,.391,1.592),'MULTIPLY')
  t.set('Base Color',t.mix(t.remap(d,.649,.741,.0,.85),skin,'6d3f25'))
  t.set('Roughness',t.remap(n,.35,.81,.266,.485));t.bump(d,.235,.00039)
  return t.m
 colours=[wax(i,c) for i,c in enumerate(['a7974e','9d9b46','998748','aba945','898443','b09751'])]
 def pear(m,pt,r):
  a=U(-.62,.67);rot=Euler((a,U(-.69,.49),U(-pi,pi))).to_matrix()
  c=pick(colours)
  p=V(pt)
  m.lathe(pt,[(u*r,v*r) for u,v in [(.046,-.813),(.208,-.886),(.534,-.807),(.786,-.592),(.982,-.304),(1,-.014),(.944,.292),(.752,.637),(.553,.866),(.294,.974),(.138,.946),(.084,.851)]],c,19,rot)
  m.tube([p+rot@V((0,0,r*.782)),p+rot@V((.005,-.004,r*1.099)),p+rot@V((.004,.003,r*1.422))],[.0023,.0018,.0014],timber,6)
  m.ball(p+rot@V((0,0,-r*.834)),.0035,ebony,5)
 for x,y,z in [(40.045,-247.922,.682),(31.316,-248.341,.684)]:
  M.lathe((x,y,z+.012),[(.201,.0),(.23,.063),(.248,.098),(.146,.117),(.028,.116)],straw,26)
  for n in range(118):
   a=2.399*n;d=U(.037,.204)
   p=V((x+d*cos(a),y+d*sin(a),z+U(.109,.132)))
   M.tube([p+V((cos(a+k)*.067,sin(a+k)*.068,.011*sin(k))) for k in (.23,.68,1.363)],.0017,pick([straw,rope,paper]),4,False)
  for t,h,d0,n,k0 in [(1,.155,.19,13,.0),(1,.169,.095,6,.021),(1,.167,.0,1,.56),(2,.234,.136,9,.22),(2,.242,.039,3,.74),(3,.306,.068,4,.4)]:
   for i in range(n):
    a=tau*i/n+k0;d=d0+U(-.003,.003)
    pear(M,(x+d*cos(a),y+d*sin(a),z+h+U(-.003,.003)),U(.043,.048))
 # Coiled baskets and rough ceramic necks. Give a few handled bowls crazed slip and bands of cobalt.
 def jar(p,r,h,m,pattern=False):
  M.lathe(p,[(w*r,z*h) for w,z in [(.412,.0),(.526,.026),(.534,.065),(.48,.078),(.832,.27),(.982,.47),(1,.576),(.984,.642),(.891,.713),(.588,.831),(.412,.87),(.4,.94),(.471,.949),(.483,.986),(.433,1),(.346,.994),(.316,.968),(.356,.901),(.53,.81),(.843,.71),(.893,.509),(.422,.203)]],m,35)
  if pattern:
   for w,z in [(.531,.055),(.988,.648),(.941,.685),(.484,.971)]:
    M.tube([(p[0]+r*w*cos(t),p[1]+r*w*sin(t),p[2]+h*z+.0004*sin(t*5.391)) for t in np.linspace(0,tau,56)],.00183,blue,6)
   for k in range(13):
    a=k*tau/13
    M.tube([(p[0]+r*(.994+.012*sin(t*pi))*cos(a+.212*t),p[1]+r*(.994+.012*sin(t*pi))*sin(a+.212*t),p[2]+h*(.556+.069*sin(t*pi))) for t in np.linspace(-1,1,16)],.00162,blue,6)
  if m==dark:
   for sign in [-1,1]:
    M.tube([(p[0]+sign*r*(.52+.51*sin(t*pi)),p[1],p[2]+h*(.887-.19*t)) for t in np.linspace(0,1,10)],.009,m,7)
 def basket(x,y,z,h,r):
  M.lathe((x,y,z),[(r*.79,0),(r*.96,h*.85),(r,h),(r*.937,h+.001),(r*.88,h*.82),(r*.746,.015)],wood,19)
  for j in range(6):
   w=r*(.809+.037*j)
   M.lathe((x,y,z+(j+.5)*h/6),[(w,-.011),(w+.004,.001),(w+.002,.009)],straw,17,cap=False)
  for j in range(14):
   a=tau*j/14
   M.rod((x+r*.807*cos(a),y+r*.807*sin(a),z+.012),(x+r*1.013*cos(a),y+r*1.013*sin(a),z+h),.006,rope,4)
 for j in range(11):
  x=34.7+U(-.69,.92);y=-249.566+U(-.221,.086)
  jar((x,y,.309),U(.097,.174),U(.286,.466),pick([dark,white,pot]),True)
 for j in range(4):
  x=34.52+.318*j
  jar((x,-248.526,.039),U(.114,.162),U(.39,.502),pick([dark,green]))
 # Woven trays, indigo and madder cloth, vessels and parcels under the street stalls, off the procession line.
 clothes=[mat('篷布'+str(i)) for i in [0,1,2,3,4,5,6] if mat('篷布'+str(i))]
 greens=[mat('叶脉 · '+str(j),'青枝细梗') for j in (0,1,3,5,6)]
 M.finish('市集 · 筐内衬草与熟梨',uv=True)
 M=Mesh()
 for s in (-1,1):
  for i in range(12):
   if i in (1,4,7,10):continue
   x=s*(22.17+.59*cos(i*.814));y=-279-i*11.38
   if i%3==1:continue
   for j in [-1,0,1]:
    v=y+1.877*j
    if j:
     for a in [-1,1]:
      for b0 in [-1,1]:M.box(x+.32*a,v+b0*.673,.39,.061,.069,.782,timber)
     M.box(x,v,.786,.817,1.725,.081,wood)
    for k in range(5):
     u=x+.081*cos(k*2.389);yy=v+(k-2)*.308
     if not j:yy=v+.111*sin(k);u=x+(k-2)*.379
     z=.826 if j else .777
     if i%3==0 and j:
      jar((u,yy,z),U(.089,.149),U(.19,.493),pick([white,dark,pot,green]))
     else:
      for a in range(R.randint(2,5)):
       M.box(u,yy,z+.049+.071*a,.55 if j else .307,.283 if j else .579,.075,pick(clothes),U(-.071,.071))
    if j:
     for k in range(2):
      d=U(.177,.31);u=x-s*.931;v1=v+k*.631
      basket(u,v1,.006,.28,d)
      for a in range(11):
       q=V((u+U(-.102,.103),v1+U(-.091,.091),.176))
       for k0 in range(4):curveleaf(M,q,.213,.046,U(0,tau),U(.43,1.631),pick(greens),U(-.61,.721),4,.514,.367)
    if j:
     c=pick(clothes)
     for a in [-1,1]:
      M.box(x+s*.233,v+.453*a,1.481,.028,.442,1.376,c)
      for b1 in [-1,1]:M.box(x+s*.216,v+.453*a+b1*.164,1.481,.032,.026,1.375,linen)
     M.rod((x+s*.233,v-.92,2.175),(x+s*.233,v+.92,2.175),.025,timber,6)
     M.rod((x+s*.233,v-.92,2.175),(x+s*.233,v-.92,2.444),.009,rope,5)
     M.rod((x+s*.233,v+.92,2.175),(x+s*.233,v+.92,2.444),.009,rope,5)
   # Tapered shop post, lintel, removable shutters and a counter below the awnings.
   for yy in [y-3.86,y+3.86]:
    M.rod((x+s*1.926,yy,0),(x+s*1.929,yy,2.838),.152,timber,9,.121)
    M.rod((x+s*1.924,yy,0),(x+s*1.927,yy,.234),.217,clay,10)
   M.box(x+s*1.956,y,2.66,.286,8.018,.188,wood)
   for k in range(5):
    xx=x+s*1.824;yy=y-3.643+k*.376
    M.box(xx,yy,1.417,.118,.351,2.444,timber)
    for v in [-1,1]:M.box(xx-s*.056,yy,1.409+v*.827,.063,.352,.057,wood)
 M.finish('市集 · 布幌与陶货',uv=True)
 # Hands sort objects level with the shoulder of the basket; bodies stay clear of the worktop.
 for no in [3,5,11,15]:
  actor=next(o for o in S.objects if o.name.startswith('%02d · '%no) and o.type=='EMPTY')
  for o in actor.children_recursive:
   if o.name.startswith('衣裾'):o.scale.x*=1.044;o.scale.y*=1.077
   if o.name.startswith(('大腿','小腿','裤')):o.scale.x*=.89
 # Layer the steamer vapour more transparently, retain the moving currents already present.
 for m in D.materials:
  if m.name.startswith('蒸气 · '):
   nt=m.node_tree
   for n in list(nt.nodes):
    if n.type=='VOLUME_SCATTER' and n.inputs['Density'].links:
     inp=n.inputs['Density'];old=inp.links[0].from_socket
     w=nt.nodes.new('ShaderNodeMath');w.operation='MULTIPLY';w.inputs[1].default_value=.486
     nt.links.new(old,w.inputs[0]);nt.links.new(w.outputs[0],inp)
 # Dish glazes and food respond to the overcast sky with different roughness.
 for nm,c in [('青瓷','6c846d'),('褐釉','371e11'),('蒸饼','b6a073'),('菜梗','809445')]:
  m=D.materials.get(nm)
  if not m or not m.node_tree:continue
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  u=t.bs.inputs[0];v=u.links[0].from_socket if u.links else u.default_value[:]
  p=t.pos();noise=t.noise(p,34,5,.681,.317);tiny=t.noise(p,173,3,.688)
  t.set('Base Color',t.mix(t.remap(noise,.177,.852,.0,.48),v,c))
  t.set('Roughness',t.remap(noise,.219,.83,.187,.435) if nm not in ('蒸饼','菜梗') else .62)
  t.bump(tiny,.284,.000836)
bazaar()
def forecourt():
 # Coarse stone through the gate passage; keep the thin visible layer close to the old datum.
 group('35｜通廊与细作')
 M=Mesh();dark=mat('缝中潮土');slate=mat('殿庭 · 青石');c=mat('桥道 · 磨蚀')
 for j in range(111):
  y=-202.923+j*.993
  if -185.36<y<-164.19:continue
  x=-26.87
  while x<26.9:
   l=min(26.92-x,U(.938,1.719));h=.0125+.0009*cos(x*1.44-y)+U(-.0011,.0011)
   if l>.09:M.box(x+l/2,y+.496,h-.034,l-.016,.978,.068,slate if U(.0,1)<.91 else c)
   x+=l
 M.finish('丹道 · 地坪',uv=True,bev=.0056)
 light('门洞 · 过厅漫光',(-3.14,-184,6.73),(0,-171,1),334.,7.39,(.97,.941,.844))
 light('门洞 · 晨光',(.26,-166.74,7.56),(-1,-174.74,2.914),356,8.31,(.901,.945,.996))
forecourt()
