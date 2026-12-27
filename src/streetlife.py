"""Eastern vanishing point and vegetable trade in street takes only.
Everything is built in world metres. This file also runs in the packed project builder."""
def extend_lanes():
 if D.collections.get('38｜街市纵深'):return
 layer=group('38｜街市纵深');R.seed(69135)
 ma=lambda k:D.materials[k]
 # Leaf-ribs growing out of the same stem, each with its own turn, weight and torn/buckled edge.
 vein=ma('菜梗');greens=[ma('菜叶 · '+str(k)) for k in range(7)]
 edit=[o for o in S.objects if o.type=='MESH' and o.data.name.startswith('小菘菜')]
 templates=[]
 for n in range(7):
  M=Mesh()
  M.lathe((0,0,0),[(.011,.003),(.021,.008),(.03,.031),(.021,.068),(.013,.122)],vein,13)
  for k in range(10):
   a=2.399*k+U(-.13,.13);sp=U(-.16,.16);d=(k+.18)/10
   L=U(.176,.258)-.041*d;rad=U(.033,.047)*(.66+.44*d)
   lean=U(.069,.143)*d+.014;az=V((cos(a),sin(a),0));bn=V((-sin(a),cos(a),0));up=V((0,0,1))
   phase=U(0,tau);m=pick(greens)
   def pt(t,r):
    w=rad*max(.0,sin(pi*t))**.49*(1-.54*exp(-((t-.19)/.21)**2))
    w*=1+.041*sin(53*t+r*.22+phase)+.082*sin(17*t+r*3.6+phase)
    crease=abs(r)**1.77
    offset=.0031*crease*sin(37*t+phase+6*r)+.0017*sin(13*t+11*r+phase)*t
    return az*(.016+lean*t**1.83+w*crease*.21+offset)+bn*(r*w+sp*t*.066)+up*(.031+L*(t-.294*d*t**4)-w*(sp*r+.151*r*r)+offset)
   M.grid([[pt(i/13,r) for r in (-1,-.78,-.47,-.18,0,.18,.47,.78,1)] for i in range(1,13)]+[[pt(.992,r) for r in (-1,-.78,-.47,-.18,0,.18,.47,.78,1)]],m,True)
   M.tube([V((.012*cos(a),.012*sin(a),.004))]+[pt(t,0)+az*.00036 for t in [.136,.274,.376,.485,.61,.72,.821,.905]], [.0069,.0091,.0099,.0083,.0052,.0027,.0018,.0011,.00055],vein,6)
   if k%2:
    for sign in [-1,1]:
     for t in [.46,.58,.7]:
      M.tube([pt(t+j*.13,sign*j*.84)+az*.0007 for j in (.0,.4,.73,1)], [.0015,.001,.00063,.00019],vein,4,False)
  o=M.finish('菜市 · 卷边叶与叶脉');templates.append(o)
 for o in edit:o.data=pick(templates).data
 for o in templates:kill(o)
 # A low, irregular layer of straw. The original red basket was a bare shallow shell.
 M=Mesh();straw=ma('篾条');rope=ma('棕绳');reed=ma('青篾');paper=ma('皮纸');dry=[straw,reed,rope,paper]
 for xx,yy,zz in [(39.348,-247.922,.682),(30.619,-248.341,.684)]:
  M.lathe((xx,yy,zz),[(.202,.012),(.24,.041),(.258,.082),(.238,.097),(.178,.103),(.047,.101)],reed,41)
  for k in range(316):
   a=U(-pi,pi);r=U(.181,.248);z=U(.083,.108)
   bent=[(xx+(r+.008*cos(u*5))*cos(a+u),yy+(r+.007*sin(9*u))*sin(a+u),zz+z+.009*sin(9*u+a)) for u in (0,.136,.265,.382)]
   M.tube(bent,U(.00072,.0021),pick(dry),4,False)
  for j in range(17):
   a=U(0,tau);r=U(.163,.239)
   M.tube([(xx+r*cos(a+.44*t),yy+r*sin(a+.44*t),zz+.094+.056*t+.029*sin(pi*t)) for t in (0,.21,.52,.871,1)],.00151,pick(dry),4,False)
 M.finish('菜市 · 篾筐内衬',uv=True)
 # Clay jars, low willow and camphor clusters at the eastern reaches of the long market street.
 # Trees are kept out of the through-route and out of the bridge and its foundations.
 close=D.objects['岸柳.003'].data
 trees=[o.data for o in S.objects if o.type=='MESH' and o.name.startswith(('庭中樟','落木黄')) and len(o.data.polygons)<44000]
 trees=list(dict.fromkeys(trees))
 for i,(x,y) in enumerate([(55.6,-241.894),(74.22,-242.179),(80.11,-241.864),(97.9,-242.449),(100.68,-241.724),(124.94,-241.91),(140.2,-241.786),(142.44,-242.23),(147.11,-241.889),(174.75,-241.96),(181.19,-242.128),(201.17,-241.917),(210.487,-242.31)]):
  mesh=close if i in (0,4,9) else pick(trees)
  sc=U(.7,1.295)
  instance(mesh,(x,y,-.042),U(-pi,pi),(sc*U(.81,1.11),sc*U(.81,1.1),sc),name='东街 · 岸树')
 # New background passers remain behind the foreground performance. Avoid the camphor at (65,-244.5).
 bodies=list(dict.fromkeys(o.data for o in S.objects if o.type=='MESH' and o.name.startswith('行路 · 衣') and max(abs(p[1]) for p in o.bound_box)<.83))
 steps=list(dict.fromkeys(o.data for o in S.objects if o.type=='MESH' and o.name.startswith('行路 · 足')))
 routes=[(57.41,-245.46,-.832),(61.33,-246.92,.99),(64.4,-247.15,1.027),(72.2,-245.63,-.81),(74.365,-245.7,-.794),(82.32,-244.04,.72),(81.816,-246.43,-.941),(89.276,-245.31,.917),(97.119,-244.02,-.71),(105.47,-246.08,-.96),(111.69,-246.61,1.21),(116.26,-244.4,.93)]
 for index,(x,y,v) in enumerate(routes):
  a=copysign(pi/2,v);s=U(.9,1.079);z=.035 if x<=73 else .014
  o=instance(pick(bodies),(x,y,z),a,s,name='东街 · 过客')
  feet=[instance(pick(steps),(x,y,z),0,s,name='东街 · 足') for j in range(2)]
  start=U(0,pi)
  for f in range(-4,144,2):
   t=(f-1)/24;cx=x+v*t;cy=y+.048*sin(index+1.477*t)
   u=start+t*(4.634+1.54*abs(v))
   put(o,f,(cx,cy,z+.0121*cos(2*u)),(.048+.017*sin(u),.02*cos(u),a+.039*sin(u)))
   for sign,foot in zip([-1,1],feet):
    put(foot,f,(cx,cy+sign*.098*sin(a),z+.852*s),(.277*sin(u)*sign*abs(v),0,a))
 # Worn low stands at the far end, with uneven cloth shades hung on bamboo uprights.
 M=Mesh();wood=ma('雨痕老木')
 for j,(x,y) in enumerate([(54.1,-248.57),(60.7,-248.26),(68.1,-248.543),(78.42,-249.216),(89.14,-248.944)]):
  w=U(1.15,1.828);h=U(.678,.863)
  M.box(x,y,h-.036,2*w,.8,.072,wood)
  for dx in (-w+.134,w-.134):
   for dy in (-.286,.263):M.box(x+dx,y+dy,h*.5,.081,.072,h-.026,wood)
  for u in range(8):
   r=U(.094,.127);p=(x+w*(u/4-.9),y+U(-.14,.16),h)
   M.lathe(p,[(.41*r,.0),(1.01*r,.143),(.967*r,.254),(.613*r,.293),(.628*r,.328),(.493*r,.35),(.41*r,.33)],pick([ma('青瓷'),ma('褐釉'),reed]),13)
 M.finish('东街 · 摊案',uv=True)
 note('EAST LANE',len(edit),'vegetables',len(routes),'walkers',len(layer.objects),'objects')
extend_lanes()
