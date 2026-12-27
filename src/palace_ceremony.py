"""重阙. Processional movement, 50 x 4 beats at 80, 150 seconds."""
from palace_pulse import *
b.beat=.75
# pedal foundations, deep orchestral colour, wide intervals
C={'d':[38,45,50,53,57,62,65],'b':[34,41,46,50,53,58,62],'c':[36,43,48,52,55,60,64],
 'g':[31,38,43,46,50,55,58],'a':[33,40,45,52,55,57,64],'f':[29,36,41,45,48,53,57],
 's':[33,40,45,50,57,62,64],'D':[38,45,50,54,57,62,66]}
prog=('ddbc'+'dgbs'+'sd'+'dbgc'+'dfbs'+'dcbg'+'dbsd'+'dg'+'bgds'+'dbgs'+'dbgc'+'fbgc'+'bs'+'dbdD')
assert len(prog)==50
def line(t,i,n,d,g,p,attack=.12,detune=0):
 speed=2**(detune/1200)
 z=sound(i,n,speed)[:int(fs*(d*.75+.255))]
 x=seconds(len(z)/fs)
 env=np.minimum(1,x/attack)*np.minimum(1,(x[-1]-x)/min(.235,.38*d))
 # Bow / breath dynamics on sustained instruments
 env*=.84+.22*np.sin(np.pi*x/x[-1])+.11*x/x[-1]
 put(t*.75-attack*.58+rng.uniform(-.015,.015),z*env[:,None],g*rng.uniform(.945,1.055),p)
def gong(t,g):
 hit(t*.75,'gong_hit_ff',.55*g,.26,.79,.27)
 hit(t*.75,'crash_hit_ff_loose',.49*g,-.29,.87,.43)
def boom(t,g,hard=True):
 tm=t*.75
 hit(tm,'bdrum3_fff_1',.99*g,0,.81,.81)
 hit(tm,'EthnicLargeSticks_hit_fff_1',.9*g,-.08,.72,1.64)
 hit(tm+.019,'tenor_fff_2',.66*g,.32,.72,2)
 hit(tm-.018,'Timpani1_Hit_v3_rr1_Sum',.62*g,-.29,.824,1.02)
 if hard:hit(tm,'bdrum_fff_1',.8*g,.09,.92,.72)
 u=seconds(1.38)
 put(tm,np.sin(2*np.pi*(44*u+2.01*(1-np.exp(-u*28))))*np.exp(-u*3.67),g*1.7)
def tom(t,g,j):
 hit(t*.75,'EthnicLargeSticks_hit_f_2' if j%2 else 'EthnicLargeMallet_hit_ff_1',g,-.34 if j%2 else .34,[.85,1.02,.75,.91][j%4],1.61)
 hit(t*.75-.012,'tenor_fff_'+str(1+j%2),g*.67,.23*(-1)**j,.91,2.1)
def roll(t,g):
 b.swell(t,1.75*g,3.54)
 for j in range(10):
  tom(t-1.25+j*.125,(.1+.059*j)*g,j)
 for j in range(5):hit((t-1.25+j*.25)*.75,'Timpani2_Hit_v4_rr1_Sum',g*(.13+.08*j),-.24,.77,2.3)
def block(t,n,d,g,kind):
 # principal horn pair plus lower trombone; high strings carry over the hall.
 if kind=='solo':
  line(t,4,n-12,d,.72*g,.27,.12)
  line(t,0,n-12,d,.49*g,-.19,.114)
  return
 if kind=='garden':
  line(t,8,n,d,.47*g,.23,.09)
  line(t,6,n,d,.38*g,-.3,.19)
  play(7,n-12,t,1.82,.38*g,-.39)
  return
 line(t,0,n-12,d,.70*g,.27,.092,-3)
 line(t+.032,0,n-12,d,.48*g,-.38,.127,5)
 line(t,1,n-24,d,.54*g,-.26,.084)
 line(t,4,n-12,d,.41*g,.38,.16)
 line(t,6,n,d,.49*g,-.56,.17)
 if kind=='grand':
  line(t,2,n,d,.32*g,.18,.09)
  line(t,6,n+12,d,.2*g,.38,.21,4)
  line(t,12,n,d,.17*g,-.38,.115)
 if d>=1.45:play(13,n-12,t,.65,g*.32,.2)
def lead(bar,kind,g,mel):
 t=bar*4
 for n,d in mel:
  if n:block(t,n,d,g,kind)
  t+=d
 assert t%4==0,(bar,t)
