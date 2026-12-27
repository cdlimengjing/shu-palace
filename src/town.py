def skyline():
 group('13｜西山与平畴')
 # Mountain ridges are intentionally on the western horizon, not a ring around the palace.
 R.seed(893)
 for i in range(4):
  M=Mesh()
  dist=[15900,22500,30300,39200][i]
  peak=[488,1070,1770,2590][i]
  # Silhouettes vary over several scales. Observed elevation is less than 5 degrees.
  mat=material('天际 · '+str(i),['63747b','899399','9eaaaf','adb7c4'][i],.98)
  ns=1400;h=np.zeros(ns);u=np.linspace(0,1,ns)
  for k in [9,23,53,111,277,633]:h+=np.interp(u,np.linspace(0,1,k),[U(-1,1) for j in range(k)])*(k/9)**(-.665)
  h=1+.39*h
  rows=[]
  for level in range(8):
   out=[]
   for j in range(ns):
    alpha=-1.82+3.73*j/(ns-1)
    edge=.18+.82*min(1,max(0,1.74-abs(alpha))**.74)
    radial=dist*(.826+.0261*level+.0138*h[j])+U(-35,35)
    z=peak*(max(.1,h[j])*edge*(level/7)**1.23+U(-.009,.009))-45
    out.append((-cos(alpha)*radial,sin(alpha)*radial,z))
   rows.append(out)
  M.grid(rows,mat,True);M.finish('西岭 · 第%d重'%(i+1))
 field=[material('平畴%d'%i,c,.89) for i,c in enumerate(['65653d','626838','59603d','726a39','8e7b4f','575933','424936','737348'])]
 m=Mesh()
 for i in range(-38,38):
  for j in range(-36,36):
   if abs(i)<9 and abs(j)<10:continue
   w=U(57,89);d=U(64,92)
   xx=i*90+U(-8,8);yy=j*92
   a0=U(-.043,.054)
   colour=pick(field)
   if max(abs(i),abs(j))>11 or U(0,1)<.46:
    m.box(xx,yy,-.807,w,d,1.57,colour,a0)
    for j0 in [-1,1]:
     m.box(xx+U(-1,2),yy+j0*d*.281,-.457,w*.984,d*.417,.876,pick(field),a0+.016)
    for j0 in [-.36,-.125,.213]:
     m.box(xx+j0*w,yy,-.351,.89,d,.69,field[6],a0+.032)
 m.box(0,0,-6,96500,96500,2,field[1])
 m.finish('城外稻畦')
