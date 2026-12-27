"""Subordinate halls, gardens and service courts. Archaeological evidence is local.
The light domestic roofs and placement of individual plants are art direction."""
group('15｜院落回廊')
R.seed(23044)
treePlots=[]
def plot(x,y,w,d,n,s=1):treePlots.append([x,y,w,d,n,s])
def smallwall(m,x,y,w,d,h=2.64,finish=lime,opening=5.1):
 for j in [-1,1]:
  for a,b1 in [(-w/2,-opening/2),(opening/2,w/2)] if j<0 else [(-w/2,w/2)]:
   for z,u,t,k in [(.12,.73,.45,slate),(h*.5,.54,h,finish),(h,.82,.21,grays[3]),(h+.2,.45,.23,grays[2])]:m.box(x+(a+b1)*.5,y+j*d*.5,z,b1-a,u,t,k)
  for z,u,t,k in [(.12,.73,.45,slate),(h*.5,.54,h,finish),(h,.82,.21,grays[3]),(h+.2,.45,.23,grays[2])]:m.box(x+j*w*.5,y,z,u,d,t,k)
  m.box(x+j*opening*.478,y-d*.5,h*.59,.36,.59,h*1.36,wood)
  m.beam((x-opening*.62,y-d*.5+j*.79,h*1.233),(x+opening*.62,y-d*.5+j*.79,h*1.233),1.89,.24,grays[1])
 m.box(x,y-d*.5,h*1.38,opening*1.31,.33,.27,grays[3])
def well(m,x,y):
 m.rod((x,y,-.19),(x,y,.31),1.57,oldstone,10)
 for i in range(12):
  a=i*tau/12
  m.box(x+.89*cos(a),y+.89*sin(a),.6,.46,.476,.88,stone,a)
 m.rod((x,y,.31),(x,y,.37),.72,dark,16)
 for s in [-1,1]:
  m.rod((x+1.5*s,y,0),(x+1.5*s,y,2.18),.124,timber,8)
 m.rod((x-1.92,y,2.14),(x+1.82,y,2.14),.146,wood)
