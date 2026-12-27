"""A gardener sweeping wet leaves. Off-beat strokes, fixed supporting feet, a two-hand grip
on one rigid pole and a splayed brush that rises clear on the recovery."""
sweep_strokes=[(554,577),(593,614),(632,651),(671,691),(710,733),(754,775),(795,817)]
def sweep_motion(f,seed):
 # The west garden stays in action across the three camera positions.
 tm=f if seed==931 else f+16
 times=sweep_strokes
 j=max([k for k,(a,z) in enumerate(times) if a<=tm] or [0])
 if tm<times[0][0]:tm=times[0][0]+(tm-times[0][0])%39
 a,z=times[j];n=times[min(j+1,len(times)-1)][0] if j<len(times)-1 else z+19
 start=.513+.064*sin(j*4.413);end=-.481-.059*cos(j*2.433)
 if tm<z:
  u=max(0,(tm-a)/(z-a));v=smooth01(u)
  reach=start+(end-start)*v
  depth=.844-.078*sin(u*3.142)+.069*cos(j*3.732)
  down=sin(pi*u)**.65
  lift=.014*(1-down)
 else:
  u=min(1,(tm-z)/(n-z));v=smooth01(u)
  reach=end+(.513+.064*sin((j+1)*4.413)-end)*v
  depth=.844+.116*sin(pi*u)+.069*((1-v)*cos(j*3.732)+v*cos((j+1)*3.732))
  down=0;lift=.014+.108*sin(pi*u)**1.23
 return reach,depth-.8,down,lift
def make_broom():
 m=Mesh()
 stem=D.materials['竹竿 · 1']
 fibre=[twine,reed2,bolts[1],bolts[6],bolts[14],bolts[4],bolts[2]]
 m.lathe((0,0,0),[(.019,.247),(.017,.422),(.0169,.431),(.017,.438),(.0145,.632),(.0142,.859),(.0145,1.122),(.0146,1.473),(.0132,1.482)],reed,17)
 for h in (.478,.839,1.204,1.436):
  m.lathe((0,0,0),[(.0141,h),(.0167,h+.003),(.0165,h+.007),(.0143,h+.014)],stem,16)
 for band,w in ((.231,.060),(.28,.047),(.328,.036),(.382,.023)):
  for j in range(5):
   h=band+j*.006
   m.lathe((0,0,0),[(w-j*.0015,h),(w+.0015-j*.0015,h+.003),(w-j*.0015,h+.0058)],twine if j!=1 else reed2,22,cap=False)
 for i in range(245):
  a=U(0,tau);r=U(.15,1);m1=pick(fibre)
  x=cos(a)*r;y=sin(a)*r
  tx=x*U(.175,.225)+U(-.012,.012);ty=y*U(.049,.088)+.023
  f=U(.294,.405);z0=U(-.007,.017)+.008*(tx/.24)**2
  pts=[(.02*x,.02*y,f),(.042*x,.036*y,.281),(.057*x,.044*y,.222),(.104*x+.009,.054*y,.135),(.82*tx+.014,.84*ty,.052),(tx+.008,ty,z0)]
  m.tube(pts,[.0049,.0047,.0041,.0037,.0026,U(.00073,.0021)],m1,5,False)
  if i%2==1:
   m.tube([pts[-3],(.883*tx+U(-.02,.02),ty,.074),(tx+U(-.036,.046),ty+.008,z0+.004)],[.0026,.0017,.00079],pick(fibre),4,False)
 return m.finish('竹帚 · 束篾',uv=True)
def aim_broom(f,broom,controls,s,pelvis,bm,scale):
 x,y,press,lift=s
 tip=V((x,-.80-y,.003+lift-.009*press))
 top=pelvis+bm@V((-.094,-.243-.054*y,.451+.051*lift))
 pole=(top-tip).normalized()
 u=V((pole.y,-pole.x,0)).normalized()
 v=pole.cross(u).normalized()
 mat=Matrix((u,v,pole)).transposed()
 put(broom,f,tuple(tip),mat.to_quaternion())
 for side,grip in ((-1,top),(1,top-pole*(.313+.032*press))):
  across=V((1.,0.,0.));across=(across-pole*across.dot(pole)).normalized()
  rot=Matrix((across,-pole,across.cross(-pole))).transposed()
  # Hand Y should align to the shaft, with the knuckles toward -Y and the wrist toward the chest.
  if (rot@V((0.,0.,1.))).y<0:rot=Matrix((across,pole,across.cross(pole))).transposed()
  controls[side]=(grip-rot@V((-.023*side,0,-.081)),rot.to_euler())
