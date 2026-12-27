def embellish():
 # Architectural polychromy. Place ornament in relief on the front purlins.
 def medallion(x,y,z,r,m):
  rod((x,y,z),(x,y-.021,z),r,teal,24)
  for j in range(8):
   a=tau*j/8;ca,sa=cos(a),sin(a)
   face([(x+ca*p*r-sa*q*r,y-.024,z+sa*p*r+ca*q*r) for p,q in [(.1,0),(.49,-.17),(.93,0),(.49,.17)]],m)
  rod((x,y-.024,z),(x,y-.05,z),r*.17,m,12)
 def panel(x,y,z,w,h):
  medallion(x,y,z,h*.39,gold)
  for a in [-1,1]:
   for b in [-1,1]:
    u=x+w*.46*a
    beam((u,y,z+b*h*.34),(x+.51*h*a,y,z+b*h*.34),.023,.024,gold)
    beam((u,y,z+b*h*.34),(u-.35*h*a,y,z),.034,.032,teal)
    beam((x+a*h*.66,y,z+b*h*.32),(x+a*h*.41,y,z),.039,.039,gold)
    for i in range(3):
     p=x+(.222*w+i*.083*w)*a
     beam((p-.21*h*a,y,z),(p,y,z+b*.13*h),.043,.043,teal)
     beam((p+.21*h*a,y,z),(p,y,z+b*.13*h),.043,.043,teal)
 for w,y,z,n,k in [(66,-15,13.36,11,1.2),(45,-99.5,7.1,7,7.1/7),(52,-185.5,8,9,8/7),(12,165.5,4.24,3,4.24/7)]:
  for i in range(n):
   x=w*((i+.5)/n-.5)
   panel(x,y-.303*k,z,w/n,.89*k)
   if w==66:panel(x*.91,y+2.99-.32*k,z+3*k,5.34,.47*k)
   for j in [-1,1]:
    a=x+j*(w/n/2-.08*k)
    for dz,dh,cm in [(-.95,.12,teal),(-.8,.054,gold),(-1.1,.055,gold)]:
     if j==1 or not i:post(a-.08*k*(1 if j<0 else -1),y,z+dz*k,dh*k,.339*k,cm,36)
 for xo in [-21,-14,-6,6,14,21]:
  for z in [1,1.24,6.45,6.58]:
   post(xo,-199,z,.09,.548,teal if z==1.24 else gold,32)
 for x,w,h in [(0,12,10),(-10,8,8.8),(10,8,8.8),(-17.5,7,8),(17.5,7,8)]:
  panel(x,-199.38,h-1,w,.68);panel(x,-199.38,h-2,w,.48)
 for x in [-5,5,-13,13,-20,20]:
  for j in [-1,1]:
   for i in range(2):
    beam((x,-199.39,6.85-i*.19),(x+1.17*j,-199.39,7.97-i*.19),.23,.15,teal if i else gold)
 # Two lateral entrance bays. Leave the central route open.
 for y,W,h in [(-175,52/9,8),(-91,45/7,7.1)]:
  for side in [-1,1]:
   for ix in [1,2,3]:
    x=side*ix*W
    box(x,y,h/2,W-.04,.7,h,red)
    if ix==1:
     for u in [-1,1]:
      xx=x+u*W*.205
      box(xx,y-.4,h*.42,W*.403,.17,h*.82,wood)
      box(xx,y-.47,h*.42,W*.38,.17,h*.794,red)
      for i in range(6):
       for j in range(8):
        px=xx+W*.055*(i-2.5);pz=h*(.1+.09*j)
        rod((px,y-.54,pz),(px,y-.65,pz),.066,gold,10)
      medallion(xx-u*.61,y-.65,h*.39,.28,gold)
     box(x,y-.44,h*.9,W,.39,.66,blue);panel(x,y-.65,h*.9,W,.66)
   box(side*W*.49,y-2,h*.43,.31,4.3,h*.86,red)
   for i in range(7):
    for j in range(7):
     x=side*W*.49;rod((x,y-3.88+i*.57,.7+j*.75),(x-side*.26,y-3.88+i*.57,.7+j*.75),.073,gold)
 for y in [-91,-175]:
  for j in range(-10,11):
   for i in range(-26,26):box(i*.88,y+j*.74,.018,.87,.73,.037,brick)
 for xx,ww in [(0,8),(-24.14,4.5),(24.14,4.5)]:
  for i in range(21):
   z=(i+1)*.16
   box(xx,-17.5-.335-(20-i)*.34,z-.059,ww-.01,.012,.115,stone)
   box(xx,-17.5-.343-(20-i)*.34,z-.017,ww+.013,.066,.036,white)
 for x in range(-34,35):
  box(x,-17.511,1.58,.943,.035,1.49,stone)
 for j in [-1,1]:
  for i in range(6):
   for b in range(4):
    x=j*(6+6*i)+b*.21
    if i<5:box(x,-10.19,8.43,.06,.24,8.95,red)
 for i in range(70):
  a=U(0,tau);x=U(-46,46);y=U(-82,-27);L=U(.047,.148)
  face([(x+L*cos(a+t),y+L*.55*sin(a+t),.037+U(0,.016)) for t in [0,1.2,3.14,5]],pick(leaves[4:]))
 flush('彩画 · 门钉 · 细石作')
embellish()
