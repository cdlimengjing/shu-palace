"""Carved and gilt furniture in the hall. Motifs are original interpretations, not tracings.
The photographed side scrolls and the seats share this geometry across both camera units."""
if 'mat' not in globals():
 def mat(name,sub=None):
  return D.materials.get(name) or next((m for m in D.materials if m.name.startswith(name)),None) or (D.materials.get(sub) if sub else None)
R.seed(199208)
group('23｜殿内陈设')
burnish=mat('铜泛金');remgold=mat('暗金 · 销金');bronze=mat('镂铜 · 氧化')
jade=mat('嵌碧');carved=mat('老漆木');plum=mat('心板');cream=mat('彩作 · 白粉')
def oldleaf(n,base,dark,light):
 t=Shader(n,base,.48,.57)
 q=t.pos()
 a=t.noise(q,12.7,5,.68,.362);u=t.noise(q,151,5.071,.637,.244);v=t.noise(q,441,3,.621)
 c=t.mix(t.remap(a,.214,.774,.088,.843),dark,light)
 wear=t.remap(t.op('ADD',a,u),.974,1.47,0,.721)
 t.set('Base Color',t.mix(wear,t.mix(1,c,t.remap(v,.243,.719,.794,1.306),'MULTIPLY'),'422714'))
 t.set('Roughness',t.remap(u,.231,.842,.251,.699))
 t.bump(t.op('ADD',u,t.op('MULTIPLY',.361,v)),.266,.00083)
 return t.m