def fallen(m,x,y,z,a,l,w,mat,twist=0):
 c=V((x,y,z));u=V((cos(a),sin(a),0));v=V((-u.y,u.x,0))
 nodes=[];lines=[]
 for t in np.linspace(-1.,1.,8):
  r=.5*l*t;pr=max(0,1-abs(t)**1.51)**.687
  p=c+u*r+v*(.009*t**2)+V((0,0,.002+.003*cos(3.1*t+twist)+.007*t**2))
  nodes.append(p)
  lines.append([p+v*(pr*w*f)+V((0,0,pr*(.006*f*t+.004*f*f+.0025*sin(5.9*f+4.2*t+twist)))) for f in (-1,-.56,0,.63,1)])
 m.grid(lines,mat,True)
 m.tube([nodes[0]-u*.018]+nodes[:-1],[.0014,.0012,.0012,.00092,.00074,.0006,.00035,.00027],twine,4,False)
def sweep_leaves(actor):
 R.seed(239323)
 shades=[material('沾泥 · 庭叶 '+str(i),c,U(.382,.661)) for i,c in enumerate(('80543b','94703d','735023','5a5122','a47635','5e5b39','784423','a67258'))]
 shades+=[foliage[k] for k in [3,6,8]]
 bed=Mesh()
 for j in range(102):
  x,y=U(-1.81,1.76),U(-1.894,.811)
  if j<51:x,y=R.gauss(-.665,.112),R.gauss(-.856,.127)
  elif x*x+y*y<.364 or abs(x)<.58 and abs(y+.817)<.21:continue
  fallen(bed,x,y,.004+U(.0,.017 if j<50 else .003),U(0,tau),U(.054,.138),U(.013,.033),pick(shades),U(-pi,pi))
 bed.finish('枯叶 · 长阶',parent=actor)
 for j in range(35):
  m=Mesh();a=U(0,tau)
  fallen(m,0,0,0,0,U(.061,.13),U(.013,.033),pick(shades),U(-pi,pi))
  o=m.finish('收叶 · 随帚',parent=actor)
  i=2+j%3;a0,z=sweep_strokes[i]
  x=U(-.327,.532)
  t=next((t for t in range(a0,z) if sweep_motion(t,931)[0]<x+.035),z-1)
  y=-.80-sweep_motion(t,931)[1]+U(-.037,.019)
  dz=U(.003,.007)
  put(o,t-1,(x,y,dz),(.012,0,a))
  target=U(-.823,-.534);offset=U(-.136,.038);turn=U(-1.639,1.842)
  for k in range(t,z+6):
   u=(k-t)/(z+5-t)
   cx=-.038+sweep_motion(k,931)[0]
   tx=min(x,cx) if k<=z else min(x,-.038+sweep_motion(z,931)[0])
   tx+=(target-tx)*smooth01((u-.49)*1.962)
   put(o,k,(tx,y+offset*u,dz+.011*u+.036*sin(u*pi)**1.52),(.317*sin(4*u),.212*sin(pi*u),a+turn*u))
 # Hand plaited collection basket, slightly turned toward the work.
 m=Mesh();basket(m,(0,0,0),.311,.238)
 for sign in [-1,1]:
  m.tube([(sign*.27,.075,.219),(sign*.301,.084,.29),(sign*.315,.009,.318),(sign*.293,-.077,.294),(sign*.272,-.08,.214)],.01,twine,8)
 for j in range(84):
  a=U(0,tau);d=.239*sqrt(U(0,1))
  fallen(m,d*cos(a),d*sin(a),.213-.057*(d/.235)**2+U(-.013,.015),a+U(-1.,1.),U(.068,.127),U(.02,.033),pick(shades))
 m.finish('庭下 · 收叶竹箩',pos=(-1.072,-.416,.002),angle=.517,parent=actor,uv=True)
