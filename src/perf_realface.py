"""One optical centre for each eye. Old facial expressions cannot translate
the eyeball separately. Recompute the iris on the globe, in vertex-ID order,
through the whole lift. The buyer's eye is a moving point in head space."""
def realface():
 assert key=='fruit'
 h=D.objects['面 · 果摊主人'];me=h.data
 keys=me.shape_keys.key_blocks
 def read(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3).astype(float)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
 def norm(a):return a/max(1e-8,np.linalg.norm(a))
 def g(u):return np.exp(-u*u)
 def hill(q,w,f):return math.exp(-((f-q)/w)**2)
 import math
 base=read(keys[0].data)
 area=np.zeros(len(me.vertices),'i')
 for f in me.polygons:area[list(f.vertices)]=f.material_index
 white=area==2;iris=area==3;rows=np.flatnonzero(iris)
 assert (white.sum(),len(rows))==(228,124)
 contact=(white|iris)
 sampler=np.zeros_like(base)
 eyes=[];scale=1.092 if 'deepiris' in args else 1.058
 for side in (-1,1):
  ball=white&(side*base[:,0]>0);id0=np.flatnonzero(iris&(side*base[:,0]>0))
  center=base[ball].mean(0)
  disc=base[id0]-base[id0].mean(0)
  raw=disc*np.array([scale,1.016,scale])+np.array([.0,-.011523,0])
  dst=np.searchsorted(rows,id0)
  assert np.all(rows[dst]==id0)
  eyes.append((side,center,dst,raw))
  base[id0]=center+raw
 note('EYE CENTRES',np.round([v[1]*1000 for v in eyes],3).tolist())
 # Place all the old blink and smile keys on identical sclerae. Shape
 # deltas which animate the iris are rebuilt below from the measured target.
 drift={}
 for k in keys:
  p=read(k.data);drift[k.name]=float(np.max(np.linalg.norm(p[white]-base[white],axis=1))*1000)
  p[contact]=base[contact];send(k.data,p)
 send(me.vertices,base)
 meta=json.loads((out/'eyeline.json').read_bytes())
 angles=meta['angles']
 times=[int(e[0]) for e in angles]
 frames=[];pitch=[];check=[];target0=[]
 for t in times:
  S.frame_set(t)
  back=h.matrix_world.inverted()
  parcel=back@D.objects['梨三枚 · 包纸'].matrix_world
  guest=back@D.objects['面 · 问价'].matrix_world
  # The fold is checked just before the offer. Look up before the head
  # stops. The eye movement lasts 4 frames and then settles on the buyer.
  eyeoffset=-.017+.034*smooth((t-82.6)/2.33)-.023*smooth((t-100.6)/2.78)
  a=np.array(parcel@V((.015,-.034,.137)))
  b=np.array(guest@V((eyeoffset,-.079,.001)))
  sw=smooth((t-68.82)/3.43)
  k=norm(norm(a)*(1.-sw)+norm(b)*sw)
  focus=k/((1.-sw)/np.linalg.norm(a)+sw/np.linalg.norm(b))
  target0.append(focus.tolist())
  values=base[iris].copy()
  arcs=[]
  for side,center,ids,raw in eyes:
   u=norm(focus-center)
   # Angle between the central pupil ray and the sight line. A small,
   # nearly constant bias is specific to this actor's asymmetric lids.
   pan=np.clip(atan2(u[0],-u[1]),-.363,.363)+.009*side
   tilt=np.clip(asin(u[2]),-.555,.268)-.059
   if 'dip' in args:tilt-=.039+.014*side
   w=Euler((-tilt,0.,pan),'XYZ').to_matrix()
   values[ids]=center+raw@np.array(w).T
   arcs.append([pan,tilt])
  frames.append((values-base[iris]).ravel());pitch.append(np.mean(arcs,0)[1])
  check.append([t,np.round(np.degrees(arcs),4).tolist(),np.round(focus,5).tolist()])
 data=np.array(frames);u,s,v=np.linalg.svd(data,full_matrices=False)
 n=max(1,int((s>2e-6).sum()))
 err=float(abs((u[:,:n]*s[:n])@v[:n]-data).max())
 active=[k for k in keys if k.name.startswith('聚焦 · ') and k.name[-2:].isdigit()]
 while n>len(active):
  k=h.shape_key_add(name='聚焦 · %02d'%len(active),from_mix=False)
  k.slider_min=-2.;k.slider_max=2.;active.append(k)
 assert err<2.e-6 and n<22,(n,len(active),err)
 # Numeric keys already carry linear interpolation at every exposure.
 def value(k,seq):
  for f,val in zip(times,seq):
   k.value=float(val);k.keyframe_insert(data_path='value',frame=f)
 for j,k in enumerate(active):
  if j>=n:
   value(k,np.zeros(len(times)));continue
  scale0=u[:,j]*s[j];amp=max(float(np.max(abs(scale0))),1.e-7)
  p=base.copy();p[iris]+=amp*v[j].reshape(-1,3)
  send(k.data,p);value(k,scale0/amp)
 # A downward look should carry the upper lid with it. Bind the small lash
 # tufts to the same arc. Preserve the original separate hard blink.
 p=base.copy()
 x,y,z=base.T;front=smooth((-.025-y)/.058)
 face=(area==0)*front
 lashes=(area==5)
 ax=abs(x)
 upper=face*g((ax-.030)/.0155)*g((z-.0036)/.0053)
 lower=face*g((ax-.030)/.016)*g((z+.006)/.006)
 p[:,2]+=.00258*upper+.00074*lower+.0024*lashes
 p[:,1]-=.00055*upper+.00056*lashes
 k=keys['聚焦 · 眼睑'];send(k.data,p)
 value(k,[np.clip((r+.082)/.45,-1.,.62) for r in pitch])
 # Lasting small movement of the brow at the end of the saccade. The crown
 # and lashes move independently. No change is made to any of the hand tracks.
 p=base.copy()
 arch=(~contact)*front*g((ax-.029)/.023)*g((z-.016)/.009)
 p[:,2]+=(.00113+.00085*np.sign(x))*arch
 p[:,1]-=.00059*arch
 k=h.shape_key_add(name='眉间 · 招呼',from_mix=False);send(k.data,p)
 value(k,[.27*hill(54.,7.1,t)+.88*hill(75.7,5.6,t)+.34*hill(101.,6.4,t) for t in times])
 me.update()
 note('STABLE EYES',n,'modes',round(err*1e6,3),'um','older motion mm',round(max(drift.values()),4),'max nominal shift mm',round(abs(data).max()*1000,3))
 # Independently evaluate each eye from its actual deformed vertices.
 ad=me.shape_keys.animation_data
 paths={fc.data_path:fc for l in ad.action.layers for st in l.strips for ch in st.channelbags if ch.slot_handle==ad.action_slot_handle for fc in ch.fcurves}
 for fc in paths.values():
  if '聚焦 · ' in fc.data_path:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
 diff0=[(paths.get(k.path_from_id('value')),(read(k.data)-base)[contact]) for k in list(keys)[1:]]
 errors=[]
 for it,t in enumerate(times):
  delta=sum(fc.evaluate(t)*d for fc,d in diff0 if fc is not None)
  errors.append([abs(delta[white[contact]]).max(),abs(delta[iris[contact]].ravel()-data[it]).max()])
 residual=np.max(np.array(errors),axis=0)*1.e6
 assert residual[0]<.004 and residual[1]<2.2,residual
 (out/'fixedgaze.json').write_text(json.dumps(dict(shot=key,times=len(times),driftBeforeMm=max(drift.values()),residualMicrons=residual.tolist(),angles=check)))
realface()