leaf=oldleaf('雕屏 · 旧金箔','b5893d','89602e','d7b168')
shine=oldleaf('雕屏 · 磨亮','c19752','9a6f37','e5c479')
low=oldleaf('雕屏 · 阴刻积尘','704320','452f18','845227')
source=(root/'src/objects.py').read_text(encoding='utf8')
exec(source[source.index('def paths'):source.index('def eave_detail')],globals())
def pigment(m,x,y,z,r,side,angle=0):
 def pos(u,v,d=.0):
  return V((x+side*r*(u*cos(angle)-v*sin(angle)),y-r*d,z+r*(v*cos(angle)+u*sin(angle))))
 def ball(u,v,w,h,d=.059,color=None):
  m.ball(pos(u,v,d),(r*w,r*(w+h)*.383,r*h),color or leaf,13,7)
 def flow(points,w,c=leaf,d=.081,n=6,steps=5):
  # Interpolating Catmull-Rom line with varying width, high relief and pointed ends.
  pts=[];wd=[]
  p=[pos(*t) if len(t)==3 else pos(t[0],t[1],d) for t in points]
  for j in range(len(p)-1):
   a,b,q,e=p[max(j-1,0)],p[j],p[j+1],p[min(j+2,len(p)-1)]
   for k in range(steps):
    f=k/steps
    pts.append((b*2+(q-a)*f+(2*a-5*b+4*q-e)*f*f+(-a+3*b-3*q+e)*f*f*f)*.5)
    wd.append(r*(w if isinstance(w,(int,float)) else w[j]+f*(w[j+1]-w[j])))
  pts.append(p[-1]);wd.append(r*(w if isinstance(w,(int,float)) else w[-1]))
  m.tube(pts,wd,c,n)
  return pts,wd
 for j,size in enumerate([1.016,.992,.937,.844,.821]):
  circle_xz(m,x,y-.004*(1+j*.12),z,r*size,r*(.008 if j!=2 else .013),[low,shine,leaf,shine,low][j],88)
 # Engraved fret band with inner and outer key returns.
 for j in range(34):
  a=tau*j/34
  m.tube([pos(v*cos(a+t),v*sin(a+t),.022) for t,v in [(.0,.879),(.0,.919),(.077,.919),(.077,.868),(.159,.868),(.159,.91),(.127,.91)]],r*.0102,leaf,5)
  if j%2==0:ball(.965*cos(a),.965*sin(a),.013,.013,.018,shine)
 # Scaled, tapering body wound around the flaming pearl; variation follows the two side leaves.
 curl=U(-.032,.027)
 center,wd=flow([(.109,.359),(-.204,.543),(-.519,.47),(-.632,.189),(-.531,-.056),(-.276,-.21),(-.14,-.459),(.126,-.53),(.357,-.37),(.57,-.202),(.629,.092),(.56,.267+curl),(.614,.53),(.452,.44),(.407,.301)],
 [.083,.089,.087,.081,.079,.079,.07,.068,.064,.061,.052,.044,.028,.017,.003],leaf,.083,12,8)
 for i in range(2,len(center)-3,2):
  a=(center[i+1]-center[i-1]).normalized()
  n=V((-a.z,0,a.x))*side
  if n.dot(center[i]-V((x,y,z)))<0:n=-n
  p=center[i];rad=wd[i];front=V((0,-1,0))
  for j in range(3):
   entry=-.974+j*.621
   pts=[]
   for t in np.linspace(0,pi,7):
    ang=entry-.061+.424*(1-cos(t))
    pts.append(p+n*sin(ang)*rad+front*(.993*rad*cos(ang))+a*(rad*.407*sin(t)-.009*r*(j%2)))
   m.tube(pts,rad*.062,low if (i//2+j)%3 else shine,4,False)
  if i%4==0:
   m.tube([p+n*rad*.795,p+n*rad*1.443-a*rad*.101,p+n*rad*1.537+a*rad*.864,p+n*rad*1.184+a*rad*1.59],[rad*.232,rad*.25,rad*.114,r*.0024],leaf,5)
 # Four carved legs with wrists, bent toes and hooked claws. Back pair curves around the lower clouds.
 legs=[[(-.398,.432),(-.291,.279),(-.417,.178),(-.218,.076)],[(-.576,.199),(-.431,.008),(-.55,-.171),(-.617,-.303)],[(-.221,-.342),(-.044,-.251),(.085,-.337),(.213,-.228)],[(.222,-.503),(.409,-.576),(.538,-.427),(.685,-.341)]]
 for j,path in enumerate(legs):
  flow(path,[.052,.046,.031,.027],leaf,.141,7)
  u,v=path[-1];theta=[-.52,-1.526,.28,.646][j]
  ball(u,v,.047,.034,.149,shine)
  for k in range(4):
   a=theta+(k-1.5)*.742
   t=u+.083*cos(a);s=v+.087*sin(a)
   flow([(u,v),(u+.048*cos(a-.218),v+.041*sin(a-.218)),(t,s),(t+.035*cos(a+.934),s+.037*sin(a+.943))],[.013,.015,.0095,.00099],shine,.158,5,3)
 # A long muzzle, separated jaw, flaring brow, coiled whiskers and branching antlers.
 for j in range(11):
  t=j/10
  u=.062-.131*t;v=.449-.134*t
  flow([(u,v),(-.084-.076*t,.406-.202*t),(-.24-.046*t,.348-.176*t),(-.202+.094*t,.262-.186*t)],[.023,.031,.017,.0016],shine if j%3==0 else leaf,.159+j*.002,6,4)
 for j in range(2):
  a=.026+j*.119
  flow([(a,.446),(a-.081,.561),(a-.222,.668),(a-.341,.673),(a-.38,.718)],[.031,.027,.021,.013,.002],leaf,.153)
  flow([(a-.094,.577),(a-.084,.678),(a-.137,.745)],[.018,.012,.001],shine,.161)
  flow([(a-.227,.669),(a-.245,.745),(a-.219,.795)],[.017,.011,.0026],shine,.166)
 ball(.093,.389,.154,.137,.166,leaf)
 ball(.211,.359,.115,.083,.169,leaf)
 ball(.301,.316,.082,.064,.167,shine)
 ball(.295,.335,.021,.016,.224,low)
 flow([(.064,.329),(.151,.272),(.231,.25),(.299,.203),(.27,.173),(.186,.184),(.088,.22),(.042,.279)],[.051,.018,.011,.009,.015,.023,.029,.044],low,.185,6)
 flow([(.069,.29),(.118,.216),(.216,.176),(.293,.182),(.323,.209)],[.042,.037,.031,.021,.004],leaf,.196)
 flow([(.119,.253),(.167,.234),(.247,.244),(.267,.226)],[.012,.016,.008,.002],shine,.209,5)
 for j in range(5):
  u=.176+.037*j;v=.312-.011*j
  flow([(u,v),(u-.003,v-.021),(u-.011,v-(.063 if j in (1,4) else .031))],[.011,.008,.001],shine,.217,5,3)
 ball(.135,.421,.072,.052,.261,low)
 ball(.153,.416,.041,.037,.274,shine)
 ball(.175,.411,.021,.02,.304,low)
 ball(.18,.416,.006,.006,.322,cream)
 flow([(.21,.459),(.117,.48),(.055,.534),(-.065,.496),(-.162,.511)],[.012,.032,.023,.019,.001],shine,.283)
 flow([(.17,.37),(.09,.365),(.032,.315),(.031,.242)],[.008,.013,.008,.002],bronze,.258)
 for j in (-1,1):
  flow([(.319,.321),(.347+j*.043,.377),(.432+j*.052,.379+j*.064),(.434+j*.068,.237),(.361+j*.081,.102),(.399+j*.036,.018)],[.013,.012,.009,.007,.005,.001],shine,.251)
  flow([(.081,.242),(.122+j*.076,.163),(.129+j*.167,.111),(.106+j*.123,.032)],[.016,.012,.009,.001],shine,.216)
 # Flame and uneven vapor on a shallow backing plane.
 ball(.002,-.075,.076,.079,.102,shine)
 for j in range(5):
  a=j*tau/5
  flow([(.078*cos(a),-.075+.078*sin(a)),(.121*cos(a+.511),-.075+.121*sin(a+.511)),(.175*cos(a+.211),-.075+.152*sin(a+.211))],[.012,.008,.001],leaf,.115,5,4)
 for a in np.linspace(.0,tau,15,endpoint=False):
  p=[]
  for t in np.linspace(0,1,16):
   aa=a+.46*t
   p.append(pos((.702+.055*sin(8*t))*cos(aa),(.714+.06*sin(8*t))*sin(aa),.036))
  m.tube(p,[.012*r*(1-.88*i/16) for i in range(16)],remgold,5)
old=D.objects.get('雕屏 · 云龙与宝珠')
if old:kill(old)
build=source[source.index('def hallart'):source.index(' # Interior half light')]
exec(build,globals());hallart()

def court_finish():
 group('23｜殿内陈设')
 # Substitute hand-thrown court bottles for the faceted original ones near the hanging scroll.
 o=D.objects['前殿 · 屏座书案']
 bm=bmesh.new();bm.from_mesh(o.data)
 toss=[]
 for f in bm.faces:
  p=o.matrix_world@f.calc_center_median()
  if abs(abs(p.x)-4.72)<.29 and abs(p.y-5.21)<.28 and 5.143<p.z<5.972 and o.data.materials[f.material_index].name.startswith(('CY | Glazed','CY | Underglaze')):
   toss.append(f)
  elif abs(abs(p.x)-4.72)<.156 and abs(p.y-5.21)<.156 and 5.681<p.z<5.861:toss.append(f)
  elif o.data.materials[f.material_index].name=='CY | Chair brocade' and abs(p.x)<1.01 and 4.855<p.y<6.075 and 4.942<p.z<5.091:toss.append(f)
 bmesh.ops.delete(bm,geom=toss,context='FACES')
 bm.to_mesh(o.data);bm.free()
 M=Mesh();blue=mat('青花 · 落笔');body=mat('青白 · 窑火');iron=mat('卵白釉')
 for side in (-1,1):
  x=4.72*side;y=5.21;z=5.16
  def wall(h):
   return np.interp(h,[.0,.023,.036,.083,.17,.223,.247,.277,.298,.323,.361,.416,.458,.469],[.097,.111,.103,.142,.181,.193,.182,.156,.119,.083,.072,.079,.092,.086])
  def pt(a,h,b=.0012):
   r=wall(h)*(1+.0084*cos(a*3.0+h*14)+.00361*sin(a*5.031)) + b
   return (x+r*cos(a),y+r*sin(a),z+h+min(h*12,1)*.00191*sin(2*a))
  rows=[[pt(a,h,0) for a in arange(73)] for h in np.linspace(0,.469,56)]
  rows.extend([[pt(a,h,-.012) for a in arange(73)] for h in np.linspace(.469,.062,26)])
  M.grid(rows,body,True,True)
  for h,r in [(.062,.0042),(.075,.0019),(.222,.002),(.236,.0036),(.296,.0021),(.406,.0023),(.419,.0034),(.46,.0031)]:
   M.tube([pt(a,h) for a in np.linspace(0,tau,124)],r,blue,6)
  for j in range(11):
   a=j*tau/11
   M.tube([pt(a+.07*sin(t*pi),.058+.145*t) for t in np.linspace(0,1,17)],.00226,blue,5)
   for h0 in [.115,.172]:
    for s in [-1,1]:
     M.tube([pt(a+.07+s*.166*sin(t*2.517),h0+t*.041-.016*sin(t*4)) for t in np.linspace(0,1,14)],[.001+sin(pi*t)*.0042 for t in np.linspace(0,1,14)],blue,5)
 M.finish('案侧 · 双青花',uv=True)
 # Soften the reflection on reliefs and on mural silks. Ragged leaf is rubbed away at exposed highlights.
 for name,fade in [('CY | Inset damask',.71),('CY | Suanzhi',.636),('CY | Chair brocade',.684),('CY | Runner',.717),('鎏金',.437),('CY | Patinated bronze',.521)]:
  m=D.materials.get(name)
  if not m or not m.node_tree:continue
  t=Shader('',tree=m.node_tree);t.bs=next((n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not t.bs:continue
  inp=t.bs.inputs[0];raw=inp.links[0].from_socket if inp.links else inp.default_value[:]
  v=t.pos();pat=t.noise(v,2.75,6,.638,.682);d=t.noise(v,71.1,4,.601,.642);fine=t.noise(v,358,3,.67)
  shade=t.op('MULTIPLY',t.remap(pat,.182,.812,.36,1.181),t.remap(d,.29,.717,.761,1.289))
  c=t.mix(1,raw,shade,'MULTIPLY')
  if name=='鎏金':c=t.mix(t.remap(d,.611,.766,0,.826),c,'734320')
  t.set('Base Color',c)
  r=t.remap(t.op('ADD',pat,d),.513,1.395,fade-.183,min(.961,fade+.176))
  t.set('Roughness',r)
  t.bump(t.op('ADD',d,t.op('MULTIPLY',fine,.26)),.316,.00221)
 note('temple retouched',len(toss))
 # Raised twill over straw padding with tied corners, pressure at the centre and a sewn welt.
 M=Mesh();broc=mat('CY | Chair brocade');goldwork=mat('熟绢 · 暗花');thread=mat('暗金 · 销金')
 def pt(u,v,drop=0):
  edge=max(abs(u),abs(v))
  w=u*(.945-.028*abs(v)**10)
  d=v*(.555-.018*abs(u)**10)
  domed=.077-.035*edge**10-.026*exp(-4.13*u*u-3.82*v*v)
  h=5.016+domed+.0046*cos(11.392*u+9.07*v)*sin(9*v+u)-drop
  return V((w,5.48+d,h))
 M.grid([[pt(i,j) for i in np.linspace(-1,1,81)] for j in np.linspace(-1,1,51)],broc,True)
 def side(j,t):return [(t,-1),(1,t),(-t,1),(-1,-t)][j]
 for j in range(4):
  rim=[pt(*side(j,t)) for t in np.linspace(-1,1,68)]
  rows=[]
  for u in np.linspace(0,1,8):
   rows.append([(x*(1+.0141*sin(pi*u)),y+(y-5.48)*.038*sin(pi*u),z*(1-u)+4.944*u) for x,y,z in rim])
  M.grid(rows[::-1],broc,True)
  for line in (rows[0],rows[4],rows[-1]):M.tube(line,.0062,goldwork,7)
  border=[pt(*(np.array(side(j,t))*.931)) for t in np.linspace(-1,1,58)]
  M.tube(border,.0032,thread,5)
 for i in range(15):
  for j in range(7):
   x0=(i-7)*.113+.044*(j%2);v0=(j-3)*.232
   a=[pt(x0+.048*cos(t),v0+.098*sin(t),-.0012) for t in np.linspace(0,tau,21)]
   M.tube(a,.00156,goldwork,4)
   for s in (-1,1):
    M.tube([pt(x0+.042*t*s,v0+.069*sin(3.14*t),-.0013) for t in np.linspace(0,1,9)],.00126,goldwork,4)
 M.finish('宝座 · 织锦软垫',uv=True)
 note('carved dragon masks',len(D.objects['雕屏 · 云龙与宝珠'].data.polygons))
court_finish()
