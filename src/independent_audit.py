from pathlib import Path
import numpy as np,sys
for i in sys.argv[1:]:
 f=Path('work/cast6/ind/geo'+i+'.npy')
 if not f.exists():continue
 p=np.load(f);x,y,z=p.T;a=abs(x)
 print(i,'max',p.max(0),'min',p.min(0))
 def stats(name,mask,cols):
  if mask.any():print(name,*np.round(1000*np.percentile(cols[mask],[1,99],axis=0)).astype(int).ravel().tolist())
 for m in np.arange(245,920,40):stats(m,(abs(a-m/1000)<.012)&(z>.93),p[:,1:])
 for m in [25,75,105,155,220,325,420,515,610,720,860,980,1100,1190,1250,1360,1420,1480,1560]:
  stats('z'+str(m),(abs(z-m/1000)<.012)&(a<.32),np.c_[a,y])
