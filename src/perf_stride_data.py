"""Fukuchi, Fukuchi & Duarte, WBDS31/36 walk O02 S/C, CC BY 4.0
https://doi.org/10.6084/m9.figshare.5722711.v6
Phase align on alternating anterior heel excursions. Use only relative excursions and
hip asymmetry of the overground walks. Do not copy measured floor or path coordinates."""
import json,numpy as np
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'work/performance'
def clip(path):
 a=np.loadtxt(path,skiprows=1)
 hp=a[:,1:13].reshape(-1,4,3).mean(1)
 assert np.isfinite(hp).all() and hp[-1,0]>hp[0,0]
 n=len(a)
 events=[]
 for slot,k in [(34,0),(58,1)]:
  heel=a[:,slot:slot+3]
  lead=heel[:,0]-hp[:,0]
  events.extend([(i,k) for i in range(3,n-3) if lead[i]==max(lead[max(0,i-24):i+25]) and lead[i]>180])
 events.sort();assert len(events)>=4 and all(k!=s for (_,k),(_,s) in zip(events,events[1:]))
 phase=np.array([i+events[0][1] for i in range(len(events))])
 frames=np.array([i for i,k in events])
 # Fit periodic displacement to two or three strides without fitting any absolute location.
 # A small drift polynomial is removed and not exported. Harmonics keep heel loading asymmetric.
 u=np.interp(np.arange(frames[0],frames[-1]+1),frames,phase)
 def basis(p):
  return np.stack([trig(np.pi*m*p) for m in range(1,7) for trig in [np.sin,np.cos]],axis=1)
 t=np.linspace(-1,1,len(u))
 sel=slice(frames[0],frames[-1]+1)
 cols=np.c_[hp[:,0],hp[:,1],hp[:,2],(a[:,1]-a[:,4]+a[:,7]-a[:,10])*.5,(a[:,2]-a[:,5]+a[:,8]-a[:,11])*.5,
  a[:,32]-hp[:,1],a[:,56]-hp[:,1],a[:,22]-hp[:,0],a[:,46]-hp[:,0]]
 assert np.isfinite(cols[sel]).all()
 co=np.linalg.lstsq(np.c_[np.ones_like(t),t,t*t,basis(u)],cols[sel],rcond=None)[0]
 data=basis(np.arange(201)/100)@co[3:]*.001
 assert np.max(abs(data[0]-data[-1]))<1e-8
 print(path.name,events,np.round(np.ptp(data,axis=0)*1000,2))
 return dict(source=path.name,landmarks=events,columns=['forward','lift','lateral_right','pelvic_yaw_m','pelvic_drop_m','right_ankle','left_ankle','right_knee','left_knee'],data=np.round(data,7).tolist())
if __name__=='__main__':
 result={p.name[4:6]+p.name[13]:clip(p) for p in sorted(out.glob('WBDS*mkr.txt'))}
 assert len(result)==4
 (out/'phase.json').write_text(json.dumps(result,separators=(',',':')))
