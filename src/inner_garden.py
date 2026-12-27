"""Reconstruction by inference. Leave the middle five metres either side of the centreline clear.
Physical units in metres. No asserted excavation positions for planting or stair ornaments."""
import ast
def court_functions(source,names):
 path=root/'src'/(source+'.py')
 tree=ast.parse(path.read_text(encoding='utf8'))
 tree.body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in names]
 exec(compile(tree,str(path),'exec'),globals())
court_functions('ground',('courtZ',))
court_functions('greenery',('breeze','curveleaf'))
court_functions('sweeping',('fallen',))
R.seed(427513)
group('41｜庭前 · 花台与叠山')
Mtl=D.materials
foliage=[Mtl['叶脉 · '+str(j)] for j in range(12)]
twine=Mtl['棕绳'];bark=Mtl['香樟树皮'];twig=Mtl['青枝细梗']
botanical={}
def sources(name,prefix,minimum=0,maximum=10**8):
 botanical[name]=[me for me in D.meshes if me.name.startswith(prefix) and minimum<=len(me.polygons)<maximum]
 if not botanical[name]:raise KeyError((name,prefix))
sources('草汀','草汀 · ');sources('野蕨','scan.fern_02');sources('矮丛','scan.shrub')
sources('青竹','修竹 · 风动');sources('芙蓉','木芙蓉')
sources('苔石','scan.rock_moss');sources('野草','scan.grass_medium')
sources('香樟','庭中樟',61000);sources('蓬荫','落木黄',1000)
sources('远樟','庭中樟',3000,12000);sources('近樟','庭中樟',160000)
def plant(kind,x,y,z,scale,turn=None,name=None,tilt=.057):
 me=pick(botanical[kind]);rot=(U(-tilt,tilt),U(-tilt,tilt),U(0,tau) if turn==None else turn)
 if isinstance(scale,(float,int)):scale=(scale*U(.893,1.123),scale*U(.894,1.103),scale*U(.913,1.12))
 return instance(me,(x,y,z),rot,scale,name=name or '庭植 · '+kind)
def mottled(name,c1,c2,moss=None,rough=.71,glaze=False,stone=False):
 t=Shader(name,c1,rough)
 p=t.pos();x,y,z=t.split(p)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 a=t.noise(p,1.741 if stone else 4.92,5.117,.671,.418)
 b=t.noise(t.vec('MULTIPLY',p,(.81,1.162,2.16 if stone else 1.27)),10.38 if stone else 32.7,5.44,.699,.42)
 grit=t.noise(p,179 if stone else 364,3,.648,.371)
 c=t.mix(t.remap(add(mul(a,.7),mul(b,.3)),.27,.72,.091,.995,True),c1,c2)
 c=t.mix(1,c,t.remap(grit,.14,.85,.596,1.452),'MULTIPLY')
 c=t.mix(1,c,t.remap(b,.161,.82,.583,1.37),'MULTIPLY')
 hue=t.remap(t.add('NewGeometry').outputs['Random Per Island'],0.,1.,.797,1.15)
 c=t.mix(1,c,hue,'MULTIPLY')
 wash=t.remap(add(z,mul(b,.132)),.13,.29 if stone else .195,.827,0.,True)
 if moss:
  _,_,normal=t.split(t.add('NewGeometry').outputs['Normal'])
  n=t.noise(p,6.412,6.57,.721,.72)
  f=add(add(mul(n,.48),mul(b,.333)),add(mul(a,.165),mul(normal,.067)))
  cover=t.remap(add(f,mul(wash,.121)),.587,.692,.011,.911,True)
  c=t.mix(cover,c,t.mix(t.remap(grit,.2,.69,.03,.838),'29371b',moss))
 if not glaze:c=t.mix(mul(wash,.518),c,'372e24')
 if glaze:
  t.set('Coat Weight',.27);t.set('Coat Roughness',.284)
  skin=t.noise(t.vec('MULTIPLY',p,(.7,.74,4.6)),13.5,4.16,.63,.189)
  c=t.mix(1.,c,t.remap(skin,.08,.996,.615,1.424),'MULTIPLY')
  c=t.mix(t.remap(b,.682,.786,0.,.817,True),c,'795036')
 t.set('Base Color',c);t.set('Roughness',t.remap(b,.109,.864,rough-.157,rough+.129))
 t.set('Specular IOR Level',.212 if not glaze else .39)
 n=t.bump(b,.57 if not glaze else .24,.012 if stone else .0037)
 t.bump(grit,.537 if not glaze else .213,.0034 if stone else .0011,n)
 return t.m
