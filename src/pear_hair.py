"""Individually tapered 3-D hair. The comb is computed on the subject's
actual skull and sweeps towards a gathered, bound oval at the occiput."""
def head_hair():
 from mathutils.bvhtree import BVHTree
 import subprocess
 gen=np.random.default_rng(11623)
 origin=np.array([0.,6.,9.])
 axis=np.array([0.,sin(.418),cos(.418)])
 across=np.array([1.,0.,0.]);front=np.array([0.,-cos(.418),sin(.418)])
 def fibers(name,arr,mat,rad=1.):
  cnt,ns,u=arr.shape
  c=D.hair_curves.new(name)
  c.add_curves([ns]*cnt)
  c.set_types(type='CATMULL_ROM')
  c.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(arr[:,:,:3]*.001,'f').ravel())
  r=c.attributes.new('radius','FLOAT','POINT')
  r.data.foreach_set('value',np.ascontiguousarray(arr[:,:,3]*(rad*.001),'f').ravel())
  c.materials.append(mat)
  ob=obj(name,c,parent=sceneunit)
  note('本体发丝',name,cnt,ns)
  return ob
 S.cycles_curves.shape='RIBBONS';S.cycles_curves.subdivisions=2
 def pigment():
  t=Shader('发 · 黑棕与鬓霜','211914',.51)
  strand=t.add('HairInfo');seed=strand.outputs['Random']
  tone=t.mix(t.remap(seed,.08,.966),'0d0a09','382b24')
  tone=t.mix(t.remap(seed,.982,1.),tone,'6f6052')
  t.set('Base Color',tone);t.set('Roughness',t.remap(seed,.38,.995,.394,.596))
  t.set('Specular IOR Level',.081)
  t.set('Sheen Weight',.037);t.set('Sheen Roughness',.617)
  return t.m
 silk=pigment()
 base=Shader('发 · 内层','18110f',.55)
 base.set('Specular IOR Level',.201)
 stripe=base.noise(base.tex(),66.1,3.8,.633,.376)
 base.set('Base Color',base.mix(base.remap(stripe,.221,.748),'110d0b','30251e'))
 base.bump(base.noise(base.tex(),634.4,3.16,.65,.353),.421,.00031)
 dark=base.m
 center=P[F].mean(1)
 # Filter out the pinna and anything anterior to the temple.
 shell=F[~((abs(center[:,0])>70.6)&(center[:,1]>-22.)&(center[:,2]<12.)&(center[:,2]>-51.))]
 tree=BVHTree.FromPolygons(P.tolist(),shell.tolist())
 hs=np.array([[0,81.92],[6.8,80.74],[13,80.96],[19,80.72],[23,81.65],[32.6,81.1],[39.7,85.3],[43.2,89.7],[46.8,94.1],[50.3,96.2],[56,98.8],[60,101.4],[64.,104.8],[66,104.1],[68.2,95.3],[74,90.01],[81.3,89.57],[90,87.6],[98.,89.7],[103,93.2],[108,103.1],[114.,115.],[119.,121.1],[130.,127.8],[145.,127.6],[161,124.1],[180.,122.7]])
 N,H=256,65
 table=np.zeros((N,H,6))
 def direction(a,theta):
  return (across*sin(a)+front*cos(a))*sin(theta)+axis*cos(theta)
 for i,a in enumerate(np.arange(N)*tau/N):
  s=degrees(acos(cos(a)))
  start=radians(float(np.interp(s,*hs.T)))+.016*sin(7.*a+.46)+.0097*sin(13.*a+1.)+.0055*cos(31.*a)+.0041*sin(47.*a)
  for j,u in enumerate(np.linspace(0.,1.,H)):
   angle=a+.171*u*u-.048*sin(2.4*a+u*5.34)*sin(u*pi)
   d=direction(angle,start*(1.-u)+.078*u)
   v,normal,idx,dist=tree.ray_cast(V(origin+d*156),V(-d),105.)
   if v is None:
    v0=origin+89.*d
   else:v0=np.array(v)
   table[i,j,:3]=v0
   table[i,j,3:]=d
 # In the small region above each ear a line through the discarded pinna
 # can miss the skull. Bound it to the underlying temporal bone.
 region=(abs(table[:,:,1])<31.)&(table[:,:,2]<51.)
 xcap=70.02-.0037*np.maximum(0.,table[:,:,2]-24.)**2-.0057*np.maximum(0.,-table[:,:,2]-4.)**2
 table[:,:,0]=np.where(region,np.sign(table[:,:,0])*np.minimum(abs(table[:,:,0]),xcap),table[:,:,0])
 for repeat in range(7):
  pts=table[:,:,:3]
  pts[:]=pts*.56+.22*(np.roll(pts,-1,0)+np.roll(pts,1,0))
  pts[:,1:-1]=.55*pts[:,1:-1]+.225*(pts[:,:-2]+pts[:,2:])
 # Variable depth as the locks gather at the back. A hollow interior is
 # sealed against the scalp and hidden under the cloth cord.
 q=np.arange(N)*tau/N
 u=np.linspace(0.,1.,H)
 s=q[:,None]
 r=(8.11+2.18*np.cos(5.47*u+s*2.0)+1.62*np.cos(s*9.0+2.5*u)+1.06*np.sin(17*s-8.8*u))
 r+=3.1*gauss((u-.17)/.189)*np.maximum(0.,np.cos(s))
 r=r*step(u/.213)-1.53*(1.-step(u/.069))+3.72*step((u-.657)/.31)
 table[:,:,:3]+=table[:,:,3:]*r[:,:,None]
 table=np.ascontiguousarray(table,'f')
 table.tofile(out/'comb-surface.bin')
 # Write the sampled comb for coverage underneath the individual strands.
 behind=table[:,:,:3].copy()
 # Sink the lining away from the single strands. The crown must not show
 # a geometrically straight silhouette between the roots and the flyaways.
 delay=.052+.015*np.sin(29.*s+1.96)+.0074*np.cos(61.*s)+.0057*np.sin(107*s)
 covered=step((u-delay)/.077)
 behind-=table[:,:,3:]*(.79+3.46*(1.-covered))[:,:,None]
 M=Mesh();M.grid((behind.transpose(1,0,2)*.001).tolist(),dark,True,True)
 cap=M.finish('发 · 束髻底层',parent=sceneunit)
 if cap.data.polygons[1858].normal.dot(cap.data.polygons[1858].center-V(origin*.001))<0:cap.data.flip_normals()
 polish(cap,1)
 subprocess.run([str(atlas/'comb.exe'),str(out/'comb-surface.bin'),str(out/'filaments.bin')],check=True)
 fil=np.fromfile(out/'filaments.bin','f').reshape(-1,42,4)
 assert np.isfinite(fil).all()
 # Sideburns follow the taper of the cheek, with a few unruly tips. Only
 # the terminal set of short hairs in pear_comb.cpp projects downwards.
 cut=np.random.default_rng(7269)
 locks=fil[-425:]
 rt=locks[:,0].copy()
 ttip=np.linspace(0.,1.,42)[None,:]
 arc=np.sin(ttip*np.pi)
 phase=cut.uniform(-2.2,2.2,(len(locks),1))
 temple=np.clip((-rt[:,1:2]-15.)/32.,0.,1.)
 locks[:,:,1]+=ttip**1.57*(cut.normal(1.6,2.4,(len(locks),1))-4.9*temple)+arc*(1.9*np.sin(phase+2.99*ttip))
 locks[:,:,2]+=ttip**1.85*(cut.normal(6.6,4.52,(len(locks),1))+3.9*np.sin(rt[:,1:2]*.347)+3.27*temple)
 locks[:,:,0]+=np.sign(rt[:,0:1])*(ttip**2*cut.normal(-.59,1.14,(len(locks),1))+.91*arc*np.cos(phase+1.316))
 locks[:,:,3]*=(1.-.49*ttip**1.64)
 note('根线范围',np.round(table[:,:,:3].min((0,1)),2),np.round(table[:,:,:3].max((0,1)),2))
 fibers('刘记 · 梳发',fil,silk)
 # Shorter hairs overlap the boundary of the main comb in uneven clusters.
 fringe=[]
 for k in range(681):
  phase=gen.uniform(-pi,pi) if k<170 else gen.uniform(-1.22,1.22)
  if 1.15<abs(phase)<1.86:continue
  i=(phase*N/tau)%N;j=int(i)
  p0=table[j,0,:3];d=table[j,0,3:]
  outwards=d*(d@axis)-axis
  outwards/=np.linalg.norm(outwards)
  length=gen.uniform(.46,5.14)+(gen.uniform(.88,4.85) if gen.random()<.102 else .0)
  lead=gen.normal(.014,.092);wave=gen.uniform(-2.51,2.77)
  lateral=np.cross(outwards,d)
  a0=gen.normal(.0,1.32)
  for n in range(gen.integers(3,10)):
   dd=length*gen.uniform(.63,1.39)
   begin=p0+dd*outwards+gen.normal(0,.84)*lateral
   hit=tree.ray_cast(V(begin+11.*d),V(-d),26.)[0]
   if hit is None:continue
   start=np.array(hit)-.28*d
   amp=gen.uniform(.56,2.13)+(3.15 if gen.random()<.118 else 0.)
   trace=[];l=gen.uniform(.018,.044)
   for g in np.linspace(0.,1.,14):
    u0=(i+lead*g*N/tau+g*(.39*a0+gen.uniform(-.041,.041)))%N
    p=int(u0)
    w0=g*12
    j0=int(w0)
    q=table[p,j0]*(1.-u0+p)+table[(p+1)%N,j0]*(u0-p)
    h0=table[p,j0+1]*(1.-u0+p)+table[(p+1)%N,j0+1]*(u0-p)
    dst=q*(1.-w0+j0)+h0*(w0-j0)
    point=dst[:3]+dst[3:]*(1.+amp*sin(g*pi))
    lift=(amp*.82+.87)*sin(min(1.,g*3.35)*pi)
    curve=start+(p0-start+3.1*dst[3:]+lateral*(a0+lead*54.+1.78))*g*2.9
    f=min(1.,g*2.91)
    pan=f*f*(3.-2.*f)
    point=curve*(1.-pan)+point*pan+d*lift
    point+=lateral*(wave*sin(g*pi)+.31*sin(g*8.46))
    trace.append([*point,l*(.685+.48*sin(pi*g))*(1.-.86*g**7)])
   fringe.append(trace)
 fibers('发 · 额边碎丝',np.array(fringe),silk)
 # Individual loose strands vary in length and keep a small separation
 # from the linear comb of the long locks. The loose / short fibres
 # retain the same root positions through head motion.
 newgen=np.random.default_rng(128534)
 count=659
 scatter=fil[newgen.choice(len(fil)-1135,count,replace=False),:24].copy()
 tvec=np.linspace(.0,1.,24)[None,:,None]
 unit=scatter[:,:,:3]-origin
 unit/=np.linalg.norm(unit,axis=-1,keepdims=True)
 wander=np.cross(unit,axis)
 phase0=newgen.uniform(-pi,pi,(count,1,1))
 elev0=newgen.uniform(.79,4.89,(count,1,1))+(newgen.uniform(2.1,10.4,(count,1,1))*(newgen.random((count,1,1))<.127))
 feather=(.76+.26*np.sin(7.54*tvec+phase0))*np.sin(pi*tvec)**1.43
 scatter[:,:,:3]+=elev0*feather*unit+np.sin(2.19*tvec*pi+phase0)*np.sin(pi*tvec)*elev0*wander
 scatter[:,:,3]*=(1.-tvec[:,:,0]**2.98)*.85
 fibers('发 · 未入髻的碎发',scatter,silk)
 # A few broken locks at each temple hang in a gentle asymmetric curve.
 wh=[]
 for side in (-1,1):
  for k in range(16):
   theta=side*newgen.uniform(.84,1.32);i=int(theta*N/tau)%N
   ll=newgen.uniform(12.,38.)*(1.15 if side>0 else .93)
   ang=newgen.normal(-1.23,.83)
   for v in range(newgen.integers(1,5)):
    p0=table[(i+newgen.integers(-1,2))%N,newgen.integers(4,8),:3].copy()
    p0[0]+=side*newgen.uniform(-1.,1.)
    n0=(p0-origin)/np.linalg.norm(p0-origin)
    lat=np.cross(axis,n0)*side;dist=ll*newgen.uniform(.86,1.23)
    sway=newgen.uniform(1.75,4.65);r0=newgen.uniform(.026,.05)
    silk0=[]
    for t0 in np.linspace(0.,1.,18):
     p=p0+((5.52+sway)*sin(pi*t0*.67)+sway*t0)*n0+lat*(dist*.135*t0-3.85*sin(t0*5.36+ang)*t0)
     p[2]-=dist*t0**1.18
     silk0.append([*p,r0*(.92+.19*sin(t0*pi))*(1.-t0**2.9)])
    wh.append(silk0)
 fibers('发 · 鬓边散落',np.asarray(wh),silk)
 # A loose bun of long dark hair. Some hairs tuck inside the coils.
 cen=origin+axis*127.+np.array([.78,1.3,-1.1])
 Y=-front
 def coil(a,w,r=1.):
  k=cos(w)
  rad=1.+.037*cos(3*a+1.6*w)+.017*sin(6*a-2*w)
  return cen+across*((36.9*r*k*rad+2.88)*cos(a))+Y*((34.3*r*k*rad+2.88)*sin(a))+axis*(24.6*r*sin(w)+1.7*cos(2*a)*k)
 M=Mesh()
 M.grid([[tuple(coil(a,w)*.001) for a in arange(68)] for w in np.linspace(-pi/2,pi/2,39)],dark,True,True)
 top=M.finish('发 · 盘髻',parent=sceneunit);polish(top,1)
 arr=[]
 for j in range(2680):
  a0=gen.uniform(0,tau);slack=gen.normal(0,.054);tilt=gen.uniform(.189,.29);rad=gen.uniform(.029,.052)
  rr=gen.uniform(.979,1.065)+(gen.uniform(.018,.128) if gen.random()<.023 else 0.)
  line=[]
  for t in np.linspace(0.,1.,28):
   a=a0+tilt*sin(3.2*t)+.47*t+.011*cos(15*t+a0*11.2)
   w=-1.047+t*2.70+slack
   p=coil(a,w,rr+.021*sin(a0*12.3+w*4.9)-.116*step((t-.895)/.096))
   line.append([*p,rad*(1.-.86*step((t-.81)/.18))])
  arr.append(line)
 fibers('发 · 绕髻',np.array(arr),silk)
 # An old dark-brown woven head cord, with turns at varying tension.
 t=Shader('系髻 · 旧褐布','453325',.672)
 v=t.tex();yarn=t.noise(v,936.,3.84,.602,.41);dye=t.noise(v,74.,4.67,.67,.324)
 t.set('Base Color',t.mix(t.remap(dye,.208,.761),'221b18','4b392f'))
 t.bump(yarn,.681,.000714);t.set('Sheen Weight',.079)
 M=Mesh();pitch=np.linspace(0.,tau*5.46,472)
 cord=[]
 for a in pitch:
  r=32.63+1.12*sin(2.*a)+1.71*sin(a+1.0)+.76*cos(a*3.1)+1.047*sin(.553*a)+1.3*cos(.365*a+.14)
  z=-26.5+.476*a+2.92*sin(1.081*a)+.84*sin(a*2.2)+1.38*cos(.392*a)+2.35*sin(.719*a-.421)
  cord.append(tuple((cen+across*((r+1.88)*cos(a))+Y*(r*sin(a))+axis*z)*.001))
 M.tube(cord,[.00276+.00048*sin(a*2.32) for a in pitch],t.m,10)
 tie=M.finish('布 · 挽发五匝',parent=sceneunit);polish(tie,1)
head_hair()

