"""Two camera-identical 3D layers for the opening 132 frames.
The canted camera is the original Blender trajectory in extra_cameras.
Use a metre-based blend at the sheltered sides of the street, under
the projected eaves, instead of a mask that slides with the camera."""
from pathlib import Path
import cv2,numpy as np,json
ROOT=Path(__file__).resolve().parents[1]
import sys
cv2.setNumThreads(2)
dest=ROOT/'work/performance'
cam=json.loads((ROOT/'records/extra_cameras.json').read_bytes())['street']
def xyz(r):
 _,*a=cam[r-1]
 P=np.float64(a[:3]);D=np.float64(a[3:6])
 right=np.cross(D,[0,0,1.]);right/=np.linalg.norm(right);down=np.cross(D,right)
 F=a[6]*2560/36
 def world(u,v):
  rx=(u+.5-1280)/F;ry=(v+.5-720)/F
  d=(.016-P[2])/(D[2]+rx*right[2]+ry*down[2])
  return P[0]+(D[0]+rx*right[0]+ry*down[0])*d,P[1]+(D[1]+rx*right[1]+ry*down[1])*d,d
 def pix(p,q,h=0.):
  a=np.array([p,q,h])-P
  return tuple(np.int32(np.rint([1279.5+F*np.dot(a,right)/np.dot(a,D),719.5+F*np.dot(a,down)/np.dot(a,D)])))
 return world,pix
def load(f,dir0='southA'):
 q=('%04d.png'%f)
 stock=cv2.imdecode(np.fromfile(ROOT/'extra/street'/q,'u1'),1)
 ch=cv2.imdecode(np.fromfile(dest/dir0/'street'/q,'u1'),-1)
 return stock,ch

def ease(a,b,x):
 q=np.clip((x-a)/(b-a),0,1)
 return q*q*(3.-2*q)
def print_street(f,folder,output,matte=False):
 stock,ch=load(f,folder);world,pix=xyz(f)
 assert ch.shape==(1440,2560,4)
 # Camera channels and distance falloff for a morning under a thin
 # overcast. The original ground close to the uprights is under shelter.
 plate=stock.copy()
 for c,(m,o) in enumerate(((.958,1.85),(.932,1.93),(.908,2.46))):
  plate[:,:,c]=cv2.convertScaleAbs(stock[:,:,c],alpha=m,beta=o)
 u=np.arange(2560,dtype='f')[None,:]
 active=0
 for start in range(256,1440,128):
  sl=slice(start,min(1440,start+128));v=np.arange(sl.start,sl.stop,dtype='f')[:,None]
  x,y,d=[a.astype('f',copy=False) for a in world(u,v)]
  b,g,r=cv2.split(stock[sl].astype('f'))
  # The left foreground crown grazes the canopy in the first few metres.
  # The two effects are in front of the wet road, also at subpixel edges.
  cover=ease(-14.11,-14.72,x)*np.maximum(ease(-318.,-328.,y),ease(-18.,-7.,-np.abs(y+288.)))
  twigs=np.maximum(ease(-5.,3.55,g-r),ease(81.,49.,g)*ease(-14.0,-15.08,x))
  foliage=cover*cv2.GaussianBlur(twigs,(5,5),.718)
  northern=-253.44+7.13*ease(-.8,5.92,x)-3.31*ease(12.7,16.3,x)+1.89*ease(-10.,-12.14,x)
  left=ease(-16.58,-14.58,x)
  right=ease(19.24,17.65,x)
  handoff=ease(northern+1.08,northern-1.16,y)
  mask=(ch[sl,:,3].astype('f')*(1/255.))*left*right*handoff*(1.-foliage)
  active+=int(np.sum(mask>.99))
  # Broad roll-off in the same 3D plane where rain cannot reach the
  # edges under the canopies, and over the bridge landings.
  ground=ease(27.,16.,np.abs(x))*ease(-234.,-252.,y)
  shade=ease(74.,145.,g)
  strength=ground*(.56+.44*shade)
  dz=ease(53.,165.,d)
  for c,(mult,veil,cloud) in enumerate(((.984,8.45,.063),(1.003,7.56,.116),(1.038,6.45,.148))):
   base=plate[sl,:,c]*(1.-cloud*strength)
   exposed=ch[sl,:,c].astype('f')*mult+veil*(.283+.76*dz)
   result=base+(exposed-base)*mask
   plate[sl,:,c]=np.clip(result+.5,0.,255.).astype('u1')
  if matte:plate[sl,:,:]=np.clip(plate[sl].astype('f')*.55+mask[:,:,None]*np.float32([28,6,117]),0,255).astype('u1')
 assert active>280000,active
 output.mkdir(parents=True,exist_ok=True)
 dst=output/('%04d.png'%f)
 tmp=dst.with_suffix('.partial')
 cv2.imencode('.png',plate,[cv2.IMWRITE_PNG_COMPRESSION,2])[1].tofile(tmp)
 tmp.replace(dst)
 print('PASS',f,active,flush=True)
if __name__=='__main__':
 directory,output,ids=sys.argv[1:4]
 for f in (range(1,133) if ids=='all' else [int(v) for v in ids.split(',')]):
  print_street(f,directory,dest/output/'street','matte' in sys.argv)