slates=[mottled('花基 · 砂石 '+str(i),c,d,'657337',stone=True) for i,(c,d) in enumerate((('52473d','b3a392'),('595249','ada58e'),('64544d','b39b85'),('504d47','a19e91')))]
hewn=[mottled('山石 · 苔痕 '+str(i),c,d,'717037',stone=True) for i,(c,d) in enumerate((('363832','aaa08d'),('433829','8a8471'),('403e37','a39c8b')))]
wares=[mottled('盆盎 · 窑变 '+str(i),c,d,None,.447 if i<2 else .687,i<2) for i,(c,d) in enumerate((('163a35','608275'),('402217','805337'),('4a3025','99654c'),('454339','736355')))]
bricks=[mottled('花砌 · 青灰砖 '+str(i),c,d,'585f2b') for i,(c,d) in enumerate((('383630','776e60'),('524338','93674c'),('494745','80796d')))]
earth=Mtl['缝中潮土'];silt=Mtl['行道 · 黄泥'];moss=Mtl['苑囿 · 苔地']
# Four families of late-summer and autumn flowers, varying petal count, opening and centre.
petal=[[material('小菊 · %d-%d'%(i,k),t,.529) for k,t in enumerate(row)] for i,row in enumerate((('b46729','f2bd53','f4d789'),('d7bdb4','fff2d0','e9d8af'),('9f3d49','ca5a64','ea9a8c'),('934134','bc5836','d58a58')))]
pistil=material('小菊 · 花心','d19f39',.567)
def bush(typ):
 m=Mesh()
 for i in range(26):
  a=U(0,tau);d=.392*sqrt(U(0,1))
  rp=V((.236*d*cos(a),.236*d*sin(a),-.018))
  u=U(.42,.71)-.447*d
  dst=V((d*cos(a),d*sin(a),u))
  stem=[rp,rp.lerp(dst,.37)+V((U(-.037,.037),U(-.044,.044),.025)),dst+V((.0,.0,-.074)),dst]
  m.tube(stem,[.0056,.0045,.0031,.0024],twig,5,False)
  for k in range(8):
   ang=a+k*2.442
   p=rp.lerp(dst,k*.095+.082)
   curveleaf(m,p,U(.084,.176),U(.016,.049),ang,U(.071,.73),pick(foliage[:7]),U(-.51,.48),5,U(.088,.792),.32,U(-.27,.27))
  if i%5==0:
   m.ball(dst,(.012,.012,.021),pick(petal[typ]),7);continue
  n0=U(.027,.055);sl=U(.16,.86);spin=U(-.63,.72)
  ex=V((cos(a+spin),sin(a+spin),0));ey=V((-ex.y,ex.x,0))
  nz=V((ex.x*sin(sl),ex.y*sin(sl),cos(sl)))
  ex=ey.cross(nz)
  for tier in range(2):
   for az in arange(14 if tier==0 else 9):
    az+=U(-.081,.081);r=n0*U(.79,1.09)*(1-.413*tier);w=r*U(.114,.226)
    z0=U(.022,.167)+tier*.536
    out=ex*cos(az)+ey*sin(az);side=ey*cos(az)-ex*sin(az)
    m.grid([[dst+out*(r*(t+.092))+side*(s*w*max(.017,sin(pi*t)**.43))+nz*(r*(.325*t*(1-t)+z0*t+.066*s*s+.041*sin(t*7+az))) for s in (-1,0,1)] for t in (0,.31,.628,.87,1)],pick(petal[typ]),True)
  m.ball(dst+nz*(n0*.126),(n0*.238,n0*.237,n0*.176),pistil,8)
 return breeze(m.finish('花丛 · 庭菊'+str(typ)),U(.005,.019),U(1.6,2.82),3.)
botanical['庭菊']=[]
for j in range(4):
 o=bush(j)
 botanical['庭菊'].append(o.data);kill(o)
def mums(x,y,z,s,typ):
 me=botanical['庭菊'][typ%4]
 return instance(me,(x,y,z),(U(-.12,.12),U(-.14,.09),U(0,tau)),(U(.84,1.17)*s,U(.85,1.154)*s,U(.798,1.11)*s),name='庭菊 · '+str(typ%4))
# Distinct pierced stones, generated via the surface-net C++ field. Each is anchored at its buried foot.
rocks=[]
with np.load(root/'records/karst.npz') as st:
 for k in range(5):
  vs=st['v'+str(k)];fs=st['q'+str(k)]
  o=meshobj('洞石 · '+str(k),vs.tolist(),fs.tolist(),[hewn[k%3]],smooth=True,uv=True)
  rocks.append(o.data);kill(o)
