import bpy,math,random,os,sys,time,mathutils
from math import *
from mathutils import Vector
from random import uniform as U,choice as pick
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.render.fps=24;s.frame_end=1440;s.render.resolution_x=3840;s.render.resolution_y=2160
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=14
s.render.filepath='//frames/'
s.cycles.samples=32;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=2.5
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('初霁｜云层')
s.world.use_nodes=True
s.view_settings.exposure=-.36
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def new(t):return nt.nodes.new(t)
def link(a,b):nt.links.new(a,b)
nt=s.world.node_tree
sky=new('ShaderNodeTexNoise');sky.inputs['Scale'].default_value=7;sky.inputs['Detail'].default_value=6
co=new('ShaderNodeTexCoord');link(co.outputs['Normal'],sky.inputs['Vector'])
ramp=new('ShaderNodeValToRGB');e=ramp.color_ramp.elements;e[0].position=.32;e[0].color=(.16,.32,.51,1);e[1].position=.64;e[1].color=(1.72,1.75,1.84,1)
link(sky.outputs[0],ramp.inputs[0]);bg=nt.nodes.get('Background');link(ramp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.05
def light(name,pos,aim,en,size,typ='AREA',col=(1,.82,.65)):
 d=bpy.data.lights.new(name,typ);d.energy=en;d.color=col
 if typ=='SUN': d.angle=size
 else:d.shape='DISK';d.size=size
 ob=bpy.data.objects.new(name,d);s.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light('晨光',(8,-5,4.1),(0,0,0),6.05,.095,'SUN',(1,.78,.51))
def mat(name,h,rough=.55,tex=0,bump=.15,metal=0):
 global nt
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=color(h)
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(h);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if tex:
  c=new('ShaderNodeTexCoord');no=new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=tex;no.inputs['Detail'].default_value=4;no.inputs['Roughness'].default_value=.66
  link(c.outputs['Object'],no.inputs[0])
  r=new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.24;e[0].color=tuple(v*.39 for v in color(h)[:3])+(1,);e[1].position=.78;e[1].color=tuple(v*1.28 for v in color(h)[:3])+(1,);link(no.outputs[0],r.inputs[0]);link(r.outputs[0],p.inputs[0])
  b=new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.045;link(no.outputs[0],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
  if name in ['雨庭','水镜']:
   rr=new('ShaderNodeMapRange');rr.inputs[1].default_value=.35;rr.inputs[2].default_value=.65;rr.inputs[3].default_value=.065;rr.inputs[4].default_value=rough
   link(no.outputs[0],rr.inputs[0]);link(rr.outputs[0],p.inputs['Roughness'])
   if name=='水镜':
    a=new('ShaderNodeVectorMath');a.operation='ADD';link(c.outputs['Object'],a.inputs[0]);link(a.outputs[0],no.inputs[0])
    a.inputs[1].driver_add('default_value',1).driver.expression='frame*0.003'
    p.inputs['IOR'].default_value=1.38
 return m
stone=mat('阶石','a69882',.57,3);white=mat('石栏','d0c6b2',.55,5)
red=mat('朱漆','912b1b',.425,2,.047);wall=mat('宫墙','ab4330',.76,.64,.19)
wood=mat('楠木','51261a',.46,4);gold=mat('鎏金','e4ac4c',.31,0,0,.62)
green=mat('孔雀绿琉璃','227268',.24,2,.045);tile=mat('暗碧','144039',.3);teal=mat('旋彩','267776',.48);blue=mat('青枋','15364a',.44)
brick=mat('雨庭','706e68',.52,.85,.15);water=mat('水镜','244842',.15,1.75,.21)
dark=mat('底缝','393533',.67);paper=mat('窗纱','d5bd8b',.72)
grey=[mat('筒瓦'+str(i),h,.52) for i,h in enumerate(['42474b','505054','62605e','474c4d','595855'])]
lime=mat('灰墙','baab94',.8);earth=mat('大地','75664f',.9,.25);moss=mat('苔地','505934',.9,.62)
trunk=mat('树干','43372b',.8);leaves=[mat('枝叶'+str(i),h,.8) for i,h in enumerate(['253d25','4c642d','728343','364c29','ac903f','9b5330','898845'])]
random.seed(1600)
v=[];f=[];mi=[];mats={}
def idx(m):
 if m not in mats:mats[m]=len(mats)
 return mats[m]
def face(points,m):
 i=len(v);v.extend(points);f.append(tuple(range(i,len(v))));mi.append(idx(m))
quads=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def block(ps,m):
 i=len(v);v.extend(ps);mi.extend([idx(m)]*6)
 f.extend([(i+a,i+b,i+c,i+d) for a,b,c,d in quads])
def box(x,y,z,dx,dy,dz,m):
 a=x-dx*.5;b=x+dx*.5;c=y-dy*.5;d=y+dy*.5;l=z-dz*.5;u=z+dz*.5
 block(((a,c,l),(b,c,l),(b,d,l),(a,d,l),(a,c,u),(b,c,u),(b,d,u),(a,d,u)),m)
def basis(p,q):
 z=(Vector(q)-Vector(p)).normalized();x=z.cross(Vector((0,0,1)) if abs(z.z)<.999 else Vector((0,1,0))).normalized();return x,z.cross(x)
def beam(p,q,w,t,m):
 x,y=basis(p,q);x*=w*.5;y*=t*.5
 block([tuple(Vector(a)+b) for a in [p,q] for b in [-x-y,x-y,x+y,-x+y]],m)
def rod(p,q,r,m,n=10):
 x,y=basis(p,q);a=Vector(p);b=Vector(q);i=len(v)
 for j in range(n):
  d=(x*cos(tau*j/n)+y*sin(tau*j/n))*r;v.extend((tuple(a+d),tuple(b+d)))
 f.extend((i+2*j,i+2*k,i+2*k+1,i+2*j+1) for j in range(n) for k in [(j+1)%n]);f.extend((tuple(range(i+2*n-2,i-1,-2)),tuple(range(i+1,i+2*n,2))));mi.extend([idx(m)]*(n+2))
def post(x,y,z,h,r,m,n=10):rod((x,y,z),(x,y,z+h),r,m,n)
def group(name):
 global coll
 coll=bpy.data.collections.new(name);s.collection.children.link(coll)
def flush(name,x=0,y=0,z=0,ang=0):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f)
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',mi);me.update()
 ob=bpy.data.objects.new(name,me);coll.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler.z=ang
 v.clear();f.clear();mi.clear();mats.clear();return ob
def copy(ob,x,y,z=0,ang=0,scale=1):
 a=bpy.data.objects.new(ob.name,ob.data);coll.objects.link(a);a.location=(x,y,z);a.rotation_euler.z=ang;a.scale=(scale,)*3;return a
def run(name):
 path=name+'.py'
 if os.path.exists(path):exec(compile(open(path,encoding='utf-8-sig').read(),path,'exec'),globals())


def roof(w,d,z,h,detail=1,cm=green):
 # 四坡同顶，脊端向上起翘
 a=w*.5;b=d*.5;k=min(a,b)*.87;steps=9 if detail else 4
 for side in range(4):
  A,B=(a,b) if side%2==0 else (b,a)
  def at(t,u,l=0):
   X=(A-k*t)*u;Y=-(B*(1-t) if A>=B else B-k*t)
   if A==B:Y=-(B-k*t)
   if A<B:X=A*(1-t)*u
   if A==B:X=A*(1-t)*u;Y=-B*(1-t)
   Z=z+h*(t*.61+.39*t*t)+h*(.18*(1-t)**2+.046)*abs(u)**5+l
   return ((X,Y),(-Y,X),(-X,-Y),(Y,-X))[side]+(Z,)
  N=max(16,round(A*2/.225)) if detail else 14
  for j in range(N):
   u=j*2/N-1;u1=(j+1)*2/N-1
   for i in range(steps):
    t=i/steps;t1=(i+1)/steps
    P=at(t,u);Q=at(t,u1);R=at(t1,u1);S=at(t1,u)
    face([P,Q,R,S],cm)
    if detail:
     du=.23/N
     face([at(t,u-du),at(t,u,.071),at(t1,u,.071),at(t1,u-du)],cm)
     face([at(t,u,.071),at(t,u+du),at(t1,u+du),at(t1,u,.071)],cm)
   P=at(0,u);Q=at(0,u1)
   face([P,at(0,u,-.34),at(0,u1,-.34),Q],wood)
   if detail:rod(at(0,u,-.045),at(.04,u,-.045),.089,cm,7)
  for j in range(18):
   u=j/9-1;u1=(j+1)/9-1
   beam(at(0,u,-.25),at(0,u1,-.25),.26,.14,red)
   beam(at(0,u,-.11),at(0,u1,-.11),.21,.07,teal)
   face([at(0,u,-.31),at(.45,u,-.52),at(.45,u1,-.52),at(0,u1,-.31)],wood)
   if detail:
    for ii in range(max(1,int(A/3))):
     uu=u+ii/9/max(1,int(A/3));beam(at(0,uu,-.31),at(.34,uu,-.57),.115,.135,red)
  for i in range(steps):
   beam(at(i/steps,1,.12),at((i+1)/steps,1,.12),.32,.38,cm)
  if detail:
   for j in range(5):
    x,y,zz=at(.05+j*.043,1,.26);post(x,y,zz,.24,.11,cm);box(x,y,zz+.28,.22,.21,.16,cm)
   p=at(0,1,.2);beam(p,at(-.044,1,.91),.27,.27,cm)
 if a!=b:
  for i in range(20):
   def ridge(j,l):
    t=j/10-1;r=t*(max(a,b)-k);return (r if a>b else 0,r if b>a else 0,z+h+h*.046*t**6+l)
   beam(ridge(i,.18),ridge(i+1,.18),.52,.57,cm)
   beam(ridge(i,.49),ridge(i+1,.49),.61,.105,cm)
  for j in [0,20]:
   p=ridge(j,.38);q=ridge(j+(-.36 if j else .36),.92);beam(p,q,.6,.6,cm);beam(q,ridge(j+(.23 if j else -.23),1.58),.35,.37,cm)
def rail(p,q,z,spacing=2):
 a,b=Vector((*p,z)),Vector((*q,z));N=ceil((a-b).length/spacing)
 for i in range(N+1):
  x,y,_=a.lerp(b,i/N);box(x,y,z+.62,.27,.27,1.24,white);post(x,y,z+1.24,.12,.18,white,8);post(x,y,z+1.36,.15,.12,white,8)
 for dz,w,h in [(.18,.19,.24),(.55,.105,.37),(.94,.2,.16)]:
  offset=Vector((0,0,dz));beam(a+offset,b+offset,w,h,white)
def dais(w,d,h,full):
 for dz,W,H,m in [(.48,0,.96,stone),(.082,.45,.164,white),(.8,.26,.09,white),(.93,.56,.14,white)]:
  box(0,0,h*dz,w+W,d+W,h*H,m)
 if not h:return
 gates=[0] if w<40 else [-w*.34,0,w*.34]
 for side in [-1,1]:
  last=-w/2
  for x in gates:
   width=min(8,w*.29) if x==0 else 4.5
   for i in range(ceil(h/.16)):
    hh=h*(i+1)/ceil(h/.16)
    box(x,side*(d/2+.17+(ceil(h/.16)-1-i)*.34),hh/2,width,.35,hh,white)
   if full:
    for j in [-1,1]:
     xx=x+j*width*.5;beam((xx,side*(d/2+ceil(h/.16)*.34),.27),(xx,side*d/2,h+.25),.42,.57,white)
    rail((last,side*(d/2-.23)),(x-width/2,side*(d/2-.23)),h)
   last=x+width/2
  if full:
   rail((last,side*(d/2-.23)),(w/2,side*(d/2-.23)),h);rail((side*w/2,-d/2),(side*w/2,d/2),h)
def bracket(x,y,z,k):
 for j in range(3):
  level=z+j*.31*k
  box(x,y,level,.53*k,.53*k,.36*k,teal)
  for n in [-1,1]:
   p=(.34+j*.25)*k*n
   for a,b in [(p,0),(0,p)]:
    beam((x,y,level),(x+a,y+b,level+.24*k),.23*k,.2*k,blue)
    box(x+a,y+b,level+.28*k,.26*k,.25*k,.12*k,gold if j==1 else teal)
def hall(name,X,Y,w,d,H,N,pl=1.2,double=False,detail=False,mode='hall',angle=0):
 # eave columns
 a=w/2;b=d/2;step=w/N;k=min(H/7,1.2);z=pl+H
 if pl:dais(w+5,d+5,pl,detail)
 else:box(0,0,-.07,w+1,d+1,.14,wood)
 for side in [-1,1]:
  y=side*b
  for i in range(N+1):
   x=i*step-a
   post(x,y,pl,H,.32*k,red,48)
   post(x,y,pl,.35*k,.47*k,stone)
   post(x,y,pl+.32*k,.11*k,.39*k,white)
   if detail:
    post(x,y,z-.65*k,.085*k,.35*k,gold);bracket(x,y,z-.08*k,k)
    if i<N:
     bracket(x+step*.5,y,z-.08*k,k)
     for dx in [-.29,0,.29]:
      box(x+step*(.5+dx),y,z-.38*k,.69*k,.53*k,.17*k,teal)
   if i==N or mode in ('open','gate'):continue
   xx=x+step/2;yy=y-side*(5 if mode=='main' else min(1.25,d*.15));high=H-.8*k
   if abs(xx)<.1 and side==-1:continue
   if mode=='main' and abs(xx)>27:continue
   box(xx,yy,pl+high*.5,step,.14,high,red)
   box(xx,yy,pl+high*.61,step*.84,.17,high*.61,paper if mode!='main' else wood)
   if detail:
    for j in range(1,17):
     box(xx+(j-8.5)*step*.053,yy,pl+high*.61,.072,.24,high*.62,wood if j%4 else red)
    for j in range(13):box(xx,yy,pl+high*(.315+j*.05),step*.86,.23,.056,red)
    for j in [-1,1]:
     box(xx+j*.21*step,yy,pl+high*.16,step*.36,.21,high*.21,wood)
  for dz,dep,hei,m in [(0,.55,.86,blue),(-.52,.6,.17,red),(.42,.67,.14,red),(.23,.57,.044,gold),(-.22,.57,.044,gold),(.97,.86,.31,teal)]:
   box(0,y,z+dz*k,w+.5,dep*k,hei*k,m)
   box(side*a,0,z+dz*k,dep*k,d,hei*k,m)
  n=round(d/step)
  for i in range(1,n):
   yy=-b+i*d/n
   post(side*a,yy,pl,H,.33*k,red)
   if detail:bracket(side*a,yy,z,k)
  if mode not in ('gate','open'):
   box(side*(a-(6 if mode=='main' else .9)),0,pl+H/2,.34,d-(10 if mode=='main' else min(2.5,d*.30)),H,wall)
 box(0,0,z+.55*k,w+.1,d+.1,1.39*k,wood)
 if mode=='main':
  for x in range(-27,28,6):
   for y in [-10,-5,0,5,10]:
    post(x,y,pl,H,.46,red,64);post(x,y,pl,.45,.63,stone,16)
    for zz in [.45,H-.76,H-.61]:post(x,y,pl+zz,.075,.475,gold,20)
   box(x,0,z-.36,.55,21,.78,blue)
  for y in range(-10,11,5):box(0,y,z-.53,55,.54,.61,teal)
  for x in range(-26,27,2):
   box(x,0,z-.17,.1,20,.42,gold)
  for y in range(-10,11,2):box(0,y,z-.17,54,.1,.42,gold)
  box(0,-b,z-1.15,6.4,.32,2.55,gold);box(0,-b-.06,z-1.15,6.18,.27,2.33,blue)
 if double:
  roof(w+5.6*k,d+5.6*k,z+1.23*k,H*.57,detail)
  box(0,0,z+3.02*k,w-5*k,d-5*k,4.07*k,red)
  for o,t,mm in [(3.0,.46,blue),(3.34,.125,gold),(3.69,.55,teal),(4.04,.12,wood),(4.3,.32,red)]:
   box(0,0,z+o*k,w-4.7*k,d-4.7*k,t*k,mm)
  for i in range(N*2+1):
   for side in [-1,1]:bracket((w-5*k)*(i/N*.5-.5),side*(b-2.5*k),z+3.61*k,k)
  roof(w+.7*k,d+.7*k,z+4.68*k,H*.86,detail)
 else:roof(w+4.2*k,d+4.2*k,z+1.27*k,min(d*.44,H*.8),detail)
 return flush(name,X,Y,0,angle)


group('01｜国城与金水河')
def ground(x1,x2,y1,y2,m,z=-.06):
 box((x1+x2)/2,(y1+y2)/2,z-.15,x2-x1,y2-y1,.3,m)
ground(-3800,3800,-3800,3800,earth,-4)
ground(-2200,2200,-2200,-241,earth);ground(-2200,2200,-203,120,moss)
ground(-2200,2200,120,2200,moss,-1.12)
ground(-2200,100,120,2200,moss);ground(210,2200,120,2200,moss);ground(100,210,220,2200,moss)
ground(-2200,2200,-241,-203,water,-2.6)
for y in [-241,-203]:
 box(0,y,-1.45,4400,.85,3,stone)
 for i in range(-100,101):box(i*1.81,y,.105,1.8,1,.2,white)
for x in [-18,0,18]:
 B=4.5 if not x else 3.55
 for j in [-1,0,1]:
  for l in range(24):
   def ring(t,r):
    return -222+12.7*j-r*cos(t*pi/24),-2.72+r*.475*sin(t*pi/24)
   y,z=ring(l,5.56);Y,Z=ring(l+1,5.56)
   block([(a,b,c) for a in [x-B,x+B] for b,c in [(y,z),(Y,Z),(Y,.47),(y,.47)]],stone)
   for o in [-1,1]:
    a=x+o*(B+.012)
    face([(a,y,z),(a,Y,Z),(a,*ring(l+1,6.15)),(a,*ring(l,6.15))],white)
  for sign in [-1,1]:box(x,-222+12.7*j+sign*5.95,-1.2,B*2,.8,3.25,stone)
 for n in range(80):
  for i in range(6):
   box(x+(i-2.5)*B/3,-222+(n-39.5)*.475,.5,B/3-.009,.466,.126,brick)
 for o in [-1,1]:rail((x+o*(B-.2),-241),(x+o*(B-.2),-203),.53,1.5)
 for o in [-1,1]:
  for j in range(4):box(x,-222+o*(19.21+j*.36),.46-j*.14,2*B,.365,.21,stone)
ground(-29,29,-204,-92,brick,.005);ground(-35,35,-430,-241,brick,.005)
def fence(x,y,L,hh,along=False,cm=wall):
 for z,w,h,m in [(hh/2,1.65,hh,cm),(.38,1.92,.8,stone),(hh,1.97,.21,red),(hh+.26,2.24,.36,tile),(hh+.52,1.34,.21,green),(hh+.72,.37,.26,tile)]:
  box(x,y,z,w if along else L,L if along else w,h,m)
for a,b,c,d in [(240,-175,435,9.4),(321,-201,498,5.8)]:
 for j in [-1,1]:
  for y in [b,c]:fence(j*(a+20)/2,y,a-20,d)
  for l,r in [(b,41),(75,c)]:fence(a*j,(l+r)/2,r-l,d,True)
for y in [-91,58,132,200,279,344]:
 for j in [-1,1]:fence(j*131,y,216,4.3)
for x in [-88,88]:fence(x,108,540,4.55,True)
ground(-87,87,-92,360,brick,-.025)
ground(-70,70,-89,-13,dark,.002)
for i in range(-75,75):
 for j in range(117):
  box(i*.92+.23*(j%2),-88.4+j*.635,.015,.909,.625,.035,brick)
flush('宮垣 · 内外城及三桥')
group('02｜门殿序列')
hall('端礼门',0,-175,52,21,8,9,0,True,True,'gate')
hall('承运门',0,-91,45,17,7.1,7,0,False,True,'gate')
for i in [-1,1]:
 hall('角门',i*42,-91,12,7,4.5,3,0,False,False,'gate')
 for y in [-175,-91]:
  for x in [10,15,20]:
   box(x*i,y,3.4,5,8,7.6,wall)
 hall('体仁门' if i>0 else '遵义门',i*240,58,37,14,7,7,0,True,False,'gate',i*pi/2)
 hall('侧门',i*321,58,39,11,6,7,0,False,False,'gate',i*pi/2)
for x in [-21,-14,-6,6,14,21]:
 post(x,-199,0,10,.48,red,48);post(x,-199,.01,1.2,.74,white)
 for z in [7,8.2,9.5]:post(x,-199,z,.2,.59,gold)
for x,w,h in [(0,12,10),(-10,8,8.8),(10,8,8.8),(-17.5,7,8),(17.5,7,8)]:
 for z,t,m in [(h-2,.5,teal),(h-1,.68,red),(h-.58,.15,gold),(h-.33,.36,blue)]:box(x,-199,z,w,.73,t,m)
flush('棂星门 · 门阙')
hall('广智门',0,435,42,13,7,7,0,False,False,'gate')
hall('后门',0,498,42,11,5,7,0,False,False,'gate')
hall('承运殿 · 十一间',0,0,66,30,10,11,3.36,True,True,'main')
for name,y,w,d,h,n in [('圜殿',89,49,24,8,9),('存心殿',164,53,25,8.2,9),('寝殿',240,45,19,7,9),('后寝',313,36,16,6,7)]:
 hall(name,0,y,w,d,h,n,2,True)
for i in [-1,1]:
 hall('前庭东西庑',i*72,-36,76,11,5.5,15,1,False,True,'hall',-i*pi/2)
 for y in [85,162,245,316]:hall('配殿',i*63,y,43,11,5.1,9,1,False,False,'hall',-i*pi/2)
 for y in [-135,-49,15,97,168,236,313,396]:
  if i==1 and y==168:continue
  ob=hall('宗庙' if y==-135 and i==1 else '别院',i*160,y,43,18,6.8,9,1.6,y==-135 or y==236)
  for j in [-1,1]:
   copy(ob,i*160+j*46,y-10,0,pi/2,U(.53,.78))
   copy(ob,i*160+j*18,y-31,0,0,U(.37,.55))
for i in [-1,1]:
 for j in range(4):box(-271,-127, .5*j,41-6*j,41-6*j,.55,white)
flush('社稷坛')
group('03｜前殿内景')
run('interior');flush('前殿 · 屏座书案',0,0,3.36)
def label(txt,x,y,z,size):
 d=bpy.data.curves.new(txt,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.028
 d.font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf');d.font.pack();d.materials.append(gold)
 ob=bpy.data.objects.new(txt,d);coll.objects.link(ob);ob.location=(x,y,z);ob.rotation_euler.x=pi/2
label('殿運承',0,-15.212,12.23,1.74)
light('侧窗漫反射',(6,-8,10),(1,-5,4),690,5)
light('格扇透光',(-1,-9.3,10),(0,5,5),1580,7,'AREA',(.9,.93,1))
group('04｜东府苑囿')
run('garden');flush('回池 · 水道与桥',155,170)
hall('池心榭',155,170,12,9,4.24,3,0,False,True,'open')
for i in [-1,1]:hall('园廊',155+i*42,168,62,4.5,3.7,15,0,False,False,'open',pi/2)
group('05｜成都坊市')
for i in range(-26,27):
 for j in range(-25,25):
  X=i*39;Y=j*40
  if abs(X)<350 and -222<Y<527 or abs(Y+222)<39 or abs(X)<44 and Y<0:continue
  for u in [-1,1]:
   for h in [-1,1]:
    x=X+u*8.6+U(-1,1);y=Y+h*8+U(-1.6,1.6);a=U(6,8);b=U(3.4,6.5);z=U(3,5.6)+(3 if U(0,1)<.15 else 0)
    box(x,y,z/2-.2,2*a-1,2*b-1,z+.4,pick([lime,wood,stone]))
    cm=pick(grey)
    for l in [-1,1]:
     face([(x-a,y+b*l,z),(x+a,y+b*l,z),(x+a,y,z+2.2),(x-a,y,z+2.2)],cm)
     face([(x+l*a,y-b,z),(x+l*a,y+b,z),(x+l*a,y,z+2.2)],wood)
    box(x,y,z+2.24,a*2+.4,.27,.38,cm)
for o in [-1,1]:
 fence(o*1055,0,2100,11,True,grey[2]);fence(0,o*1055,2100,11,False,grey[2])
flush('府城 · 街巷')


group('06｜庭树')
def tree(x,y,num,aut):
 def limb(p,h,r,depth,az):
  a=az+U(-.78,.78);theta=U(.12,.41) if depth==3 else U(.54,1.4)
  q=p+h*Vector((cos(a)*sin(theta),sin(a)*sin(theta),cos(theta)));rod(p,q,r,trunk,6)
  if depth>0:
   for i in range(4):limb(q,h*U(.52,.83),r*.56,depth-1,a+i*1.58)
  else:
   c=pick(aut)
   for i in range(num):
    u=U(0,tau);v=U(-1,1);R=U(.35,1.3);t=Vector((cos(u)*R,sin(u)*R,v*.86));base=q+t
    S=U(.07,.26) if num>20 else U(.42,.79)
    aa=Vector((S*cos(u),S*sin(u),U(-.15,.19)));bb=Vector((-S*sin(u),S*cos(u),U(-.17,.16)))
    face([base+aa,base+bb,base-aa,base-bb],pick([c,c,pick(aut)]))
 limb(Vector((0,0,-.15)),3.72,.21,3,0)
 return flush('乔木',x,y)
T=[]
for i in range(7):
 T.append(tree(135+i*6,203+U(-4,4),75 if i<4 else 14,([leaves[4],leaves[5],leaves[6]] if i in (2,6) else leaves[:4])))
for x,y in [(-20,-23),(20,-24),(12,24),(-19,25),(-10,26),(4,28),(32.8,14),(-35,3),(9,5),(-34,-13),(36,-9),(29,24),(-29,28)]:
 copy(pick(T[:4]),155+x,170+y,0,U(0,6),U(.81,1.57))
for i in range(640):
 x=U(-318,318);y=U(-197,475)
 if abs(x)<91 or 95<x<215 and 115<y<225 or (abs(x)<218 and (abs(x)>107 and min(abs(y-k) for k in [-135,-49,15,97,168,236,313,396])<11)):continue
 copy(pick(T[4:]),x,y,0,U(0,6),U(.75,2.1))
for i in range(1000):
 x=U(-940,940);y=U(-940,940)
 if abs(x)<340 and -260<y<523 or abs(y+222)<26:continue
 copy(pick(T[4:]),x,y,0,U(0,6),U(.81,2.1))
for sign in [-1,1]:
 for i in range(12):
  copy(pick(T[:4]),sign*(33+i*8),-200,0,U(0,6),U(.75,1.48))
 for y in [-76,-10,15,45,68,116,138,205,266]:
  copy(pick(T[:4]),sign*55,y,0,U(0,6),U(.88,1.58))
group('07｜摄影')
run('detail');run('extra')
import json
shots=[
(1,'锦城晨霁',(-136,-585,216),(-58,-392,161),(0,8,0),(0,18,0),32),
(241,'金水三桥',(-10,-249,2.74),(-10,-237,3.92),(1,-220,1.94),(0,-204,4.94),26),
(361,'棂星门',(0,-234,2.12),(0,-217,2.26),(0,-181,5.2),(0,-179,6),25),
(481,'承运门',(0,-99,2.25),(0,-71,2.3),(0,0,7),(0,0,8.45),29),
(625,'承运殿',(-24,-57,3.32),(-8,-54,4.56),(-4,0,10.4),(0,0,11.35),24),
(769,'廊下',(-11,-17.15,5.21),(-2,-16.72,5.71),(-1,-12,8.6),(2,-9,8.92),25),
(847,'屏座',(-.72,-9.3,5.34),(-.45,-6.8,5.42),(0,5,5.95),(0,5,6.1),26),
(925,'案头',(.68,-7.52,4.92),(1.43,-7.02,4.69),(1.75,-5.94,4.30),(1.75,-5.94,4.31),36),
(1009,'回池',(166,147.6,1.9),(159,150.1,1.4),(153,167,2.76),(153,167,3.22),23),
(1153,'拱桥',(132,158,2.1),(136,157,2.6),(150,158,1.5),(152,160,1.5),26),
(1249,'北望南城',(74,357,76),(96,524,341),(0,82,3),(0,85,0),31)]
json.dump(shots,open('shots.json','w',encoding='utf8'),ensure_ascii=False,indent=2)
for n,(first,name,p,q,a,b,lens) in enumerate(shots):
 last=shots[n+1][0]-1 if n+1<len(shots) else 1440
 d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=6000;d.clip_start=.04
 if first==925:d.dof.use_dof=True;d.dof.aperture_fstop=6
 o=bpy.data.objects.new(name,d);coll.objects.link(o);s.timeline_markers.new(name,frame=first).camera=o
 if not n:s.camera=o
 for t in range(first,last+1):
  k=(t-first)/(last-first);k=.64*k+.36*k*k*(3-2*k)
  o.location=Vector(p).lerp(Vector(q),k);V=Vector(a).lerp(Vector(b),k)-o.location;o.rotation_euler=V.to_track_quat('-Z','Y').to_euler()
  o.keyframe_insert(data_path='location',frame=t);o.keyframe_insert(data_path='rotation_euler',frame=t)
  if first==925:d.dof.focus_distance=V.length;d.dof.keyframe_insert(data_path='focus_distance',frame=t)
# linear aerial perspective in scene-referred color
s.view_layers[0].use_pass_mist=True
mist=s.world.mist_settings;mist.start=8;mist.depth=2260;mist.falloff='LINEAR'
nt=bpy.data.node_groups.new('晨雾 · 空气透视','CompositorNodeTree');s.compositing_node_group=nt
nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
out=new('NodeGroupOutput');rl=new('CompositorNodeRLayers');mix=new('ShaderNodeMix');mix.data_type='RGBA'
rl.location=(-360,0);out.location=(300,0);curve=new('ShaderNodeMath');curve.operation='MINIMUM';curve.inputs[1].default_value=.64;curve.inputs[1].driver_add('default_value').driver.expression="1.0 if frame<241 or frame>=1249 else 0.64";curve.location=(-165,-290);link(rl.outputs['Mist'],curve.inputs[0]);link(curve.outputs[0],mix.inputs[0]);link(rl.outputs['Image'],mix.inputs[6]);mix.inputs[7].default_value=(.745,.786,.821,1);link(mix.outputs[2],out.inputs[0])
s.frame_set(110)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=6500;area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='MATERIAL'
for path in ['palace.py','garden.py','interior.py','detail.py','extra.py','shots.json','history.md']:
 bpy.data.texts.load(os.path.join(root,path),internal=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Shu.blend'),compress=True)





