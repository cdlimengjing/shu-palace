# Adapted sampler from book_score.py. VSCO 2 CE (CC0).
import numpy as np,wave,functools,math
from pathlib import Path
out=Path('work/flipbook');fs=48000;beat=60/128
rng=np.random.default_rng(502)
audio=np.zeros((fs*183,2),np.float32)
samples=[{} for _ in range(14)]
for f in sorted(list((out/'samples').glob('*.wav'))+list(Path('work/overture/ensemble').glob('*.wav'))):
 i,k=f.stem.split('-');i=int(i)
 note=k if i==9 else (12 if i==7 else 24)+int(k[-1])*12+'C D EF G A B'.index(k[0])+int('#' in k)
 with wave.open(str(f)) as w:
  a=np.frombuffer(w.readframes(w.getnframes()),'u1').reshape(-1,w.getnchannels(),w.getsampwidth())[:,:,-2:].copy().view('<i2')[:,:,0].astype('f')/32768
  if a.shape[1]==1:a=np.repeat(a,2,axis=1)
  a-=a.mean(axis=0)
  a=a[max(0,np.argmax(np.max(abs(a),1)>.046*np.max(abs(a)))-330):]
  amp=np.sqrt(np.max(np.mean(a[:len(a)//256*256].reshape(-1,512)**2,1)))
  samples[i][note]=(a/amp,w.getframerate())
def put(t,x,v,p=0):
 j=round(t*fs);start=max(0,-j);end=min(len(x),len(audio)-j)
 if end<=start:return
 if x.ndim==1:x=x[:,None]
 audio[j+start:j+end]+=x[start:end]*np.array([math.sqrt(1-p),math.sqrt(1+p)],'f')*v
@functools.lru_cache(350)
def sound(i,k,speed):
 key=min(samples[i],key=lambda n:abs(n-k)) if i!=9 else k
 x,s=samples[i][key]
 rate=s/fs*speed*(2**((k-key)/12) if i!=9 else 1)
 t=np.arange(0,min(len(x)-2,fs*rate*(7 if i==9 else 5.2)),rate)
 m=t.astype('i');a=(t-m).astype('f')[:,None]
 return x[m]*(1-a)+x[m+1]*a
def play(i,k,t,d,v,p=0,speed=1):
 x=sound(i,k,speed)
 short=i in [3,5,7,9]
 tail=.073 if short else .14
 z=x[:int((d*beat+tail)*fs)].copy()
 n=min(len(z)//2,round(tail*fs))
 z[-n:]*=np.linspace(1,0,n,dtype='f')[:,None]**1.5
 if i in [0,1,2,4,6,8]:
  z*=np.linspace(.96,.79,len(z),dtype='f')[:,None]
 delay=[.04,.022,.021,.012,.064,.018,.084,.009,.057,.007,.045,.086,.084,.025][i]
 put(t*beat-delay+rng.uniform(-.009,.009),z,v*rng.uniform(.92,1.06),p)
def drum(t,v,kind=0):
 v*=1.32
 j=round(t*4)%3
 if kind==0:
  play(9,'bdrum3_fff_1',t,3,v*.64,0,.97)
  play(9,'bdrum_fff_1',t,2,v*.63,0,.78)
  u=np.arange(int(fs*.86))/fs
  kick=np.sin(2*np.pi*(48*u+1.68*(1-np.exp(-u*43))))*np.exp(-u*6.5)
  put(t*beat,kick,v*1.28)
 if kind<=1:play(9,'EthnicLargeMallet_hit_ff_'+str(j%2+1),t,1.7,v*.69,[-.35,.28,-.08][j],[.77,.89,.69][j])
 if kind==2:
  play(9,['snare3_f_1','snare3_f_2','snare3_fff_1'][j],t,1,v*.62,-.12,.85)
  play(9,'bdrum_muted_ff_1',t,1.2,v*.39,.23,1.09)
def crash(t,v):
 play(9,'crash_hit_ff_loose',t,6,v*.42,-.15,.88)
 play(9,'gong_hit_ff',t,9,v*.22,.18,.72)
 u=np.arange(int(fs*2.3))/fs
 put(t*beat,np.sin(2*np.pi*(36.71*u+1.2*(1-np.exp(-26*u))))*np.exp(-u*1.88),v*.99)
def swell(t,v,d):
 x=sound(9,'crash_hit_ff_loose',.73)[:int(fs*d*beat)][::-1]
 put(t*beat-len(x)/fs,x*np.linspace(0,1,len(x))[:,None]**1.4,v*.37,.21)
def bottom(t,k,v,d):
 u=np.arange(int(fs*d*beat))/fs;l=2*np.pi*(440*2**((k-69)/12))*u
 x=np.tanh(1.35*np.sin(l)+.52*np.sin(2*l)+.14*np.sin(3*l))
 put(t*beat,x*np.minimum(1,u*36)*np.minimum(1,(u[-1]-u)*12)*np.exp(-u*.56),v)
def reverb(x):
 hop=131072
 u=np.arange(99000)/fs
 ir=rng.normal(size=len(u))*np.exp(-u*3.45)*(u>.038)
 ir=np.convolve(ir,[.21,.37,.27,.15],'same')
 ir*=.30/np.linalg.norm(ir)
 for k,g in [(.029,.098),(.057,.078),(.089,.062),(.134,.064)]:ir[int(fs*k*rng.uniform(.93,1.07))]+=g
 h=np.fft.rfft(ir,hop*2);y=np.zeros(len(x)+2*hop)
 for j in range(0,len(x),hop):y[j:j+2*hop]+=np.fft.irfft(h*np.fft.rfft(x[j:j+hop],hop*2))
 return y[:len(x)]
