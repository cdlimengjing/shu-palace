"""Two different adult dabbling ducks, original lofted forms and folded feather
rows. Only the shore camera focuses on them. Their bodies, bills, pursuit and
foot strokes use the same positions as the spectrally integrated water surface."""
import sys,hashlib
sys.path.insert(0,str(root/'src'))
import waterfowl_clock as fowl
def birds_on_water(school=False):
 if school:
  import flock_clock as motion
 else:motion=fowl
 group('51｜回池 · 双凫')
 R.seed(189436)
 def down(n,a,c,gloss=.569,velvet=.123,irid=0.,bill=False):
  s=Shader('凫羽 · '+n,a,gloss)
  p=s.tex()
  b=s.noise(s.vec('MULTIPLY',p,(1.,2.8,4.62)),139.,3.21,.591,.477)
  n=s.noise(s.vec('MULTIPLY',p,(.784,1.2,2.)),48.,3.9,.538,.481)
  g=s.add('NewGeometry').outputs['Random Per Island']
  drift=s.mix(s.remap(n,.214,.807,.091,.979),a,c)
  shade=s.mix(1,drift,s.remap(g,.093,.961,.823,1.151),'MULTIPLY')
  s.set('Base Color',s.mix(1,shade,s.remap(b,.191,.816,.616,1.437),'MULTIPLY'))
  s.set('Roughness',s.remap(n,.26,.78,gloss-.068,gloss+.06))
  s.set('Specular IOR Level',(.196 if school else .266) if not bill else .377)
  s.set('Sheen Weight',velvet);s.set('Coat Weight',.077 if not bill else .23)
  s.set('Coat Roughness',.227);s.bump(b,.232,.000337 if not bill else .000084)
  if irid:
   s.set('Metallic',.167);s.set('Coat Weight',.286)
   n=s.add('LayerWeight')
   s.set('Base Color',s.mix(s.remap(n.outputs['Facing'],.16,.781),shade,irid))
  return s.m
 bark=down('藕褐','49321e','644525')
 chest=down('赤褐','48251c','813b27')
 soot=down('栗墨','211d18','3f3424')
 ink=down('尾翎','111415','252627')
 oat=down('穗黄','765938','a6845a')
 shell=down('芦白','b19f7e','d9c8a3')
 silver=down('湿灰','77766c','b2afa0')
 sand=down('狸黄','937448','c19b66')
 cream=down('白颈','bdb6a1','e2e2d2')
 teal=down('墨绿','10231b','0e4234',.326,.077,'152436')
 speculum=down('翼镜','15232d','253c5a',.316,.061,'293463')
 oil=down('绿喙','8f773a','c4a351',.389,.013,bill=True)
 rust=down('麻喙','5c412e','a97445',.481,.016,bill=True)
 leg=down('蹼','873e24','c36932',.472,.023,bill=True)
 spot=down('喙甲','1c1511','352d26',.411,.025,bill=True)
 eyelid=down('眼眶','2f1e11','6b4727',.364,.034,bill=True)
 iris=material('凫 · 乌睛','181009',.126)
 blink=material('凫 · 瞳','090707',.083)
 wet=material('凫 · 眼神光','d1ddd3',.117)
 def spline(points,n=4):
  data=np.asarray(points,dtype=np.float64);q=[]
  for j in range(len(data)-1):
   a,b,c,d=data[max(j-1,0)],data[j],data[j+1],data[min(j+2,len(data)-1)]
   for u in np.linspace(0,1,n,endpoint=False):
    q.append(.5*(2*b+u*((c-a)+u*((2*a-5*b+4*c-d)+u*(-a+3*b-3*c+d)))))
  return np.vstack(q+[data[-1]])
 def loft(m,outline,col,steps=4,res=28,axis='x'):
  profiles=spline(outline,steps)
  start=len(m.v)
  for i,(u,z,ry,rz) in enumerate(profiles):
   k=len(m.v)
   for t in arange(res):
    if axis=='x':m.v.append((u,ry*cos(t),z+rz*sin(t)))
    elif axis=='z':m.v.append((z+rz*cos(t),ry*sin(t),u))
   if i:m.bridge(k-res,k,res,col(u) if callable(col) else col,True)
  m.poly(tuple(range(start,start+res))[::-1],col(profiles[0,0]) if callable(col) else col)
  m.poly(tuple(range(k,k+res)),col(profiles[-1,0]) if callable(col) else col)
  return profiles
 def feather(m,p,d,bend,normal,width,colour,edge=None,spine=None,fork=.0):
  p=V(p);d=V(d);bend=V(bend);normal=V(normal).normalized()
  side=d.cross(normal).normalized()
  w=width
  def path(t,r):
   return p+d*t+bend*sin(pi*t)+side*(r*w*(.016+sin(pi*t**1.41)**.723)) + normal*(.087*w*cos(1.58*r)+.00153*sin(t*pi)-fork*t*t*r*r)
  T=[.0,.179,.369,.52,.735,.868,.953,1.]
  m.grid([[path(t,f) for f in [-1.,-.456,-.01,.52,1.]] for t in T],colour,True)
  if edge:
   for sign in (1,-1):m.grid([[path(t,sign*r)+normal*.00011 for r in [.847,1.01]] for t in T],edge,True)
  if spine:m.tube([path(t,0)+normal*.00029 for t in T[:-1]],[.000351,.000313,.000284,.000207,.000156,.000093,.000027],spine,3,False)
 result=[]
 for bird in (range(7) if school else (0,1)):
  male=motion.profiles[bird][1] if school else bool(bird)
  mother=obj('青首 · 随波' if male else '麻羽 · 觅食')
  mother.empty_display_size=.09;ratio=motion.profiles[bird][0] if school else 1.099 if male else 1.026;mother.scale=(ratio,)*3
  mother['个体']=bird
  if bird>1:mother.name='游凫 · '+('雄' if male else '雌')+'%02d'%bird
  breast=chest if male else oat
  plumage=silver if male else bark
  crown=teal if male else oat
  bill=oil if male else rust
  wing=ink if male else soot
  M=Mesh()
  outline=[(-.224,.089,.005,.004),(-.197,.065,.036,.029),(-.165,.046,.061,.054),(-.093,.031,.087,.078),(-.022,.026,.097,.09),(.046,.029,.096,.094),(.096,.036,.083,.088),(.142,.046,.057,.063),(.159,.043,.032,.036),(.167,.041,.004,.006)]
  surface=loft(M,outline,lambda x:breast if x>.071 else plumage if x>-.143 else ink if male else bark)
  def shellpoint(x,theta,off=0.):
   a,r,h=[float(np.interp(x,surface[:,0],surface[:,i])) for i in (1,2,3)]
   return V((x,(r+off)*cos(theta),a+(h+off)*sin(theta)))
  # Contour feathers overlap like shingles, dark ground and fine cream margins.
  # No mapped raster feather decals or camera-facing leaves.
  for j,x in enumerate(np.linspace(-.152,.146,17)):
   for h in range(22):
    angle=-.39+(h+U(-.26,.26))*(pi+.76)/21.
    u=x+U(-.006,.007)
    length=U(.029,.052)*(1.16-.391*j/16)
    p=shellpoint(u,angle,.00042)
    angle1=angle+U(-.024,.024)
    q=shellpoint(u-length,angle1,.00127)
    n=V((0.,cos(angle),sin(angle)))
    if male:
     c=pick([chest,chest,bark]) if x>.077 else pick([silver,silver,silver,shell]) if x>-.121 else ink
     edge=chest if x>.077 else shell if U(0,1)<.318 else None
    else:
     c=pick([oat,bark,soot,bark,oat]) if x<.102 else pick([oat,bark,oat])
     edge=pick([sand,oat,sand,shell])
    feather(M,p,q-p,n*.003,n,U(.008,.013),c,edge,None)
  # A pair of long folded wings, under-coverts, primaries and the violet speculum.
  for side in (-1,1):
   for i in range(8):
    t=i/7
    p=V((-.037,.061*side,.062+.034*t))
    q=V((-.242+.049*t,side*(.013+.035*(1.-t)),.077+.045*t))
    feather(M,p,q-p,(0,side*.018,.016),(0,side*.78,.62),.018,wing,plumage,ink)
   for i in range(11):
    t=i/10.
    p=V((.056-.036*t,side*(.078-.028*t),.067+.047*t))
    q=V((-.162-.045*t,side*(.067-.042*t),.051+.058*t))
    n=V((0,side*(1.-.64*t),.227+.76*t))
    col=speculum if 2<=i<=4 else cream if i==1 or i==5 else wing
    feather(M,p,q-p,(0,side*.017,.019),n,.0126,col,ink if 1<i<5 else None,None)
   for j in range(4):
    for i in range(8):
     t=i/7.;x=.049-.023*j+U(-.005,.006)
     a=.241+1.255*t
     n=V((0,side*cos(a),sin(a)))
     p=shellpoint(x,a,.0062);p.y*=side
     d=V((-U(.053,.094),-.009*side,-.012))
     c=pick([silver,silver,soot,silver] if school else [silver,soot,bark]) if male else pick([soot,oat,bark,bark,soot])
     feather(M,p,d,(0,side*.0064,.016),n,.015,c,(silver if male else oat) if school else (shell if male else sand),wing)
  for i in range(11):
   a=(i-5)/5
   p=V((-.145,.025*a,.081))
   q=V((-.253+.026*a*a,.057*a,.138-.031*abs(a)))
   feather(M,p,q-p,(0,.004*a,-.025),(0,0,1),.014,cream if abs(a)>.79 and male else plumage,wing)
  if male:
   for i in [-1,1]:
    M.tube([(-.155,.011*i,.106),(-.213,.016*i,.115),(-.234,.019*i,.135),(-.235,.019*i,.154),(-.223,.01*i,.16),(-.209,.008*i,.142)],[.0053,.0061,.0066,.0051,.0043,.0012],ink,7)
  body=M.finish('凫身 · 覆羽与翼镜',parent=mother)
  # The curved neck eases into the breast and flexes continuously toward the surface.
  def throat(d):
   q=Mesh()
   neutral=np.array([[.058,.084,.062,.058],[.102,.087,.056,.059],[.129,.092,.046,.046],[.153,.099,.033,.032],[.179,.111,.031,.029],[.205,.126,.035,.036],[.223,.135,.03,.033]])
   reach=np.array([[.056,.082,.062,.059],[.088,.093,.059,.061],[.104,.116,.049,.058],[.101,.144,.039,.051],[.088,.166,.034,.048],[.071,.188,.034,.043],[.058,.207,.029,.038]])
   bend=neutral*(1-d)+reach*d
   # Ring orientation follows the vertebral tangent in the sagittal plane.
   smooth=spline(bend,5)
   for j,(z,x,a,c) in enumerate(smooth):
    direction=smooth[min(j+1,len(smooth)-1)]-smooth[max(j-1,0)]
    angle=atan2(direction[1],direction[0])
    if j<5:angle*=j/5.
    top=len(q.v)
    for u in arange(30):q.v.append((x+c*cos(u)*cos(angle),a*sin(u),z-c*cos(u)*sin(angle)))
    if j:
     t=j/(len(smooth)-1)
     C0=breast if t<.478 else cream if t<.566 and male else crown if male else sand
     q.bridge(top-30,top,30,C0,True)
   return q
  neck=throat(.0).finish('凫颈 · 俯身',parent=mother)
  neck.shape_key_add(name='回首')
  shapes=[]
  for d in (.5,1.):
   shape=neck.shape_key_add(name='探水' if d==.5 else '入水')
   shape.data.foreach_set('co',np.array(throat(d).v,'f').ravel());shapes.append(shape)
  head=obj('凫首 · 顾盼',parent=mother)
  H=Mesh()
  profile=[(-.052,.002,.006,.008),(-.048,.004,.019,.023),(-.037,.004,.031,.035),(-.023,.006,.037,.042),(-.004,.006,.04,.044),(.013,.004,.039,.042),(.024,.001,.035,.035),(.037,-.003,.027,.025),(.045,-.006,.014,.016),(.049,-.009,.002,.006)]
  hp=loft(H,profile,crown,4,36)
  if not male:
   # Cream supercilium and the darker stripe that passes through the eye.
   for s in [-1,1]:
    for j,(e,h,c) in enumerate([(-.01,.0093,sand),(.0053,.0051,soot),(.0174,.0069,shell),(.0312,.0054,bark)]):
     lines=[]
     for i in range(22):
      t=i/21;x=-.047+t*.083
      z,ry,rz=[float(np.interp(x,hp[:,0],hp[:,k])) for k in (1,2,3)]
      row=[]
      for tick in (-1,0,1):
       dz=e+.003*sin(3.47*t+.27)+h*tick*sin(t*pi)**.43
       dz=max(-rz*.986,min(rz*.986,dz))
       Y=ry*sqrt(max(.0,1.-(dz/rz)**2))
       row.append((x,s*(Y+.00053),z+dz))
      lines.append(row)
     H.grid(lines,c,True)
  billprofile=[(.022,-.012,.009,.013),(.035,-.012,.021,.016),(.047,-.017,.019,.011),(.065,-.024,.019,.008),(.081,-.028,.021,.007),(.094,-.03,.019,.006),(.101,-.031,.011,.004),(.104,-.032,.002,.002)]
  loft(H,billprofile,bill,4,24)
  H.ball((.098,0,-.028),(.0076,.007,.0039),spot,14)
  eyes=[]
  for side in [-1,1]:
   H.tube([(.041,.019*side,-.02),(.061,.0192*side,-.026),(.081,.021*side,-.029),(.094,.0181*side,-.031),(.101,.01*side,-.031)],[.0017,.0016,.0013,.0011,.00072],spot,6)
   H.ball((.051,.0112*side,-.0091),(.0043,.0021,.0016),spot,12,5,Euler((side*.34,.33,.19*side)).to_matrix())
   orbit=(.0093,side*.0371,.0121)
   H.ball(orbit,(.0082,.0036,.0079),eyelid,19,10)
   E=Mesh();E.ball((0,0,0),(.0068,.00461,.0065),iris,21,11)
   E.ball((.001,side*.0031,.0001),(.0041,.0021,.0042),blink,15)
   E.ball((.0022,side*.00489,.0017),.00093,wet,9)
   eyes.append(E.finish('凫眼 · 瞬膜',orbit,parent=head))
  H.finish('凫首 · 眉斑与喙',parent=head)
  # Alternating adduction and extension below the surface. The web opens on
  # the power stroke. The toe rays are carried together during recovery.
  feet=[]
  for side in (-1,1):
   hip=obj('跗 · 划水',pos=(-.069,.051*side,-.011),parent=mother)
   L=Mesh()
   L.tube([(0,0,0),(-.018,.006*side,-.039),(-.021,.019*side,-.092)],[.012,.0082,.0068],leg,9)
   L.finish('凫 · 跗跖',parent=hip)
   web=Mesh()
   coords=[]
   for i in range(3):
    x=.049 if i!=1 else .065;y=(i-1)*.029
    web.tube([(0,0,0),(.036,.48*y,-.008),(x,y,-.018)],[.0049,.0031,.0015],leg,6)
    coords.append((x,y,-.018))
   for i in range(2):web.face([(0,0,0),coords[i],(.043,coords[i][1]+.013,-.012),coords[i+1]],leg)
   pad=web.finish('凫 · 蹼',pos=(-.021,.019*side,-.092),parent=hip)
   feet.append((hip,pad))
  def key(k,t):
   x,y,yaw,speed,phase,dip,turn=motion.state(k,t)
   frame=1009+round(t*24)
   dx=x-155;dy=y-275
   surface=sum(amp*sin(dx*kx+dy*ky+.37*sin(dx*2+dy*.6+j*.42)+vel*frame/24) for j,(kx,ky,amp,vel) in enumerate([(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]))
   pos=(x,y,-.25+surface+.00287*sin(phase*2)-.0013*cos(2.251*t+k))
   roll=.026*sin(phase)+.0207*cos(2.422*t+.93*k)
   pitch=.011*cos(phase*2)+.0124*sin(2.951*t+.614)+.078*dip
   put(mother,frame,pos,(roll,pitch,yaw+.029*sin(phase+.44)))
   a=.135+.0117*sin(phase*2-.21)+.0063*sin(3.43*t+k)+.072*dip
   z=.219+.004*sin(phase*2-.36)+.0031*cos(2.77*t+k)-.152*dip
   angle=.0245*sin(phase*2+.11)+.0415*cos(3.14*t+.9*k)+.614*dip
   put(head,frame,(a,.014*sin(turn),z),(-roll+.034*sin(t*3.01+k),angle,turn))
   for shape,val in zip(shapes,[1.-abs(2*dip-1.),max(.0,2*dip-1)]):
    shape.value=val;shape.keyframe_insert(data_path='value',frame=frame)
   for j,(hip,pad) in enumerate(feet):
    p=phase+(pi if j==0 else 0)
    put(hip,frame,rot=(.19*cos(p),1.055*sin(p)-.177,.067*sin(p+.45)))
    put(pad,frame,rot=(0,.63+.74*cos(p)-.513*sin(p),.07*sin(p)),scale=(1,.36+.64*(.5+.5*cos(p)),1))
   for eye in eyes:
    e=1.-max(.93*exp(-((t-u-(.67*sin(k*3.87) if k>=2 else 0))/.044)**2) for u in ([1.926,3.738,7.11,8.91] if not k else [1.441,2.933,6.11,9.641]))
    put(eye,frame,scale=(1,.93+.07*e,e))
   return [frame,*[round(k,6) for k in (*pos,yaw,phase,dip,speed)]]
  states=[key(bird,(f-1009)/24.) for f in range(1001,1257)]
  note('DUCK',mother.name,len(body.data.polygons),len(states))
  result.append(dict(name=mother.name,scale=ratio,steps=states,leavesOfWing=len(body.data.polygons)))
 # The principal ducks do not show up at the bridge again a moment later.
 if 'edition' in args and 'skip' not in args:
  p=root/'records'/('flock.json' if school else 'waterfowl.json')
  p.write_text(json.dumps(dict(performance=result,clearance=json.loads((root/'work'/('flock-bound.json' if school else 'waterfowl-design.json')).read_bytes())),ensure_ascii=False),encoding='utf8')
if globals().get('whole_flock'):
 for o in list(D.collections['51｜回池 · 双凫'].objects):kill(o)
 birds_on_water(True)
else:birds_on_water()
