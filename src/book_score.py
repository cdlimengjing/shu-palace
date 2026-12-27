"""锦城雨歇 — 起梁. Original instrumental cue, 48 bars of 4/4 at 128.
Recorded notes from VSCO-2-CE (CC0), see score_library.py, index.json.
Time is in beats unless explicitly in seconds."""
import numpy as np,wave,functools,math
from pathlib import Path
out=Path('work/flipbook');fs=48000;beat=60/128
rng=np.random.default_rng(502)
audio=np.zeros((fs*94,2),np.float32)
samples=[{} for _ in range(10)]
for f in sorted((out/'samples').glob('*.wav')):
 i,k=f.stem.split('-');i=int(i)
 note=k if i==9 else 24+int(k[-1])*12+'C D EF G A B'.index(k[0])+int('#' in k)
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
 key=min(samples[i],key=lambda n:abs(n-k)) if i<9 else k
 x,s=samples[i][key]
 rate=s/fs*speed*(2**((k-key)/12) if i<9 else 1)
 t=np.arange(0,min(len(x)-2,fs*rate*(7 if i==9 else 3.8)),rate)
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
 delay=[.04,.022,.021,.012,.064,.018,.084,.009,.057,.007][i]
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
# voiced in fourths and fifths, pentatonic upper line
ch={'d':(38,45,50,53,57,62,65,69),'b':(34,41,46,50,53,58,62,65),'c':(36,43,48,52,55,60,64,67),'g':(31,38,43,46,50,55,58,62),'f':(29,36,41,45,48,53,57,60),'a':(33,40,45,52,55,57,64,69)}
prog='ddbc'+'ddbc'+'dfbc'+'gdba'+'dbfc'+'gdgc'+'bdgc'+'dbfc'+'bgca'+'dbfc'+'gbda'+'bcdd'
def theme(bar,notes,gain,voice):
 t=bar*4
 for k,d in notes:
  if k:
   for i,octave,v,p in voice:play(i,k+octave,t,d*.96,gain*v,p)
  t+=d