def peak(x,y,z,kind,h,s,rot):
 return instance(rocks[kind%5],(x,y,z),(U(-.095,.103),U(-.136,.124),rot),(h*s,h*.806,h),name='叠山 · 玲珑')
def rootplate(m,x,y,z,scale):
 for j in range(9):
  a=j*tau/9+U(-.23,.23);r=scale*U(.36,.914)
  u=V((cos(a),sin(a),0));v=V((-u.y,u.x,0));p=V((x,y,z))
  f=U(-.147,.16)
  pts=[p+u*(r*t+.026)+v*(f*sin(5.317*t))+V((0,0,scale*(.41*exp(-6.2*t)-.111*t**2-.012))) for t in (0,.14,.33,.56,.76,1)]
  m.tube(pts,[scale*d for d in (.078,.123,.091,.064,.041,.019)],bark,8)
  m.tube([pts[2],pts[3]+v*.084,pts[3]+v*.128+u*.24+V((0,0,-.049))],[.034,.021,.009],bark,5)
def border(m,x,y,w,d,z,h,margin,a,mat,divisions,angle=0):
 # Individual blocks with out-of-square ends, in changing bond.
 for axis,sz,sz2 in ((0,w,d),(1,d,w)):
  for side in (-1,1):
   half=(sz-(margin*2 if axis==1 else 0))*.5
   length=half*2
   count=max(1,round(length/divisions))
   bounds=[0]+[length*(j+U(-.169,.166)+a)/count for j in range(1,count)]+[length]
   for l,r in zip(bounds,bounds[1:]):
    t=(l+r)*.5-half
    o=side*(sz2-margin)*.5
    dx,dy=(t,o) if axis==0 else (o,t)
    c=cos(angle);s=sin(angle)
    local=pick(mat) if isinstance(mat,list) else mat
    m.box(x+dx*c-dy*s+U(-.002,.002),y+dy*c+dx*s,z+h*.5+U(-.0021,.0021),r-l-U(.006,.014),margin+U(-.007,.006),h+U(-.006,.006),local,(U(-.006,.006),U(-.006,.006),angle+axis*pi*.5+U(-.006,.006)))
footprints=[]
def register(kind,x,y,w,d,z,category):
 footprints.append(dict(type=kind,center=[round(x,3),round(y,3)],extent=[round(w,3),round(d,3)],height=round(z,2),category=category))
def foundation(x,y,w,d,h,grade,colour=0):
 z=grade;M=Mesh();register('石砌花台',x,y,w,d,h,'bed')
 M.box(0,0,h*.45-.018,w-.164,d-.164,h*.915,earth)
 border(M,0,0,w,d,-.031,.154,.261,.0,slates,1.061)
 for j in range(3):border(M,0,0,w-.155,d-.155,.121+(h-.247)*j/3,(h-.251)/3,.168,(-1)**j*.26,[bricks[colour]]*5+[bricks[0]],.398)
 border(M,0,0,w-.052,d-.052,h-.125,.051,.183,.0,slates,.976)
 border(M,0,0,w+.013,d+.013,h-.078,.08,.257,.061,slates,1.137)
 M.finish('花台 · 压顶与砖身',pos=(x,y,z),uv=True,bev=.0075)
 # Soil surface deliberately dips toward the rim. Small pebbles and scraps drift to the corners.
 M=Mesh();u=(w-.407)/2;v=(d-.408)/2
 M.grid([[(i*u,j*v,h-.087+.102*(1-i*i)*(1-j*j)+U(-.027,.037)) for i in np.linspace(-1,1,18)] for j in np.linspace(-1,1,19)],silt,True)
 for j in range(round(w*d*6)):
  tx=U(-u,u);ty=U(-v,v);r=U(.017,.071)
  M.ball((tx,ty,h-.051+U(-.012,.041)),(r,r*U(.51,1.01),r*.57),pick(hewn+slates),6,4)
 M.finish('花台 · 浅土与砾',pos=(x,y,z),uv=True)
 return h+z-.044
def deckflora(x,y,w,d,top,abundance=1):
 for j in range(round(w*d*4.821*abundance)):
  u=U(.264-w*.5,w*.5-.264);v=U(.272-d*.5,d*.5-.272)
  kind=pick(['草汀','草汀','野蕨','野草','野草','矮丛','野蕨'])
  f=U(.641,1.227) if kind!='矮丛' else U(.187,.452)
  plant(kind,x+u,y+v,top-U(.019,.069),f,tilt=.161)
