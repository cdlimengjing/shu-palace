"""Plants grown in 3D. Far leaflets are low-detail folded geometry, not camera-facing cards."""
R.seed(72313)
def scans_prepare():
 if not (root/'work/nursery.blend').exists():raise RuntimeError('Run src/nursery.py from a blank Blender session first')
 ix=json.loads((root/'work/scans.json').read_text())
 skip=['shrub_01','moss_01']
 if 'fast' in args:skip+=['tree_small_02']
 with D.libraries.load(str(root/'work/nursery.blend'),link=False) as (src,dst):
  dst.meshes=[nm for k in ix if k not in skip for nm in ix[k]]
 return {k:[D.meshes[x] for x in v] for k,v in ix.items() if k not in skip}
scans=scans_prepare()
def scan(k,p,s=1,a=None,i=None,parent=None,name=None):
 m=pick(scans[k]) if i is None else scans[k][i]
 return obj(name or k,m,p,U(0,tau) if a is None else a,s,parent)
def leafmat(name,sh,softness=.24,gloss=.36):
 t=Shader(name,sh,gloss)
 p=t.tex();g=t.add('NewGeometry')
 per=g.outputs['Random Per Island']
 q=t.noise(p,3.72,2.2,.59)
 wash=t.remap(q,.135,.78,.37,1.32)
 fac=t.op('MULTIPLY',wash,t.remap(per,0,1,.62,1.62))
 c=t.mix(1,sh,fac,'MULTIPLY')
 t.set('Base Color',c);t.set('Specular IOR Level',.27)
 t.set('Roughness',t.remap(per,.1,1,gloss-.127,gloss+.096))
 back=t.add('BsdfTranslucent');t.connect(back.inputs[0],t.mix(1,c,(1.24,1.16,.807,1),'MULTIPLY'))
 mix=t.add('MixShader');mix.inputs[0].default_value=softness;t.connect(mix.inputs[1],t.bs.outputs[0]);t.connect(mix.inputs[2],back.outputs[0]);t.connect(t.out.inputs[0],mix.outputs[0])
 return t.m
fol=[leafmat('叶脉 · '+str(i),x) for i,x in enumerate(['536524','303e19','3c501e','64752a','253e2a','455833','738040','908631','976532','876b35','304829','535b25'])]
fresh=[fol[i] for i in (0,1,2,2,3,1,5,2,10,4,11,2,6)]
tawny=[fol[i] for i in (0,0,1,2,2,3,3,3,6,7,7,8,9,11)]
shoot=grain('青枝细梗','4c4a1f',.58,.203,(2,2,.87))
bark3=surface('香樟树皮','594532','chinese_hackberry_bark',1.085,(.025,.38),(.44,.87),.92,'BOX')
def curveleaf(m,p,length,width,az,el,c,roll=0,n=2,bend=.33,fold=.21,a=0):
 # One leaf sprung from p, with midrib, twist and curvature. n=2 uses just four triangles.
 dx=cos(az);dy=sin(az);dz=sin(el);r=cos(el)
 start=len(m.v)
 m.v.append(tuple(p))
 for j in range(1,n):
  t=j/n;u=t*length;r0=r*u
  x=p[0]+r0*dx-dy*u*t*a;y=p[1]+r0*dy+dx*u*t*a;z=p[2]+u*(dz+(1-t)*bend)
  w=width*sin(t*pi)**.77
  m.v.extend([(x+dy*w,y-dx*w,z+(fold-roll)*w),(x,y,z),(x-dy*w,y+dx*w,z+(fold+roll)*w)])
  k=start+(j-1)*3+1
  if j==1:
   m.poly((start,k,k+1),c,True);m.poly((start,k+1,k+2),c,True)
  else:m.bridge(k-3,k,3,c,True,False)
 k=len(m.v);m.v.append((p[0]+length*(r*dx-dy*a),p[1]+length*(r*dy+dx*a),p[2]+length*dz))
 m.poly((k-3,k,k-2),c,True);m.poly((k-2,k,k-1),c,True)
