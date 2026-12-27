"""Linen on the tea bearer. All offsets expressed on the sewn mesh, before
the clearance and continuous-shoulder checks. One metre per scene unit."""
def linen_smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3.-2*t)
def linen_body(core):
 q=core.reshape(21,52,3)
 x,y,z=core.T;side=np.sign(x);u=abs(x)
 # The collar and knot stay seated. Extra cloth can bunch only where free.
 v=linen_smooth((z-.172)/.081)*linen_smooth((.568-z)/.079)
 # Move the silhouette down where the cloth leaves the shoulder joint.
 q[14:19,:,2]-=.0082*linen_smooth((abs(q[14:19,:,0])-.089)/.099)*linen_smooth((q[14:19,:,2]-.398)/.097)
 line=.064-.192*(.588-z)/.477-.034*np.sin(2.81*(.588-z)/.477)
 lapel=linen_smooth((abs(x-line)-.022)/.036)
 lab=linen_smooth((-y-.041)/.056)
 h=(.0088*np.sin(92*x+11.31*z+1.79*np.cos(21.3*x+2.42*z))+.0036*np.cos(158*x+21*z-.27))
 h*=1-.56*linen_smooth((z-.29)/.203)
 h+=.0081*np.exp(-((z-.223-.31*x)/.035)**2)*np.sin(73*z-29*x)
 h-=.0072*np.exp(-((u-.117-.167*(z-.37))/.018)**2)*linen_smooth((z-.28)/.117)
 core[:,1]-=lab*lapel*h*v
 core[:,0]+=v*side*linen_smooth((u-.105)/.055)*(.0062*np.cos(47*z+19*y+.618*side)+.0023*np.sin(86*z-12*y))
def linen_arm(v,s,f):
 # Preserve the cut at the shoulder and the armpit. Pressed transverse folds
 # at a bent elbow become longer and fewer as one moves down the forearm.
 smooth=linen_smooth
 n=len(v);assert n==44
 u=np.arange(n)[:,None]/(n-1)
 k=np.arange(32)[None,:]*tau/32
 center=v.mean(axis=1,keepdims=True)
 rays=v-center
 unit=rays/np.maximum(np.linalg.norm(rays,axis=-1,keepdims=True),.0001)
 tang=np.gradient(center,axis=0)
 tang/=np.maximum(np.linalg.norm(tang,axis=-1,keepdims=True),.0001)
 arm=(center[22]-center[9])[0];fore=(center[-1]-center[22])[0]
 bend=1.-np.dot(arm,fore)/(np.linalg.norm(arm)*np.linalg.norm(fore))
 outside=unit[:,:,0]*s
 phase=.017*(f-1009)
 active=smooth((u-.041)/.24)*(1.-smooth((u-.76)/.215))
 elbow=np.exp(-((u-.493)/.184)**2)
 stretch=np.exp(-((u-.274)/.133)**2)
 sag=smooth((u-.49)/.29)
 belly=1.-smooth((unit[:,:,2]+.82)/1.31)
 # Local bias on woven fabric. The waves are tied to the same material
 # points over the action. Direction changes with the forearm, not the lens.
 gather=68.43*u+1.73*np.sin(2*k+.418*s)+.6*np.cos(3*k+.378*s)+.3*np.sin(phase*1.52-k)
 twist=4*k+6.04*u+s*.721+.82*np.cos(3*k-3.1*u)
 ridge=(.0087+.0031*bend)*elbow*(np.sin(gather)+.216*np.cos(1.71*gather))
 ridge+=stretch*(.0049*np.cos(twist)+.0037*np.sin(8*k+11*u))
 ridge+=.0047*np.cos(7*k-2.23*s+1.058*np.sin(7.7*u))
 ridge+=.0064*np.exp(-((u-.7)/.173)**2)*np.cos(50*u-1.42*np.sin(4*k+1.2*s)+1.4*outside)
 ridge*=active*(.59+.41*smooth((outside+.51)/1.46))
 shift=unit*ridge[:,:,None]
 # Hanging weight under the cuff. Drape the folded edge over a thin lining.
 low=np.exp(-((u-.914)/.27)**2)
 shift[:,:,2]-=sag*(.0041+.0127*belly+.0119*low*belly*np.sin(3*k-.74*s))
 shift+=rays*(sag*low*(.039*np.sin(5*k+2.13*s)+.052*np.cos(2*k-.761*s)))[:,:,None]
 shift+=tang*(sag*low*(.0054*np.sin(3*k+6.19*u+.741*s)+.0035*np.cos(5*k+.742*s)))[:,:,None]
 # Correct for the excess triangular panel over each deltoid.
 shift[:,:,2]-=np.exp(-((u-.14)/.147)**2)*(.002+.0061*smooth((outside+.23)/1.17))*smooth(u/.106)
 shift[:,:,0]-=np.exp(-((u-.16)/.128)**2)*(.0033+.0042*outside)*s*smooth(u/.102)
 v+=shift