def forecourt_bed(x,y,w,d,h,arr,grade=None,typ=0):
 if grade is None:grade=courtZ(x,y)
 z=foundation(x,y,w,d,h,grade,int(arr%3))
 if arr in (0,1,2,4,5,7):
  tx=x+U(-w*.134,w*.133);ty=y+U(.018,d*.186)
  scale={0:.554,1:.696,2:.971,4:.711,5:.396,7:.568}[arr]*U(.906,1.136)
  tree=plant('近樟' if arr in (1,2) else '香樟',tx,ty,z-.019,scale,None,tilt=.062)
  M=Mesh();rootplate(M,0,0,.0,scale)
  M.finish('花台 · 露根',pos=(tx,ty,z),uv=True)
  if arr in (1,2,4,7):plant('青竹',x-w*.238,y+d*.17,z-.047,U(.33,.596),None,tilt=.074)
 if arr in (1,3,4,6,7):
  a0=.47 if x<0 else -.82
  height={1:1.886,3:3.641,4:2.137,6:1.946,7:2.769}[arr]
  k=typ%5
  peak(x-.107*w,y-.052*d,z-.021,k,height,.896,a0)
  peak(x+.184*w,y+.15*d,z-.046,k+2,height*.713,.734,a0+1.33)
  if w>3.6:peak(x-.303*w,y+.126*d,z-.079,k+1,height*.55,.837,a0+.617)
  plant('青竹',x+.246*w,y-.143*d,z-.037,U(.273,.447))
  for j in range(7):
   a=tau*j/7+U(-.19,.19)
   plant('苔石',x+cos(a)*w*.224,y+sin(a)*d*.216,z-.179,U(.193,.394))
 for j in range(2 if w<3 else 4):
  a=tau*j/4+U(-.51,.454)
  plant('芙蓉',x+w*.279*cos(a),y+d*.284*sin(a),z-.057,U(.379,.72),tilt=.136)
 for j in range(round((w+d)*1.16)):
  a=tau*j/round((w+d)*1.16)+U(-.28,.27);r=U(.281,.376)
  mums(x+cos(a)*r*w,y+sin(a)*r*d,z-.034,U(.576,1.22),typ+(0 if j%3 else 1))
 deckflora(x,y,w,d,z,1.4 if arr==1 else .681)
def pot(x,y,bottom,s,form,flowers,tree=False):
 # Squat ceramic jardiniere on a protective stone stand. Uneven lip, iron speckle and thinly glazed ridges.
 M=Mesh();paint=wares[form%4];rim=wares[form%4] if form%2 else wares[3]
 if form%2:
  profile=[(.273,0),(.286,.015),(.283,.057),(.253,.067),(.265,.09),(.367,.229),(.413,.368),(.412,.458),(.394,.47),(.431,.476),(.442,.504),(.43,.536),(.372,.536),(.369,.491),(.357,.432)]
 else:profile=[(.321,0),(.347,.027),(.348,.064),(.314,.073),(.346,.132),(.452,.282),(.462,.364),(.45,.423),(.463,.44),(.489,.453),(.491,.48),(.478,.499),(.421,.503),(.422,.467),(.409,.413)]
 r=U(.065,.119)
 M.lathe((0,0,-.012),[(.426,0),(.435,.019),(.408,.052),(.402,r),(.371,r+.016)],pick(slates),8 if form%3 else 28,sm=False)
 M.lathe((0,0,r),profile,paint,49)
 for h,w in [(profile[3][1],profile[3][0]),(profile[5][1],profile[5][0]),(profile[-4][1],profile[-4][0])]:
  M.lathe((0,0,h+r),[(w,-.013),(w+.007,-.007),(w+.007,.005),(w,.012)],rim,49,cap=False)
 top=r+profile[-1][1]+.02
 M.lathe((0,0,r),[(.261,.216),(.376,top-r),(.181,top-r+.019)],earth,37)
 for j in range(24):
  a=U(0,tau);d=U(.104,.353)
  M.ball((d*cos(a),d*sin(a),top+.007),(U(.021,.054),U(.019,.048),U(.011,.026)),pick([silt,moss,earth]),7)
 for i,p in enumerate(M.v):
  xx,yy,zz=p;dr=.0043*sin(3*atan2(yy,xx)+.351)+.0028*sin(6.2*atan2(yy,xx)+.513)
  M.v[i]=(xx*(1+dr),yy*(1+dr),zz+U(-.0018,.0018))
 M.finish('花盎 · 釉陶',pos=(x,y,bottom),angle=U(0,tau),scale=s,uv=True)
 register('庭前花盎',x,y,s,s,.555*s,'pot')
 z=bottom+s*(top-.011)
 if tree:plant('芙蓉',x,y,z,s*U(.694,1.007))
 else:plant('矮丛',x,y,z-.012,s*U(.224,.476))
 for i in range(5):
  a=i*tau/5+U(-.312,.312);rr=s*U(.171,.259)
  mums(x+rr*cos(a),y+rr*sin(a),z,s*U(.478,.738),flowers+(1 if i==3 else 0))
  plant('草汀',x+rr*cos(a),y+rr*sin(a),z-.021,s*U(.316,.618))
