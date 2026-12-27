"""Continuous trouser legs, drawn around the actual moving hip, knee and ankle.
The short jacket, trouser hem, leg wraps and shoes remain separate cloth items."""
group('43｜西庑 · 收叶')
R.seed(324847)
def sample_loc(o):
 curves={c.array_index:c for layer in o.animation_data.action.layers for strip in layer.strips for slot in strip.channelbags for c in slot.fcurves if c.data_path=='location'}
 return lambda f:np.array([curves[j].evaluate(f) for j in range(3)])
def leg_cloth():
 root=next(o for o in D.objects if o.name.endswith(' · 扫花径'))
 sub=sorted(root.children,key=lambda a:a.name)
 pair=lambda name:[o for o in sub if o.name.startswith(name)]
 jeans=[]
 for ix,(upper,lower,foot) in enumerate(zip(pair('衣纹 · thigh'),pair('衣纹 · shin'),pair('履'))):
  hip,knee,ankle=map(sample_loc,(upper,lower,foot))
  cloth=upper.data.materials[0];ties=lower.data.materials[-1]
  for ob in (upper,lower):ob.hide_render=True;ob.hide_viewport=True
  side=-1 if ix==0 else 1
  # Changing radius is sourced along the full length. Coarse folds at the knee, fine compression wrinkles under the binding.
  lin=np.concatenate((np.linspace(-.068,.262,17,endpoint=False),np.linspace(.262,.659,45,endpoint=False),np.linspace(.659,.687,6,endpoint=False),np.linspace(.687,.846,28)))
  t=lin[:,None];angle=np.linspace(0,tau,40,endpoint=False)[None,:]
  phase=U(-1,4)
  radius=np.interp(lin,[-.07,.019,.129,.241,.314,.38,.422,.465,.539,.61,.634,.65,.662,.674,.687,.702,.767,.807,.849],[.079,.102,.114,.104,.102,.093,.089,.088,.088,.083,.085,.079,.082,.067,.053,.052,.049,.044,.039])[:,None]
  pleat=.0046*np.cos(9*angle+phase+5*t)+.0038*np.cos(14*angle-5.72*t+phase*.213+.13*np.sin(11*angle+.37))
  diag=.687*np.sin(87*t+5*np.sin(angle)+phase+3.412*angle)+.403*np.sin(152*t-4*np.cos(angle)-phase)+.32*np.cos(107*t-9*angle+.4)
  crease=.0011+.0048*np.exp(-((t-.392)/.116)**2)+.0061*np.exp(-((t-.616)/.094)**2)
  fold=radius+(pleat+crease*diag+np.cos(6*angle+5*t)*.0021)*np.where(t<.684,1.,.281)
  a=angle+.128*np.cos(2*angle+3*t+phase)+.057*np.sin(3.71*t)
  under=.744+.256*np.clip((t-.197)/.129,0,1)
  r=fold*np.cos(a)*np.where(t<.671,.892,1.)*under
  s=fold*np.sin(a)*under
  # Wick the cloth in at the rear of the knee and tension it across the patella.
  s+=.007*np.cos(91*t+3*np.cos(a)+phase)*np.maximum(0,-np.sin(a))*np.exp(-((t-.418)/.073)**2)
  def orient(d):
   z=d/np.maximum(1.e-8,np.linalg.norm(d,axis=-1,keepdims=True))
   x=np.array([1.,0.,0.])-z*z[:,0:1]
   x/=np.maximum(.01,np.linalg.norm(x,axis=-1,keepdims=True))
   return x,np.cross(z,x),z
  def profile(f):
   start=hip(f);mid=knee(f);end=ankle(f)
   A=(mid-start)/.424;B=(end-mid)/.414
   q=t-.424
   dist=np.where(abs(q)<.122,(q+.122)**2/.488,np.maximum(q,0))
   v=np.clip((q+.122)/.244,0,1)
   P=start+t*A+dist*(B-A)
   dx,dy,dz=orient(A*(1-v)+B*v)
   ff=.97+.03*cos(f*.079+phase)
   ext=dx[:,None,:]*(r*ff)[:,:,None]+dy[:,None,:]*s[:,:,None]
   ext[:,:,2]+=.005*np.cos(4*angle+7.4*t+phase)*np.exp(-((t-.603)/.178)**2)
   return (P[:,None,:]+ext).astype('f')
  M=Mesh();pts=profile(578);M.v=pts.reshape(-1,3).tolist()
  for k in range(1,len(lin)):M.bridge((k-1)*40,k*40,40,cloth if lin[k]<.684 else D.materials['布匹 · 06'],True)
  o=M.finish('布裤 · 连膝',parent=root)
  o.shape_key_add(name='底样');o.data.shape_keys.use_relative=False
  md=o.modifiers.new('衣褶 · 压平','SUBSURF');md.render_levels=1;md.levels=0
  for f in range(578,780,2):
   p=profile(f)
   shape=o.shape_key_add(name='蹲身 %04d'%f,from_mix=False)
   shape.interpolation='KEY_LINEAR';shape.data.foreach_set('co',p.ravel())
   sk=o.data.shape_keys;sk.eval_time=shape.frame;sk.keyframe_insert(data_path='eval_time',frame=f)
  # The wrap is a separate continuous turn, in shin space, and keeps the worn heel exposed.
  M=Mesh();curve=[]
  for u in np.linspace(0,5.713,258):
   a=phase+u*tau
   z=.259+u*.0197+.0041*cos(2*a+phase);rad=.0587-.00227*u
   curve.append((rad*cos(a),rad*sin(a),z))
  M.tube(curve,.0052,ties,6)
  for j in range(3):
   M.tube([((.061-j*.002)*cos(a),(.061-j*.002)*sin(a),.269+j*.009+.006*cos(a+phase)) for a in np.linspace(0,tau,52)],.0047,ties,6,False)
  M.finish('绑腿 · 缠布',parent=lower)
  lower.hide_viewport=False;lower.hide_set(True)
 # Keep the side of the jacket clear as the upper leg rolls below the hip.
 hem=pair('衣裾')[0]
 for key in hem.data.shape_keys.key_blocks:
  pos=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',pos)
  p=pos.reshape(-1,3)
  q=np.clip((.042-p[:,2])/.241,0,1)
  p[:,0]*=1.+.122*q
  p[:,1]*=1.+.126*q
  p[:,1]-=.036*q
  key.data.foreach_set('co',pos)
 # Reduce the puffy silhouette at the top of the short sleeve and apply a small, non-periodic cloth response.
 for o in pair('通袖'):
  for k in o.data.shape_keys.key_blocks:
   pos=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',pos)
   p=pos.reshape(-1,32,3);t=np.linspace(0,1,len(p))[:,None,None]
   weight=1-.134*np.exp(-((t-.215)/.176)**2)-.112*np.exp(-((t-.467)/.193)**2)
   p[:]=p*weight+(1-weight)*p.mean(axis=1,keepdims=True)
   k.data.foreach_set('co',pos)
 # Tuck the overlapping end of the lapel into the belt instead of leaving a short rigid tab.
 chest=pair('交领短袍')[0]
 me=chest.data
 for v in me.vertices:
  p=v.co
  if .062<p.z<.281 and p.y<-.11:
   a=max(0.,min(1.,(.282-p.z)/.167))
   p.y+=.018*a
 me.update()
 note('TROUSERS',root.name)
leg_cloth()
