"""Base head topology and morph targets by MakeHuman/MPFB (CC0). All hair, hats, skin and garment shapes built here."""
from mathutils.bvhtree import BVHTree
def read_head():
 groupname=''
 folder=root/'assets/mpfb'
 groups={'joint-l-eye':set(),'joint-r-eye':set()};faces=[];verts=[]
 for line in (folder/'base.obj').read_text(encoding='utf-8').splitlines():
  f=line.split()
  if not f:continue
  if f[0]=='v':verts.append(tuple(map(float,f[1:4])))
  elif f[0]=='g':groupname=f[1]
  elif f[0]=='f' and (groupname=='body' or groupname in groups):
   q=tuple(int(k.split('/')[0])-1 for k in f[1:])
   if groupname=='body':faces.append(q)
   else:groups[groupname].update(q)
 vs=np.asarray(verts)
 ex={}
 for sex in ['male','female']:
  for age in ['young','old']:
   item=vs.copy()
   with gzip.open(folder/('asian-%s-%s.target.gz'%(sex,age)),'rt') as fi:
    for line in fi:
     f=line.partition('#')[0].split()
     if f:item[int(f[0])]+=np.asarray(f[1:4],float)
   ex[sex,age]=item
 return ex,faces,list(map(sorted,groups.values()))
facemap,facepoly,eyeinds=read_head()
def skintone(c,j):
 t=Shader('面色 · '+str(j),c,.51)
 p=t.tex();x,y,z=t.split(p)
 v=t.noise(p,71,3,.62,.06)
 grey=t.remap(v,.31,.736,.833,1.106)
 flush=t.op('MULTIPLY',t.remap(y,-.092,-.046,.68,0,True),t.remap(t.op('ABSOLUTE',t.op('ADD',z,.026)),.0,.029,.38,.0))
 t.set('Base Color',t.mix(flush,t.mix(1,c,grey,'MULTIPLY'),'bc6556'))
 t.set('Subsurface Weight',.077)
 t.set('Subsurface Scale',.0024)
 t.set('Specular IOR Level',.237);t.set('Roughness',t.remap(v,.157,.91,.486,.701))
 t.bump(t.noise(p,664,2),.206,.00024)
 return t.m
skins=[skintone(c,i) for i,c in enumerate(['a07459','b37e61','bf9476','c39578','99674a','b28161','aa7859'])]
lips=[material('唇色 · '+str(i),c,.529) for i,c in enumerate(['925f4c','9f6455','9d5c4e','b47060'])]
coaleye=material('瞳','1e120c',.216);sclera=material('白睛','b9a18a',.26)
ashair=[grain('鬓发 · '+str(i),c,.522,.136,(8,.56,1)) for i,c in enumerate(['1d1715','302824','211b16','382f26','443a34','71645a'])]
for m0 in ashair:
 tHair,orig=alter(m0)
 q0=tHair.tex();p0=tHair.vec('MULTIPLY',q0,(3.2,2.7,.25))
 knots=tHair.noise(p0,87.3,4,.63,.33)
 tHair.set('Base Color',tHair.mix(1,orig('Base Color'),tHair.remap(knots,.26,.741,.421,1.486),'MULTIPLY'))
 tHair.set('Roughness',tHair.remap(knots,.18,.779,.461,.689));tHair.set('Specular IOR Level',.236);tHair.bump(knots,.489,.0019)
