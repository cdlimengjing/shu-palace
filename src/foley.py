"""Run from sound.py. Synchronisation is derived from camera, contact and droplet data."""
mainpoints=read('cameras')
extrapoints=read('extra_cameras')
steps=read('steps')
cast=read('cast')
overflow=read('overflow')
points={}
for s in CUT:
 q=extrapoints.get(s.key) or [t for t in mainpoints if s.clock<=t[0]<s.clock+s.size]
 if s.key=='main3' and opts.lock_arch:
  from river_clock import camera
  q=[[k,*camera(0.)] for k in range(241,361)]
 points[s.key]=np.asarray(q,dtype='f')
 assert points[s.key].ndim==2 and len(q)>5
def locate(s,t,pos):
 tr=points[s.key]
 px,py,pz,dx,dy,dz,lens=[np.interp(t,tr[:,0],tr[:,k]) for k in (1,2,3,4,5,6,7)]
 x,y,z=pos[0]-px,pos[1]-py,pos[2]-pz
 d=max(.63,math.sqrt(x*x+y*y+z*z))
 c=max(.15,math.hypot(dx,dy))
 p=(x*dy-y*dx)/(d*c)
 facing=(x*dx+y*dy+z*dz)/d
 pan=math.tanh((.936+min(lens/60,1))*p)*.884
 att=20*math.log10(1+.454*d)+3.6*(1-facing)
 return (s.start-1+t-s.clock)/FPS,d,pan,att
def pick_mode(key):
 if key in ('library','main8','throne','painting','main9'):return 'hall'
 if key in ('gate','main5','column','bracket'):return 'arch'
 if key in ('main6','main4','courtyard','lion'):return 'court'
 if key in ('stove','market','fruit','craft','terrace'):return 'screen'
 return 'open'
# An asymmetrical, broad noise sweep supplies light textile friction at each movement.
def friction(dur,low,high):
 a=noise(dur,low,high)
 t=timevals(len(a))
 jitter=np.interp(t,np.linspace(0,dur,max(3,round(dur*45))),R.uniform(.42,1.2,max(3,round(dur*45)))).astype('f')
 return fade(a*jitter,min(.066,dur*.33),min(.11,dur*.59))
def strike(dur,base=178,soft=.032):
 t=timevals(n(dur))
 a=np.zeros(len(t),'f')
 for j,(ratio,weight) in enumerate([(1,1),(1.546,.512),(2.1,.32),(3.47,.33),(6.93,.121)]):
  a+=weight*np.exp(-t/(soft*(1-.1*j)))*np.sin(t*math.tau*base*ratio+rng(-.41,.41))
 a*=np.minimum(1,t/.0028)
 return a
def garment(dur):
 # Real, loose woven cotton, with variable phase to avoid a rhythmic zipper sound.
 contacts=[6.9456,7.4787,8.2843,10.8712,11.4342,11.9419,14.5628,16.3106]
 at=contacts[int(R.integers(len(contacts)))]
 sp=rng(.837,1.082)
 a=clip('cotton',at-min(dur*.277,.168)*sp,dur,sp,True)
 return fade(eq(a,rng(173,282),rng(4230,7098)),min(.087,dur*.21),min(.19,dur*.35))
