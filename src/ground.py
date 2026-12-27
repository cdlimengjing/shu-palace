"""Re-lay the roadway and forecourt in independent, worn elements. Geometry in metres."""
group('24｜街石与丹墀')
R.seed(819307)
bed=np.fromfile(root/'records/bed.f32',np.float32).reshape(361,1537,3)
X0,Y0=21.38,-250.11
def sample_bed(x,y,column=0):
 a=max(.0,min(1535.999,(x-X0)*48))
 d=max(.0,min(359.999,(y-Y0)*48))
 i=int(a);j=int(d);a-=i;d-=j
 return float((1-d)*((1-a)*bed[j,i,column]+a*bed[j,i+1,column])+d*((1-a)*bed[j+1,i,column]+a*bed[j+1,i+1,column]))
def laneZ(x,y):
 if x< -22.04:return .005
 if x<21.91:
  if abs(abs(x)-19.9)<.33 and y<-248.93:return .032
  if y>-242.962:return .004
  return .019+.003*sin(x*.85+y*.55)
 return sample_bed(x,y)-.0016
def courtZ(x,y):
 return .043+.0023*sin(.843*x+1.3*y)+.0031*sin(.37*x-.641*y)-.0029*exp(-((abs(x)-9.1)*1.31)**2)
def roughblock(name,c,age,stonework=0):
 t=Shader(name,c,.702)
 p=t.pos();x,y,z=t.split(p);rnd=t.add('NewGeometry').outputs['Random Per Island']
 s=t.vec('SCALE',t.combine(rnd,rnd),6.235)
 q=t.vec('ADD',t.vec('SCALE',p,.571),s)
 source='rock_pitted_mossy' if stonework!=2 else 'gray_rocks'
 color=t.img(source,q,'diff')
 side=t.remap(t.split(t.add('NewGeometry').outputs['True Normal'])[2],.25,.945,.481,1)
 gris=t.add('RGBToBW');t.connect(gris.inputs[0],color)
 base=t.remap(gris.outputs[0],.028,.357,.459,1.535)
 vein=t.noise(t.vec('MULTIPLY',q,(.913,1.91,2)),2.371,4,.667,.493)
 slab=t.remap(rnd,.026,.988,.762,1.154) if stonework==1 else t.remap(rnd,.01,.936,.673,1.35)
 f=t.op('MULTIPLY',t.op('MULTIPLY',slab,base),t.op('MULTIPLY',side,t.remap(vein,.24,.768,.735,1.18)))
 c1=t.mix(1,c,f,'MULTIPLY')
 split=t.remap(t.noise(q,6.39,5,.591,.123),.521,.742,0,age,True)
 c1=t.mix(split,c1,'514532')
 v=t.noise(p,2.4,4,.63);u=t.noise(p,146,2,.72)
 sand=t.img(source,q,'disp');pore=t.noise(t.vec('MULTIPLY',q,(1.267,4.38,1.37)),37.4,3,.653,.716)
 score=t.op('ADD',t.op('MULTIPLY',sand,.652),t.op('MULTIPLY',pore,.348))
 large=t.bump(score,.556 if stonework==1 else .726,.016)
 t.bump(t.op('ADD',u,t.op('MULTIPLY',split,.65)),.416,.0026,large)
 if stonework==1:
  # The pavement under the gate is sheltered. Restrained patchy dampness, never a continuous gloss.
  awning=t.op('MINIMUM',t.op('ABSOLUTE',t.op('ADD',y,91)),t.op('ABSOLUTE',t.op('ADD',y,175)))
  cover=t.remap(awning,6.88,11,.023,1,True)
 else:cover=t.remap(y,-249.04,-247.74,.06,1,True)
 damp=t.op('MULTIPLY',cover,t.remap(v,.268,.734,.861,.128,True))
 t.set('Base Color',t.mix(damp,c1,'393831'))
 t.set('Roughness',t.mix(damp,t.remap(pore,.25,.77,.574,.894),.431))
 t.set('Specular IOR Level',.351);t.set('Coat Weight',.036);t.set('Coat Roughness',.456)
 return t.m
