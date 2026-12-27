"""Southern frontage, service gardens, grain sheds and urban terrain.
Additional buildings are plausible fills. No claims about exact ownership."""
group('27｜内外交错的街巷')
R.seed(738121)
def ways():
 for mat,mode in [(soil,0),(moss,1),(road,2)]+[(v,1) for v in D.materials if v.name.startswith('苑囿 · 苔地')]:
  t,old=alter(mat);p=t.pos();x,y,z=t.split(p);src=old('Base Color')
  def mul(a,b):return t.op('MULTIPLY',a,b)
  def add(a,b):return t.op('ADD',a,b)
  def uni(a):return t.op('ABSOLUTE',a)
  def mn(a,b):return t.op('MINIMUM',a,b)
  def mx(a,b):return t.op('MAXIMUM',a,b)
  core=t.noise(p,.0187,4.3,.61,.21)
  drifts=t.noise(p,.134,4.6,.67,.217)
  humus=t.noise(p,.61,5,.644,.176)
  stems=t.noise(p,4.06,4,.64,.28)
  mottled=add(add(mul(.31,core),mul(.36,drifts)),add(mul(humus,.203),mul(.127,stems)))
  erosion=t.remap(mottled,.38,.636,.452,1.417,True)
  green1=t.mix(t.remap(humus,.152,.79),'323824','6c713d')
  grass=t.mix(t.remap(core,.191,.726,.0,.663),green1,'756b44')
  strip=t.vec('MULTIPLY',p,(3.42,.121,1))
  track=t.noise(strip,.372,4,.66,.248)
  off=add(x,mul(1.466,add(core,-.5)))
  margin=t.remap(y,-241,-460,1,1)
  route=mx(t.remap(uni(off),17,22,.0,1,True),t.remap(y,-246,-241))
  route=mn(route,t.remap(uni(add(y,58)),7,11,0,1,True))
  route=mn(route,t.remap(uni(add(y,245)),4,7,0,1,True))
  if mode==0:
   # Compacted ochre earth giving way to moss, old grass and darker tracks.
   soilbase=t.mix(.471,src,t.mix(t.remap(drifts,.236,.759),'504531','877253'))
   soilbase=t.mix(mul(t.remap(mottled,.422,.553,.01,.997,True),route),soilbase,grass)
   soilbase=t.mix(mul(t.remap(uni(x),2.5,18,.56,0),t.remap(track,.345,.728)),soilbase,'453a29')
  elif mode==1:
   soilbase=t.mix(t.remap(mottled,.391,.56,.01,.926,True),t.mix(.34,src,'846844'),grass)
  else:
   soilbase=t.mix(t.remap(track,.244,.763,.147,.631),src,'756149')
   soilbase=t.mix(t.remap(drifts,.191,.687,.042,.716),soilbase,'554e3b')
  t.set('Base Color',t.mix(.85,soilbase,erosion,'MULTIPLY'))
  t.set('Roughness',t.remap(mottled,.331,.638,.466,.823));t.set('Specular IOR Level',.223)
  t.set('Coat Weight',.008)
  oldn=t.bs.inputs['Normal']
  t.bump(stems,.396,.0134,oldn.links[0].from_socket if oldn.links else None)