def linen_mat(robe,who,chest):
 # Split yarn from its reused stock colour. Keep a weak warp and weft tied
 # to the garment rest surface, including when both hands turn palm in.
 mat=robe.data.materials[0].copy()
 robe.data.materials[0]=mat
 t=Shader('',tree=mat.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 orig=t.bs.inputs['Base Color'].links[0].from_socket
 prev=t.bs.inputs['Normal'];normal=prev.links[0].from_socket if prev.is_linked else None
 attr=t.add('Attribute');attr.attribute_name='经纬无漂移'
 p=attr.outputs['Vector'];x,y,z=t.split(p)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 warp=t.noise(t.vec('MULTIPLY',p,(1.,.51,.138)),443.7,4.14,.704,.27)
 weft=t.noise(t.vec('MULTIPLY',p,(.091,.63,1.)),531.1,3.98,.647,.191)
 grain=add(mul(warp,.54),mul(weft,.46))
 fibre=t.noise(p,56.,3.881,.66,.29)
 shade=t.noise(p,9.3,4.16,.71,.3)
 # Small patches of darkening at sleeve level, restrained in the upper chest.
 c=t.mix(1.,orig,t.remap(shade,.21,.78,.712,1.174),'MULTIPLY')
 c=t.mix(1.,c,t.remap(grain,.283,.72,.68,1.144),'MULTIPLY')
 c=t.mix(mul(t.remap(fibre,.361,.712,.0,.219),t.remap(y,-.09,-.244)),c,'57412d')
 t.set('Base Color',c);t.set('Roughness',t.remap(fibre,.235,.77,.641,.896))
 t.set('Sheen Weight',.117);t.set('Sheen Roughness',.723)
 t.bump(grain,.37,.00031,normal)
 # The ends of the old crossing were touching the inner strip in profile.
 collar=next(o for o in who.children_recursive if o.name.startswith('交领 · 随胸叠襟'))
 pts=np.asarray([v.co[:] for v in collar.data.vertices])
 x,y,z=pts.T
 f=linen_smooth((z-.524)/.043)*linen_smooth((x-.034)/.017)*linen_smooth((-.021-y)/.021)
 # The separate white braid is a radius 1.66 mm tube along the edge.
 start=7*46+95*(13+3*6+5)
 assert len(pts)==start*2-7*46
 a0=start+95*13
 turn=pts[a0+2*95*6:a0+3*95*6].reshape(95,6,3)
 ring=turn.mean(axis=1,keepdims=True)
 turn[:]=ring+.774*(turn-ring)
 turn[:,:,1]-=.00112*linen_smooth((ring[:,:,2]-.512)/.038)
 pts[start:,1]-=.0032*f[start:];pts[start:,0]+=.0019*f[start:]
 collar.data.vertices.foreach_set('co',np.ascontiguousarray(pts,'f').ravel());collar.data.update()
 note('WOVEN',robe.name,collar.name)
def linen_survey(who,space,vertices,first,end):
 pair=lambda prefix:sorted([o for o in who.children if o.name.startswith(prefix)],key=lambda o:o.name)
 wrists=pair('腕与里袖')
 palms=pair('掌')
 inner={}
 for s,w,h in zip((-1,1),wrists,palms):
  for o in [w,h]:
   metric={int(k.name[-4:]):k for k in o.data.shape_keys.key_blocks if k.name[-4:].isdigit()}
   for f in range(first-3,end+4):
    T=space(o,f)
    a=vertices(metric[f].data)@T[:3,:3].T+T[:3,3]
    if o==w:inner[f,s]=[T,a.reshape(-1,28,3)]
    else:inner[f,s].append(a)
 done=set()
 def fit(v,s,f,welt=None):
  T,w,h=inner[f,s]
  if 'lookcuff' in args and (f,s) not in done and f in (1009,1034,1060,1084,1096,1106,1112,1127):
   done.add((f,s))
   np.savez(out/('wrist-%d-%d.npz'%(f,s)),sleeve=v,w=w,hand=h,fore=T)
  q=(v-T[:3,3])@np.linalg.inv(T[:3,:3]).T
  smooth=linen_smooth
  along=np.arange(len(v))[:,None]
  if welt is not None:
   # The lining follows the arm back inside the sleeve, folding against
   # the under-sleeve. The small inner closure sits behind the rolled wrist.
   p=q[-1];axis=p.mean(0)-q[-9].mean(0);axis/=np.linalg.norm(axis)
   u=np.arange(32)*tau/32
   points=[]
   for j,(depth,scale) in enumerate(welt):
    weight=smooth((j-3.)/12.)
    corr=smooth((j-2.)/5.)*(1-smooth((j-12.)/5.))
    a=p.mean(0)+axis*depth+(p-p.mean(0))*scale
    a[:,:2]-=weight*(1.-scale)*p[:,:2].mean(0)
    a[:,2]+=(.081+.004*np.sin(3*u+s)-a[:,2])*weight
    a[:,:2]*=(1.+(.069*np.sin(5*u+.61*j+.63*s)+.117*np.cos(3*u-.487*j-s))*corr)[:,None]
    radius=np.linalg.norm(a[:,:2],axis=1)
    needed=(.042+.009*smooth((a[:,2]-.125)/.035))*smooth((a[:,2]-.091)/.036)
    extra=(needed-radius)
    a[:,:2]*=(1.+.5*(extra+np.sqrt(extra*extra+.000003))/np.maximum(.001,radius))[:,None]
    points.append(a)
   return np.array(points)@T[:3,:3].T+T[:3,3]
  # Support the warp at the rolled inner cuff. Work in the forearm's own
  # coordinates so the elbow correction rotates with the hands.
  wt=smooth((along-20.)/8.)
  radius=np.linalg.norm(q[:,:,:2],axis=2)
  minimum=.046+.011*smooth((q[:,:,2]-.099)/.056)
  gap=minimum-radius
  gain=wt*.5*(gap+np.sqrt(gap**2+.000052))
  for j in range(3):
   gain+=.34*np.maximum(0,(np.roll(gain,1,1)+np.roll(gain,-1,1))*.5-gain)
  q[:,:,:2]+=(q[:,:,:2]/np.maximum(.00001,radius[:,:,None]))*gain[:,:,None]
  v[:]=q@T[:3,:3].T+T[:3,3]
 return fit