def hut(M,x,y,a,d,h,m,finish,along=False,lod=0):
 # front elevation faces the courtyard. a,d are half widths
 def pos(i,j,k):return (x-j,y+i,k) if along else (x+i,y+j,k)
 def box(i,j,k,dx,dy,dz,mat):M.box(*pos(i,j,k),dy if along else dx,dx if along else dy,dz,mat)
 o=.48
 box(0,0,h*.5-.21,2*a-o*2,2*d-o*2,h+.42,finish)
 rise=d*U(.41,.585)
 for sign in [-1,1]:
  M.face([pos(sign*(a-o),-d+o,h-.1),pos(sign*(a-o),0,h+rise),pos(sign*(a-o),d-o,h-.1)],timber if finish==wood else finish)
  box(0,sign*(d-.08),h,2*a,.18,.23,ebony)
  for j in range(2):
   def p(i,step):
    return pos(i,sign*d*(1-step),h+rise*(step*.74+step**2*.26)+.042)
   M.face([p(-a,j*.5),p(a,j*.5),p(a,(j+1)*.5),p(-a,(j+1)*.5)],m)
  if lod:
   # A restrained kit of recessed timber screens, wooden infill, eaves and gables.
   # The street elevation can be seen from the water and from the roofs beyond.
   high=lod>1 or abs(x)<330 and -420<y<-140
   box(0,sign*(d-.432),.24,2*a-.85,.19,.65,slate)
   box(0,sign*(d-.466),h*.19,2*a-.793,.172,.133,timber)
   for b0 in [-1,1]:
    box(sign*(a-.456),b0*(d-.509),h*.494,.196,.196,h+.015,ebony)
    if high:
     box(sign*(a-.457),0,h-.109,.183,2*d-.842,.264,ebony)
     box(sign*(a-.419),0,h*.087,.238,2*d-.89,.169*h,slate)
     box(sign*(a-.424),0,h*.665,.144,2*d-.945,.123,timber)
     box(sign*(a-.406),b0*(d-.49)*.53,h*.514,.163,.16,h*1.044,ebony)
     box(sign*(a-.404),b0*(d-.49)*.264,h*.51,.116,(d-.54)*.398,h*.25,dark)
     for s0 in range(5):
      box(sign*(a-.321),b0*(d-.49)*(.081+.096*s0),h*.51,.086,.071,h*.28,timber)
     M.beam(pos(sign*(a-.394),b0*(d-.48),h+.014),pos(sign*(a-.394),0,h+rise),.197,.223,ebony)
   box(sign*(a-.421),0,(h+rise)*.497,.146,.194,h+rise,timber)
   if high:
    box(0,sign*(d-.436),h*.696,2*a-.759,.158,.139,ebony)
    for j1 in range(5):
     w0=(a-.57)*.4;b0=w0*(j1-2)
     if j1==2:
      box(b0,sign*(d-.41),h*.343,w0*.816,.183,h*.68,dark)
      for g1 in [-1,1]:
       box(b0+w0*.263*g1,sign*(d-.346),h*.336,.291*w0,.105,h*.674,timber)
       box(b0+w0*.109*g1,sign*(d-.275),h*.34,.077,.089,h*.685,ebony)
      continue
     box(b0,sign*(d-.449),h*.46,w0*.77,.122,h*.319,dark)
     for k in range(7):box(b0+(k-3)*.116*w0,sign*(d-.352),h*.461,.077,.087,.346*h,timber)
     for u in (.293,.529,.618):box(b0,sign*(d-.326),u*h,w0*.82,.104,.081,wood)
    for j1 in range(int(2*a/.42)):
     u=-a+.23+j1*.42
     M.beam(pos(u,sign*(d+.042),h*.978),pos(u,sign*(d-1),h+.183),.127,.136,timber)
    for j1 in range(round(a*5.2)):
     u=-a+(j1+.5)*2*a/round(a*5.2)
     M.rod(pos(u,sign*(d+.048),h+.03),pos(u,sign*(d-.22),h+.119),.081,m,6)
    box(0,sign*(d-.398),h-.152,2*a-.428,.186,.23,ebony)
   box(0,sign*(d-.56),h*.57,2*a-.88,.19,.16,ebony)
   for i in range(6):box((a-.56)*(i/2.5-1),sign*(d-.54),h/2,.21,.18,h,ebony)
   if lod>1:
    for i in range(round(a*4)):
     u=i/(round(a*4)-1)*2*a-a
     for j in range(2):M.beam(p(u,j*.5),p(u,(j+1)*.5),.082,.067,m)
 box(0,0,h+rise+.104,a*2+.18,.32,.33,m)
 if lod:
  for i in (-1,1):
   box(i*(a-.12),0,h+rise+.25,.26,.34,.42,ebony)
   for side in [-1,1]:
    M.beam(pos(i*(a-.124),.05*side,h+rise+.16),pos(i*(a-.124),d*side,h+.04),.22,.22,m)