roughstreet=[roughblock('巷石 · 手凿 %02d'%i,c,.56,2 if i==2 else 0) for i,c in enumerate(['756d5f','83796b','695d50','685f50'])]
roughcourt=roughblock('殿庭 · 青石','817d71',.206,1)
roughcourt2=roughblock('丹陛石 · 新补','989183',.12,1)
roughbridge=roughblock('桥道 · 磨蚀','79786e',.312,1)
mudbank=roughblock('行道 · 黄泥','64513d',.629,2)
oldjoint=roughblock('缝中潮土','615442',.638,2)
def surface_water():
 t=Shader('洼中止水','443f33',.094)
 t.set('Transmission Weight',.72);t.set('IOR',1.333)
 n=t.add('TexImage');n.image=D.images['R0001.png']
 n.image_user.frame_start=1;n.image_user.frame_duration=480;n.image_user.use_cyclic=True;n.image_user.use_auto_refresh=True
 p=t.pos();t.connect(n.inputs[0],t.vec('SCALE',p,1/10.5))
 norm=t.add('NormalMap');norm.space='WORLD';norm.inputs[0].default_value=.153;t.connect(norm.inputs[1],n.outputs[0])
 pattern=t.noise(p,47,3,.641)
 t.bump(pattern,.123,.0005,norm.outputs[0])
 t.set('Roughness',t.remap(t.noise(p,2.22,3,.586),.28,.714,.092,.188,True));return t.m
standing=surface_water()
def chipped(M,points,baseZ,c,wear=.04,depth=.09,rad=.017,dense=False):
 # Clip each corner separately. Fracture and chamfer operate in plan and in profile.
 outline=[];n=len(points)
 for i,(x,y) in enumerate(points):
  a,b=points[i-1];d,e=points[(i+1)%n]
  c1=min(.19,U(.16,1.54)*wear/hypot(a-x,b-y));c2=min(.26,U(.19,1.33)*wear/hypot(d-x,e-y))
  u=U(.012,.988)
  outline.append((x+(a-x)*c1,y+(b-y)*c1))
  if u<.21 and dense:outline.append((x+(a-x)*c1*.61+(d-x)*c2*.74,y+(b-y)*c1*.61+(e-y)*c2*.74))
  outline.append((x+(d-x)*c2,y+(e-y)*c2))
  if dense:
   for j in range(1,5):
    t=.175+j*.146
    outline.append((x+(d-x)*t+U(-.008,.008),y+(e-y)*t+U(-.012,.012)))
 x0=sum(v[0] for v in points)/n;y0=sum(v[1] for v in points)/n
 # Paired concentric rings keep the upper face visually continuous with the chamfer.
 cnt=len(outline);r=len(M.v)
 tilt=U(-.0044,.0042) if dense else U(-.002,.002)
 shear=U(-.005,.005) if dense else U(-.003,.003)
 off=U(-.0023,.0022) if dense else U(-.0014,.0014)
 def top(x,y):
  return baseZ(x,y)+off+tilt*(x-x0)+shear*(y-y0)
 M.v.extend([(x,y,top(x,y)-depth) for x,y in outline])
 for level in ([0,1,2,3,4] if dense else [0,1]):
  start=len(M.v)
  for x,y in outline:
   length=hypot(x-x0,y-y0)
   if level<2:ratio=(rad*U(.58,1.464) if level else 0)/length
   else:ratio=(level-1)/4
   xx,yy=x+(x0-x)*ratio,y+(y0-y)*ratio
   zz=top(xx,yy)-(U(.57,1.379)*rad if not level else U(.0003,.0021) if level==1 else .00029)
   M.v.append((xx,yy,zz))
  M.bridge(start-cnt,start,cnt,c,level>1)
 middle=len(M.v);M.v.append((x0,y0,top(x0,y0)))
 for i in range(cnt):M.poly((start+i,start+(i+1)%cnt,middle),c,True)
