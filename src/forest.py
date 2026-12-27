"""The plantation is a series of individual planting sites and loose groups.
Keep large trunks out of gates, beds of the canals, paving and along building footprints."""
def cypress(index):
 m=Mesh();height=U(8.1,13.51);angle=U(0,tau);dx=U(.12,.47)*cos(angle);dy=U(.13,.48)*sin(angle)
 def centre(t):return V((dx*t*t+.123*sin(t*6.1)*t,dy*t+.251*t**3,height*t-.173))
 m.tube([centre(j/14) for j in range(15)],[.309*(1-j/15)**1.213+.018 for j in range(15)],bark3,9,True)
 shade=pick([fol[1],fol[2],fol[4],fol[5],fol[10]])
 for j in range(89):
  t=U(.172,.959);p=centre(t);a=j*2.3972;rad=U(.088,.215)*height*(1-t)**.56
  u=V((cos(a),sin(a),.0));side=V((-sin(a),cos(a),0))
  v=p+rad*u+V((0,0,U(.35,1.15)*(1.6-t)))
  q=(p+v)*.5-V((.0,.0,.14));m.tube([p,q,v],[.044,.023,.006],bark3,4,False)
  for i in range(15):
   l=q.lerp(v,U(-.39,1.1));w=U(-.63,.63)
   tint=pick([shade,shade,fol[4],fol[10],fol[1],fol[0]])
   b0=l+side*w+u*U(.04,.31)+V((0,0,U(.154,.749)))
   for k in range(4):
    a0=U(0,tau);c=b0+V((cos(a0)*.256,sin(a0)*.256,.247))
    m.face([l,b0-u*.179,c,b0+u*.179],tint,True)
 return m.finish('侧柏 · '+str(index))
