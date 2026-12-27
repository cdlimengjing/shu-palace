"""Editorial reconstruction of the principal seat. Late Ming hardwood joinery,
brocade and cut-through ornament. No inventory of this particular room survives
in the materials consulted. Chair, footstool, censer and lamps are conjectural."""
def fit_dais():
 group('56｜承运殿内陈设推演')
 R.seed(379604);mt=D.materials
 # Reuse the cabinet-maker's functions; the two interior sets are independent.
 recipe=(root/'src/chamber_casework.py').read_text(encoding='utf8')
 exec(recipe[:recipe.index('def warm_casework')],globals())
 wood=timber_bay('宝座 · 牙板','361812','773c21',(1.,9.192,10.381),.379)
 post=timber_bay('宝座 · 云足','27120d','603220',(8.3,7.441,1.),.36)
 dark=mt['漆木 · 烟褐'];hl=mt['铜泛金'];ochre=mt['雕屏 · 旧金箔'];gilt=mt['暗金 · 销金']
 shadow=mt['雕屏 · 阴刻积尘'];red=mt['心板'];ring=mt['镂铜 · 氧化']
 cloth=jacquard('秋香','846035','b78d44')
 bolster=jacquard('织金床缘','482425','ab5924')
 silk=jacquard('绛罗','561d16','92331e',False)
 edge=jacquard('丝绳','9e6527','ceaa62',False)
 lining=jacquard('青地','1b3230','495348')
 def finish(M,n,w=0):return M.finish(n,uv=True,bev=w)
 def decorative(M,fn,x,z,s,h,mat,rad):
  curlwork(M,fn,(x,z),s,h,rad,mat)
  for k in (-1,1):
   def p(t):
    return fn(x+k*s*(.175+.956*t-.136*sin(t*tau)),z+h*(.178-.601*sin(t*1.779*pi)+.028*cos(t*7.1)))
   M.tube([p(t) for t in np.linspace(0,1,29)],[rad*(.845-.669*t) for t in np.linspace(0,1,29)],mat,7)
   M.ball(p(.89),rad*.621,mat,9)
 def daisy(M,pt,s,mat):
  M.ball(pt(0,0),s*.135,gilt,13)
  for j in range(8):
   a=tau*j/8;rad=.023+(.025 if j%2 else 0.)
   def P(t):return pt(cos(a+.296*sin(t))*s*(.51+.414*cos(t)),sin(a+.296*sin(t))*s*(.51+.414*cos(t)))
   M.tube([P(u)for u in np.linspace(0,tau,31)],rad*s*1.926,mat,6)
 def ornamental_post(M,x,y,z,h,s):
  M.lathe((x,y,z),[(s*r,t*h) for t,r in [(0,.95),(.044,1.12),(.109,1.12),(.144,.93),(.181,.85),(.21,.89),(.258,.95),(.467,.77),(.612,.86),(.646,.83),(.68,1.03),(.695,.991),(.729,.962),(.865,.931),(.884,.98),(1,1.07)]],post,21)
  for a,r,w in [(.062,1.143,.011),(.112,1.13,.027),(.206,.963,.011),(.682,1.059,.019),(.73,.988,.013),(.866,.985,.015)]:
   M.lathe((x,y,z),[(r*s*.994,h*a),(r*s,h*(a+w*.5)),(r*s*.993,h*(a+w))],gilt if a<.7 else hl,21)
 M=Mesh();Q=Mesh()
 # The dais face aligns with the surviving block at y=4.641. Feet rest on
 # the riser at z=4.302 and bear the frame at z=4.79.
 for side in (-1,1):
  for y in [5.019,6.141]:
   x=.99*side
   ornamental_post(M,x,y,4.302,.492,.099)
   for j in range(12):
    a=tau*j/12;d=V((cos(a),sin(a),0))
    M.tube([V((x,y,4.405))+d*(.078+.026*cos(t*5.35))+V((0,0,.213*t))for t in np.linspace(0,1,19)],[.0108-.0064*t for t in np.linspace(0,1,19)],post,6)
   Q.box(x,y,4.704,.191,.219,.174,wood)
   Q.box(x,y,4.372,.201,.206,.134,post)
  # curved spandrel under each arm and the end blossom on the post
  x=side*1.015
  ornamental_post(M,x,5.017,4.936,.545,.073)
  for z,ww,hh,mm in [(5.36,.059,.052,wood),(5.425,.091,.019,gilt),(5.102,.077,.083,post)]:
   Q.box(x,5.613,z,ww,1.125,hh,mm)
  for j in [-1,1]:
   for r in range(3):
    a=5.244+.338*r
    fn=lambda y,z:(x+j*.039,y,z)
    decorative(M,fn,a,5.244,.151,.151,wood,.015)
    curlwork(M,lambda y,z:(x+j*.053,y,z),(a,5.244),.151,.151,.00433,ochre)
    M.ball((x+j*.069,a,5.245),.0171,hl,13)
  for y in (5.172,5.956):
   fn=lambda xx,z:(xx,y,z)
   Q.beam((x,y,6.323 if y>5.9 else 5.39),(x,y+.039,5.303),.056,.057,wood)
  for s in [-1,1]:
   M.tube([(side*(1.015+s*.062*sin(pi*t)),6.037-.083*sin(t*2.717),5.519+.874*t)for t in np.linspace(0,1,38)],.0338,wood,12)
  fn=lambda xx,z:(xx,5.919,z)
  curlwork(M,fn,(.917*side,6.204),.12,.203,.0186,wood)
  M.ball((side*1.05,6.098,6.535),.076,hl,21)
  for j in [-1,1]:
   M.tube([(side*(1.108-.234*t),5.994+.012*j+.071*cos(t*5.31),6.506+.141*t+.067*sin(t*tau))for t in np.linspace(0,1,41)],.0301 if j<0 else .041,ochre if j<0 else wood,9)
  Q.box(side*1.121,5.554,4.73,.053,1.183,.126,wood)
  for j in range(4):
   curlwork(M,lambda y,z:(side*1.121,y,z),(5.083+.312*j,4.576),.164,.143,.0268,post)
  daisy(M,lambda u,v:(x+u,4.858,5.514+v),.065,ochre)
  Q.box(x,4.923,5.206,.122,.074,.51,post)
  decorative(M,lambda xx,z:(xx,4.883,z),x,5.144,.058,.143,wood,.0126)
  # pair of silk arm bolsters. Gilt piping independent of the pattern.
  soft_block(M,(.774*side,5.434,5.196),(.245,.719,.236),bolster,edge,72,.036*side)
  for t in [5.121,5.708]:
   M.tube([(.774*side+.125*cos(a),t,5.201+.12*sin(a))for a in np.linspace(0,tau,44)],.0049,edge,6)
 # under-seat lattice, projecting shoulders and the small valance of a second tread
 Q.box(0,4.914,4.739,1.964,.093,.116,wood)
 Q.box(0,4.868,4.691,1.889,.047,.032,post)
 Q.box(0,4.856,4.768,1.848,.022,.013,gilt)
 for j in range(-2,3):
  x=.351*j;h=4.596+.036*cos(j*1.8)
  decorative(M,lambda x,z:(x,4.925,z),x,h,.174,.158,wood,.022)
  curlwork(M,lambda x,z:(x,4.902,z),(x,h),.174,.158,.0051,ochre)
  M.tube([(x+.119*s,4.917,h+.054+.083*s*s)for s in np.linspace(-1,1,21)],.0175,post,8)
  daisy(M,lambda u,v:(x+u,4.879,h+v),.059,gilt)
 # Long shoe rest, shaped feet with a gently worn raised border.
 for side in (-1,1):
  for j in [-1,1]:
   ornamental_post(M,.737*side,4.277+.188*j,4.111,.177,.061)
  M.tube([(.741*side,4.277+.218*u,4.195+.073*sin((u+1)*pi/2))for u in np.linspace(-1,1,24)],.0254,post,9)
 Q.box(0,4.277,4.271,1.694,.544,.075,wood)
 Q.box(0,4.277,4.305,1.764,.587,.033,post)
 Q.box(0,4.277,4.327,1.732,.578,.026,wood)
 Q.box(0,3.992,4.314,1.704,.017,.011,gilt)
 soft_block(M,(0,4.276,4.362),(1.639,.476,.073),lining,edge)
 for j in range(-2,3):
  curlwork(M,lambda x,z:(x,4.037,z),(.298*j,4.211),.142,.083,.0119,wood)
  curlwork(M,lambda x,z:(x,4.023,z),(.298*j,4.211),.142,.083,.00354,gilt)
 for j in [-1,1]:
  # raised curved crest rails, fillets and carved blossoms
  def P(u):return (j*1.071*u,6.091-.044*cos(u*3.6),6.549+.188*cos(u*2.066)**4+.043*cos(u*11.331))
  M.tube([P(u)for u in np.linspace(0.,1.,67)],.0664,wood,16)
  for t in [-1,1]:
   M.tube([(x,y-.056,z+.031*t)for x,y,z in [P(u)for u in np.linspace(0.,1.,68)]],.01066,gilt if t>0 else hl,9)
  for k in range(4):
   x=(k+.5)*.228*j
   curlwork(M,lambda x,z:(x,5.991,z),(x,6.463+.051*(1-k/4)),.114,.104,.01143,ochre,9)
  # A single curved lower-back pad, kept low enough to read the central carving.
 soft_block(M,(0.,5.756,5.169),(1.287,.256,.227),cloth,edge)
 daisy(M,lambda u,v:(u,5.969,6.599+v),.117,gilt)
 finish(Q,'宝座 · 束腰、抱肩与脚踏',.00351)
 finish(M,'宝座 · 绦环牙、透雕卷草与旧锦')
 # Paired stands for bronze burners. The left painting must remain legible.
 def burner(side):
  x=side*2.022;y=4.957;z=4.11
  M=Mesh();B=Mesh()
  for j in range(4):
   a=(j*.5+.25)*pi;dx=.351*cos(a);dy=.351*sin(a)
   p=(x+dx,y+dy,z)
   M.tube([(x+dx*f,y+dy*f,z+h) for f,h in [(1.115,.025),(1.096,.121),(.933,.198),(.883,.483),(1.157,.674),(1.012,.811)]],[.034,.031,.027,.029,.045,.037],post,11)
   M.ball((p[0]+.115*dx,p[1]+.115*dy,p[2]+.023),(.052,.051,.027),wood,13)
   for factor,k in [(1.113,.054),(.986,.178),(1.04,.57)]:
    M.lathe((x+dx*factor,y+dy*factor,z+k),[(.036,0),(.038,.008),(.036,.014)],gilt,13)
   B.box(x+dx*.913,y,z+.198,.041,.483,.046,wood)
   B.box(x,y+dy*.913,z+.198,.483,.041,.046,wood)
  for j in (-1,1):
   curlwork(M,lambda xx,zz:(x+xx,y+.274*j,z+zz),(0,.646),.246,.106,.0217,wood)
   curlwork(M,lambda yy,zz:(x+.272*j,y+yy,z+zz),(0,.646),.246,.106,.0217,wood)
  for w,h,hh,m in [(.543,.735,.075,wood),(.591,.79,.043,post),(.603,.818,.013,gilt),(.627,.844,.041,wood)]:
   B.box(x,y,z+h,w,w,hh,m)
  finish(B,'炉几 · 攒框与足撑',.00267)
  z+=.865
  t=Shader('炉 · 雨洗铜绿 '+str(side),'915524',.412,.713);v=t.tex()
  q=t.noise(v,9.366,5.729,.627,.664);d=t.noise(v,196.7,4.812,.663)
  base=t.mix(t.remap(q,.224,.722),'362112','a7793d');t.set('Base Color',t.mix(t.remap(d,.611,.791,0.,.453),base,'324539'));t.bump(d,.171,.00115);patina=t.m
  for j in range(3):
   a=(j+.721)*tau/3
   M.lathe((x+.141*cos(a),y+.141*sin(a),z),[(.032,0),(.034,.015),(.019,.055),(.028,.087),(.039,.112)],patina,22)
  M.lathe((x,y,z),[(.09,.061),(.123,.067),(.163,.08),(.181,.096),(.193,.115),(.203,.166),(.202,.201),(.188,.226),(.178,.236),(.176,.25),(.192,.261),(.193,.271),(.182,.278),(.17,.28),(.16,.254),(.172,.226),(.182,.164),(.153,.11),(.109,.093)],patina,87)
  for s in [-1,1]:
   M.tube([(x+s*r,y,z+h)for r,h in [(.177,.192),(.249,.207),(.263,.247),(.256,.311),(.229,.349),(.207,.349),(.191,.322),(.174,.265)]],.0146,patina,12)
   M.ball((x+s*.209,y,z+.353),(.027,.021,.023),ochre,16)
  for h,r,w in [(.116,.197,.0032),(.2,.203,.0031),(.218,.196,.002),(.26,.19,.004)]:
   M.tube([(x+r*cos(a),y+r*sin(a),z+h)for a in np.linspace(0,tau,94)],w,gilt,6,False)
  for j in range(16):
   a=j*tau/16
   for k in range(2):
    M.tube([(x+.205*cos(a+.199*cos(t)),y+.205*sin(a+.199*cos(t)),z+.159+.037*sin(t+pi*k)) for t in np.linspace(0,tau,32)],.0028,gilt if k==1 else ring,5,False)
  # The lid is pierced through, not shaded floral cutouts.
  M.lathe((x,y,z),[(.165,.269),(.177,.281),(.154,.302),(.112,.309)],shadow,67)
  for j in range(32):
   a=j*tau/32
   M.tube([(x+.154*cos(t)*cos(a+t*.386),y+.154*cos(t)*sin(a+t*.386),z+.302+.124*sin(t)) for t in np.linspace(0,pi/2,16)],.0076,patina,6)
  M.lathe((x,y,z),[(.056,.405),(.071,.419),(.054,.435),(.029,.441),(.023,.456),(.029,.461),(.036,.485),(.031,.515),(.01,.531)],ochre,25)
  finish(M,'香具 · 双耳透雕盖与三足炉')
 for j in [-1,1]:burner(j)
 note('DAIS',len(G.objects))
fit_dais()
