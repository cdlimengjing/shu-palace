"""The two courts and a quiet ending. Independently seeded Foley so retaking a shot does not
shuffle the market. 24 frames/sec, exactly 2000 audio samples per picture frame."""
R=np.random.default_rng(712864);rng=R.uniform
def rides(track,knots):
 a=STEMS[track]
 first=max(0,n(knots[0][0]));last=min(len(a),n(knots[-1][0]))
 val=np.interp(np.arange(first,last)/F,*zip(*knots))
 a[first:last]*=np.exp(val*np.log(10.)/20.).astype('f')[:,None]
def softened(track,a,b,freq,depth):
 y=STEMS[track][n(a):n(b)]
 smooth=eq(y,53,freq,2)
 amount=fade(np.ones(len(y),'f'),.87,1.14)[:,None]*depth
 y[:]=y*(1-amount)+smooth*amount
softened('rain',99.61,108.13,1167.,.81)
softened('air',100.06,107.61,2160.,.37)
softened('rain',134.62,145.33,2991.,.771)
rides('rain',[(128.83,0.),(132.93,-1.41),(137.38,-4.61),(141.73,-6.14),(149.99,-3.6)])
rides('water',[(132.,0.),(134.2,-2.58),(135.64,-4.56),(136.25,-3.03),(137.14,0.)])
def service_steps():
 people=cast+read('court_cast')+read('entry_cast')
 contacts=read('court_steps')+read('entry_steps')
 # Include the earlier crossing in the gate, placed 38.6m beyond the original walk.
 for name,t,side,x,y,z,j in steps:
  if j==43:contacts.append(['门中随员',t,side,x+2.02,y+38.6,z+.0073,43])
 tally={};last={}
 for key in ('gate','main5','courtyard','main6'):
  s=INDEX[key];mode=pick_mode(key);tally[key]=0
  for label,t,left,x,y,z,who in contacts:
   if not s.clock<=t<s.clock+s.size:continue
   if key=='gate' and who<101 and who!=43:continue
   tm,d,pan,loss=locate(s,t,(x,y,z))
   if d>26.41 or loss>27.46:continue
   size=people[who-1]['scale']
   vel=rng(.893,1.103)/size
   idx=int(R.integers(23))
   if last.get(who)==idx:idx=(idx+1)%23
   last[who]=idx
   a,on=impact_step(key not in ['gate'],idx,vel,mode)
   pk=-14.26-loss*.927+rng(-1.56,.27)+db(size)+(.97 if left==-1 else -.611)
   if key=='gate':pk-=1.7
   if key=='main5' and d<12:pk+=1.94
   if key=='courtyard':pk-=2.93
   effect('steps','sole',a,tm+d/343,pk,pan,mode,on,.83,name=label,frame=t,shot=key,metres=round(d,2),contact=round(tm,6),foot=left,source=idx,actor=who)
   tally[key]+=1
   if d<9.9 and R.random()<.367:
    effect('foley','hem',garment(rng(.191,.459)),tm-.117,pk-12,pan,mode,send=.4,shot=key)
 print('Additional steps',tally)
def broom():
 # The three strokes occur in the pressing half of each cycle, with a quieter scattered trail.
 s=INDEX['courtyard'];start=(s.start-1)/FPS
 for i,(a,b) in enumerate(((632,651),(671,691),(710,733))):
  tm=start+(a-s.clock)/FPS
  dur=(b-a)/FPS
  t=timevals(n(dur));u=t/dur
  envelope=np.power(np.maximum(.0,np.sin(np.pi*u)),1.27)
  wind=noise(dur,477,4117)
  sand=noise(dur,1581,7719)
  cloth=clip('cotton',[6.613,10.647,15.773][i],dur,[1.038,.896,1.137][i],True)
  coarse=np.interp(u,np.linspace(0,1,63),R.uniform(.463,1.36,63)).astype('f')
  wave=(scale(wind,-7.5)+scale(sand,-15.8)+scale(cloth,-11.1))*envelope*coarse
  for j in range(21+i*4):
   pos=rng(.056,.898)*dur;tap=friction(rng(.007,.077),rng(812,2148),rng(5264,8841))
   tap=scale(tap,rng(-28,-11))
   add(wave,pos,tap)
  pan=.163-.079*i
  effect('foley','sweep',wave,tm+.014,[-22.35,-20.68,-21.11][i],pan,'court',0,.715,first=a,last=b,shot=s.key)
  tail=friction(.244+.032*i,1078,5377)
  effect('foley','fallen leaves',tail,tm+dur-.093,-30.633,.018-.082*i,'court',send=.313,shot=s.key)
  fric=garment(.346)
  effect('foley','wrist',fric,tm+dur+.075,-34.36,.114,'court',send=.49,shot=s.key)
def service():
 d=read('tea');s=INDEX['terrace'];tm=(s.start-1+d['contact']-s.clock)/FPS
 # Dry hardwood contact under the four short feet comes first. Two delicate porcelain transients follow.
 effect('foley','tray on table',strike(.34,183,.044),tm,-19.367,.039,'screen',send=.925,frame=d['contact'],shot='terrace')
 for delay,sp,lev in ((.008,1.237,-22.345),(.069,1.413,-31.473)):
  tone=clip('porcelain',1.924,.437,sp,True)
  onset=.03133/sp
  tone=fade(eq(tone,431,8171),.007,.27)
  tone*=1-.74*np.clip((timevals(len(tone))-onset-.035)/.064,0.,1.)
  effect('foley','cup settles',tone,tm+delay,lev,.056 if delay<.01 else -.027,'screen',onset,.813,shot='terrace')
 for stamp,dur,pan in [(139.37,.437,.068),(140.78,.426,-.062),(141.23,.326,.092)]:
  effect('foley','sleeve',garment(dur),stamp,-33.84,pan,'screen',send=.514,shot='terrace')
 # A sparse end cadence below the returning birds. No repeated wave and no unseen pour.
 for tm,pan,level0 in [(136.857,-.49,-34.8),(137.647,.584,-32.71),(138.652,-.586,-36.22),(139.866,.72,-35.003),(141.142,-.48,-33.435),(141.618,-.365,-36.149)]:
  effect('water','last drops',rate(splash(True),rng(.81,1.16)),tm,level0,pan,'open',send=.88,shot='terrace')
service_steps();broom();service()