def city():
 group('14｜成都里坊')
 R.seed(266);patch=[lime,lime,wood,boards,stone,ebony]
 # Offset rows follow secondary streets. Courtyard layout changes by frontage, depth, orientation and height.
 global citywood
 citywood=[];n0=0;assets=[]
 for lod in range(2):
  unit=[]
  for i in range(26):
   M=Mesh();faceM=pick(patch);tileM=pick(grays)
   side=pick([-1,1]);h=U(3.5,4.95)+(U(1.3,3.1) if i%4==0 else 0)
   hut(M,0,8.3,U(6.77,9.05),U(3.92,5.18),h,tileM,faceM,False,lod)
   if i%5!=4:hut(M,0,-8.9,U(5.45,8.76),U(3.41,4.22),U(2.9,5.5),pick(grays),pick(patch),False,lod)
   for sign in ([side,-side] if i%3==1 else [side]):
    hut(M,sign*6,-.6,4.38,U(2.26,3.08),U(2.85,4.1),pick(grays),faceM,True,lod)
   if i%3!=1:
    M.box(-side*8.2,0,1.28,.34,13,2.9,lime);M.box(-side*8.2,0,2.76,.61,13,.21,tileM)
   if i%5==4:hut(M,-side*3.5,-7.3,4.8,3,3.4,pick(grays),timber,False,lod)
   M.box(0,0,-.19,17.5,25.7,.31,soil)
   unit.append(M.finish('川西合院 · %d'%i,uv=True))
  assets.append(unit)
 M=Mesh()
 # Only model near-city neighbourhoods in detail. The montage does not show
 # a conjectural square city wall, or extend a south-side canal across Chengdu.
 y=-1102
 while y<1220:
  step=U(28.1,37)
  x=U(-1032,-989)
  while x<1038:
   w=U(19.3,24.2);x+=w+(U(4,11) if U(0,1)<.127 else 0)
   yy=y+U(-1.51,1.51)
   if abs(x)<482 and -452<yy<689:continue
   if abs(x)<20 and yy<0 or abs(x)<13 and yy>0:continue
   if abs(yy+58)<9 or U(0,1)<.079:continue
   # A few offset districts retain the old skew; the new north-south axis dominates.
   skew= .0
   if abs(x)>710 and -505<yy<899 or x<-420 and yy>782:
    dx=(abs(x)-710)%172;dy=(yy+515)%194
    if dx<15 or dy<15:continue
    skew=-.435+U(-.034,.031)
   near=abs(x)<624 and -577<yy<754
   a0=pick([0,pi])+skew+U(-.042,.042)
   sc=(w*(.044 if skew else .05),step*(.029 if skew else .0332),U(.785,1.19))
   instance(pick(assets[int(near)]),(x,yy,0),a0,sc)
   if n0%21==1:
    xx=x+cos(a0)*(8.62*sc[0]);ya=yy+sin(a0)*8.5
    if abs(xx)>482 or ya<-452 or ya>689:citywood.append((xx,ya,U(.77,1.6)))
   n0+=1
  y+=step
 # Densities fall toward the surrounding plain. Distant roofs have several scales.
 for i in range(1150):
  x=U(-1521,1587);y=U(-1520,1647)
  if abs(x)<1060 and -1128<y<1249 or U(0,1)<.185:continue
  instance(pick(assets[0]),(x,y,0),pick([0,.12,-.51,pi])+.04*U(-1,1),(U(.96,1.34),U(.81,1.36),U(.94,1.32)))
 # Secondary settlements follow lanes fringed by orchards. Haze and fields
 # overlap the model margin; nowhere does a hard-edged shanty belt meet blank soil.
 for k in range(454):
  x=U(-2771,2585);y=U(-1318,2684)
  if abs(x)<1106 and -1128<y<1245:continue
  rot=pick([-.39,-.43,-.19,.11,.24,.0])+.082*U(-1,1)
  s0=U(.91,1.32)
  for x1 in range(R.randint(3,8)):
   for idx in [-1,1]:
    if U(0,1)<.304:continue
    xx=x+cos(rot)*24*x1-sin(rot)*idx*19;yy=y+sin(rot)*24*x1+cos(rot)*(idx*19+U(-2,2))
    if abs(xx)<1049 and yy<1235:continue
    instance(pick(assets[0]),(xx,yy,0),rot+(.0 if idx<0 else pi)+U(-.143,.143),(s0*.846,U(.73,1.126),U(.83,1.07)))
    if x1%3==1:citywood.append((xx+cos(rot)*11,yy+sin(rot)*11,U(1.09,2.23)))
 for arr in assets:
  for proto in arr:kill(proto)
 # A processional way on which the old palace grid meets commercial lanes.
 for i in range(30):M.box(1.467*sin(i*.502),-436-i*23,-.133,15.31+U(-1.46,.915),24,.283,road,.025*sin(i*.797))
 M.finish('城南夹道 · 土路',uv=True)
 note(n0,'courtyard compounds')
def small_roofs():
 # Covered lateral passages. They link secondary doors, add roof shadows and break up the open courts.
 group('15｜院落回廊')
 m=Mesh()
 def covered(x,y,length,ang,height=3.7,width=3.2,cm=green):
  a=length*.5;h=height;d=width/2
  def pt(u,v,z):return (x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z)
  def box(u,v,z,l,r,h,c):m.box(*pt(u,v,z),l,r,h,c,ang)
  box(0,0,.099,length,width,.27,stone)
  n=round(length/4.21)
  for sign in [-1,1]:
   for j in range(n+1):
    u=a*(j*2/n-1)
    m.rod(pt(u,sign*(d-.34),.15),pt(u,sign*(d-.34),h),.133,pick([redwood,redwood,wood,edgered]),13)
    box(u,sign*(d-.34),.348,.48,.48,.29,stone)
   box(0,sign*(d-.34),h,length,.31,.43,teal)
   for j in range(3):
    def p(side,t):return pt(side*(a+.19),sign*(d+.64)*(1-t),h+.16+.989*t**1.21)
    m.face([p(1,j/3),p(-1,j/3),p(-1,(j+1)/3),p(1,(j+1)/3)],cm)
   box(0,sign*(d+.56),h+.094,length+.38,.21,.22,redwood)
  box(0,0,h+1.182,length+.62,.42,.21,cm)
 for s in [-1,1]:
  for y in [38,112,189,266,333]:
   covered(42*s,y,33,0,U(3.53,4.29),3.93)
  for y in [-143,389]:
   covered(s*160,y+13,62,0,3.6,3.81,pick([green,tile,grays[3]]))
  covered(s*84,-38,84,pi/2,4.3,3.5)
  covered(s*84,224,261,pi/2,4,4.1)
  for y in [-145,-112]:
   for x in [49,70]:covered(x*s,y,23,pi/2,3.55,4.6,green)
 m.finish('联阁与步廊',uv=True)
skyline();city();small_roofs()