fibre=material('眉睫','241910',.574)
blackhat=fabric('乌纱','201e19',True);liner=fabric('里衣','c2b89f',True)
def makehead(sex,age,skin,hat,hatcol,detail,name):
 iswoman=sex=='female';aged=age>.58;hair=ashair[4 if aged else pick([0,1,2])]
 points=facemap[sex,'young']*(1-age)+facemap[sex,'old']*age
 planes=[points[ii].mean(0) for ii in eyeinds]
 eyeZ=(planes[0][1]+planes[1][1])*.5
 eyeD=(planes[0][2]+planes[1][2])*.5
 s=.22/(points[:12000,1].max()-eyeZ+.991)
 s=min(.108,max(.094,s))
 width=U(.95,1.075);depth=U(.97,1.071);jaw=U(-.129,.124)
 converted=points.copy()
 converted[:,0]=points[:,0]*(1+jaw*np.exp(-((points[:,1]-eyeZ+.631)/.432)**2))*s*width
 converted[:,1]=((eyeD-points[:,2])*s-.072)*depth
 converted[:,2]=(points[:,1]-eyeZ)*s
 fs=[q for q in facepoly if min(converted[j,2] for j in q)>-.162]
 idx=sorted(set(i for q in fs for i in q));remap={i:k for k,i in enumerate(idx)}
 raw=converted[idx];fs=[tuple(remap[i] for i in q) for q in fs]
 m=Mesh()
 m.v=[tuple(v) for v in raw]
 lip=lips[3 if iswoman and not aged else pick([0,1,2])]
 for f in fs:
  x,y,z=sum((V(m.v[q]) for q in f),V())/len(f)
  # Lips and the inside of the mouth; the eyelid rim inherits the surrounding skin.
  flat=((x/.022)**2+((z+(.636 if iswoman else .739)*s)/.0082)**2<1 and y<-.0775)
  m.poly(f,lip if flat else skin,True)
 surfaceTree=BVHTree.FromPolygons(m.v,fs,all_triangles=False)
 top=float(raw[:,2].max());base=float(raw[:,2].min())
 for ei in eyeinds:
  x,y,z=converted[ei].mean(0);y-=.00081;sgn=1 if x>0 else -1
  m.ball((x,y,z),(.01225,.01244,.01226),sclera,16)
  m.ball((x,y-.01119,z-.00046),(.00516,.00168,.00518),coaleye,12)
  brow=[]
  for j in range(11):
   t=j*.1;xx=x+sgn*(t-.412)*.041;zz=.0144+.0052*sin(pi*t)-.0028*t
   loc=surfaceTree.ray_cast((xx,-.31,zz),(0,1,0),.58)[0]
   if loc:brow.append((xx,loc.y-.00079,zz))
  if len(brow)>3:
   m.tube(brow,[.00069+(.0018 if not iswoman else .00117)*sin(pi*j/len(brow))**.61 for j in range(len(brow))],hair,6)
  if detail:
   for j in range(39):
    a=U(0,pi);u=x+.01278*cos(a);v=z+.00463*sin(a)
    p=surfaceTree.ray_cast((u,-.211,v),(0,1,0),.4)[0]
    if p is not None:m.rod(p,(u+sgn*.00087,p.y-.00279,v+U(.00016,.0011)),.00018,fibre,3,.000052)
 # Rear hair cap hugs the actual skull. Trim just in front of the ear.
 hairverts={}
 def edge(x,y,z):
  return .058-.132*min(1,max(0,((y+.084)/.167)))**1.44-.022*min(1,abs(x)/.074)**3+.004*sin(129*x)
 for f in fs:
  x,y,z=sum((V(m.v[q]) for q in f),V())/len(f)
  if z<=edge(x,y,z) or abs(x)>.077 and abs(z)<.024:continue
  for j in f:
   if j not in hairverts:
    x1,y1,z1=m.v[j];hairverts[j]=len(m.v)
    m.v.append((x1*1.079,y1*1.066+.002,z1*1.069+.0025))
  m.poly(tuple(hairverts[j] for j in f),hair,True)
 # Slightly risen hair at the back joins a coiled bun. Individual locks run back from the temples.
 m.ball((0,.049,.031),(.073,.067,.084),hair,24,15)
 if detail and hat in ('bun','band','woman'):
  # Project the contours of pulled-back locks on the skull, letting the shortest
  # back hairs clear the nape. Varied stray strands pick up the rim light.
  hairTree=BVHTree.FromPolygons(m.v,m.f,all_triangles=False)
  rng=random.Random(7001+int(age*318)+len(m.v))
  center=V((0,.024,.039))
  for ii in range(296 if detail==2 else 151):
   a=(ii+rng.random())*2.3999632
   low=-.14-.855*cos(a)+rng.uniform(-.091,.086)
   line=[]
   for i1 in range(17):
    t=i1/16
    th=a+.27*t*t+.034*sin(a*3.16+t*4.71)
    ph=low+(1.391-low)*t
    d1=V((sin(th)*cos(ph),cos(th)*cos(ph),sin(ph)))
    p=hairTree.ray_cast(center+d1*.214,-d1,.273)[0]
    if p is None:continue
    lift=.00103+.00051*sin(t*13+a)+(.00279*sin(t*pi) if ii%11==1 else .0)
    line.append(p+d1*lift)
   if len(line)>12:m.tube(line,[rng.uniform(.00037,.00083)*(1-.61*i/len(line)) for i in range(len(line))],rng.choice(ashair[:4]),4,False)
  for ii in range(29):
   a=rng.uniform(-.97,1.12)
   q=V((.077*sin(a),.022+.088*cos(a),-.032))
   m.tube([q,q+V((.002,.003,-.018)),q+V((.001,.002,-.021-rng.random()*.021))],(.00094,.00047,.0001),hair,4,False)
 for sg in [-1,1]:
  for j in range(12 if detail else 5):
   t=j/12
   m.tube([(sg*(.063+.004*t),-.043+.02*t,-.021+t*.079),(sg*.074,-.021,.029+.043*t),(sg*.073,.027,.054+t*.029),(sg*.053,.082,.069+.031*t),(sg*.019,.074,.096+.014*t)],[.002,.004,.005,.006,.003],pick([hair,hair,ashair[3]]),6)
 if not iswoman and (aged or hat in ('official','keeper')):
  # Individual marks for moustache or beard grow from the face, not from a separate flat decal.
  for sign in (-1,1):
   for j in range(51 if detail else 14):
    dx=sign*U(.002,.024);z=-.0638-U(-.0022,.0032)-abs(dx)*.348
    p=surfaceTree.ray_cast((dx,-.30,z),(0,1,0),.46)[0]
    if p is None:continue
    a=V((dx+sign*.005,p.y-.00173,z-.005));q=V((dx+sign*.009,p.y+.0008,z-U(.006,.014)))
    m.tube([p,a,q],[.0008,.000586,.00014],pick([hair,ashair[4] if aged else hair]),4,False)
  if aged:
   for i in range(82 if detail else 17):
    x=U(-.023,.023);z=U(-.102,-.087)
    p=surfaceTree.ray_cast((x,-.30,z),(0,1,0),.46)[0]
    if p is not None:m.tube([p,p+V((.002,-.004,-.012)),p+V((U(-.004,.005),.003,U(-.048,-.016)))],[.00177,.0012,.00018],pick(ashair[3:]),4,False)
 if hat in ('bun','band','woman'):
  z=top+(.028 if hat!='woman' else .013)
  m.ball((0,.048,z),(.051,.057,.048),hair,24,13)
  for j in range(47 if detail else 9):
   u=tau*j/47
   m.tube([(.045*cos(u),.049+.05*sin(u),z-.029),(.052*cos(u+.397),.048+.057*sin(u+.397),z),(.042*cos(u+.85),.048+.047*sin(u+.85),z+.028),(.011*cos(u+1.55),.048+.011*sin(u+1.55),z+.043)],U(.0008,.0022),pick(ashair[:4]),4,False)
  for k in range(7):
   p=[(.0493*cos(a),.048+.0576*sin(a),z-.023+.0054*k+.008*sin(a+1.41*k)) for a in np.linspace(0,tau,24)]
   m.tube(p,.0034,pick([hair,ashair[1],ashair[2]]),5,False)
  if hat=='woman':
   m.rod((-.091,.066,z+.021),(.068,.051,z-.017),.00317,brass,8,.0017)
   m.ball((-.088,.066,z+.021),(.011,.007,.006),porcelain,10)
   m.tube([(-.057,.069,z-.02),(.0,.094,z-.034),(.059,.071,z-.012)],.0072,hatcol,7)
  if hat=='band':
   for j in range(3):
    p=[(.085*sin(a),.016-.108*cos(a),.012+.037*cos(a)+.013*j+.003*sin(2*a+j)) for a in np.linspace(0,tau,36)]
    m.tube(p,.0098,hatcol,9,False)
   m.ball((.035,.117,.002),(.029,.019,.024),hatcol,12)
   for j in [-1,1]:m.tube([(.03,.116,.002),(.029+.028*j,.121,-.042),(.037+.037*j,.103,-.104)],(.014,.012,.007),hatcol,7)
 elif hat in ['official','keeper','cap']:
  if hat=='official':
   m.ball((0,.079,.101),(.086,.074,.085),blackhat,24,12)
   # Folded service cap. No rank device is claimed.
   m.ball((0,.018,.086),(.092,.115,.083),blackhat,24)
  else:
   m.ball((0,.017,.073),(.087,.107,.083),hatcol,24)
   m.ball((0,.018,.158),(.011,.012,.008),hatcol,9)
   for a in arange(6):m.tube([(.088*sin(a)*cos(t),.018-.109*cos(a)*cos(t),.061+.099*sin(t)) for t in np.linspace(0,pi/2,11)],.0017,blackhat,4,False)
  rows=[]
  for z,w in [(0,1.012),(.004,1.021),(.033,1.017),(.041,.993)]:
   rows.append([(.09*w*sin(a),.018-.113*w*cos(a),.009+.022*cos(a)+z) for a in arange(36)])
  m.grid(rows,blackhat,True,True)
 elif hat=='straw':
  m.ball((0,.025,.092),(.079,.097,.063),hair,17)
  m.lathe((0,.0,.021),[(.034,.068),(.092,.064),(.298,.044),(.295,.055),(.136,.121),(.049,.158),(.012,.162)],reed,48)
  for a in arange(48):m.rod((.043*cos(a),.043*sin(a),.179),(.296*cos(a),.296*sin(a),.073),.0016,reed2,4)
  for j in range(17):
   r=.069+.0133*j;h=.193-.402*r
   m.lathe((0,0,0),[(r-.001,h+.002),(r+.001,h+.001)],reed2,48,cap=False)
  for j in (-1,1):m.tube([(j*.093,-.028,.088),(j*.072,-.039,-.036),(j*.036,-.043,-.101),(0,-.044,-.115)],.0027,twine,5)
 o=m.finish(name)
 o['source']='MPFB CC0 base and age targets, hand-built eyes, hairstyles and headwear'
 if detail:
  smooth=o.modifiers.new('表面细分','SUBSURF');smooth.levels=1;smooth.render_levels=1
  # Lower lid and upper lid travel along a globe for a brief blink.
  o.shape_key_add(name='睁眼')
  k=o.shape_key_add(name='眨眼')
  for ei in eyeinds:
   ex,ey,ez=converted[ei].mean(0)
   for j,(x,y,z) in enumerate(raw):
    dx=x-ex;dz=z-ez
    if abs(dx)>.016 or abs(dz)>.0132 or y>ey-.0008:continue
    fac=min(1,max(0,(.014-abs(dz))/.007))*min(1,max(0,(.016-abs(dx))/.005))
    v=z-(dz+.00126)*fac
    u=min(y,ey-.0016-sqrt(max(0,.0128**2-dx*dx-(v-ez)**2)))
    k.data[j].co=(x,u,v)
  n=U(12,89);k.value=0
  while n<1449:
   for f,w in [(n-1.86,0),(n,1),(n+1.03,.976),(n+3.64,0)]:
    k.value=w;k.keyframe_insert(data_path='value',frame=f)
   n+=U(57,143)
 return o
