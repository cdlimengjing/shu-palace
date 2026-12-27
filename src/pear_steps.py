"""Foley for the standalone six-second walk. Reuse the background production
stems, withholding footsteps and foreground props from other actors."""
from pathlib import Path
import numpy as np,subprocess as sp, json,wave
from scipy.signal import butter,sosfilt
root=Path(__file__).resolve().parents[1]
out=root/'work/triposr/streetFinal'
sr=48000
def audio(f,at=0,duration=6,ch=2):
 data=sp.check_output(['ffmpeg','-v','error','-ss',str(at),'-i',str(f),'-t',str(duration),'-ar',str(sr),'-ac',str(ch),'-f','f32le','-'])
 return np.frombuffer(data,dtype='<f4').reshape(-1,ch).astype(float)
def norm(x):return x/max(np.max(abs(x)),.00001)
def db(x):return 20*np.log10(x+1e-10)
def band(x,lo,hi):return sosfilt(butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),x)
def ramp(x,start,end):
 y=x.copy()
 a=int(sr*start);b=int(sr*end)
 y[:a]=y[:a]*np.sin(np.linspace(0,np.pi/2,a))**2
 y[-b:]=y[-b:]*np.cos(np.linspace(0,np.pi/2,b))**2
 return y
def clip(src,at,dur,speed):
 t=np.arange(round(dur*sr))*speed+at*sr
 return np.interp(t,np.arange(len(src)),src)
def add(x,t,pan,g):
 n=int(round(sr*t))
 for tt,amp,p in [(0,1,pan),(.028,.115,-pan+.16),(.049,.074,-.22),(.077,.037,.14)]:
  i=n+round(sr*tt)
  a=max(0,-i);z=min(len(x),len(bus)-i)
  if z>a:bus[i+a:i+z]+=x[a:z,None]*(amp*g)*np.sqrt([1.-p,1.+p])
base=sum(audio(root/'work/mixK/stems'/(k+'.wav'),18.867)*gain for k,gain in [('air',.62),('rain',.75),('water',.85),('street',.49)])
base*=.039/np.sqrt((base**2).mean())
bus=np.zeros_like(base)
def sample(n):
 src=root/'assets/sound'/n
 data=json.loads(src.with_suffix('.json').read_bytes())
 assert 'zero/1.0' in data['license']
 return audio(src.with_suffix('.mp3'),duration=26,ch=1)[:,0]
steps=sample('stepstone');wet=sample('foot');linen=sample('cotton')
hard=[.414,.9349,1.4282,1.9548,2.4506,2.9771,3.4794]
damp=[.496,1.112,1.793,2.235,2.931,3.731,6.937,7.517,8.814]
cloth=[6.9456,7.4787,8.2843,10.8712,11.4342,11.9419,14.5628,16.3106]
frames=[0,14.6,28.7,42.4,55.8,69.7,84.,99.,115.]
for i,f in enumerate(frames):
 t=(f-1)/24+.018;speed=[.98,.93,1.02,.96,.93,1.01,.92,.88,.907][i]
 g=[.113,.119,.14,.132,.148,.152,.156,.132,.084][i]
 pan=[-.25,-.156,-.24,-.154,-.19,-.05,-.094,.036,-.018][i]
 a=clip(steps,hard[i%7]-.045,.31,speed)
 w=clip(wet,damp[i]-.045,.31,speed)
 x=norm(band(a,92,2620))+.39*norm(band(w,138,5480))
 x=norm(ramp(x,.011,.11))
 add(x,t-.045/speed,pan,g)
 if i:
  c=clip(linen,cloth[i-1]-.12,.375,.891+.05*np.sin(i*3.47))
  add(norm(ramp(band(c,243,5400),.093,.165)),t-.345,pan,.035)
a=clip(linen,14.35,.728,.85)
add(norm(ramp(band(a,210,4890),.126,.31)),4.36,-.21,.049)
x=np.stack([ramp(v,.045,.216) for v in (base+bus*1.52).T],axis=1)
assert abs(x).max()<.94
print('Peak',db(np.abs(x).max()),'RMS',db(np.sqrt((x*x).mean())),'steps',frames)
with wave.open(str(out/'lane.wav'),'wb') as f:
 f.setparams((2,2,sr,len(x),'NONE','not compressed'));f.writeframes(np.rint(x*32767).astype('<i2').tobytes())
