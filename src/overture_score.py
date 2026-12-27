"""Original score: 落墨 / 锦城. Instrument recordings VSCO 2 CE (CC0).
4/4 opening at 120, feature at 72. No music pulled from another film."""
import overture_orchestra as o
from overture_orchestra import put,sound,play,drum,crash,swell,fs,rng
import numpy as np,math,wave
from pathlib import Path
w=Path('work/overture')
# pentatonic inflections and optional pressed note on the plucked string
def pluck(t,n,v,pan,bend=0,d=1.75):
 snd=sound(7,n,1)[:int(fs*d)]
 u=np.arange(len(snd))/fs
 if bend:
  j=np.cumsum(2**(bend/12*np.exp(-((u-.22)/.14)**2)))
  snd=np.stack([np.interp(j,np.arange(len(u)),s,right=0) for s in snd.T],1)
 snd=snd*(np.exp(-u*.83)*np.minimum(1,(u[-1]-u)*8))[:,None]
 put(t*o.beat-.007+rng.uniform(-.005,.005),snd,v,pan)
def tone(t,i,n,d,v,p,arch=.23):
 # Individual breathing and a slight overlap on legato notes.
 atk={6:.185,4:.17,0:.16,8:.076,1:.19}.get(i,.07)
 dur=d*o.beat+.24
 x=sound(i,n,[1.,1.001,.999][int(t*4+i)%3])[:round(dur*fs)]
 a=np.arange(len(x),dtype='f')/fs
 env=np.minimum(1,a/atk)*np.minimum(1,(a[-1]-a)/(.254 if d>=1 else .126))
 env*=1-arch*.6+arch*np.sin(a/len(a)*fs*math.pi)
 put(t*o.beat-atk*.57+rng.uniform(-.012,.012),x*env[:,None],v*rng.uniform(.92,1.04),p)
def chime(t,n,g):
 u=np.arange(fs*3)/fs
 x=sum(a*np.sin(2*np.pi*440*2**((n-69)/12)*h*u)*np.exp(-u*b) for h,a,b in [(1,.7,1.7),(2.002,.32,2.1),(2.82,.12,3.8),(4.19,.07,6.1)])
 put(t*o.beat,x*np.minimum(u*270,1)*np.minimum((3-u)*6,1),g,.36)
def sweep(t,d,v,p):
 n=round(fs*d);u=np.arange(n)/n
 z=rng.normal(size=n)
 y=np.convolve(z,np.hanning(129)/6,'same')+.25*np.convolve(z,np.hanning(19)/3,'same')
 put(t-.74*d,y*np.sin(np.pi*u**2)**3,v,p)
def write(name,a):
 with wave.open(str(w/(name+'.wav')),'wb') as f:
  f.setparams((2,2,fs,0,'NONE',''))
  f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def db(a):return np.round(20*np.log10(1.e-9+a),2)
q={'D':(38,45,50,57,62,64,69),'G':(31,38,43,50,59,62,67),'B':(35,42,47,54,59,62,66),'A':(33,40,45,52,57,62,64),'E':(40,47,52,55,59,64,67),'F':(30,37,42,49,57,61,66),'C':(36,43,48,55,60,64,67)}
o.beat=.5
motif=[
 [74,69,71,74,76,0,81,76],[78,76,74,71,69,0,66,69],
 [71,74,76,81,79,76,74,71],[69,71,74,76,69,0,0,0],
 [62,69,74,76,78,0,76,74],[71,74,78,81,83,81,78,74],
 [76,0,0,79,0,0,83,0],[81,0,74,0,69,0,76,0],
 [71,74,78,81,83,86,88,90],[86,81,78,76,74,69,66,64],
 [62,66,69,71,74,76,78,81],[83,81,78,74,71,69,66,62],
 [67,71,74,76,79,83,81,79],[76,74,71,69,64,69,71,76],[74,0,0,0,0,0,0,0]]
