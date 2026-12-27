"""West bay of the hall. A hypothetical movable scholar's corner. No historical claim
is made for the actual position, binding titles, company of officials or objects."""
def library():
 group('33｜西次间书具');R.seed(110587)
 wood=mat('CY | Suanzhi');rim=mat('漆木 · 烟褐');walnut=mat('老漆木')
 paper=mat('宣纸绢边');paper1=mat('CY | Page edges')
 gold0=mat('包角铜');bamboo=mat('斑竹')
 reed=mat('竹笔');ivory=mat('卵白釉');silver=mat('青白 · 窑火')
 ink=mat('墨池');blue=mat('青花 · 落笔');rust=mat('印泥')
 stone=mat('黛砚');cloth=mat('熟绢 · 暗花')
 def weave(n,c):
  return grain('书衣 · '+n,c,.823,.136,(1.68,2.71,7.13))
 covers=[weave(t,c) for t,c in [('青','324351'),('旧','655744'),('淡','677469'),('蓝','233240'),('褐','674633'),('麻','a79870')]]
 curtain=weave('绫','846b41')
 cord=mat('棕绳')
 M=Mesh()
 base=3.362;z=base+.855;px=-18.405;py=-2.145
 def desk(x,y,w,d,h):
  y0=base+h
  for s in (-1,1):
   for j in (-1,1):
    u=x+s*(w/2-.143);v=y+j*(d/2-.121)
    M.box(u,v,base+h*.458,.073,.07,h*.916,walnut)
    M.box(u,v,base+.024,.081,.078,.041,rim)
    M.box(u,v,base+h-.211,.085,.083,.022,rim)
    M.beam((u,v,base+h-.37),(u-s*.237,v,base+h-.12),.037,.035,wood)
   M.box(x+s*(w/2-.143),y,y0-.126,.074,d-.148,.11,wood)
   M.box(x+s*(w/2-.143),y,base+.174,.052,d-.192,.041,rim)
   M.box(x,y+s*(d/2-.121),y0-.118,w-.216,.073,.098,walnut)
   M.box(x,y+s*(d/2-.121),y0-.167,w-.216,.077,.013,rim)
  M.box(x,y,y0-.059,w+.006,d+.005,.031,rim)
  M.box(x,y,y0-.025,w,d,.049,wood)
  for s in (-1,1):
   M.box(x,y+s*(d*.5-.047),y0-.002,w-.032,.064,.005,walnut)
   M.box(x+s*(w*.5-.041),y,y0-.002,.063,d-.136,.006,walnut)
  M.box(x,y,y0-.0019,w-.148,d-.133,.0051,wood)
 desk(px,py,2.441,1.036,.855)
 # Two paneled cabinets, mortise-and-tenon shelves and casework with string-bound, closed volumes.
 def book(x,y,z,w,d,h,a,c,detailed=False):
  def pt(u,v,t):return x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),z+t
  def box(u,v,t,w0,d0,h0,c0):M.box(*pt(u,v,t),w0,d0,h0,c0,a)
  box(0,0,h*.49,w*.989,d*.968,h-.002,pick([paper,paper1,cloth]))
  for v in [0,h]:box(0,0,v+.0003,w,d,.0022,c)
  box(w*.474,0,h*.5,.048,d+.001,h+.001,c)
  for j in range(4):
   r=.327+.089*sin(1.137*j+a*3)
   box(0,-d*.485,(.083+j*.221)*h,w*(.93-.124*j),.00098,.00071,cloth)
   box(-w*.493,.019,(j+.32)*h*.218,.00086,d*r*1.619,.00053,cloth)
  box(w*.24,d*.137,h+.002,.042,d*.491,.00136,paper)
  if detailed:
   for k in range(4):
    y0=d*(k/3-.5)*.77
    M.tube([pt(w*.433,y0,h+.0014),pt(w*.502,y0,h+.0029),pt(w*.504,y0,-.0012),pt(w*.432,y0,-.001)],.00104,cord,5)
   M.rod(pt(w*.434,d*.386,h+.0012),pt(w*.435,-d*.386,h+.0012),.00116,cord,5)
   for j in range(6):box(U(-.03,.03),-.487*d,(j+.8)*h/7,w*.68,.00081,.00061,cloth)
 def stack(x,y,z,w=.312,d=.264,count=5,det=False):
  a=U(-.173,.16) if det else U(-.124,.111);c=pick(covers)
  for i in range(count):
   h=U(.013,.036) if det else U(.013,.041)
   book(x+U(-.016,.017),y+U(-.017,.018),z+.001,w*(.94+.049*cos(1.474*i+a)),d*(.956+.074*sin(i*1.63)),h,a+U(-.063,.059),c if i%4 else pick(covers),det)
   z+=h+.002
 def roll(x,y,z,l,rad,a):
  p=V((x,y,z));axis=V((cos(a),sin(a),0))
  M.rod(p-l*.5*axis,p+l*.5*axis,rad,pick([paper,paper1,cloth]),28)
  for side in (-1,1):
   M.rod(p+axis*(l*.5-.001)*side,p+axis*(l*.5+.027)*side,rad*.386,rim,18)
   M.rod(p+axis*(l*.4)*side,p+axis*(l*.4+.011)*side,rad*1.024,pick(covers),22)
   for j in range(3):
    t=l*.5+.00027*j
    M.rod(p+axis*t*side,p+axis*(t+.00031)*side,rad*(.837-j*.144),paper if j%2 else paper1,23)
 for x in [-20.218,-16.582]:
  y=.698
  M.box(x,y+.211,base+1.426,1.564,.041,2.726,rim)
  for s in (-1,1):
   M.box(x+.776*s,y,base+1.411,.068,.543,2.807,walnut)
   M.box(x+.745*s,y-.27,base+1.411,.066,.053,2.833,wood)
   M.box(x+.392*s,y-.223,base+.413,.697,.057,.637,wood)
   M.box(x+.392*s,y-.258,base+.41,.581,.019,.515,walnut)
   M.box(x+.101*s,y-.284,base+.43,.115,.029,.098,gold0)
   M.ball((x+.104*s,y-.308,base+.419),.026,rim,9)
  for h in [.117,.743,1.226,1.761,2.286,2.752]:
   M.box(x,y,base+h,1.514,.514,.049,wood)
   M.box(x,y-.26,base+h,1.58,.047,.056,walnut)
   if .73<h<2.5:
    for i in range(3):
     cx=x+.466*(i-1)
     if U(0,1)<.286:
      for u in [-1,1]:
       for j in range(2):
        roll(cx+u*.097,y-.049,base+h+.093+j*.138,U(.391,.553),.069,-pi*.5)
     else:stack(cx,y-.056,base+h+.026,U(.327,.427),.337,R.randint(4,9))
  M.box(x,y,base+2.833,1.72,.624,.093,rim)
 # A light screen behind an unfurled landscape, placed above the lamp spill.
 for i in range(4):
  x=-19.169+i*.511;y=.836+.053*(-1)**i
  M.box(x,y,base+1.479,.52,.033,2.71,mat('隔纸 · 竹帘纹'))
  for n in range(8):M.box(x+.064*(n-3.5),y-.033,base+1.49,.012,.021,2.71,wood)
  for n in range(15):M.box(x,y-.031,base+.141+n*.191,.521,.029,.012,wood)
  for s in [-1,1]:
   M.box(x+.246*s,y-.038,base+1.468,.042,.067,2.919,rim)
   M.box(x,y-.038,base+1.49+1.354*s,.524,.067,.042,rim)
 for k in ['绢本 · 侧屏书画','厅侧 · 悬轴']:
  src=D.objects[k];inst=instance(src,(px+5.652*.804,.612-4.273*.804,base+.059-4.13*.804),scale=.804,name='书阁 · 绢屏')
 # Small bamboo chair, curved top rail, back splat, seat and corner braces.
 x=px+.612;y=py+.932
 M.box(x,y,base+.456,.631,.491,.063,rim)
 M.box(x,y,base+.491,.544,.434,.027,cloth)
 for s in [-1,1]:
  for j in [-1,1]:
   M.rod((x+s*.281,y+j*.205,base),(x+s*.281,y+j*.205,base+(.672 if j<0 else 1.157)),.026,wood,17)
  M.beam((x+s*.28,y-.23,base+.209),(x+s*.28,y+.23,base+.223),.023,.052,walnut)
 M.tube([(x+t*.409,y+.237-.097*t*t,base+1.143+.039*t*t) for t in np.linspace(-1,1,31)],.036,wood,13)
 M.grid([[(x+s*.102,y+.232-.091*sin(t*pi),base+.469+t*.665) for s in (-1,1)] for t in np.linspace(0,1,18)],walnut,True)
 for j in range(8):M.box(x+(j-3.5)*.068,y+.212,base+.732,.009,.022,.35,wood)
 stack(px+.72,py+.11,z+.001,.351,.271,6,True)
 stack(px-.791,py+.107,z+.001,.335,.281,3,True)
 for i in range(3):roll(px-.619,py-.266+i*.086,z+.039,.554-.056*i,.039,.013*(i-1))
 # Partially opened pages in paper covers, ruled margins, small brush tray.
 for j in [-1,1]:
  M.box(px+j*.121,py+.019,z+.012,.243,.303,.023,cloth)
  for i in range(12):
   def P(t,u):return (px+j*t*.237,py+.025+u*.147,z+.023+.018*sin(pi*(t+.091))+.0028*t+.00036*sin(3.3*u+i*.26))
   M.face([P(q/12,u) for q,u in [(i,-1),(i+1,-1),(i+1,1),(i,1)]],paper)
   if i in range(1,12):M.rod(P(i/12,-.829),P(i/12,.866),.00059,rust,4)
  for u in (-.82,.865):M.tube([P(q/12,u) for q in range(13)],.00066,rust,4)
 M.box(px+.447,py-.218,z+.023,.25,.165,.046,stone)
 M.lathe((px+.507,py-.218,z+.048),[(.052,-.005),(.051,.002),(.048,.0023)],ink,34)
 for j in [-1,1]:
  p=V((px+.377+j*.021,py-.327,z+.031))
  M.rod(p,p+V((-.011,-.018,.236)),.0036,bamboo,12)
  M.rod(p+V((-.011,-.018,.236)),p+V((-.012,-.018,.265)),.0037,ink,10,.0001)
 M.lathe((px+.377,py-.327,z+.001),[(.044,.0),(.048,.012),(.048,.153),(.045,.161),(.039,.159),(.039,.033)],wood,36)
 # Cut foliage, water jar and narrow side table.
 desk(-20.26,-2.03,.731,.738,.781)
 p=V((-20.26,-2.043,base+.781))
 M.lathe(p,[(.102,0),(.113,.026),(.153,.106),(.189,.21),(.182,.286),(.133,.355),(.065,.385),(.058,.472),(.07,.489),(.052,.49),(.044,.443)],silver,49)
 leaves=[mat('叶脉 · '+str(k),'青枝细梗') for k in (1,4,5,7)]
 for i in range(9):
  a=2.399*i;h=U(.73,1.29)
  tip=p+V((.349*cos(a),.279*sin(a),h));mid=p+V((.017*cos(a),.027*sin(a),.51))
  M.tube([p+V((0,0,.373)),mid,tip],[.006,.004,.0017],bamboo,6)
  for k in range(7):
   b=a+U(-1.1,1.1);q=mid.lerp(tip,k/7+.141);w=q+V((.13*cos(b),.133*sin(b),.037))
   M.rod(q,w,.00167,bamboo,5,.0005)
   for j in range(3):curveleaf(M,w,U(.052,.187),U(.012,.025),b+U(-.862,.871),U(-.82,.786),pick(leaves),.237,6,.311,.154)
 M.finish('西次间 · 雕案、束册与晚枝',uv=True,bev=.00062)
 # Reuse a complete walking performance behind the desk, including the hand-held parcel, on a separate track.
 # The window opens to the south, the moving attendant is seen behind the study only.
 original=D.objects['58 · 捧卷过廊']
 holder=obj('书阁 · 送册路径',pos=(-7.158,13.371,0))
 def duplicate(o,dest):
  v=o.copy();G.objects.link(v);v.name='西次间 · '+o.name;v.parent=dest
  for child in list(o.children):duplicate(child,v)
 duplicate(original,holder)
 light('书阁 · 斜窗',(-16.238,-5.683,7.123),(px,-1.957,4.284),362,2.01,(1,.907,.834))
 light('书阁 · 纸面散射',(-19.46,-3.442,6.591),(-18.432,.416,4.818),74,2.29,(1,.871,.739))
 light('书阁 · 庭院返照',(-14.02,-3.912,7.052),(-19.119,-1.548,4.88),191,3.52,(.838,.889,1.0))
library()
