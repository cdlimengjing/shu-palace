"""Publish the Kelvin C++ elevation field as a 16-bit displacement sequence.
First image is source frame 1001, centre of a pixel is the physical grid node."""
import sys,hashlib,numpy as np,json,cv2 as cv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
flock='--shoal' in sys.argv
folder='shoal' if flock else 'wakes'
dst=ROOT/'water'/folder
dst.mkdir(exist_ok=True,parents=True)
raw=np.memmap(ROOT/'work'/(folder+'.f32'),dtype='<f4',mode='r',shape=(256,512,512))
assert np.isfinite(raw).all() and -.050<raw.min()<-.01 and .002<raw.max()<.022
m={'count':len(raw),'first':1001,'x0':158.5,'y0':254.,'width':12.,'n':512,'mm':[float(raw.min()*1000),float(raw.max()*1000)],'strength':.074,'center':32768/65535,'source':hashlib.sha256((ROOT/'src/kelvin.cpp').read_bytes()).hexdigest(),'clock':hashlib.sha256((ROOT/'src/waterfowl_clock.py').read_bytes()).hexdigest(),'sha256':[]}
if flock:
 m['swarm']={k:hashlib.sha256((ROOT/k).read_bytes()).hexdigest() for k in ['src/shoal.cpp','src/flock_clock.py','work/fish.f32','work/flock.dat']}
 m['bounds']=json.loads((ROOT/'work/flock-bound.json').read_bytes())
 m['strength']=.083
for i,p in enumerate(raw):
 png=dst/('Q%04d.png'%(i+1))
 sample=np.rint(p[::-1]*655350.+32768.).astype('<u2')
 assert cv.imwrite(str(png),sample,[cv.IMWRITE_PNG_COMPRESSION,3])
 assert np.all(cv.imread(str(png),-1)==sample)
 m['sha256'].append(hashlib.sha256(png.read_bytes()).hexdigest())
assert len(set(m['sha256']))==len(raw)
(ROOT/'records'/('shoal.json' if flock else 'wake.json')).write_text(json.dumps(m,indent=1),encoding='utf8')
print(len(raw),m['mm'],m['strength'],'verified')
# Relief proof for checking polarity, wavefield and boundary damping.
for frame in [1024,1064,1118]:
 v=raw[frame-1001]
 a,b=np.gradient(v,12/512)
 l=(a*.74-b*.67)*2.17
 p=(np.array([75,90,52],float)[None,None,:]+np.clip(l,-.48,.79)[:,:,None]*np.array([128,159,124])).clip(0,255).astype('uint8')
 cv.imwrite(str(ROOT/'work'/(folder+'-propagation-%d.png'%frame)),p[362:46:-1,31:453])