def impact_step(wet,which,speed,kind):
 pts=[.496,1.112,1.793,2.235,2.931,3.731,6.937,7.517,8.814,9.410,10.051,10.668,11.301,11.942,12.573,13.882,15.728,16.967,18.102,18.774,20.647,21.891,23.131]
 t=pts[which%len(pts)]
 before=.045
 hard=clip('stepstone',[.414,.9349,1.4282,1.9548,2.4506,2.9771,3.4794][which%7]-before,.248/speed,speed,True)
 a=clip('foot',t-before,.248/speed,speed,True) if wet else hard.copy()
 if wet:a+=hard*(.256*max(.0002,rms(a))/max(.00002,rms(hard)))
 # Water and mud impulses are attenuated once the feet pass under the eaves.
 a=eq(a,113 if wet else 85,rng(3640,7370) if wet else rng(1260,2360),2)
 a=fade(a,.009,.083)
 k=n(before/speed)
 dry=not wet
 first=strike(.171,rng(126,193) if kind!='hall' else rng(105,154),rng(.019,.034) if dry else .019)
 a/=max(.000001,float(np.max(np.abs(a))))
 add(a,k/F,first*(.16 if wet else .212))
 brush=friction(.079,437,3499)
 add(a,k/F+.043,brush/max(.0001,float(np.max(abs(brush))))*(.065 if wet else .038))
 return a, k/F
def footwear():
 stock={};last={} 
 counts={}
 for s in CUT:
  counts[s.key]=0
  if s.key in ('main2','main12','rear','east','park','street','main7','stove','bracket','main9','painting','throne'):continue
  mode=pick_mode(s.key)
  for name,t,side,x,y,z,who in (read('west_steps') if s.key=='library' and (ROOT/'records/west_steps.json').is_file() else steps):
   if not s.clock<=t<s.clock+s.size:continue
   if s.key=='library':
    if who!=58:continue
    if not (ROOT/'records/west_steps.json').is_file():
     x,y=-24.22-(16.014+y),-7.502+13.602+x
     t=747+(t-766)*1.402
    name='送册入室'
   if s.key=='gate' and y< -193.5 and abs(x)<5:continue
   clock,d,p,loss=locate(s,t,(x,y,z))
   if d>22.5 or loss>27.5:continue
   if s.key in ('fruit','craft','terrace') and d>8:continue
   if s.key in ('main8','column') and d>14:continue
   wet=s.key in ('bridge','market','lion','side','main3','main4','servants','pool','courtyard','main6')
   who_scale=cast[who-1]['scale'] if who<=len(cast) else 1.
   vel=(1.09 if not wet else .986)*rng(.927,1.061)/who_scale
   weight=(1.086 if side==-1 else .922)*who_scale
   base=-10.6 if wet else -13.2
   pk=base-loss*.91+db(weight)+rng(-1.54,.59)
   if d<6.8:pk+=2.46*max(0,1.-(d-2.1)*.196)
   if s.key in ('fruit','craft'):pk-=5.01
   if s.key in ('library','column'):pk-=2.2
   if s.key=='terrace':pk-=3.58
   if s.key=='servants':pk-=1.264
   if s.key in ('main6','main5'):pk+=1.51
   index=int(R.integers(0,23))
   if index==last.get(who):index=(index+7)%23
   last[who]=index
   a,on=impact_step(wet,index,vel,mode)
   effect('steps','sole',a,clock+d/343,pk,p,mode,on,1.,name=name,frame=t,shot=s.key,metres=round(d,2),contact=round(clock,6),foot=side,source=index)
   if d<7.38 and (R.random()>.36 or not wet):
    cloth=garment(rng(.159,.294))
    effect('foley','hem',cloth,clock-.155,pk-rng(11,16),p,mode,send=.3,shot=s.key)
   counts[s.key]+=1
 print('Foley',sum(counts.values()),'footfalls',counts,flush=True)
# Perceived drop attacks. Small splashes use a band-limited impact, ringing only at the water surface.
def splash(liquid):
 dur=.168 if liquid else .086
 t=timevals(n(dur))
 a=noise(dur,rng(1570,2493),rng(6400,12800))
 a*=np.exp(-t/(.015 if liquid else .008))*np.minimum(1,t/.00075)
 if liquid:
  f=rng(744,2336)
  ring=np.sin(math.tau*f*t*(1+.49*t))*np.exp(-t/rng(.011,.032))*np.minimum(1,t/.002)
  a+=ring*.361
 return a
