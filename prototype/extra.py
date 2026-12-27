def precincts():
 for j in [-1,1]:
  for i in range(3):
   x=j*(34+i*15)
   ground(x-6,x+6,-171,-95,moss,.02)
   for y in range(-164,-93,14):
    copy(pick(T[:4]),x,y+U(-1.8,1.8),0,U(0,6.26),U(.67,1.35))
  for y in [-155,-130,-106]:
   ground(j*47-16,j*47+16,y-1.4,y+1.4,brick,.043)
  for y in [-136,-45,22,96,166,242,321,392]:
   if j==1 and y==166:continue
   x=160*j
   ground(x-54,x+54,y-29,y+18,brick,.014)
   ground(x-3,x+3,y-39,y-6,stone,.031)
   for i in [-1,1]:
    for h in [-1,1]:
     ground(x+28*i-5,x+28*i+5,y-14+9*h-3,y-14+9*h+3,moss,.048)
     copy(pick(T[4:]),x+28*i,y-14+9*h,0,U(0,6.26),U(.71,1.08))
  for y in [-180,-118,-36,39,110,188,268,332,416,475]:
   for i in range(13):
    copy(pick(T[4:]),j*U(249,309),y+U(-20,16),0,U(0,6.27),U(.97,2.13))
  for y in [-70,-60,-50,-40,-30,-20,-10,0]:
   box(60*j,y,0,1.2,9.93,.12,white)
  for x in [43,67]:
   for y in [-262,-283,-328]:
    copy(pick(T[:4]),x*j,y,0,U(0,6),1.62)
 for x in [-19,19]:
  for y in [58,132,200,279,344]:
   box(x,y,2.34,9,2,4.7,wall)
 for y in [58,132,200,279,344]:
  for i in [-1,1]:fence(10*i,y,12,4.4)
 for i in range(4):
  for j in range(-12,13):
   x=j*5.82;y=-17.61+i*.23
   if abs(x)>35:continue
   box(x,y,3.36,.22,.21,.105,white)
 flush('甬道 · 宫苑铺装')
 # miniature stone relief around bridge posts
 for x in [-18,0,18]:
  for o in [-1,1]:
   xx=x+o*(4.3 if not x else 3.35)
   for j in range(27):
    y=-241+38*j/26
    post(xx,y,2.035,.132,.085,white,12)
    for a in [-1,1]:
     box(xx+a*.136,y,1.23,.022,.15,.75,stone)
     box(xx+a*.148,y,1.23,.017,.108,.686,white)
    if j==26:continue
    cy=y+19/26
    for a in [-1,1]:
     box(xx+a*.06,cy,1.08,.023,1.08,.26,stone)
     for k in [-1,1]:
      for l in [-1,1]:beam((xx+a*.075,cy,1.08+.12*k),(xx+a*.075,cy+.47*l,1.08),.035,.03,white)
 for x in [-18,0,18]:
  for j in [-1,1]:
   for i in range(3):
    x1=x+j*(4.51 if not x else 3.56)
    for a in range(8):
     for b in range(2):
      box(x1,-222+(i-1)*12.7+(a-3.5)*1.575,.315+.141*b,.125,1.564,.136,stone if a%2 else white)
 flush('三桥细部')
 # wet stone and leaf litter
 for i in range(490):
  X=U(-36,36);Y=U(-242,-202);a=U(0,6.28)
  if abs(X)<5 or abs(abs(X)-18)<4.1:continue
  L=U(.035,.152)
  face([(X+L*cos(a+t),Y+L*.6*sin(a+t),-2.596+U(0,.008)) for t in [0,1.2,3.14,5]],pick(leaves[4:]))
 flush('河上漂叶')
 # explicit moving concentric wavelets, low amplitude
 for i,(x,y,zz) in enumerate([(155+U(-18,18),170+U(-18,-11),-.248) for j in range(26)]+[(U(-13,-5),U(-240,-213),-2.598) for j in range(32)]):
  for j in [1,.77,.56]:
   for k in range(42):
    face([(r*cos(t*tau/42),r*sin(t*tau/42),h) for r,t,h in [(j,k,0),(j+.018,k,.004),(j+.018,k+1,.004),(j,k+1,0)]],water)
  ob=flush('落雨 · 余波',x,y,zz);start=U(0,40)
  for ax in [0,1]:
   ob.driver_add('scale',ax).driver.expression=f'0.035+((frame+{start})%42)*0.016'
  ob.driver_add('location',2).driver.expression=f'{zz} - 0.000027*max(0,((frame+{start})%42)-24)**2'
precincts()