# Rising D-A-D call. Answers alternate fourths and fifths and settle on the tonic.
A=[(62,1.5),(69,.5),(74,3),(72,1),(69,2),(65,1.5),(67,.5),(69,2),(67,3),(62,1)]
B=[(69,1.5),(72,.5),(74,2),(77,3),(74,1),(72,1),(69,1),(65,1.5),(62,.5),(69,3),(0,1)]
F=[(74,3),(69,1),(72,1.5),(74,.5),(77,2),(79,2),(77,1),(74,1),(72,3),(67,1)]
lead(0,'brass',.96,[(50+12,2.5),(57+12,1.5),(74,3),(72,1),(69,3),(65,1),(67,3),(0,1)])
lead(4,'solo',.97,[(69,2),(65,1),(62,1),(67,2.5),(65,.5),(62,1),(65,1.5),(67,.5),(69,2),(69,3),(0,1)])
lead(8,'brass',.88,[(57,1.5),(62,.5),(64,1),(69,1)])
lead(9,'grand',1.18,A)
lead(13,'brass',.96,[(67,3),(65,1),(69,2.5),(72,.5),(74,1),(77,2),(74,1),(72,1),(69,2),(65,1),(62,1)])
lead(17,'brass',.97,[(69,3),(0,1)])
lead(18,'grand',1.06,[(74,3),(69,1),(72,2),(67,2),(65,1.5),(67,.5),(69,2),(67,2),(62,2)])
lead(22,'grand',1.18,[(69,1.5),(72,.5),(74,2),(77,2.5),(74,.5),(72,1),(69,1),(74,1),(76,1.5),(72,.5),(74,4)])
lead(26,'solo',.91,[(69,2),(65,1),(62,1),(67,3),(62,1)])
lead(28,'brass',.85,[(65,2),(69,2),(67,1.5),(65,.5),(62,2),(69,1.5),(72,.5),(74,2),(69,3),(0,1)])
lead(32,'solo',.8,[(74,3),(69,1),(65,1.5),(67,.5),(69,2),(67,2),(65,1),(62,1),(69,3),(0,1)])
lead(36,'brass',.9,A)
lead(40,'garden',.94,[(69,2.5),(72,.5),(74,1),(77,3),(74,1),(67,1.5),(69,.5),(74,2),(72,3),(67,1)])
lead(44,'brass',.99,[(65,1),(67,1),(69,1.5),(72,.5),(69,3),(0,1)])
lead(46,'grand',1.16,[(62,1.5),(69,.5),(74,2),(77,2),(74,1),(69,1),(74,5),(0,3)])
for bar,k in enumerate(prog):
 t=bar*4;q=C[k]
 v=np.interp(bar,[0,3,4,7,9,13,16,18,21,23,25,26,28,31,34,36,39,41,43,46,48,49],[1,.85,.66,.68,1.17,.92,.96,1.1,.98,1.03,1.19,.69,.82,.7,.53,.85,.91,.59,.65,1,1.18,.55])
 if bar==49:break
 strong=bar in (0,1,3,8,9,10,12,14,16,18,20,22,23,24,25,28,30,36,38,44,46,47,48)
 quiet=bar in [4,5,6,7,26,27,32,33,34,35,40,41,42,43]
 d=5.8 if bar==48 else 4.1
 line(t,11,q[0],d,.52*v,.17,.13)
 line(t,4,q[1],d,.46*v,.27,.17)
 line(t,6,q[4],d,.31*v,-.45,.23)
 line(t+.065,6,q[5]+12,d-.07,.295*v,.34,.28,4)
 line(t+.026,12,q[3]+12,d-.08,.21*v,-.15,.22)
 if not quiet:
  line(t,10,q[0],d if strong else 2.25,.56*v,.08,.105)
  line(t,1,q[1],2.65,.35*v,-.24,.15)
  line(t,0,q[4],d,.29*v,.31,.18)
  b.bottom(t,q[0]-12 if q[0]>35 else q[0],v*.53,d)
 if bar in (0,9,14,18,22,25,30,36,46,48):gong(t,v*1.18)
 if bar in (0,3,5,9,12,15,18,22,25,28,32,36,40,44,46,48):
  for j,nn in enumerate([q[0],q[1],q[2],q[4],q[5],q[4]+12]):
   play(7,nn+12,t+j*.067,2.35,v*.285,-.39)
 if strong:boom(t,1.23*v)
 if bar==48:break
 if not quiet:
  for j,k0 in enumerate([0,1,2,0,1,2,1,0]):
   g=[.91,.36,.53,.81,.59,.45,.73,.43][j]*v
   if bar in (8,17,24,45) and j>4:break
   play(3,q[k0],t+.5*j,.52,.88*g,.19)
   play(5,q[k0+3]+12,t+.5*j,.42,.465*g,-.47)
   if j in (0,3,6):
    play(13,q[2],t+.5*j,.59,.48*g,.13)
    if strong:tom(t+j*.5,g*.94,j)
   if 17<bar<25 or 8<bar<13 or bar in (46,47):
    play(5,q[(j%2)+3]+12,t+.5*j+.25,.26,.315*g,.33)
  if bar in (0,2,9,10,12,14,18,19,21,22,23,25,30,36,38,44,46,47):
   boom(t+2,.66*v,False)
   tom(t+2.75,.39*v,0);tom(t+3,.62*v,1)
  if bar in (0,2,8,12,16,20,22,25,29,37,44,46):
   for j in range(4):tom(t+3+j*.25,v*(.32+.12*j),j)
 else:
  if bar%2==0:boom(t,.53*v,False)
  for j,ind in enumerate([1,2,3,4,5,4]):
   play(7,q[ind]+12,t+[0,.51,1.5,2,2.5,3.5][j],2,.44*v,-.31)
   if j in (0,2,5):play(3,q[ind],t+[0,.51,1.5,2,2.5,3.5][j],.68,.37*v,.14)
 if bar in (8,13,17,21,24,29,35,45,47):roll(t+4,1.03*v)
 if bar in (1,9,18,22,37,46):
  for j,n in enumerate([57,62,65,69,72,74,77,81]):play(7,n,t+2.98+j*.105,1.66,.25*v,-.4+.11*j)
# Anchor big reveals to their actual picture cuts, including the first reverse aerial.
for tc in [28.5,33,54,59,64,75,89,101,115,142]:
 t=tc/.75
 if tc%3 and tc%3<2.8:
  tom(t,.89,2);hit(tc,'Timpani4_Hit_v4_rr1_Sum',.42,.25,.84,.9)
 if tc in [28.5,64,75,142]:rush(tc,1.7,.095)
x=b.audio[:150*fs].copy();room(x,1.34)
x=master(x,.148)
x[-fs*4:]*=np.linspace(1,0,fs*4)[:,None]**1.25
x[:2400]*=np.linspace(0,1,2400)[:,None]
save('ceremony',x)
print('RMS',np.round(20*np.log10(x.reshape(30,-1).std(1)),1))
