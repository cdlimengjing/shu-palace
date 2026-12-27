import palace_band as b
from palace_band import put,play,fs,sound,rng
import numpy as np,wave
from pathlib import Path
w=Path('work/overture'); b.beat=.5
def seconds(d):return np.arange(round(d*fs),dtype='f')/fs
def hz(n):return 440*2**((n-69)/12)
def note(t,n,d,g,p=.1,pluck=False):
 u=seconds(d);f=hz(n)
 sweep=1.5*(1-np.exp(-u*34))*.004
 phase=2*np.pi*f*(u+sweep*.03)
 if pluck:
  x=np.sin(phase)+.63*np.sin(phase*2.002)+.38*np.sin(phase*3.012)+.23*np.sin(phase*5.016)
  x*=np.exp(-u*10)
 else:
  x=np.tanh(1.7*np.sin(phase)+.75*np.sin(phase*2)+.55*np.sin(phase*3)+.33*np.sin(phase*4)+.19*np.sin(phase*6))
  x*=np.minimum(1,.13+(t+u)% .5*6)*np.exp(-u*1.6)
 put(t,x*g*np.minimum(1,u*310)*np.minimum(1,(d-u)*38),1,p)
def hit(t,key,g,pan=0,rate=1,decay=1.8):
 x=sound(9,key,rate)
 u=seconds(len(x)/fs)
 put(t-.005,x*np.exp(-u[:,None]*decay),g,pan)
def kick(t,g):
 u=seconds(.405)
 phase=2*np.pi*(49*u+2.35*(1-np.exp(-54*u))+.3*(1-np.exp(-485*u)))
 x=np.tanh(2.35*np.sin(phase)*np.exp(-u*9))*.95+np.sin(2*phase)*.24*np.exp(-u*13)
 x+=rng.standard_normal(len(u))*.4*np.exp(-u*190)
 put(t,x*np.minimum(1,(.405-u)*68),g*1.66)
 hit(t,'EthnicLargeSticks_hit_fff_1',.58*g,0,.91,6)
def snap(t,g):
 u=seconds(.37)
 z=rng.standard_normal(len(u));z=np.convolve(z,np.hanning(8)/3,'same')-.72*np.convolve(z,np.hanning(38)/17,'same')
 env=sum((u>=dt)*np.exp(-np.maximum(u-dt,0)*r) for dt,r in [(0,180),(.009,183),(.018,152),(.026,22)])
 put(t,(z*env*.76+np.sin(2*np.pi*(188*u+.88*(1-np.exp(-95*u))))*np.exp(-u*27)) * g,1)
 hit(t,'snare3_fff_1',.65*g,.1,.94,6)
 hit(t+.006,'slapstick1',.33*g,-.2,.72,7)
def tick(t,g,wide=False):
 u=seconds(.19)
 z=rng.standard_normal(len(u));z=np.diff(z,prepend=0)
 put(t,z*np.exp(-u*(22 if wide else 85)),.185*g,rng.choice([-.44,.44]))
 if wide:hit(t,'tambourine_down_3',.28*g,-.23,1.08,7)
def rush(t,d,g,p=0):
 u=seconds(d);a=rng.standard_normal(len(u))
 z=np.convolve(a,np.hanning(29)/5,'same')+.23*np.convolve(a,np.hanning(7)/2,'same')
 put(t-.74*d,z*np.sin(np.pi*(u/d)**2)**3,g,p)
def accent(t,v=1):
 hit(t,'crash_hit_ff_tight',.6*v,-.23,.89,1.45)
 hit(t,'gong_hit_ff',.36*v,.2,.79,.87)
 u=seconds(1.25)
 put(t,np.sin(2*np.pi*(36.71*u+2.5*(1-np.exp(-34*u))))*np.exp(-3.2*u),v*.8)
def room(x,g):
 mono=x.mean(axis=1)
 for i in [0,1]:x[:,i]+=g*b.reverb(.77*x[:,i]+.23*mono)