h=[(0,-12,.6,.11),(6,0,.54,-.38)]
full=h+[(2,0,.24,.37),(6,0,.42,.33),(4,-12,.32,-.29)]
flute=[(8,12,.4,.23),(7,0,.37,-.3)]
A=[(69,1.5),(67,.5),(65,1),(62,1),(65,2),(62,1),(60,1),(57,1.5),(60,.5),(62,1),(65,1),(67,3),(65,.5),(67,.5)]
B=[(69,2),(74,1.5),(72,.5),(69,1.5),(67,.5),(65,1),(62,1),(65,1),(67,1),(69,1.5),(72,.5),(67,3),(65,.5),(67,.5)]
C=[(74,2.5),(72,.5),(69,1),(70,1.5),(69,.5),(65,1),(62,1),(69,1.5),(67,.5),(65,1),(69,1),(67,3),(72,1)]
theme(0,[(62,3),(57,1),(62,2.5),(65,.5),(67,1),(65,3),(62,1),(67,3),(0,1)],.73,[(0,-12,.67,.23),(7,0,.7,-.37)])
theme(4,A,1,h);theme(8,B,1.02,full);theme(12,[(70,2),(69,1),(67,1),(69,2),(65,2),(62,1),(65,1),(67,1),(70,1),(69,3),(0,1)],1,full)
theme(16,C,1.13,full)
theme(20,[(67,1.5),(65,.5),(62,2),(57,2),(62,1),(65,1),(67,2),(65,1),(62,1),(60,3),(62,.5),(65,.5)],1,flute)
theme(24,[(65,2),(62,2),(69,2),(67,1),(65,1),(62,1.5),(65,.5),(67,2),(72,2),(67,2)],.9,h+flute)
theme(28,B,1,full)
theme(32,[(65,2),(62,2),(67,2),(70,2),(72,2),(67,1),(64,1),(69,3),(0,1)],1.08,full)
theme(36,C,1.23,full+[(6,12,.28,-.16)])
theme(40,[(70,2),(69,1),(67,1),(65,2),(62,2),(69,1.5),(72,.5),(74,2),(76,3),(0,1)],1.2,full+[(8,12,.22,.3)])
theme(44,[(77,1.5),(76,.5),(74,1.5),(72,.5),(72,1),(67,1),(69,1),(72,1),(74,6)],1.24,full+[(6,12,.24,-.3)])
for bar,key in enumerate(prog):
 t=bar*4;q=ch[key]
 if bar==47:break
 end=bar==46
 v=.65+bar*.075 if bar<4 else .99 if bar<8 else 1.08 if bar<20 else .55 if bar<24 else .87 if bar<28 else 1 if bar<36 else 1.2
 stop=bar in (3,15,19,27,35,43)
 dur=6 if end else 3.03 if stop else 4
 bottom(t,q[0],v*.55,dur)
 play(4,q[0]+12,t,dur,.41*v,.31)
 play(6,q[4]+12,t,dur,.23*v,-.42)
 play(6,q[5]+12,t,dur,.28*v,.28)
 if bar not in range(20,24):
  play(1,q[0]+12,t,dur if end else 1.28,.45*v,-.13)
  if bar>=4 and not end:play(1,q[1]+12,t+2,.86,.3*v,.26)
 if end:drum(t,1.35);crash(t,1.35);break
 for j,m in enumerate([0,1,2,0,1,3,2,1]):
  if stop and j>5:continue
  vol=[1,.58,.65,.94,.76,.65,.98,.66][j]*v
  if bar<4 or 19<bar<28 or bar%4==0:play(7,q[m+1]+12,t+j*.5,2.4,vol*.53,-.44)
  if bar>=2 and bar not in range(20,23):
   play(3,q[m],t+j*.5,.48,vol*.58,.17)
   play(5,q[m+3]+12,t+j*.5,.46,vol*.39,-.42)
   if bar>=8 and bar not in range(19,26) and j in (1,3,4,6,7):
    play(5,q[4+(j%3)]+12,t+j*.5+.25,.28,vol*.26,.39)
 if bar in (0,4,5,8,11,16,20,26,28,32,36,39,41,44):crash(t,v*(1 if bar%4==0 else .64))
 if bar not in (21,22):
  drum(t,v)
  if bar>=2 and bar not in range(20,24):
   for offset,gain,kind in [(1.5,.75,0),(2,.95,2),(2.75,.55,1),(3,.73,0),(3.5,.53,1)]:
    if stop and offset>2:continue
    drum(t+offset,v*gain,kind)
   if bar%2 or bar>=36:
    for m in [.75,1,1.25]:drum(t+m,.39*v,1)
   if bar>=28 and not stop:
    for m in [1,3,3.75]:drum(t+m,.53*v,2)
 if stop or bar in (7,10,25,31,38,45):
  swell(t+4,1.25,3 if stop else 1.85)
  for j in range(6):drum(t+3+j/6,v*(.17+j*.095),2 if j%2 else 1)
# spatial hall, short reflections and diffuse tail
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
mono=audio.mean(1)
for i in range(2):audio[:,i]+=reverb(.74*mono+.26*audio[:,i])
audio=audio[:fs*90]
audio[-2*fs:]*=np.linspace(1,0,2*fs)[:,None]**1.28
audio[:1500]*=np.linspace(0,1,1500)[:,None]
audio=.89*np.tanh(.265*audio)
print('RMS',20*np.log10(np.sqrt(np.mean(audio**2))),np.round(np.std(audio.reshape(15,-1),1),3))
with wave.open(str(out/'score.wav'),'wb') as w:
 w.setparams((2,2,fs,0,'NONE',''))
 w.writeframes((audio*32767).astype('<i2').tobytes())