for i,seq in enumerate(motif):
 a=q['DBGADBEABDBG GAD'.replace(' ','')[i]];t=i*4
 for j,m in enumerate(seq):
  if not m:continue
  tick=t+j*.5
  g=[.86,.46,.54,.75,.66,.48,.68,.44][j]
  pluck(tick,m,g,-.26 if j%2 else .2,.38 if j==3 and i%2==0 else 0)
  if i not in (6,7,14):
   play(3,a[[0,1,2,1,0,1,2,1][j]],tick,.46,g*.52,.06)
   play(5,m-12,tick,.45,g*.38,-.44)
  if (i%2 and j in [2,6]) or i in [8,11,13]:pluck(tick+.25,m-12,.22,.52)
 if i in (0,2,4,6,9,10,12,14):chime(t,seq[0],.46)
 if i in (3,5,8,11,13):swell(t+4,.64,1.8)
 if i in (6,7,8,10,11,12,13,14):
  tone(t,6,a[4]+12,3.65,.17,-.38)
  tone(t,4,a[2],3.7,.32,.28)
 if i not in (6,7,14):
  for dt,v,kind in [(0,.72,0),(1,.42,1),(1.5,.44,0),(2,.48,2),(2.75,.31,1),(3,.51,0),(3.5,.41,1)]:
   if i==13 and dt>=2:continue
   drum(t+dt,v,kind)
 if i in (0,4,9,12,14):crash(t,.62)
 if i==13:
  for j in range(8):drum(t+2+j*.25,.22+.07*j,1 if j%2 else 2)
for t in (12,13.5,15,16.5,18,28):
 drum(t,.87,0);chime(t,74 if t!=15 else 81,.54)
for s in (2.9,6.4,8,12,12.75,13.5,14.25,16.95,18,20,23.5,27.8):
 sweep(s,.31 if s in (12.75,13.5) else .68,.097 if s!=14.25 else .24,.33*math.sin(s*3))
# descending glass harmonics over the turning digital sculpture
for j in range(15):
 chime(28.5+j*.25,[93,90,88,86,83,81,78,76,74,71,69,66,64,62,57][j],.195)
for j in range(7):
 pluck(55.2+j*.11,[57,62,64,69,74,76,81][j],.48,-.5+j*.15)
# Main movement. 45 bars, rubato through timing offsets of the soloists.
o.beat=60/72
def beat(bar):return 36+4*bar
# 0-30 street and market; 30-60 moat and approach; 60-80 ceremonial halls;
# 80-115 colonnade, scrolls and library; 115-140 garden; 140-150 city.
prog='DGBADGEAA'+'DGBEDGGAA'+'DBGGAD'+'BGADEBGADA'+'GDBEGADA'+'GDD'
assert len(prog)==45,len(prog)
for bar,key in enumerate(prog):
 t=beat(bar);a=q[key]
 v=np.interp(bar,[0,3,7,9,12,16,19,23,24,28,30,33,35,38,41,43,44],[.67,.53,.58,1,.75,.93,1.04,1.12,.52,.45,.37,.45,.74,.58,.72,1.02,.52])
 quiet=24<=bar<=33
 # Root and fifth change bow at different times to keep the breathing continuous.
 tone(t,4,a[0],4.03,v*.46,.26)
 tone(t+.047,4,a[1],3.82,v*.25,.09)
 tone(t-.025,6,a[4],3.98,v*.245,-.49)
 tone(t+.10,6,a[5]+12,3.77,v*.125,.36)
 if bar==44:continue
 if bar in (0,9,15,18,19,22,23,34,42,43):
  tone(t,1,a[0]+12,2.65,.22*v,-.16)
  drum(t,.69*v);play(9,'gong_hit_ff',t,5,.16*v,.11,.73)
 if bar in (0,9,18,23,34,43):crash(t,.51*v)
 if bar in (8,17,22,33,41,42):swell(t+4,.57,2.98)
 if 9<=bar<=23 or bar>=39:
  for j,dt in enumerate([0,1.5,2,3.25]):
   gain=v*[.56,.33,.41,.26][j]
   play(3,a[[0,1,2,1][j]],t+dt,.63,gain,.25)
   if bar in (11,14,18,19,21,22,41,42):drum(t+dt,gain*.81,0 if j==0 else 1)
 # Sweep each harmony from the low open strings into a pentatonic upper voice.
 notes=[a[k]+12 for k in (0,1,2,4,5,6)]
 for j,dt in enumerate([0,.52,1,1.52,2.55,3.02]):
  if quiet and j in (1,3,4) and bar%2==0:continue
  if bar in (8,23,28,33,41,43) and dt>1.55:break
  pluck(t+dt,notes[[0,1,2,3,5,4][j]],(.53 if quiet else .39)*[1,.51,.73,.75,.6,.51][j],-.42,.27 if j==4 else 0,2.6)
 if bar in (1,4,8,24,26,29,32,36,39,43):
  chime(t+.027,notes[4],.29)
 if bar in (8,17,22,28,33,41):
  for j,k in enumerate([57,59,62,64,66,69,71,74,76]):pluck(t+3.095+j*.092,k,.215,-.42+.06*j)
