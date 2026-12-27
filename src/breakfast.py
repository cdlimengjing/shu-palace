"""Two steamers, light and heavy dough, plaited baskets, rim condensation.
The pinches in each risen skin share vertices. No isolated conical spikes.
A few portions have already been sold from the nearer basket."""
def full_baskets():
 rng=random.Random(4336813);r=rng.uniform;ch=rng.choice
 group('34｜百货与市棚')
 old=D.objects['市肆 · 笼中蒸饼']
 reed=D.materials['篾条'];rope=D.materials['棕绳'];wood=D.materials['雨痕老木']
 M=Mesh()
 def uneven(k,brown):
  t=Shader('发面 · '+str(k),brown,.677)
  pos=t.tex();normal=t.add('NewGeometry').outputs['Normal']
  x,y,z=t.split(normal)
  cloth=t.noise(pos,44.71,4.5,.623,.171)
  grain=t.noise(pos,348.26,4.19,.748,.232)
  fleck=t.noise(pos,807.321,3.631,.695,.471)
  fine=t.noise(pos,1132.,2.67,.62)
  rise=t.remap(z,-.186,.981,.684,1.03)
  freckles=t.remap(grain,.731,.795,0,.47,True)
  pock=t.remap(fleck,.614,.741,.0,.913,True)
  fibre=t.mix(1.,brown,t.remap(cloth,.229,.774,.844,1.147),'MULTIPLY')
  fibre=t.mix(1.,fibre,rise,'MULTIPLY')
  fibre=t.mix(freckles,fibre,'714728')
  fibre=t.mix(t.op('MULTIPLY',pock,.283),fibre,'946539')
  t.set('Base Color',fibre)
  t.set('Roughness',t.remap(grain,.25,.74,.431,.722))
  t.set('Specular IOR Level',.237);t.set('Sheen Weight',.036)
  t.set('Subsurface Weight',.226);t.set('Subsurface Scale',.00267)
  n=t.bump(t.op('SUBTRACT',1,pock),.474,.000547)
  t.bump(t.op('ADD',fine,grain),.38,.000245,n)
  return t.m
 flour=[uneven(j,base) for j,base in enumerate(['d1bda0','d0b796','c6ae8e','c2aa87','cdb296','d3c09e'])]
 crumbs=uneven(6,'a78a61')
 water=Shader('竹甑 · 凝露','947552',.089)
 water.set('IOR',1.335);water.set('Transmission Weight',.832)
 water.set('Coat Weight',.44);water.set('Coat Roughness',.081)
 wet=water.m
 # Risen bun. A deformable lower shoulder and an asymmetric pinched
 # centre with pressure creases, a soft face and an inward fold at the top.
 def shape(x,y,z,d,h,flavour,number):
  rot=r(0,tau);ax=r(.935,1.066);ay=r(.945,1.044)
  cx=r(-.168,.168);cy=r(-.155,.163);pitch=r(-.062,.059)
  m=ch(flour);spin=r(.18,.82)
  if flavour=='fold':
   pattern=rng.randint(7,14);depth=r(.107,.256);rise=r(.042,.113)
   rings=[(.51,0),(.704,.021),(.864,.073),(.93,.171),(.989,.321),(1.,.421),(.961,.563),(.875,.698),(.748,.791),(.612,.854),(.527,.914),(.43,.952),(.327,.96),(.254,.971),(.182,1.),(.107,.993),(.063,.938),(.045,.87),(.017,.855)]
  elif flavour=='roll':
   pattern=3;depth=.015;rise=.037
   rings=[(.668,0),(.809,.032),(.911,.092),(.962,.178),(.985,.304),(.99,.497),(.934,.648),(.833,.789),(.754,.863),(.574,.941),(.367,.978),(.212,.996),(.116,.998),(.019,.994)]
  else:
   pattern=rng.randint(3,5);depth=.143;rise=.07
   rings=[(.62,0),(.744,.037),(.917,.116),(.981,.219),(.994,.477),(.934,.639),(.886,.746),(.684,.828),(.538,.891),(.448,.932),(.349,.967),(.244,.934),(.109,.889),(.036,.897)]
  def pt(a,rr,v,layer):
   w=(1-cos(pi*v))*.5;u=a+rot
   phi=pattern*(u+v*spin)+.475*sin(5*u+rot)+.476*cos(u*4+rot)
   crease=(.5+.5*cos(phi+.57*sin(2*u)))**3.546
   delta=(.5+.5*sin(phi+1.677))**1.47
   weight=w**2.96
   radius=rr*(1.-depth*crease*weight+.031*sin(3*u+v)+.018*cos(5*u+rot+.32*v)+.014*delta*weight)
   if flavour=='roll':
    radius*=1+.067*abs(cos(2*u+.8))
   if flavour=='split':
    radius*=1.+.145*w*sin(phi)
   angle=u+weight*(.11+spin*.19)
   zz=h*(v+w*(.0187*sin(u*2)+.0157*sin(3*u+rot)+pitch*cos(u)*radius+rise*weight*(delta-.98*crease)))
   if flavour=='split':
    zz+=w*w*.0057*sin(phi+.2)
   return (x+d*(ax*radius*cos(angle)+cx*weight),y+d*(ay*radius*sin(angle)+cy*weight),z+max(.0,zz))
  rows=[[pt(a,rr,v,idx) for a in arange(92)] for idx,(rr,v) in enumerate(rings)]
  M.grid(rows,m,True,True);M.face(rows[0][::-1],m);M.face(rows[-1],m)
  # Brown speck in the crease, not repeated on every bun.
  if flavour!='roll' and number%6==1:
   close=V((x+d*cx*.913,y+d*cy*.917,z+h*.863))
   M.ball(close,(.00328,.00294,.00311),crumbs,11)
  for j in range(3 if number%4 else 0):
   layer=rng.randrange(5,len(rows)-3);i=rng.randrange(92)
   if r(0,1)<.285:
    M.ball(rows[layer][i],(r(.0003,.000771),.000297,.00025),crumbs,6,4)
 track=[]
 for k,(x,count) in enumerate([(45.854,2),(46.514,1)]):
  y=-248.17;h0=1.068+.119*(count-1)
  z=h0+(.0895 if k==0 else .091)
  M.lathe((x,y,z-.018),[(.218,0),(.225,.006),(.224,.016)],reed,63)
  # Cross woven mat showing through the few gaps between the food.
  for a in [-1,1]:
   for j in range(-17,18):
    ry=.0124*j;w=sqrt(.219**2-ry*ry)
    line=[]
    for u in np.linspace(-w,w,38):
     line.append((x+(u if a<0 else ry),y+(ry if a<0 else u),z-.002+.00077*a*sin(j*pi+u*254+.623)))
    M.tube(line,.00169,reed if j%5 else rope,5,False)
  loaded=[]
  for i,total in enumerate([1,6,12]):
   phase=r(-.16,.16)+.396*(i%2)+.215*k
   for j in range(total):
    if k and i==2 and j in (1,10):continue
    if not k and i==2 and j==4:continue
    angle=phase+j*tau/total+r(-.042,.043)
    d=(.0,.091,.182)[i]+r(-.0038,.0038)
    u,v=x+cos(angle)*d,y+sin(angle)*d
    radius=r(.0405,.0461) if i!=2 else r(.0396,.0443)
    # The walled edge compresses the soft outer ring.
    if i==2:radius=min(radius,.227-abs(d))
    mode='fold' if k==0 else ch(['roll','roll','split'])
    ht=r(.0558,.0679) if k==0 else r(.0551,.0664)
    shape(u,v,z-.0006,radius,ht,mode,j)
    loaded.append([u,v,radius,ht,mode])
  track.append(loaded)
  # Little knots in the bamboo lashing, fibres and vagrant splinters
  # across the split outer band. Only patch the basket, not the steam.
  for layer in range(count):
   ht=1.068+.119*layer
   for u in range(34):
    a=r(0,tau);angle=r(.034,.207);dist=r(.2527,.25395)
    pz=r(.032,.079);q=r(-.0011,.0016)
    path=[]
    for t in np.linspace(.0,1,9):
     d=dist+.0017*sin(pi*t)+.00095*sin(a*34+t*7)
     path.append((x+d*cos(a+t*angle),y+d*sin(a+t*angle),ht+pz+t*q))
    M.tube(path,[.000062+.000296*sin(v*pi) for v in np.linspace(0,1,9)],ch([rope,reed]),4,False)
   for u in range(52):
    a=r(0,tau);p=r(.0,1);s=r(.00049,.001749)
    zz=ht+(.085 if p<.62 else .021)+r(-.002,.002)
    distance=.25895+.000381*sin(a*48)
    M.ball((x+distance*cos(a),y+distance*sin(a),zz),(s,s,s*r(1,2.146)),wet,7,5)
   for u in range(12):
    a=r(.2,pi-.126);d=.237
    M.ball((x+d*cos(a),y+d*sin(a),ht+.12443),(.00157,.00116,.00089),wet,8,4)
 # Keep the steamer and heated clay from looking machined or lacquered.
 hearth=D.objects['摊头 · 早食'];data=hearth.data
 for i,m in enumerate(list(data.materials)):
  if not m.name.startswith(('泥炉','铸铁','蒸笼 ·')):continue
  cp=m.copy();data.materials[i]=cp;cp.name='炊具 · '+m.name
  t=Shader('',tree=cp.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  q=t.bs.inputs[0];base=q.links[0].from_socket if q.is_linked else q.default_value[:]
  p=t.tex();_,_,z=t.split(p)
  streak=t.noise(t.vec('MULTIPLY',p,(1.42,1.32,.136)),42.,4.77,.677,.518)
  clumps=t.noise(p,11.73,5.33,.671,.337)
  brush=t.noise(t.vec('MULTIPLY',p,(.287,.291,1.92)),116.,4.64,.637,.361)
  pits=t.noise(p,668.,3.665,.654,.681)
  if m.name.startswith('蒸笼'):
   shade=t.mix(t.remap(clumps,.292,.778,.049,.388),base,'482910')
   tone=t.mix(1,shade,t.remap(brush,.231,.712,.68,1.244),'MULTIPLY')
   t.set('Base Color',tone)
   t.set('Specular IOR Level',.248);t.set('Coat Weight',t.remap(streak,.353,.873,.048,.619))
   t.set('Coat Roughness',.21)
   t.bump(brush,.249,.000831)
  else:
   iron=m.name=='铸铁'
   grime=t.remap(t.op('ADD',t.op('MULTIPLY',clumps,.47),t.op('MULTIPLY',brush,.53)),.413,.647,.042,.867)
   burn=t.remap(t.op('ADD',z,t.op('MULTIPLY',streak,.169)),1.042,1.212,.0,.827)
   clay=t.mix(t.remap(pits,.249,.725),'2f221b' if not iron else '110f0c','78543b' if not iron else '4e3929')
   tone=t.mix(grime,base,clay)
   t.set('Base Color',t.mix(burn,tone,'201a15'))
   t.set('Roughness',t.remap(clumps,.239,.771,.338 if iron else .529,.818))
   t.set('Specular IOR Level',.217)
   n=t.bump(clumps,.431,.00356)
   t.bump(t.op('ADD',pits,brush),.586,.00106,n)
  if not m.name.startswith('蒸笼'):note('STOVE SURFACE',cp.name)
 # The thin steam cloud still follows the physical volume velocities.
 ob=M.finish('食寮 · 试模',uv=True)
 oldme=old.data;old.data=ob.data;kill(ob)
 if not oldme.users:D.meshes.remove(oldme)
 note('STEAMERS',list(map(len,track)),len(M.f))
 if 'skip' not in args:(root/'records/steamers.json').write_text(json.dumps(track),encoding='utf8')
full_baskets()