def drainage():
 for s in CUT:
  if s.key not in ('bridge','stove','market','fruit','column','main7','servants','pool','terrace'):continue
  k=s.key
  if k in ('pool','servants','terrace'):
   for t,x,y in read('droplets'):
    f=t+960
    if s.clock<=f<s.clock+s.size:
     tm,d,p,loss=locate(s,f,(x,y+105,-.25))
     if d<18 and R.random()<.84:effect('water','pool',splash(True),tm+d/343,(-19.032 if k=="pool" else -21.56)-.83*loss+rng(-4.2,2.21),p,'open',send=.66,shot=k,frame=f)
  for mode,start,end,x,y,z in overflow:
   if mode=='阶水' or not (s.clock<=end<s.clock+s.size):continue
   zhit=.033 if mode=='篷边' else (3.37 if z>9 else .04)
   dt=(end-start)/FPS
   loc=(x-.12*dt*dt,y-.104*dt,zhit)
   tm,d,p,loss=locate(s,end,loc)
   if d>17 or (mode=='檐' and R.random()<.69):continue
   base=-22.7 if mode=='篷边' else -27.6
   effect('water',mode,splash(False),tm+d/343,base-.69*loss+rng(-4.8,3.01),p,pick_mode(k),send=.88,shot=k,frame=end)
def objects():
 # Crackle and steam above two baskets, small rolling boil below the recessed lids.
 for a,b,offset,vol in [(10.878,15.371,-.42,-35.44),(11.48,15.083,.19,-38.8)]:
  dur=b-a
  h=noise(dur,980,7561)
  t=timevals(len(h))
  v=.68+.124*np.sin(t*5.61)+.17*np.sin(t*3.712+1.7)+.08*np.sin(t*11.93)
  h=fade(scale(h*v,vol),.637,.37);room_mono('foley',a,h,offset,'screen',.67)
  store_event('steam',a,end=b,pan=offset)
 for k in range(86):
  st=rng(11.16,14.976);a=splash(True)
  effect('foley','simmer',rate(a,rng(.37,.77)),st,rng(-48,-36),rng(-.356,.238),'screen',send=.21)
 # A flexing shoulder yoke recedes as the carrier steps away from the camera.
 for e in list(events):
  if e['type']!='sole' or e.get('name')!='挑菜入市' or e['shot']!='market':continue
  if e['foot']<0:continue
  t=timevals(n(.189))
  a=friction(.189,723,3100)
  a+=.107*np.sin(math.tau*(rng(482,547)*t+63*t*t))*np.sin(np.pi*t/.189)**2
  effect('foley','basket',a,e['time']+.099,e['peak']-10.77,e['pan'],'screen',send=.53)
 # The wrapper bends at the bottom of the movement and again while the hand lifts it.
 for a,d,l,p in [(20.946,.51,-36,.15),(21.366,.343,-30.6,.22),(21.769,.113,-29.2,.24),(22.311,.481,-32.6,.16),(22.899,.557,-31.3,.042),(23.524,.212,-34,.01)]:
  q=friction(d,1350,7802)
  for i in range(int(86*d)):
   tt=rng(.02,d-.026)
   trans=friction(rng(.006,.022),693,8501)
   add(q,tt,trans*rng(.55,2.21))
  effect('foley','paper',q,a,l+4.32,p,'screen',send=.61)
 # Clear porcelain and the supporting wooden resonance. Only the first contact is strong.
 pot=read('potter')
 s=INDEX['craft'];time,d,pan,_=locate(s,pot['contact'],pot['xy'])
 assert abs(time-27.2916666667)<.000001
 porcelain=clip('porcelain',1.92,.631,.872,True)
 onset=(1.9553333333333-1.92)/.872
 t=timevals(len(porcelain));porcelain*=1-.707*np.clip((t-onset-.029)/.048,0,1)
 porcelain=fade(eq(porcelain,287,11471),.011,.139)
 effect('foley','porcelain',porcelain,time,-13.66,pan,'screen',onset,1.06,frame=pot['contact'],shot='craft')
 effect('foley','wood',strike(.229,179,.039),time,-17.31,pan,'screen',send=.72)
 for a,d,g,p in [(24.869,.629,-35,.141),(26.54,.506,-33.8,.134),(27.376,.302,-34.2,.17),(27.67,.472,-35,.041),(81.27,.572,-37,-.18),(83.517,.763,-38,-.344),(94.314,.526,-39,.36),(95.533,.474,-37,.411),(98.39,.51,-44,.59),(103.38,.52,-44,-.688),(108.69,.465,-44,-.51),(111.116,.507,-39,.149),(113.01,.71,-40,-.178),(137.26,.421,-38,.113),(139.166,.488,-39,-.129),(140.457,.67,-41,-.255)]:
  effect('foley','cloth',garment(d),a,g+4.69,p,'hall' if 94<a<115 else 'screen',send=.86)
 # Low interior reflections under the eaves, never a pour over an immobile cup.
 for a,end,p,sp in [(58.934,64.7,-.3,.89),(64.24,70.435,.583,.94),(80.381,85.122,-.03,.921),(93.87,108.62,-.58,.945),(107.53,115.28,.33,.899),(137.05,142.16,.091,.854)]:
  dur=end-a;mode='hall' if a>90 and a<115 else 'arch'
  rain=clip('leafair',rng(14,43),dur,sp,True)
  rain=fade(scale(eq(rain,166,1567 if mode=='hall' else 2534),-43.4 if mode=='hall' else -38.2),.773,.841)
  room_mono('air',a,rain,p,mode,1.63)
  store_event('reflected weather',a,end=end)
 for tm,base,mag,p in [(61.2,129,-35,-.49),(68.922,153,-38,.617),(83.429,114,-41,.57),(97.271,178,-38,.36),(104.136,161,-41,-.56),(109.34,142,-42,-.42),(111.938,124,-41,.34),(139.971,196,-37,-.161)]:
  rustle=friction(.31,137,1595)
  effect('foley','wood under load',strike(.31,base,.044)+rustle*.27,tm,mag,p,'arch' if tm<90 else 'hall',send=1.164)
