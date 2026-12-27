"""Fit independent left/right roll and swing trajectories, WBDS31 O02 C/S."""
def extract(take):
 events=take['landmarks']
 table=np.loadtxt(root/'work/performance'/take['source'],skiprows=1)
 curves={};u=np.linspace(0,2,201)
 for leg,idx in [(-1,31),(1,55)]:
  strides=[]
  for j,(i,side0) in enumerate(events[:-2]):
   if side0!=(leg==1):continue
   j1,j2=[a[0] for a in events[j+1:j+3]]
   phase=np.interp(u+.071,[0,1,2,3],[i,j1,j2,j2+j2-j1])
   b0=np.array([np.interp(phase,np.arange(len(table)),a) for a in table.T[idx:idx+9]]).T
   heel=b0[:,3:6];toe=b0[:,6:9]
   angle=np.arctan2(heel[:,1]-toe[:,1],toe[:,0]-heel[:,0]);angle-=np.median(angle[30:76])
   # Use metatarsal progression while rolling forward, change to heel on landing.
   v=np.clip((u-1.42)/.51,0,1);v=v*v*(3.-2.*v)
   def forward(p):return (p-p[118])/(p[-1]-p[118])
   prog=forward(toe[:,0])*(1.-v)+forward(heel[:,0])*v
   # At flight start the toe is low; the heel becomes the low edge at the end.
   lift=np.minimum(toe[:,1]-np.median(toe[50:100,1]),heel[:,1]-np.median(heel[:10,1]))
   strides.append(np.stack([prog,angle,lift*.001],axis=1))
  mean=np.mean(strides,axis=0)
  kernel=np.exp(-(np.arange(-6,7)/3.3)**2);kernel/=kernel.sum()
  for i in range(3):mean[:,i]=np.convolve(np.pad(mean[:,i],6,mode='edge'),kernel,mode='valid')
  t=np.maximum.accumulate(mean[118:,0])
  mean[118:,0]=(t-t[0])/(t[-1]-t[0])
  curves[leg]=mean
 return curves
dsets=json.loads((root/'work/performance/phase.json').read_bytes())
normal=extract(dsets['31C']);slow=extract(dsets['31S'])
def dynamics(s,u,event):
 a=sm(event,2,6)
 r=normal[s]*(1-a)+slow[s]*a
 pitch0=float(r[0,1])
 t=float(np.clip(u,0.,2.))*100.;i=min(199,int(t))
 prog,pitch,h=r[i]+(r[i+1]-r[i])*(t-i)
 h=float(np.clip(h,.0,.033))
 return float(prog),float(pitch),h,pitch0