def court_offices():
 m=Mesh()
 old=D.objects['西南署舍']
 # The model is composed from separate halls, with gate and flanking accommodations.
 for j in [-1,1]:
  name='东府' if j>0 else '西府'
  for x,y,sz,deep in [(160,-1,.92,1),(160,37,.71,.91),(162,95,.728,.87)]:
   instance(old,(j*x,y,0),0,(sz,deep,.76 if y>0 else .87),name=name+' · 堂寝')
  for x in [110,209]:
   for y in [-19,28,87]:
    instance(D.objects['配殿'],(j*x,y,0),pi/2 if x<160 else -pi/2,(.73,.77,U(.701,.863)),name=name+' · 厢房')
  for y in [-32,14,74]:
   for x in [132,189]:
    hut(m,j*x,y,8.85,4.6,U(3.3,4.5),pick(grays),pick([wood,lime]),False,1)
  for x in [126,193]:
   plot(j*x,50,15,8,4,.91);plot(j*x,-46,18,7,4,1.1)
   plot(j*x,1,8,9,3,1.02);plot(j*x,84,9,8,3,.83)
  for y in [-74,67]:
   for x in [118,201]:hut(m,x*j,y,16.2,4.04,4.42,pick(grays),timber,False,1)
  region(m,*sorted([j*155.5,j*164.5]),-90,116,road,.015)
  for y in [-37,21,79]:region(m,*sorted([j*105,j*213]),y-2.63,y+2.63,road,-.008)
  # Service compounds beyond the perimeter channel. These are not private town houses.
  def office(x,y,w,d,num=2,h=3.9):
   x=x*j;smallwall(m,x,y,w,d,U(2.38,3.24),pick([lime,wall,lime]))
   hut(m,x,y+d*.29,w*U(.262,.369),6.31,h+1.12,pick(grays),lime,False,1)
   hut(m,x,y-d*.42,12.11,4.12,h,pick(grays),timber,False,1)
   for s in [-1,1]:
    if num==1 and s<0:continue
    hut(m,x+s*(.5*w-7.39),y-.08*d,d*.201,5.04,h,pick(grays),pick([timber,lime]),True,1)
   region(m,x-2.5,x+2.5,y-d*.49,y+d*.29,road,-.031)
   for s in [-1,1]:plot(x+w*.192*s,y-.129*d,8,d*.29,3 if num==2 else 6,.89)
  for x,y,w,d in [(341,-149,85,120),(422,-128,52,94),(334,16,61,92),(416,39,62,114),(338,164,85,131),(417,218,58,111),(346,324,76,114),(417,385,57,97),(340,457,73,96),(400,543,72,94),(277,576,107,113),(143,581,97,115)]:
   office(x,y+U(-7,7),w,d,pick([1,2,2]),U(3.3,5.75))
  for x,y,w,d in [(351,65,48,33),(390,133,55,36),(349,252,64,22),(402,316,63,31),(355,566,27,72),(320,612,24,25),(423,-186,37,12),(328,-298,162,103),(201,605,34,54),(164,503,164,20),(43,642,58,18)]:
   plot(j*x,y,w,d,max(6,round(w*d*.024)),U(.81,1.36))
  for x in [249,296]:
   for y in [-117,75,226,369]:
    plot(j*x,y,8,97,9,1.09)
  for x in [76,134,197]:
   plot(x*j,446,47,9,6,1.13)
  for y in [-154,-108,52,104,171,248,309,396]:
   plot(j*228,y,9,36,7,.97)
  # Covered rear courts and service wings. Spread the ancillary houses on either side of the royal chambers.
  for y in [135,211,282,354]:
   for x in [40,67]:
    hut(m,x*j,y,U(9,11.94),4.84,U(4.2,5.42),green if y==282 else grays[2],timber,False,1)
   plot(j*53,y-9.9,19,6,3,.777)
  for y in [156,237,311,377]:
   for x in [38,79]:
    plot(x*j,y,7,31,5,.944)
  for x in [129,187]:
   plot(j*x,424,34,10,6,1.21)
  for y in [6,80,142,243,339,403]:
   for x in (97,222):plot(j*x,y,6,21,5,.978)
  for y in [-98,-165]:
   plot(j*211,y,13,14,4,1)
  for x in [115,164,209]:
   hut(m,j*x,-169,16.7,4.06,3.8,pick(grays),lime,False,1)
  for s in [-1,1]:
   hut(m,j*(160+s*27.62),-120,9.1,5.7,U(3.45,4.72),pick(grays),lime,False,1)
  plot(j*27,-134,5,69,8,.889)
  for x in (52,72):
   plot(j*x,-125,9,39,4,1.23)
  # Retain open formal approach. Side plantings are not in the line of court ceremony.
  for x in [34,52,75]:
   plot(j*x,-193,14,9,3,.873)
  for x in range(82,235,39):
   hut(m,j*x,-181.6,16.65,3.37,3.04,grays[3],lime,False,1)
  for x in range(53,262,44):
   plot(j*x,-252 if x>104 else -275,21,9,4,.93)
 # North service court and screen.
 smallwall(m,18,574,93,101,3,wall)
 for y in (548,578,604):hut(m,18,y,23,6.76,5.4,green,lime,False,1)
 for x in (-14,51):
  hut(m,x,573,27,4.78,4.28,grays[2],timber,True,1)
  plot(x-3,510,19,22,4,1.2)
 # Southern ritual precincts. Southwest site and eastern storeyard are not interchangeably placed.
 for x,y,w,d,hu in [(-211,-337,101,122,4.15),(-96,-332,93,117,3.45),(-292,-325,42,75,3.26)]:
  smallwall(m,x,y,w,d,hu,wall)
  hut(m,x,y+d*.36,w*.276,6.39,6.24,green,wood,False,1)
  if w<58:
   hut(m,x,y,11,6.3,5.14,green,wood,False,1);continue
  for j in range(4):
   a=39-j*4.57
   m.box(x,y-8,.24+.52*j,a,a,.53,stone if j%2 else white)
   if j==3:continue
   for k in range(4):
    for s in [-1,1]:
     m.box(x+s*(a*.5+.372*k),y-8,.47+j*.52-k*.12,.38,6.13,.234,stone)
     m.box(x,y-8+s*(a*.5+.372*k),.47+j*.52-k*.12,6.13,.38,.234,stone)
  for s in [-1,1]:
   plot(x+w*.395*s,y+6.7,7,d*.64,6,1.114)
 smallwall(m,122,-315,124,86,3.57,wall)
 smallwall(m,225,-372,88,72,3.24)
 for y in [-348,-372,-397]:hut(m,225,y,31.4,7.77,4.44,grays[1],wood,False,1)
 for x in [99,-91]:
  smallwall(m,x,-393,58,41,2.75)
  for y in [-384,-401]:hut(m,x,y,21.08,5.2,4.29,grays[2],lime,False,1)
 for x in [-407,342]:
  smallwall(m,x,-247,76,96,2.95)
  for y in [-215,-244,-277]:hut(m,x,y,28.6,6.1,4.38,grays[1],lime,False,1)
 well(m,82,-377)
 for s in [-1,1]:
  # Four cross streets. Houses form short frontages beside the way and do not continue over shrines.
  for y in [-290.38,-324.52,-358.66,-392.8]:
   region(m,*sorted([s*16,s*46]),y-3.6,y+3.6,road,.004)
   plot(s*40,y,6,5,1,.728)
  for y in [-279,-300,-312,-335,-347,-370,-381,-404]:
   if y<-360 and s>0:continue
   hut(m,s*39.8,y,4.51,4.57,U(3.1,5.6),pick(grays),pick([lime,wood]),True,1)
  for x in (50,202,266,337,402):
   if x in [202,266] and s==1:continue
   plot(x*s,-385,9,43,4,.84)
 # Eastern ground of the early service quarters.
 for s in [-1,1]:
  hut(m,158*s if s>0 else -141,-133,15,7.29,4.88,grays[2],wood,False,1) if s>0 else None
 m.finish('礼仪庭与内外署院',uv=True)
