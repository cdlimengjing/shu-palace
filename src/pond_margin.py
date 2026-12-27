"""Eastern enclosure, late-season margins, materials matched to the bridge shots.
The original water bed is retained. Scatter in surveyed wet or dry zones only."""
import ast
from mathutils.bvhtree import BVHTree
def margin():
 R.seed(923601)
 margin=group('47｜回池 · 北岸蓼汀')
 from collections import Counter
 stats=Counter()
 mt=D.materials
 wc=D.objects['回池 · 水道与桥']; C.view_layer.update()
 back=wc.matrix_world.inverted()
 garden=BVHTree.FromPolygons([v.co for v in wc.data.vertices],[p.vertices[:] for p in wc.data.polygons])
 def roof(x,y):
  pt,n,i,dt=garden.ray_cast(back@V((x,y,4.61)),V((0,0,-1)),4.97)
  if pt is None or i is None or i<0:return ('',-9)
  return wc.data.materials[wc.data.polygons[i].material_index].name,(wc.matrix_world@pt).z
 def wet(x,y,r=.38):
  if not (123.2+r<x<186.8-r and 254.2+r<y<295.8-r):return False
  if 144.4-r<x<165.6+r and 267-r<y<283+r:return False
  if 145-r<x<149+r and y<268+r:return False
  if 171-r<x<179+r and (y>292.29-r or y<257.76+r):return False
  if 132.94-r<x<137.06+r and (y>293.68-r or y<256.37+r):return False
  return roof(x,y)[1]<-.252
 def avail(x,y):
  if x<111.4 or x>197 or y>319.91 or y<255:return None
  if abs(x-147)<2.1:return None
  kind,z=roof(x,y)
  if kind.startswith('苑囿 · 苔地') and -.09<z<.05:return z
 def palette(name,n):return [mt[name+str(i)] for i in range(n)]
 shade=palette('叶脉 · ',12)
 waters=palette('荷面 · ',8)
 straw=mt['漂枝']
 stalk=mt['藕梗']
 ochre=mt['莲实']
 vein=mt['荷脉 · 浅蜡']
 ns=dict(globals())
 ns.update(lotuscolours=palette('莲衣 · ',6),duckcolors=palette('萍 · ',6),ochre=ochre,
   pollen=mt['花药'],drip=mt['雨珠 · 叶上'],lotstem=stalk,Uidx=R.randint)
 for script,names in [('greenery',['breeze','curveleaf']),('aquatic',['waveZ','afloat','weed','lotus'])]:
  tree=ast.parse((root/('src/'+script+'.py')).read_text(encoding='utf8'))
  tree.body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names]
  exec(compile(tree,script,'exec'),ns)
 def variations(name):return [m for m in D.meshes if m.name.startswith(name)]
 grass=variations('草汀 · ')+variations('苑草 · 荫生')
 shrubs=variations('scan.shrub');ferns=variations('scan.fern')
 stones=variations('scan.rock_moss')
 rush=variations('蒲苇')
 assert min(map(len,[grass,shrubs,ferns,stones,rush]))>0
 # Width and height of each stem change with shade and the distance to the bank.
 # New blades are real surfaces with radial folds, shallow cups, split margins and seed pods.
 def leaf(age):
  M=Mesh();twist=U(.0,tau);high=U(.126,.51) if age!=0 else U(.009,.03)
  rad=U(.164,.313) if age!=2 else U(.107,.231)
  if age==3:rad=U(.068,.121)
  tip=V((0,0,high));pose=U(-.058,.056) if age==0 else U(-.749,.742)
  if age==2:pose=U(.602,1.21)
  bend=Euler((pose,U(-.034,.051) if not age else U(-.381,.351),twist)).to_matrix()
  M.tube([(-.13,.051,-.76),(-.116,.02,-.177),(-.044,.016,high-.21),(0,0,high)],[.009,.0084,.006,.0047],stalk,6,False)
  if age==3:
   M.lathe(tuple(tip),[(.0062,-.017),(.013,.0001),(.036,.021),(.041,.031),(.041,.041),(.037,.044)],pick([stalk,ochre,straw]),13,bend)
   for i in range(12):
    r=.0284*sqrt(i/12.)
    M.ball(tip+bend@V((r*cos(i*2.399),r*sin(i*2.399),.044)),.0053,pick([straw,ochre]),5,3)
  else:
   c=waters[pick([0,1,3,4,2,0,7,4,3,4])] if age!=2 else pick(waters[5:])
   phase=U(0,tau);cup=U(.058,.157) if not age else U(.171,.441)
   curl=.253 if age==2 else .069
   div=32;T=[]
   for j in range(8):
    u=max(.0002,j/7);row=[]
    for a in arange(div):
     nick=.117*max(0,cos(7*a+phase))**25 if age==2 else .041*max(0,cos(3*a+phase))**106
     r=(1+.037*cos(7*a+twist)+.066*sin(3*a+phase)+u**4*(.03*sin(9*a+twist)-nick))*rad*u
     z=rad*(cup*u**1.72+.047*sin(4*a+phase)*u+.011*cos(16*a)*u+curl*u**2.4*sin(5*a+twist))
     row.append(tip+bend@V((r*cos(a),r*sin(a),z)))
    T.append(row)
   M.grid(T,c,True,True,True)
   for l in range(0,div,2):
    M.tube([row[l] for row in T[::2]]+[T[-1][l]],[.0017,.0013,.00093,.0007,.00026],vein if age!=2 else ochre,3,False)
   for i in range(3 if age==0 else 1):
    q=T[R.randint(1,6)][R.randint(0,31)]
    M.ball(q,.0039,mt['雨珠 · 叶上'],5,3)
  ob=M.finish('回池 · 节候荷叶')
  return ns['breeze'](ob,U(.004,.014) if not age else U(.017,.028),U(1.36,2.22),2.7)
 prototypes=[[leaf(i) for _ in range(n)] for i,n in enumerate([15,17,11,7])]
 foliage=[];pond_area=0.
 # Elliptical, overlapping masses of rhizomes. Break the outlines with a few detached leaves.
 masses=[(126.41,282.2,2.44,6.26,132,-.256),(129.72,286.33,3.9,2.14,72,.4),
  (131.7,291.82,3.34,1.7,47,.67),(140.81,293.78,3.8,1.51,33,-.22),
  (155.25,291.01,4.81,3.5,82,.716),(159.91,292.88,3.6,2.17,56,-.281),(153.87,285.28,2.76,1.19,29,.53),
  (165.98,293.71,2.56,1.19,41,.12),(172.27,289.787,3.12,1.78,47,-.41),
  (181.8,288.56,3.59,5.23,151,-.208),(184.19,282.47,2.48,5.06,77,-.1),
  (185.02,272.83,1.72,5.77,61,-.132),(181.234,267.64,4.271,2.217,83,.391),
  (182.61,261.49,4.334,3.28,104,.73),(175.449,261.81,3.294,1.573,36,.47),
  (168.37,268.78,2.281,2.706,54,-.259),(167.67,278.914,1.377,2.193,39,.744),
  (138.38,275.67,3.37,1.77,30,.449),(126.32,265.97,1.937,4.915,81,.053),
  (130.01,261.088,2.843,2.036,61,-.11),(141.562,262.649,2.109,1.491,28,.213)]
 for j,(x0,y0,w,d,n,turn) in enumerate(masses):
  a=U(0,tau)
  for i in range(n):
   u=i*2.399+a+U(-.39,.39)
   f=U(.0,1.)**.672*(1+.22*sin(u*3+a)+.13*cos(7*u+2.414)+.61*(i%19==4))
   x=x0+f*(cos(u)*w*cos(turn)-sin(u)*d*sin(turn))
   y=y0+f*(cos(u)*w*sin(turn)+sin(u)*d*cos(turn))
   scale=U(.729,1.31)
   age=pick([0,0,0,1,1,1,1,1,2,2,3] if f<.76 else [0,0,0,0,0,1,1,2,3])
   if not wet(x,y,.37*scale):continue
   if any(abs(xx-x)<.505 and abs(yy-y)<.505 and hypot(xx-x,yy-y)<(.334 if age==0 or kind==0 else .296)*scale for xx,yy,kind in foliage):continue
   proto=pick(prototypes[age])
   name=['水畔 · 漂叶','水畔 · 立叶','水畔 · 秋褐','水畔 · 莲房'][age]
   foliage.append((x,y,age));stats[name]+=1
   ob=instance(proto,(x,y,-.25),U(0,tau),(scale,scale*U(.836,1.157),scale*U(.847,1.187)),name=name)
   if not age:
    ph=U(0,tau)
    # Living leaves are anchored by the petiole. No horizontal drift for these.
    for fr in range(1001,1260,6):
     t=(fr-1009)/24
     put(ob,fr,(x,y,-.25+ns['waveZ'](x,y,fr,True)),(.025*cos(t*2.674+ph),.036*sin(t*1.693+ph),ph+.028*cos(t*1.443+ph)))
   if age!=3:pond_area+=pi*.212**2*scale**2
  if j in (0,1,4,5,9,11,12,15,19):
   ns['lotus'](x0+.04,y0-GN-.092,U(.806,1.228),U(.374,.664),U(.842,1.02) if j%3==0 or j==5 else U(.132,.332),U(.1,.412))
   stats['花蕾与余荷']+=1
 for proto in sum(prototypes,[]):kill(proto)
 for x,y,w,d,n in [(126.32,283,2.267,3.813,27),(127.77,266.1,2.84,2.107,18),
   (143.02,280.77,.87,2.21,16),(156,294.141,4.019,1.251,30),(185.095,277.193,.895,6.423,38),
   (181.34,263.647,3.19,2.722,26),(169.484,291.1,1.32,.82,13),(167.36,272.18,.841,4.22,21)]:
  ns['weed'](True,x,y-GN,w,d,n);stats['细萍小丛']+=n
 for x,y,w,d in [(123.96,281.6,.361,3.334),(125.534,294.93,1.54,.313),(139.441,294.796,2.27,.367),
    (157.78,294.91,4.621,.283),(170.22,294.249,.59,1.031),(181.137,294.914,1.12,.329),(185.927,288.179,.364,3.731),
    (185.917,269.841,.336,3.22),(185.74,260.817,.323,2.867),(166.652,270.473,.311,1.149),(124.125,268.31,.271,1.728)]:
  for i in range(R.randint(7,20)):
   tx=x+U(-w,w);ty=y+U(-d,d)
   if not wet(tx,ty,.401):continue
   size=U(.593,1.583)
   instance(pick(rush),(tx,ty,-.308),U(0,tau),(.91*size,1.08*size,size),name='水畔 · 菖蒲')
   stats['蒲苇']+=1
 # Wet fallen leaves and short twigs get independent slow drift and wave phase.
 leaves=variations('水上残叶')
 for k in range(169):
  x,y,w,d,_,a=pick(masses)
  x+=U(-w,w);y+=U(-d,d)
  if not wet(x,y,.631):continue
  if k%5 and leaves:
   ob=instance(pick(leaves),(0,0,0),0,U(.49,1.537),name='回水 · 落叶')
  else:
   M=Mesh();l=U(.092,.379)
   M.tube([(-.61*l,0,0),(-.17*l,.026,.011),(.163*l,.009,.008),(.538*l,-.011,.003)],[.0021,.0047,.0034,.00086],straw,5,False)
   M.rod((-.17*l,.026,.011),(.071,.096,.016),.0029,straw,5,.00041)
   ob=M.finish('回水 · 枯梢')
  ns['afloat'](ob,x,y,U(0,tau),True,U(.003,.018),.071)
  stats['落叶与枯梢']+=1
 # The grass builds up under roots and between stands of bamboo. Dry paths stay free of sprawling growth.
 pockets=[]
 for x0,y0,w,d,N in [(152.41,306.41,75,16.04,245),(116.715,275.83,8.1,42.88,96),(193.431,279.36,6.66,36.155,63)]:
  for k in range(N):
   x=x0+U(-w,w)*.5;y=y0+U(-d,d)*.5
   base=avail(x,y)
   if base is None:continue
   factor=.671+.17*sin(x*.782+cos(.974*y))+.265*cos(y*.917+.281*x)
   if U(.0,1.164)>factor+.207:continue
   f=U(.944,1.704);pockets.append((x,y))
   if k%6==2 and abs(x-147)>3.7:
    instance(pick(shrubs),(x,y,base-.062),U(0,tau),U(.349,1.294),name='汀上 · 灌丛')
    stats['灌木']+=1
   elif k%4==1:
    instance(pick(stones),(x,y,base-.301),U(0,tau),U(.199,.991),name='汀上 · 青石')
    stats['石根']+=1
   for i in range(R.randint(7,17)):
    r=U(0,2.872);a=U(.0,tau);xx=x+r*cos(a);yy=y+r*sin(a)
    z=avail(xx,yy)
    if z is None:continue
    typ=(i%11==0)
    sc=U(.591,1.353)*f
    if typ:sc*=.706
    instance(pick(ferns if typ else grass),(xx,yy,z-.004),a,(sc,sc*U(.683,1.262),sc*U(.742,1.445)),name='汀上 · 野蕨' if typ else '汀上 · 莎草')
    stats['蕨丛' if typ else '草丛']+=1
 # Rays at each water plant have cleared the abutments, path and paving.
 assert len(foliage)>388 and len(pockets)>91 and stats['草丛']>846
 stats['实测土面生境']=len(pockets)
 notes=dict(land=stats,groups=len(masses),floaters=len(foliage),approxLeafArea_m2=round(pond_area,2),methods=['north and east only','no bridge, steps or landing','ray test for planting surface'])
 (root/'records/pond.json').write_text(json.dumps(notes,ensure_ascii=False,indent=1),encoding='utf8')
 note('POND LIFE',notes,'objects',len(margin.objects))
margin()
