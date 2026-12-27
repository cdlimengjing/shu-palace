"""Contact work in shadow and near the west aisle. These do not change the survey coordinates."""
import numpy as np,ast
R.seed(61248)
def windel():
 # Low body vertices from the source scan include the start of the clavicle.
 # Blend the moving head into the independently skinned junction, including all morphs.
 for o in list(D.collections['43｜西庑 · 收叶'].objects)+list(D.collections['42｜王府执事 · 值守与递送'].objects)+list(D.collections['45｜仪门 · 班直与通报'].objects):
  if not o.name.startswith('面 ·') or o.type!='MESH' or o.data.get('nape'):continue
  me=o.data
  for source in [me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []):
   d=np.empty(len(me.vertices)*3,np.float32);source.foreach_get('co',d)
   p=d.reshape((-1,3));x,y,z=p.T
   f=np.clip((-.089-z)/.058,0,1);f=f*f*(3-2*f)
   g=f*np.clip((y+.087)/.066,0,1)
   x*=1-.662*g
   y+=(np.minimum(y,.022)-y)*g-.023*g
   z-=.024*g
   source.foreach_set('co',d)
  me['nape']=True;me.update()
def softskin(actor):
 for ob in actor.children:
  if ob.name.startswith(('交领','衣裾','通袖','掌','面 ·','小腿','裤','腿','上臂','履')) and not any(m.type=='SUBSURF' for m in ob.modifiers):
   smooth=ob.modifiers.new('布边软化','SUBSURF');smooth.render_levels=1;smooth.levels=0
def dew():
 # Darkened weave, repeated handling, varied strips and a damp ring on the underside.
 it=D.objects['庭下 · 收叶竹箩']
 for i,m in enumerate(list(it.data.materials)):
  if m.name not in ('棕绳','篾条','青篾','楠木'):continue
  new=m.copy();new.name='庭箩 · '+m.name;it.data.materials[i]=new
  t=Shader('',tree=new.node_tree)
  t.bs=next(v for v in t.nt.nodes if v.type=='BSDF_PRINCIPLED')
  inp=t.bs.inputs[0];prev=inp.links[0].from_socket if inp.links else inp.default_value[:]
  p=t.pos();x,y,z=t.split(p);a=t.noise(p,14.671,3,.627,.191);b=t.noise(p,432,3.8,.59,.312)
  var=t.remap(t.add('NewGeometry').outputs['Random Per Island'],.031,.951,.571,1.131)
  pat=t.mix(t.remap(b,.21,.78,.267,.69),t.mix(t.remap(a,.18,.762,.017,.952),'5a3f24','90734e'),prev)
  pat=t.mix(1,pat,t.op('MULTIPLY',var,t.remap(a,.211,.764,.571,1.046)),'MULTIPLY')
  pat=t.mix(t.remap(t.op('ADD',z,t.op('MULTIPLY',a,.062)),.072,.162,.87,0.,True),pat,'332317')
  t.set('Base Color',pat);t.set('Roughness',t.remap(a,.22,.769,.591,.859));t.set('Specular IOR Level',.187)
  t.bump(b,.322,.00067)
 for ob in D.collections['43｜西庑 · 收叶'].objects:
  if ob.name.startswith('竹帚 · 束篾'):
   s=ob.data.materials[0]
   if D.materials.get('庭箩 · 篾条'):ob.data.materials[0]=D.materials['庭箩 · 篾条']
