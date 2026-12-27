"""Close sound perspectives for the two insert lenses. No dialogue or music.
Use the natural production stems, not a second recording under the original mix.
Outside the two affected scenes the 24-bit samples remain bit identical."""
from pathlib import Path
import numpy as np
import json,wave,sys
from perf_mix import src,out,ride,peak,rms,sr,N
from timeline import CUT
R=np.random.default_rng(133675)
def on_disk(name):
 return json.loads(name.read_bytes())
def unpack(data):
 raw=np.frombuffer(data,'u1').reshape(-1,3)
 x=np.zeros((len(raw),4),'u1')
 x[:,1:]=raw
 return x.view('<i4').reshape(-1,2).astype('f')*(1/2147483648.)
def pack(data):
 assert np.max(np.abs(data))<.998
 dither=R.random(data.shape,dtype='f')-R.random(data.shape,dtype='f')
 x=np.rint(data*8388608+dither).astype('<i4')
 return x.view('u1').reshape(-1,4)[:,:3].copy().tobytes()
def curve(t,dots):
 u,v=np.asarray(dots,dtype=float).T
 assert np.all(np.diff(u)>0)
 s=np.clip(np.searchsorted(u,t,side='right')-1,0,len(u)-2)
 f=np.clip((t-u[s])/(u[s+1]-u[s]),0,1)
 return (v[s]+(v[s+1]-v[s])*(.5-.5*np.cos(np.pi*f))).astype('f')
def db(x):return np.power(10.,x*.05)
def track(k,t,idx):
 with wave.open(str(src/'stems'/(k+'.wav')),'rb') as w:
  w.setpos(idx)
  stem=unpack(w.readframes(len(t)))
 return stem*db(trim+curve(t,levels[k]))[:,None]
def rot(x,pan):
 # Equal-power pan toward the moving bristle edge without collapsing the stereo return.
 return x*np.stack((np.sqrt(1.-pan),np.sqrt(1.+pan)),axis=-1)
def patch(k,b,start,orig):
 t=np.arange(len(orig))/sr+start
 paths={}
 def slab(name,dots,pan=0):
  nonlocal b
  raw=track(name,t,round(start*sr))
  shaped=raw*db(curve(t,dots))[:,None]
  if isinstance(pan,list):shaped=rot(shaped,curve(t,pan))
  b+=shaped-raw
  paths[name]=[peak(raw),peak(shaped),rms(raw),rms(shaped)]
 if k=='courtyard':
  # First contact is seen from just above the paving. Second and third are from standing farther back.
  q=np.asarray(on_disk(TIPS/'tips.json'))
  st=next(s for s in CUT if s.key==k)
  stamp=(st.start-1+q[:,0]-st.clock)/24
  friction=np.sqrt(q[:,3]/max(q[:,3]))*np.minimum(1,np.abs(q[:,4])/1.83)
  w=np.interp(t,stamp,friction).astype('f')
  m=track('foley',t,round(start*sr))
  offset=curve(t,[(70,0),(70.14,.36),(70.87,1.28),(71.201,.57),(71.62,-1.85),(72.68,-1.26),(73.34,-1.81),(74.49,-1.32),(74.93,0)])
  offset+=w*curve(t,[(70,1.98),(70.71,1.83),(71.52,.31),(75,.28)])
  pan=curve(t,[(70,0),(70.15,.095),(70.45,.045),(70.829,-.335),(71.079,-.16),(71.407,0),(71.77,.079),(72.551,-.093),(72.85,0),(73.45,.051),(74.33,-.073),(74.71,0)])
  dry=rot(m*db(offset)[:,None],pan)
  b+=dry-m
  paths['tips']=[peak(m),peak(dry),rms(m),rms(dry)]
  slab('air',[(70,0),(70.3,-1.4),(71.42,-.75),(72.29,-1.69),(73.36,-.86),(74.96,0)])
  slab('rain',[(70,0),(70.4,-1.61),(71.27,-1.32),(71.94,.39),(74.8,0)])
  slab('water',[(70,0),(70.31,.43),(70.92,1.53),(71.503,0)])
 elif k=='terrace':
  # The tray's feet, then the two porcelain rings already exist on the production stem.
  d=on_disk(src.parents[1]/'records/tea.json')
  st=next(s for s in CUT if s.key==k)
  put=(st.start-1+d['contact']-st.clock)/24
  assert abs(put-140.291666667)<.00001
  slab('foley',[(137,0),(138.71,.09),(139.156,1.12),(139.45,2.4),(140.05,1.41),(put-.013,-1.5),(put+.006,-1.42),(put+.047,.239),(put+.093,1.15),(put+.28,.5),(140.86,1.91),(141.29,1.61),(141.95,0)])
  slab('rain',[(137,0),(138.8,-.522),(139.22,-1.6),(140.12,-2.62),(141.26,-1.7),(141.97,0)])
  slab('steps',[(137,0),(138.72,-.44),(139.34,-3.22),(141.61,-2.82),(141.93,0)])
  slab('water',[(137,0),(138.81,-.26),(139.24,-1.87),(140.47,-1.28),(141.81,0)])
  slab('air',[(137,0),(138.75,-.345),(139.31,-.85),(140.42,-2.57),(141.43,-1.35),(141.98,0)])
 else:raise KeyError(k)
 info=dict(start=start,end=start+len(b)/sr,tracks=paths,peak=[peak(orig),peak(b)],rms=[rms(orig),rms(b)])
 assert np.max(abs(orig[[0,-1]]-b[[0,-1]]))<.000005
 return info
if __name__=='__main__':
 TIPS=out/(sys.argv[1] if len(sys.argv)>1 else 'bristlesC')/'courtyard'
 levels=on_disk(out/'perspective.json')['riders_db']
 trim=on_disk(src/'sound.json')['trim_db']+1.46
 report={}
 with wave.open(str(out/'perspective.wav'),'rb') as a, wave.open(str(out/'soundB.wav'),'wb') as b:
  assert (a.getnframes(),a.getsampwidth(),a.getframerate(),a.getnchannels())==(N,3,sr,2)
  b.setparams(a.getparams())
  for i,s in enumerate(CUT):
   assert a.tell()==(s.start-1)*2000
   data=a.readframes(2000*s.size)
   if s.key in ('terrace','courtyard'):
    m=unpack(data)
    q=m.copy()
    report[s.key]=patch(s.key,q,(s.start-1)/24,m)
    data=pack(q)
   b.writeframesraw(data)
  assert a.tell()==b.tell()==N
 print(json.dumps(report,indent=1))
 (out/'soundB.json').write_text(json.dumps(report,indent=1))
