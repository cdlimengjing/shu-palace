"""Rain front crossing the city. Original pressure-noise synthesis, no sound
library for the thunder. Fades and pan are measured on the continuous cut."""
import math
from math import pi
R=np.random.default_rng(897236);rng=R.uniform
def far_storm(num,at,duration,peak,pan,km,sequence):
 # Multiple parts of the same discharge reach the listener on different paths.
 # The longer the path, the shorter its high-frequency tail. Retain a common
 # pressure wave below 80 Hz for loudspeaker and mono playback.
 t=timevals(n(duration));u=t/duration
 core=np.zeros_like(t);echo=np.zeros_like(t);early=np.zeros_like(t)
 def shape(offset,rise,fall,width):
  rel=np.maximum(t-offset,0.)
  out=(1.-np.exp(-rel/rise))*(.5*np.exp(-rel/fall)+.5*np.exp(-(rel/width)**2))
  return out
 def layer(rel,rise,tau,g):
  fine=(.32+.68*np.exp(-rel*.44/km))
  core[:]+=shape(rel,rise,tau,tau*1.91)*g
  echo[:]+=shape(rel+.151*km,rise*4.116,tau*1.697,tau*2.017)*g
  early[:]+=shape(rel,rise*.546,tau*.437,tau*.187)*g*fine
 gross=np.zeros(n(duration),'f')
 for st,amp,width in sequence:
  layer(st,.0227*km+rng(.006,.083),width,amp)
  for k in range(int(13.+width*8.)):
   delay=rng(.001,.449)*width**.661
   layer(st+delay,rng(.018,.064)*km,rng(.124,.66)*width,amp*rng(.033,.214))
  # A handful of broadened pressure doublets for the most distinct returns.
  for k in range(139):
   a=st+abs(R.normal(.012,width*.093))
   l=rng(.0027,.0166)*math.sqrt(km)
   v=timevals(n(l*5.4))/l
   N=(1.-1.861*v)*np.exp(-1.76*v)*np.minimum(1.,v*6.26)
   add(gross,a,N*amp*rng(.14,1.163)*math.exp(-3.736*(a-st)))
 def band(a,b):return scale(noise(duration,a,b),0.)
 def modulated(a,w):
  g=R.uniform(.339,1.667,round(duration*w)+1)
  return a*np.interp(u,np.linspace(0.,1.,len(g)),g).astype('f')
 core=modulated(core,6.41)
 early=modulated(early,18.335)
 echo=modulated(echo,2.43)
 a0=band(31.21,71./km**.311)*(.624*core+.286*echo)
 a1=band(62.3,164./km**.347)*(.793*core+.271*echo)
 a2=band(130,441./km**.655)*(.327*core+.441*early)
 a3=band(321,1701./km**.487)*(.19/km**.81*early+.011*core)
 # Frequency falls continuously as the receding end of the channel arrives.
 transient=scale(eq(gross,56,1393./km**.696),-11.62)
 # A steeper pressure front survives only for the two nearer discharges.
 # Its irregular split onset is still audible on small speakers.
 impulse=np.zeros_like(t)
 if num in (2,3):
  delay=.049 if num==2 else .161
  for offset,volume,lf,hf,attack,fall in [(.0,.64,151,1138,.005,.134),(.067,.77,82,596,.009,.079),(.154,1.,64,447,.011,.21),(.217,.743,48,252,.002,.276),(.332,.713,62,367,.006,.155),(.681,.31,57,321,.014,.326)]:
   burst=band(lf,hf)
   impulse+=burst*shape(delay+offset,attack,fall,fall*.791)*volume
  impulse=modulated(impulse,64.61)
  impulse*=np.maximum(.1,2.089/max(1.e-4,rms(impulse[:n(1.)])))
 dry=a0+a1+a2*1.13+a3+transient+impulse*(1.011 if num==2 else .814)
 push=fade(eq(dry,29.,2612.,2),.019,duration*.349)
 stereoOut=np.zeros((len(push),2),'f')
 for i,side in enumerate((-1,1)):
  v=stereoOut[:,i]
  add(v,max(0.,-.000491*side*pan),push*math.sqrt(1.+side*pan))
  # A separate, broad binaural tail. Left/right air energy is decorrelated,
  # while the direct footsteps and contact sounds retain their own location.
  b=band(82.1,266.)*(echo*.266+.061*core)+band(171.,611.)*.084*core
  add(v,rng(.012,.064),b)
  damped=eq(push,43.,332.)
  for j in range(18):
   inv=-1 if j%4==1 else 1
   add(v,rng(.139,.296)+j*.1091,damped*(inv*.1662*math.exp(-j*.131)*rng(.673,1.253)))
 stereoOut=fade(eq(stereoOut,26.,5011.),.023,.264*duration)
 # On entering the timber hall, leave only the slower pressure at the door.
 if at+duration>94.:
  a=94.-at;q=np.clip((t-a+.56)/1.314,0.,1.)[:,None]
  stereoOut=stereoOut*(1-q)+eq(stereoOut,47.,186.)*.459*q
 stereoOut*=level(peak)/max(.00001,float(np.max(np.abs(stereoOut))))
 add(STEMS['rain'],at,stereoOut)
 store_event('distant thunder',at,index=num,end=round(at+duration,3),peak=peak,pan=pan,source='original synthesis',path_km=km,returns=sequence,group='rain')
 print('Thunder',num,at,peak,round(db(rms(stereoOut)),2),flush=True)
