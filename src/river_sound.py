"""The camera under the east arch. Match a sparse, audible subset of the
measured rain impulses, and model the reflected bubble noise across the arch."""
def rain_hits():
 # Replay the RNG for rain_solver.py, and check its drainage series against
 # the exact production file before using the positions of smaller impacts.
 P=np.random.default_rng(123792)
 proof=[];ref=[]
 for step in range(-216,480*4):
  cnt=int(P.poisson((51+18*np.sin(.008*step)+17*np.sin(.014*step))/96))
  for i in range(cnt):
   y,x=P.integers(8,1344-8,2)
   amp=min(.0038,P.exponential(.00107)+.0005)
   radius=int(P.choice(4,p=(.36,.38,.22,.04)))
   if step>=0:ref.append((step/4+1,(float(x)+.5)/1344,1.-(float(y)+.5)/1344,amp,radius))
  if step>=0 and step%11==0 and P.random()<.76:
   xx=float(P.choice([149.143,152.361,158.824,163.987]))+P.normal(0,.013);yy=161.919+P.normal(0,.027)
   x=int(xx*128)%1344;y=1343-int(yy*128)%1344
   if min(x,y,1344-x,1344-y)>8:proof.append([step/4+1,xx,yy])
 assert len(proof)==len(read('droplets')) and np.allclose(proof,read('droplets'),atol=1.e-5)
 return ref
def river_ambience():
 ref=rain_hits()
 s=INDEX['main3']
 tr=points['main3']
 Q=np.random.default_rng(55213)
 # One stream is close to the left bank of frame, the other is reflected
 # back from the arch. Keep the far side less bright and slightly delayed.
 rides('water',[(43,0.),(44.,-4.1),(47.,-4.68),(48.66,-3.48),(49.48,-1.9),(50.14,.0)])
 t=timevals(n(6.58));a=np.zeros(len(t),'f')
 for j in range(4301):
  r=Q.uniform(.00114,.0074)
  # Minnaert frequency of a small entrained air bubble in freshwater.
  f=3.259/r;d=Q.uniform(.0029,.0119)
  u=timevals(n(d*5))
  start=Q.uniform(.002,6.4)
  envelope=(1-np.exp(-u/.000613))*np.exp(-u/d)
  u0=2*pi*f*u*(1+Q.uniform(.27,.98)*u)
  amp=Q.uniform(.029,.44)*(r/.005)**.86*(.69+.327*sin0(start*5.23)+.223*sin0(start*10.57))
  add(a,start,(np.sin(u0)+.179*np.sin(u0*2))*amp*envelope)
 def shape(rate):return np.interp(t,np.linspace(0,t[-1],rate),Q.uniform(.38,1.13,rate)).astype('f')
 bed1=noise(6.58,198,1054)
 bed2=noise(6.58,578,3261)
 arch=scale(eq(a,361,2468),-44.27)+scale(bed1*shape(26)*shape(77),-42.73)+scale(bed2*shape(57),-46.2)
 curve=np.interp(t,[0,.66,1.53,3.71,5.63,6.58],[.28,1.159,1.058,.853,.536,.14]).astype('f')
 arch=fade(curve*arch,.64,.641)
 room_mono('water',43.43,arch,-.28,'arch',.846)
 room_mono('water',43.43+15.4/343.,eq(arch,171,1468)*.41,.476,'arch',.591)
 store_event('current through arch',43.43,end=50.01,group='water',shot='main3',source='original synthesis')
 selected=[]
 for index,(off,tile,sx,sy) in enumerate([(0,10.5,0,0),(159,6.489,1.184,-3.714)]):
  for fr,x,y,amp,r in ref:
   fr=(fr-1-off)%480+1
   if not (241<=fr<361) or amp*(1+r*.12)<.00227:continue
   camx,camy=[float(np.interp(fr,tr[:,0],tr[:,j])) for j in (1,2)]
   u=(x-sx)*tile+.316*(fr-241)/24;v=(y-sy)*tile
   xx=u+round((camx-u)/tile)*tile;yy=v+round((camy-v)/tile)*tile
   for X,Y in [(xx,yy),(xx-tile,yy),(xx,yy+tile)]:
    if min(abs(X-18)-3.75,abs(X)-4.71)<.12 or not -240.4<Y<-203.6:continue
    tm,d,p,loss=locate(s,fr,(X,Y,-2.6))
    if d>5.58 or loss>16.4:continue
    selected.append((float(tm),fr,d,p,loss,X,Y,float(amp),r,index))
 last=-1;count=0
 for tm,fr,d,p,loss,x,y,amp,r,index in sorted(selected):
  if tm-last<.081:continue
  snd=rate(splash(True),Q.uniform(.902,1.297)-r*.097)
  effect('water','rain on current',snd,tm+d/343.,-24.6-.856*loss+db(amp/.00341),p,'arch',send=.521,shot='main3',frame=fr,field=index,east=round(x,5),north=round(y,5))
  count+=1;last=tm
 print('arch',count,'synchronised drops',flush=True)
sin0=math.sin
river_ambience()
