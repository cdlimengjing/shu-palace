"""Joinery, hanging landscapes and the cluster of objects around a late Ming desk.
The space is local to the fitted west bay. +Y leads to the bright side court."""
def timber_bay(name,lo,hi,cross=(1.,14.91,13.21),polish=.0):
 t=Shader('暖阁 · '+name,lo,.521)
 p=t.tex();n=t.noise(p,3.713,3.21,.623,.532)
 axis=t.vec('MULTIPLY',p,cross)
 core=t.vec('ADD',axis,t.vec('SCALE',t.combine(n,n,n),.552))
 wood=t.noise(core,2.437,4.27,.674,.425)
 grain=t.noise(core,19.66,3.28,.61,.179)
 g=t.noise(p,13.731,5,.613,.37)
 bored=t.op('ADD',t.op('MULTIPLY',wood,.72),t.op('MULTIPLY',grain,.28))
 pat=t.mix(t.remap(bored,.315,.701),lo,hi)
 pat=t.mix(t.remap(g,.613,.829,0,.149),pat,'b98c50')
 wear=t.add('NewGeometry').outputs['Random Per Island']
 t.set('Base Color',t.mix(1.,pat,t.remap(wear,.075,.982,.746,1.229),'MULTIPLY'))
 t.set('Roughness',t.remap(g,.235,.74,.381-.095*polish,.672-.132*polish))
 t.set('Coat Weight',.139*polish);t.set('Coat Roughness',.311);t.set('Specular IOR Level',.261)
 t.bump(t.op('ADD',grain,t.op('MULTIPLY',wood,.53)),.166,.00039)
 return t.m
def jacquard(n,a,c,pattern=True):
 t=Shader('绫缎 · '+n,a,.677)
 p=t.tex();x,y,z=t.split(p);v=t.noise(t.vec('MULTIPLY',p,(2.136,5.726,.72)),182.,2.56,.685,.716)
 mix=t.mix(t.remap(v,.286,.779,.137,.928),a,c)
 add=lambda a,b:t.op('ADD',a,b)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 if pattern:
  # Interlocked lobes and little flowers formed in the weft. Sample the thread
  # coordinates on the actual curved upholstery, including its return under the edge.
  u=mul(add(x,mul(.39,y)),88.76);w=mul(add(y,mul(.947,z)),88.76)
  dx=t.op('SINE',u);dy=t.op('COSINE',w)
  da=add(mul(dx,dx),mul(dy,dy))
  rose=add(mul(da,.86),mul(.37,mul(t.op('COSINE',mul(4,u)),t.op('COSINE',mul(4,w)))))
  rim=t.remap(t.op('ABSOLUTE',t.op('SUBTRACT',rose,.943)),.023,.094,.583,.0,True)
  mix=t.mix(rim,mix,'ac6127' if n=='栀黄' else 'a68c57')
  mix=t.mix(t.remap(da,.056,.137,.736,0.,True),mix,'762c16' if n=='栀黄' else '776539')
 t.set('Base Color',mix);t.set('Sheen Weight',.213);t.set('Sheen Tint',col(c));t.set('Sheen Roughness',.68)
 t.bump(v,.317,.00061);return t.m
def curlwork(M,at,centre,direction,heights,rad,mat,n=7):
 # Each concave brace is a C-shaped stem, leaf tips return to its spine.
 x,z=centre
 for sign in (-1,1):
  def at0(t,s=0.):
   u=cos(t);w=sin(t)
   return at(x+sign*direction*(.355+.571*u)+s,z+heights*(.023+.631*w))
  points=[at0(t) for t in np.linspace(.514*pi,1.921*pi,28)]
  M.tube(points,[rad*(1.03-.51*(j/27)**1.6) for j in range(28)],mat,n)
  for j in [0,1]:
   p=V(at0((1.24+.1*j)*pi))
   q=V(at(x+sign*direction*(.561-.159*j),z+heights*(.57-.17*j)))
   c=V(at(x+sign*direction*(.338+.086*j),z+heights*(.1-.087*j)))
   M.tube([p*(1-t)**2+c*(2*t*(1-t))+q*(t*t) for t in np.linspace(0,1,12)],[rad*(.6+.484*sin(t*pi)-.495*t) for t in np.linspace(0,1,12)],mat,n)
 M.ball(at(x,z),rad*1.455,mat,11)