ways()
def ancillary():
 # Smaller courts and plots grow out of the routes between compounds.
 m=Mesh();rng=R
 clay=[grit('垄土 · '+str(i),c,.833) for i,c in enumerate(['4e442e','685439','716246','5c5035'])]
 herbs=[grit('圃畦 · '+str(i),c,.821) for i,c in enumerate(['505225','787b39','596329','707637','434c2a','75703c'])]
 def hitch(x,y,w,d,an=0):
  for k in (-1,1):
   for j in [-1,1]:
    u=x+k*w*.44;v=y+j*d*.412
    m.rod((u,v,-.07),(u,v,2.85),.078,wood,6)
  for k in [-1,1]:
   m.beam((x-w*.5,y+d*.415*k,2.7),(x+w*.5,y+d*.415*k,2.76),.13,.134,ebony)
   m.face([(x-w*.53,y+d*.56*k,2.65),(x+w*.515,y+d*.56*k,2.68),(x+w*.492,y,3.38),(x-w*.502,y,3.29)],pick(grays))
 def field(x,y,w,d,high=False):
  n=max(2,round(w/1.39))
  c=pick(clay)
  m.box(x,y,.017,w,d,.173,c)
  for j in [-1,1]:
   m.beam((x+j*w*.489,y-d*.499,.391),(x+j*w*.49,y+d*.489,.413),.061,.086,wood)
   for j1 in range(0,max(1,round(d*.5))):
    u=x+j*(w*.49+U(-.06,.07));v=y-d*.47+j1*2.04
    m.rod((u,v,.04),(u+U(-.087,.07),v,U(.63,1.053)),.051,timber,5)
  for j in range(n):
   u=x+w*((j+.5)/n-.5);c=pick(herbs)
   m.box(u,y,.103,w/n*.863,d-.4,.201,pick(clay),U(-.011,.012))
   k=rng.randint(3,7)
   for i in range(k):
    v=y+d*((i+.5)/k-.5);h=U(.17,.54)*(1.64 if high else 1)
    if U(0,1)<.116:continue
    m.ball((u,v,.188),(.496,d/k*.549,h),pick([c,c,pick(herbs)]),6,4)
 def shed(x,y,w,d,h=3.64,a=0):
  hut(m,x,y,w*.5,d*.5,h,pick(grays),pick([timber,wood,lime,boards,lime]),bool(a),1)
 # Clear gaps for the east and west entrances, the turning circles and court fences.
 for s in [-1,1]:
  for x,y,w,d,a in [(434,-309,36,9,1),(406,-375,37,11,0),(333,-392,36,11,0),(393,-354,26,10,0),(396,8,21,8,0),(437,117,19,8,1),(319,562,29,8,1),(309,616,23,8,1),(72,589,31,9,1),(89,633,31,8,0),(229,523,19,8,0)]:
   shed(x*s,y+U(-3.6,4),w,d,U(3.15,4.93),a)
  for x,y,w,d in [(378,-318,29,32),(437,-368,21,24),(385,-398,25,19),(395,137,28,19),(339,249,27,14),(347,398,29,15),(340,536,26,18),(341,584,15,32),(221,629,27,24),(80,551,24,31),(420,621,28,32),(171,500,33,14)]:
   field(x*s,y+U(-1,1),w,d,U(0,1)<.27)
  # Internal service walks and unsurfaced yard entries.
  for x,y,w,d in [(293,181,4.3,836),(368,41,3.7,185),(447,113,3.2,889),(198,512,348,3.4),(383,475,133,3.5),(378,92,167,3.56),(372,-235,143,4.5),(118,-260,139,4.75),(367,234,154,3.64),(385,656,144,3.36),(291,-280,3.3,73)]:
   region(m,s*x-w/2,s*x+w/2,y-d/2,y+d/2,road,-.038+U(-.003,.002))
  for x,y,w,d in [(91,601,8,5),(322,-350,11,6),(391,299,10,7),(334,-265,11,5),(302,635,11,6),(383,-250,16,7),(387,86,11,7),(423,-341,12,6),(186,631,11,5)]:
   hitch(s*x,y,w,d)
  for x,y,w,d,n in [(35,-311,5,21,3),(31,-373,5,31,4),(109,-265,86,8,8),(200,-264,64,8,7),(213,-405,63,11,4),(441,-397,13,20,6),(315,-381,25,38,8),(447,56,7,148,16),(355,426,41,72,11),(349,369,46,9,7),(388,98,83,11,11),(437,158,21,84,9),(318,639,231,14,23),(97,561,11,138,16),(364,563,11,110,14),(435,539,9,111,12),(297,40,6,196,16),(59,461,75,13,11),(181,240,54,10,8),(149,171,44,22,8),(118,395,11,29,5),(73,26,5,36,4),(39,49,20,9,4),(146,-148,31,9,4),(72,-191,15,9,3),(142,-198,67,6,4)]:
   if y==461:continue
   plot(x*s,y,w,d,n,U(.91,1.41))
  # Remnant groves, side lanes of the south forecourt and household wells.
  for x,y in [(59,-259),(356,550),(387,103),(88,608),(361,-270), (221,-108), (203,36), (99,286)]:
   well(m,s*x,y)
  for x,y in [(274,-399),(429,-252),(383,300),(367,61),(341,551),(195,632),(145,108),(174,301)]:
   for j in range(5):
    m.rod((s*x+1.98*j,y,0),(s*x+1.98*j+.07,y,1.647),.071,wood,7)
   for j in [0,1]:
    m.rod((s*x-.3,y,.673+.847*j),(s*x+8.32,y,.753+.841*j),.079,wood,7)
  for y in (-164,-79,8,68,95,155,267,356):
   for x in (114,207):
    if 116<y<346:continue
    plot(x*s,y,11,14,5,1.18)
  # Subordinate court garden walls lead to the north residences.
  for y in (164,247,299):
   for x in [33,63]:
    if y==299 and x==63:continue
    shed(x*s,y,15.414,6.02,U(3.42,5.026))
  for x in (121,168,211):
   shed(x*s,339,23,9.42,U(3.36,4.19))
  # Short, interrupted shopfronts along four narrow cross streets. Keep a
  # clear walking strip between each counter and the central ceremonial route.
  for y in [-270.5,-306.73,-340.83,-374.82,-410.1]:
   if s>0 and y<-362:continue
   for x in [29.8,42.23]:
    if x>33 and y<-294:continue
    if x<33 and y<-294:continue
    shed(x*s,y,10.22,9.13,U(3.8,6.05),1)
  for x,y in [(30,-264),(67,-260),(172,-255),(198,-255),(220,-257),(242,-255),(266,-255)]:
   if x<79:continue
   shed(x*s,y,17.3,8.74,U(3.61,4.78))
  for j in range(26):
   x=15.44*s+U(-.97,2.1);y=-276-j*5.37+U(-2,2)
   if min(abs(y-q) for q in [-290.38,-324.52,-358.66,-392.8])<4:continue
   if j%4!=1:plot(x,y,3,4,1,U(.686,1.324))
  for y in [-277,-300,-310,-332,-347,-365,-381,-404]:
   if U(0,1)<.15:continue
   x=s*17.48
   m.box(x,y,.374,1.16,3.2,.797,boards)
   for t in (-1,1):m.rod((x,y+1.61*t,0),(x-.017,y+1.61*t,2.55+.065*t),.077,wood,6)
   m.box(x,y,2.41,3.28,4.95,.094,pick([white,redwood,boards,teal,oldstone]),(.043,-s*.187,.0))
   for j1 in range(5):
    m.ball((x+U(-.32,.29),y+U(-1.38,1.35),.829),(.261,.291,.321),pick(herbs+clay),7,4)
 # Neighbouring workshops and lanes beyond the south perimeter.
 for sign in [-1,1]:
  for i in range(21):
   x=sign*(35.7+i*18.5);y=-441.5+U(-.446,.486)
   if i in (3,10,17):continue
   shed(x,y,17.6,8.716,U(3.14,5.53))
   if i%2:plot(x+8.31*sign,y+4.49,3.21,3.2,2,1.024)
 m.finish('里巷 · 署后小院与菜圃',uv=True)
ancillary()
group('15｜院落回廊')
