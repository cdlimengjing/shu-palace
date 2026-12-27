"""A shallow film on the west paving. The 4 mm survey includes the visible
slab joints. Diffuse the hydraulic head, never more water than a cell holds.
No-flow boundaries surrounding the macro frame are outside the camera frustum."""
from pathlib import Path
import numpy as np,cv2,json
work=Path(__file__).resolve().parents[1]/'work/performance'
f=np.load(work/'floor-west.npz')
h=f['z'].copy()*1000
rg=np.random.default_rng(34968)
def grain(d):
 g=rg.standard_normal((round(h.shape[0]/d),round(h.shape[1]/d))).astype('f')
 return cv2.resize(g,h.shape[::-1],interpolation=cv2.INTER_CUBIC)
# millimetres. Millstone pits retain moisture before connected patches form.
rough=.174*grain(1.7)+.227*grain(5.3)+.297*grain(18.9)
bed=h+rough
water=np.clip(.39+.14*grain(84.7)+.048*grain(11.9),.145,.77)
mass=float(water.sum(dtype='d'))
energy=np.zeros_like(bed)
for k in range(129):
 inc=np.zeros_like(bed);top=water+bed
 for ax in (0,1):
  a,b=((slice(1,None),slice(None)),(slice(None,-1),slice(None))) if not ax else ((slice(None),slice(1,None)),(slice(None),slice(None,-1)))
  delta=np.clip(.209*(top[a]-top[b]),-.243*water[b],.243*water[a])
  inc[a]-=delta;inc[b]+=delta
  energy[a]+=np.abs(delta)
 water+=inc
assert np.min(water)>-1e-6 and abs(float(water.sum(dtype='d'))/mass-1.)<1e-6
# Warm staining follows the smallest pores. A shallow spall also traps fine silt.
def blur(a,r):return cv2.GaussianBlur(a,(0,0),r)
dry=blur(bed,7.3)-bed
wet=np.clip(.72*blur(water,1.31)+.57*blur(water,8.1)+.103*grain(5.7)-.14*rough,0,1)
silt=np.clip(.44*dry+.12*grain(2.1)+.18*blur(energy,2.1)-.237,0,1)
rough=np.clip(.5+.43*rough-.16*dry+.051*grain(1),0,1)
data=np.stack([wet,silt,rough,np.ones_like(h)],axis=-1).astype('f')
np.save(work/'western-film.npy',data)
info=dict(shape=list(data.shape),water_litres=mass*float(f['pitch'])**2,drain_fraction=float(np.mean(water<.04)),retention_mm=np.percentile(water,[10,50,80,95,100]).tolist(),relative_error=abs(float(water.sum(dtype='d'))/mass-1.))
print(info)
(work/'runoff-qa.json').write_text(json.dumps(info,indent=2))