def breeze(o,amp=.045,speed=1.6,block=1,turn=.65):
 # Spatial phase across branches, with a fixed root. Motion prefigures the same NW breeze as the clouds.
 if not amp:return o
 m=o.data;p=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 x,y,z=p.T
 h=max(.1,float(z.max()))
 f=np.maximum(z/h,0)**1.67
 phi=U(0,6)
 o.shape_key_add(name='静')
 for j,(d,s,r) in enumerate([(amp,speed,1),(amp*.39,speed*1.91,-1)]):
  k=o.shape_key_add(name='细风'+str(j));k.slider_min=-1
  q=p.copy();u=f*d*(.77+.275*np.sin(x*1.13*block+y*.831*block+z*.63+2.7*j))
  q[:,0]-=u;q[:,1]+=u*(turn*r+.42*np.sin(x*1.57*block+y*2.14*block+phi));q[:,2]+=u*.34*np.cos(x*1.95+y+z*.2*block)
  k.data.foreach_set('co',q.ravel())
  drive(k,'value','0.74*sin(frame*%.7f+%.5f)+0.25*sin(frame*%.7f+%.5f)'%(s/24,phi+2.2*j,s*.027,phi))
 return o
def tree_proto(lod,season=0,willow=False):
 m=Mesh();variant=U(.82,1.19)
 colors=(tawny if season else fresh)+[pick(tawny if season else fresh)]*7
 spread=U(.73,1.13)
 ascend=U(-.238,.206)
 forks=pick([4,5,5,6]) if not lod else pick([4,5,5])
 limbStretch=U(.84,1.22)
 seedphase=U(0,tau)
 leafwidth=U(.74,1.22)
 heart=pick([bark3,bark3,bark,bark3]) if lod==0 else bark3
 # Growth follows a main leader with whorled lateral forks. Terminal branches arc down under their leaves.
 def grow(p,theta,el,L,w,lev):
  seg=6 if lev>=3 else (3 if lev>0 else 2)
  pts=[p];rs=[w]
  drift=U(-.225,.225);alpha=U(-.34,.34)
  for j in range(1,seg+1):
   t=j/seg
   az=theta+alpha*t+U(-.146,.146)
   phi=max(-1.35,min(1.69,el+(drift+(.0 if lev>1 else -.255))*t+U(-.19,.19)+(.0 if lev==3 else ascend)))
   p=p+V((cos(az)*cos(phi),sin(az)*cos(phi),sin(phi)))*(L/seg)
   pts.append(p);rs.append(w*(1-(.56 if lev>1 else .85)*t**.69))
  if lev>=1 or lod>=1:
   if lev==3:
    # A flared collar with ridges leads into radial buttresses rather than separate poles.
    for ix,(a,b0) in enumerate(zip(pts[:],rs[:])):
     if ix==0:rs[ix]*=1.53
     if ix==1:rs[ix]*=1.09
    n=26 if lod else 10;k0=len(m.v)
    m.tube(pts,rs,heart,n,False)
    for idx in range(len(pts)):
     for j,t in enumerate(arange(n)):
      a=t+seedphase+.14*idx
      off=(.032+.18*exp(-1.6*idx))*(.518*sin(5*a)+.388*sin(9*a+.21)+.5*cos(3*a+.2))
      ori=V(m.v[k0+idx*n+j]);m.v[k0+idx*n+j]=tuple(pts[idx]+(ori-pts[idx])*(1+off))
   else:m.tube(pts,rs,heart if lev>=1 else shoot,9 if lev>1 and lod else 6 if lev else 4,False)
   if lod and lev>=1:
    m.ball(pts[-1],rs[-1]*1.023,heart,8 if lev>1 else 6,4)
  if lev:
   cnt=forks if lev==3 else (5 if lev>1 or lod else 4)
   for j in range(cnt):
    a=theta+tau*j/cnt+U(-.47,.47) if lev==3 else theta+(j/(cnt-1)-.5)*3.18+U(-.61,.61)
    e=U(.42,1.24) if lev==3 else min(1.52,.47*el+U(-.54,.94))
    start=pts[max(1,round((.47+.53*j/(cnt-1))*seg))]
    grow(start,a,e,L*U(.528,.882)*(spread if lev==3 else 1),w*U(.37,.59),lev-1)
  else:
   # Branchlets are distributed among shoot tips instead of uniformly filling a globe.
   for q in range(4 if lod>0 else 3):
    a=theta+U(-2,2);e=U(-.64,1.04)
    b0=pts[1 if q==0 else 2];p1=b0+V((cos(a)*cos(e),sin(a)*cos(e),sin(e)))*U(.33,.83)
    if lod>0:m.rod(b0,p1,.006,bark3,4,.002)
    color=pick(colors)
    if willow:
     end=p1+V((.12*cos(a),.13*sin(a),-min(max(.55,p1.z-2.192),U(1.32,3.238))))
     pts1=[tuple(p1.lerp(end,t/6)+V((.187*sin(pi*t/6)*cos(a),.187*sin(pi*t/6)*sin(a),.0))) for t in range(7)]
     m.tube(pts1,[.006,.005,.004,.003,.0025,.002,.0009],shoot,4,False)
     for i in range(39):
      t=U(0,5.99);loc=V(pts1[int(t)]).lerp(V(pts1[int(t)+1]),t%1)
      curveleaf(m,loc,U(.112,.253),U(.009,.023),U(0,tau),U(-1.33,-.25),pick(colors),U(-.59,.64),5,.51,.35,.115*sin(i))
    else:
     for j in range((12,24,40)[lod]):
      az=U(0,tau);e=U(-1.3,1.36);u=V((cos(az)*cos(e),sin(az)*cos(e),sin(e)))*U(.025,.48)
      loc=p1+u
      if lod>=1:
       # A spray of nine twigs, each bearing five leaves.
       if j%5==0:
        end=p1+u.normalized()*U(.22,.51)
        m.rod(p1,end,.003,shoot,4,.001)
       loc=p1.lerp(end,.252+.18*(j%5))
      c=pick(colors) if j%4==1 else color
      le=U(.103,.204)*(2.18,1.39,1.053)[lod];w0=le*U(.173,.318)*leafwidth
      if lod:
       curveleaf(m,loc,le,w0,az+U(-.86,.86),U(-1.22,.85),c,U(-1.1,1.1),5 if lod==2 else 3,U(-.36,.46),U(.13,.52),.123*sin(j))
      else:
       x,y,z=loc;dx=cos(az);dy=sin(az);s=le*.56
       m.face([(x-dx*s,y-dy*s,z+U(-s,s)),(x+dy*w0,y-dx*w0,z+.04),(x+dx*s,y+dy*s,z+U(-s,s)),(x-dy*w0,y+dx*w0,z-.035)],c,True)
 collar=U(.219,.337);a0=U(-pi,pi)
 grow(V((0,0,-.09)),a0,U(1.214,1.553),U(3.38,4.51)*variant,collar,3)
 # Root ribs taper below irregular earthen mounds. Finer lateral roots leave and re-enter soil.
 if lod:
  m.ball((.0,0,-.148),(collar*2.13,collar*1.93,.233),soil,12,6)
  for j in range(R.randint(5,9)):
   a=a0+j*2.4+U(-.32,.32);dx=cos(a);dy=sin(a);curl=U(-.39,.31);length=U(.661,1.274)
   ar=collar*U(.281,.534)
   ps=[(.083*dx,.083*dy,U(.39,.66))]
   for i in range(1,9):
    t=i/8;rho=collar*.631+t*length;a1=a+t*curl+.086*sin(8*t+a)
    ps.append((rho*cos(a1),rho*sin(a1),.187*exp(-t*7)-.139*t+.026*sin(9*t+3*a)))
   m.tube(ps,[ar,ar*.94,ar*.82,ar*.684,ar*.55,ar*.416,ar*.31,ar*.233,.007],bark3,8,False)
   if lod==2:
    rootpt=V(ps[2]);p1=V(ps[3])+V((-.126*dy,.126*dx,.017));p2=V(ps[4])+V((-.317*dy,.317*dx,.021))
    m.tube([rootpt,p1,p2,p2+V((.166*dx,.166*dy,-.107))],[ar*.56,ar*.347,ar*.158,.004],bark3,6,False)
 o=m.finish('岸柳' if willow else '落木黄' if season else '庭中樟')
 if lod==2 or willow:breeze(o,.11 if willow else .061,U(1,1.51),.86)
 return o
run('forest')
run('garden_live')