def planter_pair(x,y,s,typ,grade=None):
 for sign in (-1,1):
  z=courtZ(x*sign,y) if grade is None else grade
  pot(x*sign,y+(.281 if sign>0 and typ!=2 else -.109),z,s*(.957 if sign>0 else 1.),typ,typ+int(sign>0),True)
  ex=x*sign+sign*s*(.788 if sign<0 else .7);ey=y-(.39 if sign>0 else .567)*s
  if sign>0:ex+=.159*s
  if sign<0 and y< -58 and y> -90:continue
  pot(ex,ey,courtZ(ex,ey) if grade is None else grade,s*(.576 if sign>0 else .673),(typ+1)%4,typ)
def guardians():
 # An expressly interpretive pair of smaller carved guardians. The attested bridge lions are left in place.
 for sg in (-1,1):
  x=sg*5.456;y=-25.942
  source=D.objects['石狮 · 桥南'+('.001' if sg>0 else '')];me=source.data.copy()
  me.name='阶前 · 小石狮'
  me.transform(Matrix.Translation((-sg*12.471,248.73,0)))
  for i,m in enumerate(list(me.materials)):
   if m.name=='青白石 · 凿':me.materials[i]=slates[1]
   if m.name=='狮身青石 · 风化':me.materials[i]=slates[0]
  o=obj('阶下 · 石狮',me,(x,y,courtZ(x,y)),angle=-sg*.067,scale=(.534,.501,.542))
  bevel(o,.008);register('阶下石狮',x,y,1.214,1.452,2.02,'stone')
  o['依据']='阶前位置与尺度为美术推演。文字可证的大型石狮在桥南。'
def arrange_court():
 guardians()
 planter_pair(6.523,-63.426,1.061,0)
 planter_pair(10.197,-42.918,1.027,1)
 planter_pair(14.7,-24.958,1.251,2)
 planter_pair(27.812,-24.757,1.389,1)
 for sign in (-1,1):
  # Long raised beds along the galleries, the more formal arrangements stop shy of the processional route.
  for j,(x,y,w,d,h,k) in enumerate([(20.282,-41.941,3.477,3.634,.487,0),(22.192,-57.268,3.338,4.159,.506,5),(30.951,-45.135,3.376,3.67,.497,4),(37.647,-46.347,3.775,5.143,.481,1),(38.692,-36.244,6.644,4.151,.371,3),(36.84,-69.347,5.81,5.346,.496,2),(18.39,-73.191,4.038,3.498,.426,6),(43.159,-58.019,4.818,7.73,.329,7),(44.094,-28.202,4.613,3.784,.422,2)]):
   if sign<0 and j==3:w=4.386
   if j==0 and sign<0:k=5
   forecourt_bed(x*sign,y,w,d,h,k,typ=(j+int(sign>0))%4)
 pot(-35.028,-49.154,courtZ(-35.028,-49.154),.956,1,1,True)
 pot(-34.674,-49.927,courtZ(-34.674,-49.927),.623,3,2)
 pot(-30.949,-48.701,courtZ(-30.949,-48.701),.878,2,3,True)
 pot(-30.304,-48.05,courtZ(-30.304,-48.05),.741,0,1)
def outer_green():
 group('44｜仪门 · 庑前庭植')
 for sg in (-1,1):
  for j,(x,y,w,d,h,k) in enumerate([(17.192,-149.847,3.441,5.426,.47,2),(12.45,-117.041,4.28,3.26,.484,4),(21.671,-131.847,4.264,6.117,.448,1),(18.147,-105.698,3.974,3.717,.456,5)]):
   forecourt_bed(sg*x,y,w,d,h,k,.013,typ=j+int(sg>0))
 planter_pair(7.031,-137.131,1.085,2,.0124)
 planter_pair(6.719,-109.89,1.147,1,.0124)
arrange_court();outer_green()
(root/'records/flowerbeds.json').write_text(json.dumps(footprints,ensure_ascii=False,indent=1),encoding='utf8')
note('BEDS',len(footprints),sum(len(co.objects) for co in D.collections if co.name[:2] in ('41','44')))