def basinwork():
 m=Mesh()
 rs=[x for x in D.materials if x.name.startswith('苑囿 · 红砂岩')]
 def bank(x,y,u,v):
  d=hypot(v-y,u-x)
  def pt(t,z):return (x+(u-x)*t/d,y+(v-y)*t/d,z)
  m.beam(pt(0,-.72),pt(d,-.72),.68,1.41,slate)
  n=round(d/1.8)
  for i in range(n):
   a=i*d/n+.006;c=(i+1)*d/n-.006
   m.beam(pt(a,-.197),pt(c,-.197),.91,.58,pick(rs))
   m.beam(pt(a,.11),pt(c,.11),1.12,.124,pick(rs))
 for a,c,j,k in pools[1:]:
  m.box((a+c)/2,(j+k)/2,-.302,c-a,k-j,.104,water)
  m.box((a+c)/2,(j+k)/2,-1.18,c-a,k-j,.113,mud)
 def crossing(x,y,span):
  half=span/2+.23
  for t in range(26):
   def top(t):
    u=(t/13-1);return (y+u*half,.15+1.17*(1-u*u))
   v,z=top(t);v1,z1=top(t+1)
   m.beam((x,v,z),(x,v1,z1),4.53,.27,slate)
   for j in [-1,1]:
    xx=x+j*2.12
    m.beam((xx,v,z+.73),(xx,v1,z1+.73),.156,.19,white)
    m.beam((xx,v,z-.13),(xx,v1,z1-.13),.33,.46,pick(rs))
    if t%3==0:m.box(xx,v,z+.44,.256,.256,1.05,stone)
  for j in [-1,1]:
   for i in range(4):m.box(x,y+j*(half-.52-.31*i),-.19,4.27,1.15,1.02-.19*i,rs[1])
 # East: the channel, steps and opposed terraces are a different feature from the rectangular pond.
 for points in [[(111,126),(210,126),(210,209),(197,209),(197,138),(111,138),(111,126)],
                [(-125,128),(-204,128),(-204,215),(-192,215),(-192,139),(-125,139),(-125,128)],
                [(-188,261),(-144,261),(-144,292),(-188,292),(-188,261)]]:
  for (x,y),(u,v) in zip(points,points[1:]):bank(x,y,u,v)
 crossing(147,132,12)
 for j in [-1,1]:
  m.box(182,132+j*4.93,-.513,9.47,2.52,1.43,slate)
  m.box(182,132+j*4.88,.229,9.76,2.74,.173,pick(rs))
  for x in (157.2,173):
   for k in range(6):
    m.box(x,132+j*(5.9-.307*k),.087-k*.118,3.05,.31,.159,slate)
    for s in [-1,1]:m.box(x+1.68*s,132+j*(5.9-.307*k),.214-k*.106,.378,.31,.43,rs[2])
 for y in (148.1,163.8):
  m.box(199.52,y,.22,8.1,8.9,.28,timber)
  for x in [196.8,199.5,202.42]:
   for j in [-1,1]:m.rod((x,y+j*4.1,-1.12),(x,y+j*4.1,.238),.219,timber)
 # Western garden offers similar functions with shorter channels and differently placed planting.
 m.box(-167,277,-.418,13.1,12,1.18,slate)
 m.box(-167,277,.169,13.38,12.13,.11,stone)
 m.box(-149.5,277,.18,26.29,2.5,.32,wood)
 o=instance(D.objects['园廊'],(-167,277,.21),0,(.175,1.12,.91),name='西苑 · 水亭')
 crossing(-153,133.5,11)
 for x,y,w,d,h in [(-131,217,14,7,4.33),(-210,287,9,6,4.18),(139,209,14,6,4),(181,343,16,6,5),(-177,327,16,8,4.56)]:
  hut(m,x,y,w,d,h,green,wood,False,1)
 for j in [-1,1]:
  for x,y,w,d,n in [(120,162,13,36,9),(152,178,23,38,8),(182,188,17,39,10),(135,330,46,16,11),(219,229,13,74,11),(101,287,10,50,8),(177,220,17,25,6)]:
   plot(x*j,y,w,d,n,1.02)
 for x,y,w,d,n in [(-156,245,76,14,11),(-127,284,15,47,13),(-205,252,20,19,8),(-190,310,35,12,6)]:
  plot(x,y,w,d,n,1.22)
 # Winding earthen paths above the soil, never laid through a water channel.
 for ps in [[(147,138),(147,150),(157,170),(159,189),(150,207),(147,225)], [(-153,139),(-153,169),(-136,181),(-122,215),(-126,260),(-137,277)],[(147,324),(148,338),(159,355)]]:
  for (x,y),(u,v) in zip(ps,ps[1:]):m.beam((x,y,-.072),(u,v,-.072),2.93,.151,road)
 m.finish('曲渠 · 砖护壁红砂石沿与临水踏道',uv=True)
court_offices();basinwork()
run('district')
(root/'records/plots.json').write_text(json.dumps(treePlots),encoding='utf-8')
