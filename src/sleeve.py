"""Joined animated sleeves. Continuous rings cross the elbow, where the inner
folds compress as it bends. An inclined forearm leaves the cuff hanging."""
def make_sleeve(colour,edge,style,sgn):
 broad=style in ('service','uniform','robe')
 d=[-.129,-.1,-.06,.0,.071,.13,.199,.273,.339,.424,.489,.572,.611,.685,.731,.794,.838,.872,.91,.936,.951,.97,.998,1.027,1.061,1.103,1.159,1.207,1.233,1.341,1.4,1.476,1.531,1.592,1.612,1.665,1.71,1.745,1.781,1.806,1.844,1.887,1.911,1.932,1.96,1.979,2.]
 d=np.array([x if broad or x<1.45 else 1.45+(x-1.45)*.517 for x in d])
 n=32
 theta=np.arange(n)[None,:]*(tau/n)
 t=d[:,None]
 r=np.interp(d,[-.129,-.1,-.015,.12,.31,.602,.698,.925,1,1.25,1.35,1.58,1.76,1.89,1.98,2],[.017,.043,.073,.091,.094,.091,.094,.087,.084,.091,.088,.094,.102,.103,.104,.096])
 if not broad:
  r=np.interp(d,[-.129,-.1,-.01,.125,.28,.46,.694,.82,.958,1.054,1.174,1.216,1.33,1.46,1.493,1.558,1.615,1.651,1.720,1.737],[.019,.042,.074,.091,.089,.086,.087,.083,.086,.08,.084,.079,.086,.081,.084,.073,.069,.062,.063,.06])
 seed=U(.0,tau);fold=U(.64,.887)
 pleat=(np.cos(11*theta+.74*np.sin(t*6.26)+seed)+.514*np.sin(17*theta-1.54*t+.72*seed))
 tension=np.exp(-((t-1.07)/.415)**2)
 ridge=np.cos(42*t+3.26*np.sin(theta+1.4*t+seed)+.8*np.sin(theta*4.12+t*3.8))
 phi=theta+.114*np.cos(t*5.631+theta*2.0)
 heights=r[:,None]+fold*(.00521*pleat+(.00384+.0096*tension)*ridge+.0026*np.sin(57*t+theta*5.0+2.8*np.sin(theta*3+4.6*t)))
 heights[0]*=.44
 m=Mesh()
 for j,z in enumerate(d):
  i=len(m.v);m.v.extend([(r[j]*cos(a),r[j]*sin(a),.284*z) for a in arange(n)])
  if j>0:
   material0=colour
   if broad and j>len(d)-6 or not broad and j>len(d)-10:material0=edge
   if j==len(d)-4:material0=liner if broad else colour
   m.bridge(i-n,i,n,material0,True)
 m.poly(tuple(range(i,i+n)),edge)
 o=m.finish('通袖 · 右' if sgn>0 else '通袖 · 左')
 o.shape_key_add(name='裁片');o.data.shape_keys.use_relative=False
 return o,(t,theta,phi,heights,tension,broad,seed,sgn)
def sew(info,f,p0,p1,p2,tm):
 o,params=info
 t,theta,phi,h,fold,broad,seed,sgn=params
 a=np.asarray(p0);e=np.asarray(p1);w=np.asarray(p2)
 A=(e-a);B=(w-e)
 an=A/max(1.e-5,np.linalg.norm(A));bn=B/max(1.e-5,np.linalg.norm(B))
 # Parallel transport avoids axial flips on a bent elbow.
 width=.261;u=np.clip((t-(1-width))/(2*width),0,1)
 c=a+t*A+(B-A)*np.where(t>1+width,t-1,width*u*u)
 axis=an*(1-u)+bn*u
 axis/=np.maximum(np.linalg.norm(axis,axis=1)[:,None],.001)
 loc=np.array([sgn,.0,.0])
 cross0=loc-np.sum(axis[0]*loc)*axis[0]
 cross0=cross0/max(.0001,np.linalg.norm(cross0))
 k=np.cross(axis[0],axis)
 cross=cross0+np.cross(k,cross0)+(np.cross(k,np.cross(k,cross0))/(1+np.sum(axis[0]*axis,axis=1)[:,None]+1e-7))
 y=np.cross(axis,cross)
 g=np.array([0,0,-1])
 out=g-(axis@g)[:,None]*axis
 outer=np.clip((t-.42)/1.3,0,1)
 radii= h+.0017*np.sin(theta*5.42+t*7.04+tm*4.13)*outer
 norm=np.cos(phi)[:,:,None]*cross[:,None,:]+np.sin(phi)[:,:,None]*y[:,None,:]
 bend=np.clip((norm@(bn-an)),0,1)
 radii*=1-.18*bend*fold
 coords=c[:,None,:]+radii[:,:,None]*norm
 sag=(.057 if broad else .014)*(1+.139*sin(tm*5.4+seed))*outer
 coords+=out[:,None,:]*(sag*(.826+.111*np.cos(t*6.2)))[:,:,None]*(1+.354*(norm@g)[:,:,None])
 pts=o.shape_key_add(name='通袖 %04d'%f,from_mix=False);pts.interpolation='KEY_LINEAR'
 pts.data.foreach_set('co',np.asarray(coords,dtype='f').ravel())
 keys=o.data.shape_keys;keys.eval_time=pts.frame;keys.keyframe_insert(data_path='eval_time',frame=f)
def reveal_arm(skin,style):
 m=Mesh()
 if style in ('service','uniform','robe'):
  drape(m,[(.205,.049,.054),(.239,.059,.054),(.263,.057,.051),(.275,.053,.046),(.284,.048,.039)],liner,28,9,.0038)
  drape(m,[(.243,.031,.031),(.266,.027,.028),(.292,.028,.024)],skin,21,8,.00096)
 else:
  drape(m,[(.12,.043,.047),(.163,.041,.042),(.206,.037,.037),(.247,.032,.031),(.284,.027,.028)],skin,24,5,.0014)
 return m.finish('腕与里袖')