def soft_block(M,at,ext,mat,edge,n=76,turn=0.):
 x,y,z=at;w,d,h=ext
 def pow0(x,a):return copysign(abs(x)**a,x)
 def P(u,v,e=0.):
  sx=pow0(cos(u),.348);sy=pow0(sin(u),.344)
  q=(1.+.011*sin(7*u+v*.72)+.008*sin(11*u))*abs(cos(v))**.488+e
  U=w*.5*q*sx;V=d*.5*q*sy
  fold=(sin(24*u)+.511*sin(41.71*u))*cos(v)**2*.031
  return x+cos(turn)*U-sin(turn)*V,y+cos(turn)*V+sin(turn)*U,z+h*(pow0(sin(v),.619)*.5+fold-.054*exp(-q*q*4.)+.012*sin(6.7*u))
 rows=[[P(a,v) for a in arange(n)] for v in np.linspace(-.4998*pi,.4998*pi,25)]
 M.grid(rows,mat,True,True)
 for v in (-.561,.457):
  M.tube([P(a,v,.0015) for a in np.linspace(0,tau,n+1)],.00277,edge,5,False)
def warm_casework():
 gr=group('33｜西次间书具');R.seed(318426)
 Mtl=D.materials
 board=timber_bay('楠木案面','361f15','744124',(1.02,12.81,8.417),.981)
 wood=timber_bay('攒边','281511','5c2b1d',(1.,10.4,9.71),.629)
 shank=timber_bay('抱肩榫','231310','552a21',(9.348,9.86,1.),.464)
 rail=timber_bay('格楣','2e1712','693621',(11.29,1.,8.341),.571)
 shelf=Mtl['漆木 · 烟褐'];brass=Mtl['包角铜'];ivory=Mtl['卵白釉']
 paper=Mtl['宣纸绢边'];cord=Mtl['棕绳'];hem=Mtl['牛角']
 fibre=Mtl['熟绢 · 暗花'];text=Mtl['油松烟']
 rust=Mtl['印泥'];silk=jacquard('栀黄','915520','d09b4a')
 wrap=jacquard('墨绿','1e362f','587060',False)
 trim=jacquard('绦','81612a','c49f5a',False)
 covers=[Mtl['书衣 · '+t] for t in ('青','旧','淡','蓝','褐','麻')]
 def apron(x,y,w,d,h,name,shape=True):
  B=Mesh();details=Mesh()
  B.box(x,y,h-.042,w-.028,d-.025,.056,wood)
  B.box(x,y,h-.058,w+.011,d+.012,.018,shank)
  B.box(x,y,h-.025,w+.012,d+.015,.014,rail)
  B.box(x,y,h-.013,w-.094,d-.094,.026,board)
  for a in (-1,1):
   B.box(x+a*(w/2-.024),y,h-.012,.048,d-.099,.024,rail)
   B.box(x,y+a*(d/2-.025),h-.012,w,.05,.024,wood)
   B.box(x,y+a*(d/2-.054),h-.003,w-.105,.004,.005,shank)
   B.box(x+a*(w/2-.051),y,h-.004,.005,d-.104,.007,shank)
   B.box(x,y+a*(d/2-.08),h-.102,w-.161,.051,.084,wood)
   B.box(x,y+a*(d/2-.082),h-.149,w-.134,.063,.018,rail)
   B.box(x+a*(w/2-.099),y,h-.112,.057,d-.168,.107,rail)
   B.box(x+a*(w/2-.099),y,.179,.046,d-.139,.037,rail)
   for j in (-1,1):
    cx=x+a*(w*.5-.099);cy=y+j*(d*.5-.083)
    B.box(cx,cy,h*.476,.068,.069,h*.952,shank)
    for z,dz,r in [(.029,.057,.074),(.076,.022,.078),(.107,.039,.073),(h-.182,.039,.073),(h-.159,.014,.082)]:
     B.box(cx,cy,z,r,r,dz,wood)
    for b0 in (-1,1):details.rod((cx+b0*.021,cy+j*.0341,.101),(cx+b0*.021,cy+j*.0341,h-.163),.0031,rail,6)
    length=.314 if shape else .124
    B.beam((cx,cy,h-.302),(cx-a*length,cy,h-.148),.047,.041,wood)
    for r in range(2):
     angle=(0 if r==0 else pi*.5)
     cx1=x+a*(w*.5-(.0023 if r else .0314));cy1=y+j*(d*.5-(.0314 if r else .0023))
     details.box(cx1,cy1,h-.031,.062,.0049,.051,brass,angle)
     for d0 in (-1,1):
      details.ball((cx1+.02*d0*cos(angle)+(.003*a if r else 0),cy1+.021*d0*sin(angle)+(.003*j if not r else 0),h-.028),.00343,hem,8)
    if shape:
     # shoulder spandrel, bead moulding and folded tendril on each corner
     fn=lambda xx,zz:(cx-a*xx,cy+j*.023,h-zz)
     curlwork(details,fn,(.105,.244),.103,.114,.013,wood)
     details.tube([fn(.268*(1-cos(t)),.128+.347*(1-sin(t))) for t in np.linspace(0,pi*.5,24)],.0156,rail,7)
   if shape:
    fn=lambda xx,zz:(x+a*(w*.5-.089),y+xx,zz)
    for j in (-1,1):curlwork(details,fn,(j*.127,h-.293),.132,.152,.0137,rail)
    B.box(x+a*(w*.5-.103),y,h-.401,.038,d-.214,.035,rail)
    for j in (-1,1):
     details.tube([fn(j*(.284-.163*sin(u)),h-.404-.142*(1-cos(u))) for u in np.linspace(0,pi/2,20)],.014,rail,6)
  studyFinish(B,name,.00186);studyFinish(details,name+' · 如意牙与铜护边')
 apron(0,0,2.104,.916,.855,'书案 · 夹头榫',True)
 apron(-1.379,.192,.579,.637,.729,'花几 · 四足',False)
 apron(1.379,-.127,.551,.566,.638,'香几 · 小供',False)
 # The seat faces the book, which the camera reads over the person's shoulder.
 x=.273;y=.941;B=Mesh();M=Mesh()
 B.box(x,y,.423,.639,.532,.055,rail)
 B.box(x,y,.459,.579,.477,.018,shelf)
 for i in [-1,1]:
  for j in [-1,1]:
   a=x+.287*i;b0=y+.224*j
   B.rod((a,b0,0),(a,b0,.48),.028,shank,16,.023)
   B.rod((a,b0,.033),(a,b0,.074),.032,wood,14,.029)
   B.tube([(a,b0,.419),(a,b0,.557),(a-.013*i,b0+.013,.743 if j<0 else .987)],[.023,.022,.02],shank,15)
   B.beam((a,b0,.318),(a-.106*i,b0,.401),.028,.025,wood)
  B.beam((x+.286*i,y-.23,.187),(x+.286*i,y+.233,.203),.036,.026,rail)
  B.beam((x-.29,y+.22*i,.139),(x+.29,y+.22*i,.139),.039,.027,wood)
  B.tube([(x+i*(.273+.053*sin(pi*t)),y-.317+.52*t,.758+.127*t+.043*t*t)for t in np.linspace(0,1,28)],.023,rail,17)
  for k in range(5):
   yy=y-.102+k*.071;B.rod((x+.291*i,yy,.443),(x+.302*i,yy,.805+k*.018),.0082,wood,9)
 # curved continuous crestrail and a carved solid back-splat
 B.tube([(x+.393*t,y+.239-.056*t*t,1.183+.036*t*t+.032*abs(t)**6)for t in np.linspace(-1,1,38)],.028,wood,21)
 for a in [-1,1]:
  B.tube([(x+a*(.281-.037*t),y+.224+.026*t,.879+.314*t)for t in np.linspace(0,1,12)],.0219,shank,13)
  B.tube([(x+a*(.069+.017*cos(t*6)),y+.208-.066*sin(t*pi),.467+t*.69)for t in np.linspace(0,1,16)],.0176,wood,14)
 for j in range(2):curlwork(M,lambda xx,zz:(x+xx,y+.205-.059*sin((zz-.467)/.717*pi),zz),(0,.862+.219*j),.074,.12,.0092,wood)
 B.box(x,y+.202,1.154,.157,.043,.045,rail)
 studyFinish(B,'书椅 · 直棂与搭脑',.0011)
 soft_block(M,(x,y-.026,.506),(.539,.401,.087),silk,trim)
 soft_block(M,(x,y+.098,.692),(.461,.145,.333),silk,trim,turn=.05)
 studyFinish(M,'椅上 · 暗花坐褥与靠枕')
 def volume(M,w,h,d,x,y,z,a,c,detail=False):
  def P(u,v,r):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z+r
  def block(u,v,r,W,D,H,C):M.box(*P(u,v,r),W,D,H,C,a)
  block(0,0,h/2,w-.004,d-.006,h-.002,pick([paper,Mtl['CY | Page edges']]))
  for j in (0,h-.0016):block(0,0,j+.0008,w,d,.0016,c)
  block(-.489*w,0,h*.5,.021*w,d,h,c)
  for j in [-1,1]:
   block(-.445*w,0,j*(h*.5-.0008)+.5*h,.107*w,d+.003,.0022,c)
   for k in range(5 if detail else 2):
    r=(k+.98)*h/(6 if detail else 3)
    block(U(-.014,.014),j*(d*.5-.0023),r,U(.64,.814)*w,.002,.00062,fibre)
  block(.211*w,-.124*d,h+.00038,.166*w,.513*d,.00078,paper)
  if detail:
   M.rod(P(-w*.442,-d*.402,h+.0014),P(-w*.442,d*.402,h+.0014),.00096,fibre,7)
   for k in range(4):
    b0=(k/3-.5)*d*.819
    M.tube([P(-w*.441,b0,h+.0012),P(-w*.5,b0,h+.001),P(-w*.504,b0,h*.493),P(-w*.5,b0,.0003),P(-w*.449,b0,.0004)],.00083,fibre,7)
  return h
 def scroll(M,x,y,z,d,r,ang):
  v=V((x,y,z));axis=V((cos(ang),sin(ang),0));mat=pick([paper,fibre,Mtl['CY | Page edges']])
  M.rod(v-axis*d*.5,v+axis*d*.5,r,mat,26)
  for a in (-1,1):
   M.rod(v+axis*d*.491*a,v+axis*(d*.5+.036)*a,r*.396,hem,14)
   for j in range(4):
    off=d*.5+j*.00021
    M.rod(v+axis*off*a,v+axis*(off+.00032)*a,r*(.914-.117*j),fibre if j%2 else mat,22)
   M.rod(v+axis*d*.342*a,v+axis*d*.389*a,r+.00074,pick([covers[2],covers[3],rust,trim]),24)
  M.rod(v-axis*.006,v+axis*.007,r+.00072,pick([rust,covers[1],trim]),31)
 def stacks(M,x,y,z,w,d,n,a,det):
  c=pick(covers);dz=0.
  for i in range(n):
   b0=a+U(-.143,.109) if i==n-1 else a+U(-.05,.041)
   h=U(.018,.038)
   dz+=volume(M,w*U(.938,1.049),h,d*U(.934,1.047),x+U(-.015,.018),y+U(-.019,.016),z+dz,b0,c if i%3 else pick(covers),det)+.00069
  return dz
 B=Mesh();M=Mesh()
 for side in [-1,1]:
  x=side*2.084;y=-.087 if side==-1 else -.344
  B.box(x+.197*side,y,1.335,.063,1.711,2.559,shelf)
  B.box(x,y,2.648,.612,1.823,.083,rail)
  B.box(x,y,2.588,.54,1.777,.045,wood)
  for j in [-1,1]:
   B.box(x,y+.84*j,1.331,.485,.057,2.614,shank)
   B.box(x-side*.228,y+j*.836,1.331,.089,.061,2.646,wood)
   B.box(x-side*.201,y+j*.403,.323,.052,.793,.469,rail)
   for b0 in (-1,1):
    B.box(x-side*.237,y+j*.403+b0*.367,.321,.019,.037,.421,shank)
    B.box(x-side*.237,y+j*.403,.321+b0*.201,.019,.736,.029,shank)
   M.box(x-side*.241,y+j*.094,.346,.016,.092,.123,brass)
   M.ball((x-side*.258,y+j*.094,.341),.0213,hem,9)
   M.tube([(x-side*.277,y+j*.094+.031*cos(a),.317+.031*sin(a))for a in np.linspace(0,tau,17)],.0049,brass,6)
  for k,level in enumerate([.071,.569,.997,1.467,1.926,2.299,2.543]):
   B.box(x,y,level,.468,1.624,.046,rail)
   B.box(x-side*.229,y,level,.078,1.612,.048,wood)
   if k==0 or k==6:continue
   for j in range(4):
    y0=y+(j-1.5)*.383
    a=-side*pi*.5+U(-.112,.067)
    if R.random()<.313:
     r=U(.043,.057)
     for row in range(2):
      for u in range(3-row):
       scroll(M,x+U(-.077,-.011)*side,y0+(u-1+.5*row)*r*2.079,level+.023+r*(1+1.752*row),U(.314,.418),r,U(-.071,.057))
    else:stacks(M,x-.034*side,y0,level+.024,U(.259,.294),U(.298,.317),R.randint(3,7 if k<5 else 5),a,False)
 studyFinish(B,'临窗两架 · 书橱与屉柜',.0024)
 studyFinish(M,'架上 · 书函手卷与铜活')
 M=Mesh()
 stacks(M,.707,-.042,.8553,.296,.283,4,.117,True)
 stacks(M,-.765,.112,.8553,.233,.296,3,-.037,True)
 for i in range(2):scroll(M,-.653,-.204+i*.078,.891,.438-i*.073,.035,pi-.068+.018*i)
 studyFinish(M,'案头 · 墨绫线装与束卷')
 return board,wood,shank,rail,silk,wrap,trim
bayBoard,bayWood,bayLeg,bayCross,bayBrocade,bayGreen,bayBraid=warm_casework()