def geofall():
 # Additional small fragments, decaying petals and thin chips settle around the foot of each planting.
 R.seed(928637)
 court_functions('sweeping',('fallen',));court_functions('ground',('courtZ',))
 shades=[m for m in D.materials if m.name.startswith('沾泥 · 庭叶')]
 shades+=[D.materials['叶脉 · '+str(i)] for i in [2,3,5]]
 erode=[m for m in D.materials if m.name.startswith(('小菊 · 2','小菊 · 0','芙蓉 ·'))]
 dark=[m for m in D.materials if m.name.startswith('山石 ·')]
 allitems=json.loads((root/'records/flowerbeds.json').read_bytes())
 for exterior in (False,True):
  group('44｜仪门 · 庑前庭植' if exterior else '41｜庭前 · 花台与叠山')
  M=Mesh()
  for row in allitems:
   x0,y0=row['center'];w,d=row['extent']
   if (y0<-90)!=exterior:continue
   for k in range(round((w+d)*9.84)):
    if row['category']=='pot':
     a=U(0,tau);r=w*.49+R.expovariate(3.716)
     x=x0+cos(a)*r;y=y0+sin(a)*r
    else:
     a=pick([-1,1]);r=R.expovariate(2.31)+.037
     if k%2:x=x0+U(-w,w)*.56;y=y0+a*(d*.5+r)
     else:x=x0+a*(w*.5+r);y=y0+U(-d,d)*.56
    z=.0146 if exterior else courtZ(x,y)+.0021
    a=U(0,tau)
    if R.random()<.477:
     r=U(.003,.022)
     M.ball((x,y,z),(r,r*.734,r*.211),pick(dark),5,3)
    elif k%7:
     fallen(M,x,y,z,a,U(.034,.126),U(.011,.031),pick(shades),U(-3,3))
    else:
     p=V((x,y,z+.005));u=V((cos(a),sin(a),0));v=V((-u.y,u.x,0))
     M.grid([[p+u*(.032*t)+v*(.017*f*(1-.88*t*t))+V((0,0,.0043*(t*t+f*f)+.002*sin(9.71*f+a))) for f in (-1,-.44,.191,.62,1)] for t in (-1,-.4,0,.76,1)],pick(erode),True)
  M.finish('庭隅 · 风卷余花',uv=True)
def flagstone():
 # Fine damp granular patches and dirt where the path is not swept. Preserve large hand-hewn differences.
 m=D.materials['殿庭 · 青石'];t=Shader('',tree=m.node_tree)
 t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 def inp(k):
  a=t.bs.inputs[k];return a.links[0].from_socket if a.links else a.default_value
 add=lambda a,b:t.op('ADD',a,b);mul=lambda a,b:t.op('MULTIPLY',a,b)
 p=t.pos();x,y,z=t.split(p)
 terrace=t.remap(z,.099,.254,1,0,True)
 wear=t.noise(p,.538,6.4,.697,.516)
 sand=t.noise(p,92.382,4.15,.629,.397)
 spatter=t.noise(t.vec('MULTIPLY',p,(.713,1.147,.733)),6.826,5.17,.781,.447)
 damp=t.remap(add(mul(wear,.6),mul(spatter,.4)),.323,.638,0.,.818,True)
 pat=mul(terrace,t.remap(add(mul(spatter,.61),mul(sand,.39)),.557,.771,.01,.348,True))
 c=inp('Base Color')
 c=t.mix(1,c,t.remap(sand,.213,.821,.793,1.209),'MULTIPLY')
 c=t.mix(mul(damp,terrace),c,t.mix(.349,c,'342e26'))
 c=t.mix(pat,c,'453b2f')
 t.set('Base Color',c)
 t.set('Roughness',t.mix(mul(terrace,mul(.618,damp)),inp('Roughness'),.348))
 t.bump(sand,.19,.0026,inp('Normal') if t.bs.inputs['Normal'].links else None)
windel()
for nm in ('扫花径','听差过庭','门中 · 传话','典膳所 · 送盏'):
 owner=next(o for o in D.objects if o.type=='EMPTY' and o.name.endswith(' · '+nm))
 softskin(owner)
# Add a narrow inner neckband below the nape while the back bends. Keep the old tunic's colours.
actor=next(o for o in D.objects if o.type=='EMPTY' and o.name.endswith(' · 扫花径'))
jacket=next(o for o in actor.children if o.name.startswith('交领'))
group('43｜西庑 · 收叶')
M=Mesh()
M.grid([[(.066*(1+.183*(1-t))*sin(a),-.009-.068*(1+.177*(1-t))*cos(a),.548+.069*t*(1-.768*max(0,cos(a))**2)+.007*cos(3*a)) for a in arange(44)] for t in (.0,.21,.753,.971,1)],D.materials['里衣'],True,True)
M.finish('短褐 · 颈后',parent=jacket)
dew()
if not 'court_functions' in globals():
 ss=(root/'src/inner_garden.py').read_text(encoding='utf8');exec(ss[ss.index('def court_functions'):ss.index('court_functions(\'ground\'')],globals())
twine=D.materials['棕绳']
geofall();flagstone()
note('COSTUME AND PAVING')