run('occupancy')
def plant_trees():
 group('16｜林木')
 detail='fast' not in args
 far=[tree_proto(0,j in (1,9,14)) for j in range(16)]
 pines=[cypress(j) for j in range(5)]
 medium=[tree_proto(1,j==3) for j in range(6 if detail else 2)]
 close=[tree_proto(2,False) for j in range(3)] if detail else medium
 willows=[tree_proto(1,False,True) for j in range(3)] if detail else medium
 bodhi=[];logs=[];cells={}
 def place(proto,x,y,s,z=-.055,forced=False,dna=0):
  if not forced:
   if treeblock(x,y):return
   if (-241<y<-203 and abs(x)<287) or (458<y<484 and abs(x)<287) or (263<abs(x)<287 and -203<y<458):return
   if any(x0-1<x<x1+1 and y0-1<y<y1+1 for x0,x1,y0,y1 in pools):return
   if abs(x)<31 and -430<y<-171 or abs(x)<7 and 440<y<695:return
   if 90<abs(x)<289 and abs(y+58)<6.1 or abs(x)<25 and -101<y<-81:return
   if abs(abs(x)-160)<4.6 and -97<y<122:return
   if x>0 and 144<x<150 and 105<y<359:return
   if abs(x)<54 and -65<y<-17:return
   if abs(x)<85 and min(abs(h-y) for h in [58,132,200,279,344])<2:return
   if 86<abs(x)<240 and min(abs(h-y) for h in [-91,59,115,358])<2:return
   if min(abs(abs(x)-v) for v in [88,240,460])<2 and -175<y<435:return
  i,j=floor(x/4),floor(y/4)
  if not forced:
   for a in [-1,0,1]:
    for b1 in [-1,0,1]:
     if any(hypot(xx-x,yy-y)<1.16*(s+ss) for xx,yy,ss in cells.get((i+a,j+b1),[])):return
  cells.setdefault((i,j),[]).append((x,y,s))
  scale=(s*U(.826,1.17),s*U(.871,1.126),s*U(.889,1.146))
  yaw=U(0,tau);tilt=U(-.052,.052)
  if dna:yaw=dna;tilt=.012
  o=instance(proto,(x,y,z),(tilt,U(-.034,.038),yaw),scale)
  logs.append([o.name,round(x,3),round(y,3),round(scale[0],3),round(scale[1],3),round(scale[2],3),round(yaw,3),o.data.name])
  return o
 # The close trees all have independent branch skeletons within a view.
 key=[(42.96,-248.77,1.032,close[0],.056,.686),(26.08,-241.825,1.34,willows[0],.071,2.238),
      (-30.4,-241.825,1.23,willows[1],.055,3.03),(27,-202.23,1.129,willows[-1],.008,.03),
      (65,-244.5,1.36,close[1],.026,3.26),(123.8,149.57+GN,1.259,willows[1],.013,.953),
      (129.7,145.77+GN,1.06,close[1],.01,2.93),(138.73,144.68+GN,.93,medium[1],.008,1.461),
      (169.5,145.6+GN,1.279,willows[-1],.024,.861),(177.75,146+GN,1.28,medium[-1],.008,2.86),
      (190.6,153.5+GN,1.387,close[-1],0,1.86),(184,195+GN,1.613,medium[1],-.006,1.119),
      (121.3,175+GN,1.18,willows[0],-.016,3.272),(144.77,194.56+GN,1.19,close[0],.012,4.229),
      (159.2,200+GN,1.361,medium[0],.004,2.871)]
 for x,y,s,p,z,a in key:place(p,x,y,s,z,True,a)
 if detail:
  # A survey mesh is used three times only, separated by cuts and sight lines.
  for x,y,s in [(47.98,-241.735,.94),(-23.7,-201.09,1.18),(162.14,145.62+GN,.91),(190.71,177.44+GN,1.614)]:
   o=scan('tree_small_02',(x,y,.008 if y<0 else -.05),(s*.911,s*1.09,s),name='小乔木')
   logs.append([o.name,x,y,s*.911,s*1.09,s,o.rotation_euler.z,o.data.name])
 R.seed(24771)
 for x,y,w,d,n,sc in treePlots:
  prev=None;typ=pines if (y<-265 and abs(x)<271) or (abs(x)<86 and -179<y<430) else far
  for k in range(n):
   if prev and U(0,1)<.383:
    a=U(0,tau);r=U(1.8,5.1);xx,yy=prev[0]+r*cos(a),prev[1]+r*sin(a)
    if abs(xx-x)>w/2 or abs(yy-y)>d/2:continue
   else:xx=x+U(-.5,.5)*w;yy=y+U(-.5,.5)*d
   prev=(xx,yy)
   sz=sc*U(.609,1.571)
   t=medium if abs(xx)<85 and -188<yy<40 and U(0,1)<.47 else (typ if U(0,1)<.67 else far)
   place(pick(t),xx,yy,sz,-.034)
 # A progression of individual trees, clumps and clear stretches, leaving stairs and gate axes free.
 for sign in (-1,1):
  for n in range(53):
   x=sign*U(28.3,259)
   if abs(x-27)<5:continue
   place(pick(medium if abs(x)<87 else far),x,U(-202.34,-195.3),U(.619,1.46),-.032)
   if x<-35 or x>89:place(pick(far),x,U(-242.61,-241.69),U(.72,1.48),.038)
  for y in [-76,-16,10,31,94,122,174,256,293]:
   for n in range(R.randint(1,3)):
    x=sign*(55+U(-2.7,1.21))
    place(pick(medium if y<33 else far),x,y+U(-4.81,3.41),U(.8,1.45),-.031)
  for j in range(86):
   x=sign*U(32,444);y=U(-418,-262)
   if abs(x)<49 or abs(x)<317 and y<-274:continue
   place(pick(far),x,y,U(.82,1.27))
  for i in range(24):
   xx=sign*U(61,230);yy=U(-125,-96)
   if abs(xx)<89 or abs(abs(xx)-133)<9 or abs(abs(xx)-186)<9:continue
   place(pick(far),xx,yy,U(.684,1.215))
  for i in range(161):
   xx=sign*U(91,229);yy=U(145,356)
   if 122<abs(xx)<189 and 252<yy<299 or abs(abs(xx)-197)<4 and 237<yy<308:continue
   if abs(xx)>103 and abs(xx)<144 and 201<yy<224:continue
   if abs(xx)>120 and abs(xx)<189 and 331<yy<355:continue
   place(pick(medium if xx>0 and i%4==2 else far),xx,yy,U(.619,1.56))
 # A few garden trunks cast shadows into the water through the afternoon.
 for x,y,s in [(167.55,193.86,1.48),(185,201.5,1.306),(119,168.8,1.15),(123.6,180.6,1.12),(176.8,140,1.38),(163.29,196.65,1.205),(143.88,144.63,1.08)]:
  place(pick(medium),x,y+GN,s)
 for x,y,s in citywood:place(pick(far),x,y,s)
 # Group additional broad-leaved trees around large service courtyards and not in the roads.
 for side in (-1,1):
  for i in range(461):
   x=U(306,453) if i%2 else U(70,451);y=U(-400,644) if i%2 else U(508,648)
   if abs(y+58)<9 or abs(y-511)<5:continue
   for k in range(R.randint(1,4)):
    place(pick(far),side*(x+U(-4.53,4.16)),y+U(-3.221,3.963),U(.714,2.11))
  for i in range(158):
   x=U(49,450);y=U(-415,-251)
   if 53<x<261 and -383<y<-272 or 92<x<285 and -407<y<-356 and side>0:continue
   place(pick(far),x*side,y,U(.861,1.948))
 for j in range(2925):
  x=U(-1299,1236);y=U(-1209,1379)
  if abs(x)<477 and -448<y<685 or abs(x)<23:continue
  for i in range(1+int(U(0,1)<.46)*2):
   place(pick(far if U(0,1)<.93 else pines),x+U(-4,4),y+U(-5,5),U(.997,2.08))
 for o in set(far+medium+close+willows+pines):kill(o)
 note('planted',len(logs),'tree positions')
 (root/'records/planting.json').write_text(json.dumps(logs,ensure_ascii=False),encoding='utf8')
plant_trees()