def linked_control(x,ceiling):
 # Stereo-linked gain rides. Measure 1 ms peaks, allow a 6 ms lookahead and a smooth 68 ms release.
 # Each peak interval is protected at both ends. No hard clip and no independent L/R gain.
 width=48
 pk=np.abs(x).reshape(-1,width*2).max(axis=1)
 want=np.minimum(1.,level(ceiling)/np.maximum(1e-6,pk))
 red=1.-want
 env=np.pad(red,(0,1))
 env[1:]=np.maximum(env[1:],red)
 for step in range(1,8):env[:-step]=np.maximum(env[:-step],red[step-1:]*(.5+.5*math.cos(math.pi*(step-1)/7)))
 for step in range(1,70):env[step:]=np.maximum(env[step:],red[:len(env)-step]*(.5+.5*math.cos(math.pi*(step-1)/69)))
 y=x.copy()
 for i in range(0,len(x),F*5):
  v=np.arange(i,min(len(x),i+F*5))
  y[i:i+len(v)]*=(1.-np.interp(v/width,np.arange(len(env)),env)).astype('f')[:,None]
 return y
def finish_audio():
 out=Path(opts.out);out.parent.mkdir(exist_ok=True,parents=True)
 def wavfile(path,x):
  with wave.open(str(path),'wb') as waveout:
   waveout.setnchannels(2);waveout.setsampwidth(3);waveout.setframerate(F)
   for j in range(0,N,F*5):
    part=x[j:j+F*5]
    # Triangular dither at the least significant bit of the 24-bit master.
    dither=(R.random(part.shape,dtype='f')-R.random(part.shape,dtype='f'))
    q=np.round(part*8388607+dither).clip(-8388608,8388607).astype('<i4')
    waveout.writeframes(q.view('u1').reshape(-1,4)[:,:3].copy().tobytes())
 metrics={}
 raw=np.zeros_like(STEMS['rain'])
 for k,track in STEMS.items():
  track=fade(track,.24,1.51)
  track=linked_control(track,dict(rain=-17.6,air=-17.4,street=-12.9,steps=-12.41,foley=-12.03,water=-16.9)[k])
  raw+=track
  metrics[k]=[round(db(rms(track)),3),round(db(np.max(np.abs(track))),3)]
  if opts.stems:
   target=out.parent/'stems';target.mkdir(exist_ok=True)
   wavfile(target/(k+'.wav'),track)
 gain=level(opts.gain)
 raw=linked_control(raw,-2.1)
 ceiling=level(-1.89)
 raw*=gain
 # Transparent knee for rare peaks only. The loudness trim is constant for the entire film.
 hot=np.abs(raw)>ceiling*.92
 if np.any(hot):
  x=raw[hot];raw[hot]=np.sign(x)*ceiling*(.92+.08*np.tanh((np.abs(x)/ceiling-.92)/.08))
 wavfile(out,raw)
 metrics['mix']=[round(db(rms(raw)),3),round(db(np.max(np.abs(raw))),3)]
 meter=[(s.key,round(db(rms(raw[n((s.start-1)/FPS):n(s.end/FPS)])),2)) for s in CUT]
 record=dict(sample_rate=F,channels=2,duration=secs,samples_per_channel=N,trim_db=opts.gain,knee_samples=int(np.sum(hot)),meter_rms_and_peak=metrics,per_scene_dbfs=meter,sources=credits,events=sorted(events,key=lambda e:e['time']))
 (out.parent/'sound.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
 print('tracks',metrics,'events',len(events),'knee',np.sum(hot))
 print('levels',meter)
 print(out,out.stat().st_size)
field()
market()
footwear()
drainage()
objects()
# Drops parting from the eave leave sparse ceramic ticks at the lip. Impacts on the paving
# happen later on the same clock. A few muted ticks between the two long court angles give scale.
def under_eaves():
 s=INDEX['main7'];last=-1
 for mode,first,lastframe,x,y,z in sorted(overflow,key=lambda r:r[1]):
  if mode!='檐' or not s.clock<=first<s.clock+s.size:continue
  t,d,p,loss=locate(s,first,(x,y,z))
  if d>3.72 or t-last<.297 or R.random()<.15:continue
  last=t
  sound=splash(False)
  ring=strike(.073,rng(1270,1570),rng(.004,.012))
  add(sound,.0026,ring*.196)
  effect('water','tile',sound,t+d/343,-23.3-.5*loss+rng(-2,1),p,'arch',.001,.61,shot=s.key,frame=first)
 for tm,p,db0 in [(64.38,-.55,-31.7),(65.607,-.365,-33.2),(66.884,-.68,-26.75),(67.101,-.595,-30.96),(68.138,-.33,-29.7),(69.451,-.621,-34.2),(71.01,.517,-33.6),(72.267,.534,-35.1)]:
  drop=rate(splash(True),rng(.708,1.01))
  effect('water','paving',drop,tm,db0,p,'arch',.001,.959)
 for at,dur,amp,pan0 in [(68.35,.599,-37,.62),(70.72,.471,-36.6,.487),(73.739,.726,-34.7,.527),(74.45,.349,-37.4,.446)]:
  effect('foley','cloth',garment(dur),at,amp,pan0,'court',send=.543)
under_eaves()
exec(compile((ROOT/'src/court_sound.py').read_text(encoding='utf8'),str(ROOT/'src/court_sound.py'),'exec'),globals())
exec(compile((ROOT/'src/weather_track.py').read_text(encoding='utf8'),str(ROOT/'src/weather_track.py'),'exec'),globals())
finish_audio()
