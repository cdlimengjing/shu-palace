"""Scatter by habitat, slope, trampling and moisture. Each tuft has bent, keeled
blades and its own silhouette. The three mow heights are naturally mixed."""
def verges():
 R.seed(877139)
 group('31｜岸边与林下')
 # Reuse physically shaded leaf and twig material, keep prototypes light.
 palette=[D.materials.get('叶脉 · '+str(i)) for i in range(12)]
 palette=[m for m in palette if m]
 fresh=palette[:7]+palette[10:]+palette[1:6]
 tawny=palette[6:10]
 stem=D.materials.get('青枝细梗') or fresh[2]
 pale=D.materials.get('花药') or tawny[0]
 white=D.materials['莲衣 · 5'] if D.materials.get('莲衣 · 5') else D.materials['皮纸']
 soil=D.materials.get('行道 · 黄泥')
 bark=D.materials.get('香樟树皮')
 notes=[]
 def thicket(i,size):
  M=Mesh();p=U(.0,tau);pitch=U(.55,1.1)
  for j in range(33 if size<2 else 19):
   a=2.399*j+p;d=U(0,.306)**.95
   start=V((d*cos(a),d*sin(a),-.012))
   h=U(.071,.21)*pitch*(1.0,.736,1.955,1.15)[size]
   c=pick(fresh if j%19 else tawny)
   for k in range(R.randint(4,9)):
    ang=U(0,tau);L=h*U(.71,1.33);r=U(.0023,.0081)*[1.,1.7,1.3,1.86][size]
    u=L*V((cos(ang),sin(ang),0));v=r*V((-sin(ang),cos(ang),.011))
    q=start+U(.0,.085)*u;w=U(.38,.91);angvel=U(-.51,.51)
    mid=q+u*.22+V((0,0,L*w*.691));end=q+u*U(.331,1.12)+V((0,0,L*w))
    if k%4==1:end.z*=.486
    base=len(M.v)
    M.v.extend([tuple(t) for t in (q-v,q+v,mid-v*.82,mid+v*.82,end+v*angvel)])
    M.poly((base,base+1,base+3,base+2),c,True);M.poly((base+2,base+3,base+4),c,True)
   if j%5==i%5 and size!=1:
    t=start+V((.032*cos(a),.036*sin(a),h*1.36))
    v=t+V((.017*cos(a),.017*sin(a),h*.233))
    M.tube((start,t,v),(.00153,.00109,.00071),stem,4,False)
    if size==2 and j%2:
     M.rod(t,v,.0064,pick(tawny),5,.0016)
    else:
     for k in range(4):
      a2=a+1.566*k
      M.ball(v+V((.005*cos(a2),.005*sin(a2),.001)),(.005,.004,.0027),white if i%3 else pale,4,3)
  return breeze(M.finish('草汀 · '+str(i)),U(.019,.046) if size==2 else U(.012,.026),U(1.22,2.34),1.35)
 protos=[[thicket(i,k) for i in range(5 if k!=3 else 3)] for k in range(4)]
 def patch(x,y,z,s,typ=0,bend=1.):
  if -243<y<-241:
   z=.062
   s*=1.237
   bend*=1.928 if y>-242.46 else 1.173
  if y>210 and -0.24<z<.02:
   bend*=1.383;s*=1.261
  p=pick(protos[typ]);a=U(0,tau)
  sx=s*U(.84,1.23);sy=s*U(.81,1.27);sz=s*bend*U(.611,1.27)
  o=instance(p,(x,y,z),a,(sx,sy,sz),name='岸草' if y<0 else '苑草')
  notes.append((round(x,3),round(y,3),round(s,3),typ))
 # Pond margin. Wet meadow and low weeds invade the earth between the large stones.
 wc=D.objects['回池 · 水道与桥'];C.view_layer.update();back=wc.matrix_world.inverted()
 from mathutils.bvhtree import BVHTree
 garden=BVHTree.FromPolygons([v.co for v in wc.data.vertices],[p.vertices[:] for p in wc.data.polygons])
 def open0(x,y):
  if abs(x-147.)<2.2 and y<256:return False
  hit,n,i,dt=garden.ray_cast(back@V((x,y,1.74)),V((0,0,-1)),1.87)
  if hit is None or i is None or i<0:return False
  return wc.data.materials[wc.data.polygons[i].material_index].name.startswith('苑囿 · 苔地')
 # Euclidean habitat zones, heterogeneous gaps and sheltered mounds around tree bases.
 for centx,centy,spanx,spany,N in [(163.4,246.91,47.8,11,2424),(163,235.2,62,13.2,761),(191,272,8,42,364),(150,300,59,8,421),(121,278,5,33,118),(133.4,249.9,15,5,218)]:
  for j in range(N):
   x=centx+U(-.5,.5)*spanx;y=centy+U(-.5,.5)*spany
   if not open0(x,y):continue
   d=.76+.213*sin(x*.894+cos(y*1.11))+.189*cos(1.518*y+.45*x)
   if U(0,1.0)>d+.147:continue
   patch(x,y,-.003,U(.832,1.611),pick([0,0,1,2,3]),max(.39,d*1.13))
 for name,x,y,sx,sy,sz,alpha,kind in json.loads((root/'records/planting.json').read_bytes()):
  if not (119<x<211 and 222<y<304):continue
  for j in range(19):
   a=alpha+2.39*j;d=U(.31,1.682);xx=x+d*cos(a);yy=y+d*sin(a)
   if open0(xx,yy):patch(xx,yy,-.004,U(.58,1.18),pick([2,2,0,3]),1.314)
 # Clover-like leaflets, low sprays, climbing undergrowth and dry straw at the soil edge.
 M=Mesh()
 for j in range(1322):
  x=U(22.857,53.27);y=U(-242.721,-241.697)
  a=U(0,tau);d=U(.0,.257);f=.69+.24*sin(x*3.295)+.213*cos(y*7.-x)
  h=U(.079,.429)*f
  p=V((x,y,.057));r=V((d*cos(a),d*sin(a),h))
  if j%4==2:
   M.tube((p,p+r*.67+V((0,.026,.058)),p+r),(.0027,.0017,.001),stem,4)
   for i in range(7):
    ps=p+r*(.29+.112*i)+V((0,.017,.027*sin(i*.536)))
    for q in range(3):curveleaf(M,ps,.064,.024,a+q*tau/3+i*2.398,U(-.51,.56),pick(fresh),U(-.58,.48),5,.331,.421)
  else:
   for k in range(7):
    a+=2.4
    curveleaf(M,p+V((U(-.037,.033),U(-.03,.031),.004)),U(.143,.468)*f,U(.005,.024),a,U(.31,1.48),pick(fresh if k%6 else tawny),U(-.615,.648),7,.912,-.281,U(-.248,.24))
 coast=breeze(M.finish('岸草 · 交错的长叶',(0,0,0)),.041,1.922,.76)
 # Riverbank. Keep the stone kerb and the main walking line free of tuft centres.
 for side in (-1,1):
  for j in range(556 if side==1 else 174):
   x=side*U(23.08,66.5 if side==1 else 84);y=U(-242.793,-241.61)
   den=.865+.19*sin(.829*x)+.216*cos(2.33*x+.8*y)
   if U(0,1)>den+.061:continue
   patch(x,y,.043,U(.426,1.07),pick([0,0,1,2,3]),(1.12 if y>-242.42 else .78)*den)
  for x0 in ([24.2,27.3,30.06,32.62,36.161,39.52,42.76,45.44,49.136,52.7,57.1,61.7] if side>0 else [25,37,40,51,56]):
   for j in range(11):
    patch(side*(x0+U(-.528,.533)),U(-242.683,-241.76),.045,U(.526,1.129),pick([3,2,2,1]),1.31)
  for j in range(122):
   x=side*U(22.27,61.21)
   patch(x,U(-240.83,-240.467),-2.594,U(.89,1.6),2,U(1.17,1.73))
  for j in range(126):
   x=side*U(24.92,89.)
   patch(x,U(-202.84,-202.16),.003,U(.893,1.711),pick([0,2,3]),1.33)
 # Stone joint weeds never cover the central foot traffic. Reeds, stray seed and a few brown fronds.
 for k in range(153):
  x=U(22.5,53.5);y=pick([-242.968,-248.937,-249.205])
  if 38<x<41.13 and y<-248:continue
  patch(x,y+U(-.071,.051),.031,U(.132,.421),pick([0,0,1,3]),.988)
 # Lower plants at the foot of the road walls. Irregular cuts at alleys keep foot traffic clear.
 for s in [-1,1]:
  for x0,y0,h,w,n in [(49,-54,68,2.5,177),(55,-56,108,5.4,193),(27,-188,10.9,8.3,105),(51,-171,7.1,38,100),(21,-311,107,1.49,157),(18.91,-316,98,.91,74),(34.7,-362,72,3.7,66)]:
   for j in range(n):
    v=y0+U(-.5,.5)*h;xx=x0+U(-.5,.5)*w
    if 25<xx<47 and v<-252 and min(abs(v+u) for u in (272,305,342,375))<5:continue
    patch(s*xx,v,.0 if xx>21 else .008,U(.737,1.89),pick([0,0,1,2,2,3]),1.1)
 # Quiet lee at three of the inner banks, reeds rooted below the waterline.
 for k in range(174):
  x=U(123.3,186.91)
  if abs(x-147)<3 or 160<x<166.1:continue
  patch(x,254.51+U(-.079,.53),-.252,U(.63,1.183),2,1.19)
 for o in [o for row in protos for o in row]:kill(o)
 (root/'records/verges.json').write_text(json.dumps(notes,separators=(',',':')))
 note('Moisture patches',len(notes))
verges()