def save(file,x):
 with wave.open(str(w/(file+'.wav')),'wb') as f:
  f.setparams((2,2,fs,0,'NONE',''))
  f.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def master(x,level=0.15):
 rms=x.reshape(-1,fs//8,2).std((1,2))
 rms=np.convolve(np.pad(rms,(6,6),mode='edge'),np.hanning(13)/6,'valid')
 target=level*(np.median(rms)/np.maximum(.35*np.median(rms),rms))**.45/np.median(rms)
 gain=np.interp(np.arange(len(x)),(np.arange(len(rms))+.5)*fs/8,target)
 return .88*np.tanh(x*gain[:,None]/.88)
def intro():
 # 120 bpm, double-time wood and metal subdivision. Drum fill slips two 16ths for the hologram.
 bass=[38,38,34,36,38,41,34,33,38,34,38,36,34,36]
 hook=[[74,77,81,84,81,77],[74,77,79,81,77,72],[70,74,77,81,77,74],[72,76,79,84,79,76]]
 for j,root in enumerate(bass):
  t=j*2
  if j==7:continue
  for k in range(4):
   tau=t+k*.5
   if tau>=27:continue
   kick(tau,[1.06,.82,.96,.85][k])
   if k%2:snap(tau,.9)
   if k in (0,2):hit(tau,'tenor_fff_1',.48,.2,.82,4.6)
   if k==3 and j%2==1:kick(tau+.25,.61)
   for l in range(4):tick(tau+.125*l,[.56,.36,1,.44][l],l==2)
   hit(tau+.25,'maraca2',.21,.38,1.12,3)
   if j>=2 and k%2==0:hit(tau+.375,'claves_mf_2',.23,-.27,.64,9)
   note(tau+.045,root-12 if root>=36 else root,.32,.71,0)
   note(tau+.28,root,.19,.59,.02)
  for k,off in enumerate([0,.375,.625,1,1.375,1.75]):
   if t+off>=27:break
   n=hook[[0,1,2,3,0,1,2,3,0,2,1,3,2,3][j]][k]
   tim=t+off
   play(3,root+(12 if k%3==2 else 0),tim*2,.4,.57,.17)
   play(5,n-12,tim*2,.33,.41,-.43)
   if k in (0,3) or j>=9:play(13,n-24,tim*2,.59,.42,.18)
   if j in [0,1,4,5,8,9,10,11,12,13]:
    play(7,n,tim*2,.93,.49,-.25)
    note(tim,n-12,.34,.41,.32,True)
   if k in (1,4):hit(tim,'EthnicLargeSticks_hit_f_2',.51,.34,1.16,4)
  if j in (1,3,5,8,11,13):
   for k in range(6):
    tau=t+1.25+.125*k
    hit(tau,'tenor_fff_'+str(1+k%2),.34+.084*k,(-1)**k*.31,.82+.055*k,4)
    if j in (3,5,13):snap(tau,.19+.084*k)
   rush(t+2,.63,.123,-.27)
 for t in (0,2.95,6,8,12,14.25,18,20,23.5,26,28):accent(t,.86)
 for t in (2.65,5,6,7,8,9.5,12,12.75,13.5,14.25,17.92,20,23.5,24.5,25.5,26,28):
  rush(t,.385,.169,.38*np.sin(t))
  hit(t,'EthnicLargeSticks_hit_fff_1',.89,.1,.83,3)
 for t,n in [(12,74),(12.75,77),(13.5,81)]:
  play(7,n,t*2,1.2,.85,-.26);play(13,n-24,t*2,.74,.65,.14)
 # stop-time gap and the first full impact on the cyan frame
 gap=b.audio[round(13.875*fs):round(14.25*fs)]
 gap*=np.clip(1-np.arange(len(gap))/4750,0,1)[:,None]
 for k,t in enumerate([14.25,14.625,15,15.25,15.625]):
  kick(t,1.19 if not k else .86);note(t+.034,38,.246,.86,0)
  if k in (1,3):snap(t,.97)
 for k in range(14):
  t=14.25+k*.125;n=[86,84,81,79,77,74,72][k%7]-(k//7)*12
  note(t,n,.23,.49,.59*np.sin(k*.8),True);tick(t,.8)
 u=seconds(1.66)
 put(14.25,np.sin(2*np.pi*(47*u+74*(1-np.exp(-u*4))))*np.exp(-u*2),.44)
 for k in range(8):
  hit(27+k*.125,'EthnicLargeSticks_hit_f_2',.37+.077*k,.4*(-1)**k,1-.05*k,4)
 kick(28,1.32);hit(28,'bdrum3_fff_1',1,0,.86,.75)
 for a in [38,45,50]:play(13,a,56,2,.56)
 x=b.audio[:fs*30].copy()
 room(x,.49);x=master(x,.186)
 x[-fs:]*=np.linspace(1,0,fs)[:,None]
 save('pulse',x)
if __name__=='__main__':intro()