# No flash in the field of view. All rumbling originates off camera.
for num,event in enumerate([
 (2.096,7.15,-25.68,-.126,3.91,[(.0,.73,.89),(.361,.52,1.26),(1.56,1.043,1.131),(2.396,.618,.51),(3.27,.612,.951)]),
 (29.574,9.103,-17.1,.286,1.853,[(0,1.13,.63),(.187,1.224,.721),(.816,.714,.834),(1.093,.657,.427),(1.738,.966,1.189),(3.283,.653,1.295),(4.61,.482,1.767),(5.74,.223,1.19)]),
 (60.271,9.411,-19.741,.083,2.276,[(0,.81,.46),(.36,.97,1.417),(1.174,.63,1.034),(2.556,.936,1.419),(3.401,.41,.547),(4.739,.781,1.166),(5.617,.226,1.224)]),
 (88.836,8.031,-24.833,-.33,3.764,[(0,.47,.934),(.66,1.217,1.315),(1.372,.957,.637),(3.396,.892,1.043),(4.686,.513,.311)])],1):far_storm(num,*event)
def marsh_fowl():
 # The first contact of the bill and the return of the water are indexed on
 # the exact same dipping curves that drive the Blender bones and the C++ wake.
 s=INDEX['pool']
 flock=read('flock')['performance']
 for k,bird in enumerate(flock):
  pos=np.array(bird['steps']);dip=pos[:,6];phase=pos[:,5]
  samples=np.flatnonzero(((dip[1:]>.576)&(dip[:-1]<=.576))|((dip[1:]<.477)&(dip[:-1]>=.477)))+1
  count=0
  for j in samples:
   fr,x,y,z,a,q,d,h=pos[j]
   if not s.clock<=fr<s.clock+s.size:continue
   x+=.38*math.cos(a);y+=.38*math.sin(a)
   tm,dist,pan,loss=locate(s,fr,(x,y,z))
   taking=d>dip[j-1]
   sound=np.zeros(n(.383),'f')
   for l in range(7 if taking else 5):
    snap=rate(splash(True),rng(.463,.86) if taking else rng(.876,1.597))
    add(sound,rng(0.,.184),snap*rng(.361,1.))
   rush=fade(noise(.217,451,2168),.026,.127)
   add(sound,0,rush*max(.01,rms(sound))*2.41)
   effect('water','bill dips' if taking else 'bill drips',fade(sound,.002,.098),tm+dist/343.,(-18.76 if taking else -24.11)-loss*.687,pan,'open',send=.543,frame=int(fr),bird=k,shot=s.key)
   count+=1
  wet=np.flatnonzero(np.diff(np.floor((phase-1.51)/math.tau))>0)+1
  for j in wet:
   fr,x,y,z,a,q,d,h=pos[j]
   if not s.clock<=fr<s.clock+s.size or d>.5 or R.random()<.501:continue
   tm,dist,pan,loss=locate(s,fr,(x,y,z))
   wet=fade(noise(.367,196.,2093.),.052,.264)
   for _ in range(7):
    add(wet,rng(.009,.231),rate(splash(True),rng(.41,.8))*rng(.032,.316))
   effect('water','paddling',wet,tm+dist/343.,-30.7-loss*.46,pan,'open',send=.291,frame=int(fr),bird=k,shot=s.key)
  print('bill contacts',k,count)
 # A short answering sequence from the far bank. Soft, irregularly pitched,
 # with a noisy reed-like attack. It is not a repeated stock loop.
 def call(f0,length,breath):
  t=timevals(n(length));u=t/length
  f0=f0*(.812+.367*np.sin((u*.737+.121)*pi)-.246*u+.037*np.sin(39.28*u))
  f0+=scale(noise(length,4.,89.),19.)
  phase=math.tau*np.cumsum(f0/F,dtype=np.float64)
  a=np.zeros_like(t)
  for h in range(1,21):
   f=f0*h
   g=.602*np.exp(-((f-852.)/422.)**2)+.841*np.exp(-((f-1581.)/521.)**2)+.583*np.exp(-((f-2668.)/656.)**2)
   a+=np.sin(phase*h+rng(0,6.2))*g/(h**.411)
  a=scale(a,-3.6)+scale(noise(length,723,3061),breath)
  a*=np.minimum(1,u*11.3)*np.exp(-u*1.753)*np.maximum(.01,1.-u)**.286
  return fade(eq(a,267.,3294.),.011,.063)
 for a,level0,d,p,root in [(127.749,-31.93,.256,-.477,281.),(128.111,-34.61,.201,-.438,249.),(130.691,-33.14,.218,.326,326.),(131.032,-35.96,.174,.349,317.)]:
  effect('air','waterfowl beyond pavilion',call(root,d,-7.8),a,level0+1.94,p,'open',send=1.281,shot='pool',source='original synthesis')
marsh_fowl()
# Let close foot and garment details emerge indoors. Retain the timber floor
# return. The far eaves are still audible through the open portion of the window.
softened('rain',81.098,84.892,3482.,.59)
softened('rain',94.06,106.61,1317.,.729)
rides('rain',[(80.57,0.),(81.717,-1.791),(84.41,-1.485),(85.417,0.)])
rides('air',[(94.151,0.),(96.124,-1.22),(104.82,-1.114),(108.64,0.)])
exec(compile((ROOT/'src/river_sound.py').read_text(encoding='utf8'),str(ROOT/'src/river_sound.py'),'exec'),globals())
if (ROOT/'records/herd_contacts.json').is_file() and (ROOT/'src/herd_foley.py').is_file():
 exec(compile((ROOT/'src/herd_foley.py').read_text(encoding='utf8'),str(ROOT/'src/herd_foley.py'),'exec'),globals())