def puddlebed():
 # Clip along sub-cell depth contours (threshold in metres). A short meniscus
 # sinks into the actual stone at isolated edges; no staircase cut at cell centres.
 levels=bed[:,:,1].astype(float)
 depth=levels-bed[:,:,0]
 def smooth_pass(a):
  p=np.pad(a,1,mode='edge')
  return .25*a+.125*(p[1:-1,2:]+p[1:-1,:-2]+p[2:,1:-1]+p[:-2,1:-1])+.0625*(p[2:,2:]+p[:-2,2:]+p[2:,:-2]+p[:-2,:-2])
 depth=smooth_pass(smooth_pass(depth))
 lev=smooth_pass(levels)
 score=(depth-.00161)
 score[[0,-1],:]=-.002;score[:,[0,-1]]=-.002
 edge=(1-np.clip(score/.000787,0,1))**2
 level=lev-.00073-.00284*edge-.00059*np.cos(np.arange(1537)*.57)[None,:]*edge
 score=score.ravel();level=level.ravel()
 def pt(i):
  return (i%1537/48+X0,i//1537/48+Y0,float(level[i]))
 def intercept(i,j):
  a=V(pt(i));p=a.lerp(V(pt(j)),float(score[i]/(score[i]-score[j])))
  p.z-=.00274
  return tuple(p)
 wet=score.reshape((361,1537))>0
 jj,ii=np.nonzero(wet[:-1,:-1]|wet[1:,1:]|wet[1:,:-1]|wet[:-1,1:])
 snap={};vertices=[];faces=[]
 def id(a,b=None):
  key=(a,) if b==None else (min(a,b),max(a,b))
  if key not in snap:
   snap[key]=len(vertices);vertices.append(pt(a) if b==None else intercept(a,b))
  return snap[key]
 for p in (jj*1537+ii).tolist():
  sub=[p,p+1,p+1538,p+1537]
  flags=[score[i]>0 for i in sub]
  if all(flags):
   faces.append(tuple(id(i) for i in sub));continue
  tris=((0,1,2),(0,2,3)) if score[p]+score[p+1538]>score[p+1]+score[p+1537] else ((3,0,1),(1,2,3))
  for tri in tris:
   arr=[]
   for k1,a in enumerate(tri):
    h=tri[k1-1]
    if flags[h]!=flags[a]:arr.append(id(sub[h],sub[a]))
    if flags[a]:arr.append(id(sub[a]))
   if len(arr)>=3:faces.append(tuple(arr))
 meshobj('南街 · 浅洼雨水',vertices,faces,[standing],None,True)
def south_route():
 for o in list(S.objects):
  if o.name.startswith(('市面铺石','街沿 · 风扫叶')):kill(o)
 m=Mesh()
 # Curved joints, displaced patch stones and a softer low shoulder at the bank.
 lines=[-249.571,-249.096,-248.493,-247.806,-247.13,-246.299,-245.59,-244.84,-244.14,-243.51,-243.073]
 def bound(j,x):
  return lines[j]+.037*sin(.78*x+j*4.73)+.021*sin(1.83*x+j*1.313)+.046*sin(.234*x+2.42*j)
 for j in range(len(lines)-1):
  x=21.951+U(-.111,.081)
  while x<73:
   L=U(.964,1.586)
   if U(0,1)<.19:L=U(.435,.795)
   y1,y2=bound(j,x),bound(j+1,x)
   if (j in [0,9] and U(0,1)<.568) or (41.87<x<43.18 and j in [0,1]) or (28<x<38 and j==8 and U(0,1)<.28):
    x+=L;continue
   y3,y4=bound(j,x+L),bound(j+1,x+L)
   g=U(.008,.023);w=U(.011,.043)
   q=[(x+w,y1+g),(x+L-w,y3+g*.663),(x+L-w,y4-g),(x+w,y2-g*.913)]
   chipped(m,q,laneZ,pick(roughstreet if j<=2 or j>7 else [roughstreet[0],roughstreet[1],roughstreet[0],roughstreet[3]]),U(.026,.138),.068,U(.012,.036),x<56)
   x+=L
 m.finish('南街 · 补凿条石')
 m=Mesh()
 # Compacted soil beds the rock and accumulates in joints. Pinch a continuous channel next to the stoops.
 pts=[]
 for j in range(70):
  row=[]
  for i in range(401):
   x=21.517+i*.13;y=-250.078+j*.106
   z=laneZ(x,y)-U(.005,.0115)-.026*exp(-((y+249.337)/.087)**2)
   row.append((x,y,z))
  pts.append(row)
 m.grid(pts,oldjoint,True)
 for j in range(89):
  m.box(22.5+.633*j,-249.39,.061,.611,.31,.131,stone)
  if j%5!=0:m.box(22.5+.633*j,-249.09,.026,.617,.26,.084,slate)
 for i in range(1331):
  x=U(22,55)
  j=pick([0,1,1,2,3,4,5,6,7,8,8,9,9,9,9,10])
  y=bound(j,x)+U(-.037,.037)
  z=laneZ(x,y)
  r=U(.006,.047) if j>7 or j<2 else U(.004,.019)
  m.ball((x,y,z-.012),(r,r*U(.466,.93),r*U(.34,.764)),pick([stone,oldstone,mudbank,oldjoint,slate]),6,3)
 m.finish('南街 · 填缝与修补',uv=True)
 if 'dry' not in args:puddlebed()
 # Caught leaves, broken pastry straw, granular mud and damp banks.
 m=Mesh()
 for i in range(691):
  x=U(23.6,52.3);y=pick([U(-248.93,-247.43),U(-243.756,-243.069),U(-248.124,-243.114)])
  if i%3==2:y=bound(pick([2,3,7,8,9]),x)+U(-.04,.04)
  z=laneZ(x,y)
  r=U(.004,.044);a=U(0,tau)
  if i%3:
   curveleaf(m,(x,y,z+.002),r*3.26,r*.694,a,U(-.093,.036),pick(tawny),.076,4,.078,.354,U(-.15,.15))
  else:m.rod((x,y,z+.001),(x+.138*cos(a),y+.138*sin(a),z+.008),U(.00047,.00124),pick([reed,twine,wood]),4)
 for i in range(156):
  x=U(22.4,53);j=pick([1,1,2,3,5,6,7,9,9,9]);y=bound(j,x)
  z=laneZ(x,y)
  for r in range(6):curveleaf(m,(x+U(-.061,.063),y,z-.019),U(.034,.144),U(.00243,.00651),U(0,tau),U(.413,1.484),pick(fresh),0,5,.659)
 m.finish('南街 · 落叶泥草',uv=True)
def ditch():
 m=Mesh()
 for x in [-1,1]:
  for j in range(34):
   y=-250.9-j*3.91
   m.box(x*19.9,y,-.022,.688,3.89,.094,slate)
   for i in range(11):
    if i==5:continue
    m.box(x*19.9,y+(i-5)*.351,.008,.684,.288,.047,oldstone)
  # Stone channel covers wear at different rates and stop at lateral alleys.
 m.finish('路沟与道牙',uv=True)
def square():
 # Remove only the earlier rectangles that are being replaced. Preserve stone structures and stairways.
 me=D.objects['宮垣 · 内外城及三桥'].data
 bm=bmesh.new();bm.from_mesh(me)
 cut=[]
 for f in bm.faces:
  if me.materials[f.material_index]!=brick:continue
  p=f.calc_center_median()
  if -88.8<p.y<-24.93 and abs(p.x)<49 and -.006<p.z<.044:cut.append(f)
  if -241.001<p.y<-202.99 and .35<p.z<.62:cut.append(f)
 bmesh.ops.delete(bm,geom=cut,context='FACES');bm.to_mesh(me);bm.free()
 # Widths of the formal way are more regular; block lengths and joints still vary.
 m=Mesh()
 for x in [-18,0,18]:
  half=4.31 if x==0 else 3.369;count=10 if x==0 else 8
  for j in range(44):
   y=-241+j*38/44
   gaps=[-half]+[-half+2*half*k/count+U(-.23,.23) for k in range(1,count)]+[half]
   for k in range(count):
    a=x+gaps[k]+.008;q=x+gaps[k+1]-.008;e=.011
    pts=[(a,y+e),(q,y+e),(q,y+.856),(a,y+.856)]
    chipped(m,pts,lambda x,y:.563+.003*cos(y*1.72),roughbridge,U(.011,.046),.096,U(.007,.016),False)
 m.finish('三桥 · 错缝桥面')
 m=Mesh()
 for yi in range(84):
  y=-88.782+yi*.7642
  x=-48.7
  while x<48.81:
   w=pick([1.241,1.155,1.216,1.08,1.18,1.295])
   if U(0,1)<.064:w*=.576
   gap=U(.003,.013)
   pts=[(x+gap,y+.007),(x+w-gap,y+.008),(x+w-gap,y+.756),(x+gap,y+.757)]
   chipped(m,pts,courtZ,roughcourt if U(0,1)<.954 else roughcourt2,U(.006,.044),.077,U(.0035,.0161))
   x+=w
 m.finish('丹墀 · 青石错缝')
 m=Mesh()
 m.box(0,-56.821,.0114,97.991,64,.049,oldjoint)
 m.finish('丹墀 · 土床')
 m=Mesh()
 # Flagged approach to the bridges, interrupted by earthen shoulders.
 for j in range(54):
  y=-288.89+j*.9011
  # Paths widen in stages at the three bridgeheads. Mud covers part of the shoulder.
  widths=[(7.68,7.96),(8.19,7.63),(8.39,8.81),(11.18,9.83),(11.27,10.57),(13.71,14.01),(16.28,15.83),(18.56,18.59),(20.87,21.16),(21.93,21.94)]
  idx=sum(j>=k for k in [5,11,14,19,21,25,27,30,33])
  a,b1=widths[idx]
  damp=1 if j<36 else .18
  x=-a+damp*(.613*sin(.671*j)+U(-.41,.4))
  rt=b1+damp*(.571*cos(.922*j)+U(-.33,.42))
  while x<rt-.182:
   w=min(rt-x,U(.882,1.857))
   if rt-x-w<.267:w=rt-x
   g=U(.009,.031)
   pts=[(x+g,y+.017),(x+w-g,y+.017),(x+w-g,y+.876),(x+g,y+.881)]
   margin=min(x+a,rt-x-w)
   washed=(margin<U(.51,2.76) and j<36)
   stone0=pick([mudbank,oldjoint,roughstreet[2],roughbridge]) if washed else roughbridge if U(0,1)>.087 else roughstreet[0]
   chipped(m,pts,lambda a,b:.020+.003*sin(a*.85+b*.55)-(.006 if washed else 0),stone0,U(.02,.069),.056,U(.009,.025))
   x+=w
  if j<36:
   for s,ed in [(-1,-a),(1,rt)]:
    for i in range(19):
     t=U(-.283,1.35)
     m.ball((ed+s*t,y+U(.024,.861),U(-.003,.007)),(U(.02,.155),U(.03,.17),U(.009,.034)),pick([mudbank,oldjoint,roughstreet[3]]),6,3)
 m.finish('金水河外 · 驰道',uv=True)
 # Shallow pools collect at lower parts of the court. Broken reflections only in low spots.
 if 'dry' not in args:
  m=Mesh()
  for j in range(208):
   x=U(-40,30);y=U(-82,-25.8)
   r=U(.232,1.76)
   if courtZ(x,y)>.043:continue
   z=.040+U(-.0008,.001)
   k=len(m.v)
   for t in arange(35):
    d=r*(1+.216*sin(3*t+j)+.197*cos(5*t+j*.456)+U(-.081,.081))
    m.v.append((x+cos(t)*d,y+sin(t)*d*.655,z))
   m.poly(tuple(range(k,k+35)),standing)
  if m.f:m.finish('丹墀 · 局部浅洼')
def environmental_wear():
 # Revise the base varnish, including the actual diffuse response before any coating.
 t,old=alter(red);p=t.pos();x,y,z=t.split(p)
 base=old('Base Color');grain=t.noise(t.vec('MULTIPLY',p,(12,12,1.5)),3.27,6,.65,.193)
 age=t.noise(p,.372,4,.681)
 dry=t.remap(age,.23,.72,.12,.79)
 fade=t.mix(t.op('MULTIPLY',dry,.42),base,'7c4132')
 fade=t.mix(t.remap(grain,.34,.813,0,.216),fade,'4a281e')
 ground=t.op('MINIMUM',t.op('ABSOLUTE',t.op('SUBTRACT',z,3.89)),z)
 footer=t.op('MULTIPLY',t.remap(ground,.0,.882,.607,.0),t.remap(grain,.16,.66,.34,1))
 t.set('Base Color',t.mix(footer,fade,'462b1e'))
 t.set('Roughness',t.op('MAXIMUM',old('Roughness'),t.remap(t.op('ADD',grain,dry),.294,1.643,.467,.763)))
 t.set('Specular IOR Level',.238);t.set('Coat Weight',.024);t.set('Coat Roughness',.492)
 top=t.noise(t.vec('MULTIPLY',p,(4.72,4.72,1.157)),32,4,.573)
 t.bump(top,.353,.0028,t.bs.inputs['Normal'].links[0].from_socket)
 for m in [brick,road,stone,white,wood,ebony,timber,boards]:
  t,old=alter(m)
  rough=old('Roughness')
  t.set('Roughness',t.op('MAXIMUM',rough,.534 if m in [timber,wood,ebony,boards] else .454))
  t.set('Specular IOR Level',.254);t.set('Coat Weight',.018 if m in [road,brick] else .0);t.set('Coat Roughness',.288)
 for m in [wall,teal,blue,paint,edgered,redwood]:
  t,old=alter(m)
  t.set('Roughness',t.op('MAXIMUM',old('Roughness'),.52));t.set('Specular IOR Level',.264)
south_route();ditch();square();environmental_wear()