def phrase(bar,notes,voices):
 t=beat(bar)
 for n,d in notes:
  if n:
   for i,offset,g,p in voices:
    if i==7:pluck(t,n+offset,g,p,.45 if d>1 else .04,2.44)
    else:tone(t,i,n+offset,d*.985,g,p)
  t+=d
def melody(bar,lines,v):
 for j,seq in enumerate(lines):
  assert sum(d for k,d in seq)==4
  phrase(bar+j,seq,v)
fl=[(8,0,.42,.18),(7,-12,.34,-.32)]
horn=[(0,-12,.48,.18),(6,0,.285,-.39)]
big=horn+[(4,-12,.235,.33),(6,12,.14,-.24)]
quiet=[(7,0,.71,-.25),(8,0,.21,.23)]
A=[[(69,1.5),(71,.5),(74,2)],[(76,2.5),(74,.5),(71,1)],[(69,2),(66,1.5),(64,.5)],[(62,3),(0,1)]]
B=[[(74,2),(76,1),(78,1)],[(81,3),(78,.5),(76,.5)],[(74,2.5),(71,.5),(69,1)],[(71,3),(74,1)]]
melody(0,[[(0,1),(69,2),(71,1)],[(74,2.5),(71,.5),(69,1)],[(66,2),(69,1),(71,1)],[(69,2.5),(0,1.5)]],fl)
melody(4,A,[(8,0,.32,.19),(7,0,.47,-.34)])
melody(8,[[(0,2),(64,1),(69,1)]],horn)
melody(9,A,big)
melody(13,[[(66,1),(69,1),(74,2)],[(71,2.5),(69,.5),(67,1)],[(62,1.5),(67,.5),(71,2)],[(69,3),(64,1)],[(69,3),(0,1)]],horn)
melody(18,B,big)
melody(22,[[(76,1.5),(74,.5),(71,1),(69,1)],[(74,3.5),(0,.5)]],big)
melody(24,[[(0,.5),(71,1.5),(69,1),(66,1)],[(67,2.5),(64,.5),(62,1)],[(64,2),(69,1.5),(71,.5)],[(69,3),(0,1)]],quiet)
melody(28,[[(76,2),(79,.5),(76,.5),(74,1)],[(71,3),(69,1)],[(67,1.5),(69,.5),(71,2)],[(69,2),(64,1),(69,1)],[(66,2),(62,2)],[(64,3),(0,1)]],[(7,0,.56,-.27),(8,0,.28,.18)])
melody(34,[[(67,2),(69,1),(71,1)],[(74,2.5),(76,.5),(78,1)],[(76,2),(74,1),(71,1)],[(67,3),(0,1)]],fl)
melody(38,[[(71,2),(69,1),(67,1)],[(66,2),(69,1),(74,1)],[(76,2),(74,1),(71,1)],[(69,2),(0,.5),(64,.5),(69,1)]],horn)
melody(42,[[(71,1),(74,1),(76,2)],[(74,4)],[(62,3),(0,1)]],big)
for i in [9,18,34,43]:
 for j,m in enumerate([50,57,62,69,74,81]):pluck(beat(i)+j*.049,m,.38,.28)
a=o.audio[:fs*180].copy();mono=a.mean(1)
for i in range(2):a[:,i]+=o.reverb(.56*mono+.44*a[:,i])*1.39
a[:1800]*=np.linspace(0,1,1800)[:,None];a[-fs*4:]*=np.linspace(1,0,fs*4)[:,None]**1.3
print('raw rms',db(a.reshape(36,-1).std(1)),flush=True)
np.save(w/'raw_score.npy',a)
