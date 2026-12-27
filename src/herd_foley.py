"""A walk over wet stone, synchronized by planted hoof and actual lens position.
The distance and sound propagation delay are recalculated in both directions.
Short pressure impacts and low, irregular poultry calls are original synthesis."""
def domestic():
 log=read('herd_contacts')
 assert log['rate']==FPS and len(log['bird'])==4
 Q=np.random.default_rng(675371)
 def foot(front,hard):
  # A wet heel seats before the toe. The wall, frog and water film have
  # different resonances. Leave room for cloth and the listener's distance.
  dur=.211;u=timevals(n(dur));a=u*0
  def impulse(f0,x,d,amp):
   t=np.maximum(0,u-x)
   env=np.minimum(1,t/.00117)*np.exp(-t/d)
   return env*amp*np.sin(2*math.pi*t*f0*(1-.037*np.minimum(1,t/.009)))
  hz=(144.7 if front else 171.3)*Q.uniform(.89,1.078)
  between=Q.uniform(.0112,.0243)
  for scale0,base in [(1.,0.),(.51+.32*hard,between)]:
   for j,(k,amp,d) in enumerate([(1,1,.028),(2.31,.49,.021),(3.724,.56,.019),(5.27,.36,.017),(9.16,.132,.012)]):
    a+=impulse(hz*k*Q.uniform(.933,1.072),base,d*Q.uniform(.787,1.171),amp*scale0)
  g=np.exp(-u/.0057)+.827*np.exp(-np.abs(u-between)/.0044)
  a+=scale(noise(dur,520,3762),-8.1)*g*hard
  # Muted, changing water displacement on the underside of the hoof.
  a+=scale(noise(dur,174,1061),-14)*np.exp(-np.maximum(0,u-.012)/.034)
  a+=scale(noise(dur,791,6273),-20)*np.exp(-np.abs(u-.023)/.0153)
  return fade(eq(a,67,4480),.00096,.077)
 hits=0
 for key in ['lion','side']:
  s=INDEX[key]
  for row in sorted(log['marks'],key=lambda p:p['f']):
   f=row['f']
   if not s.clock<=f<s.clock+s.size:continue
   front=row['limb']=='fore'
   t,d,p,loss=locate(s,f,(row['x'],row['y'],row['z']))
   strength=(-7.91 if front else -9.12)-loss*.92+Q.uniform(-1.31,1.02)
   if key=='side':strength-=5.76
   snd=foot(front,Q.uniform(.574,1.13))
   effect('steps','pack hoof',snd,t+d/343.,strength,p,'court' if key=='lion' else 'open',send=.71,shot=key,frame=f,hoof=row['name'],metres=round(d,3),source='original synthesis')
   if front and key=='lion':
    cloth=friction(.183,231,1874)
    effect('foley','pannier',cloth,t+d/343.+Q.uniform(.049,.16),strength-13.71,p,'open',.052,.24,shot=key)
   hits+=1
  for name,f,side,x,y,z,who in log['footsteps']:
   if not s.clock<=f<s.clock+s.size:continue
   t,d,p,loss=locate(s,f,(x,y,z))
   if d>20.4:continue
   a,on=impact_step(True,int(Q.integers(0,22)),Q.uniform(.87,1.049),'court')
   effect('steps','drover',a,t+d/343.,-12.01-loss*.966,p,'court',on,.621,shot=s.key,frame=f,foot=side,metres=round(d,2))
 def call1(adult):
  d=Q.uniform(.084,.145) if adult else Q.uniform(.094,.174)
  u=timevals(n(d));t=u/d
  low=Q.uniform(302,428) if adult else Q.uniform(2482,2836)
  hz=low*(1.04+.285*np.sin(t*3.81+.24)-.283*t) if adult else low*(1.16+.154*np.sin(t*4.192)-.091*t)
  hz=hz*(1+.021*np.sin(t*31.08))
  phase=2*math.pi*np.cumsum(hz)/F
  if adult:
   a=.149*np.sin(phase)+.41*np.sin(2*phase)+.373*np.sin(3*phase+.61)+.224*np.sin(4*phase+.77)+.156*np.sin(5*phase)+.068*np.sin(8*phase+.92)
   a+=scale(noise(d,776,4132),-16.3)
  else:a=np.sin(phase)+.173*np.sin(phase*2+.32)+scale(noise(d,1902,5491),-20.4)
  return fade(eq(a*np.sin(t*math.pi)**1.41,246,5481),.014,.017)
 for i,key,f,db0 in [(0,'market',19,-15.6),(0,'market',26,-17.2),(1,'market',53,-21.6),(2,'market',68,-23.),(0,'fruit',56,-18.4),(1,'fruit',82,-23.9),(3,'craft',81,-22.8)]:
  s=INDEX[key]
  if not s.clock<=f<s.clock+s.size:continue
  bird=log['bird'][i];q=min(bird['points'],key=lambda p:abs(p[0]-f))
  t,d,p,loss=locate(s,f,(q[1],q[2],q[3]+.391*bird['scale']))
  effect('air','yard call',call1(i in (0,3)),t+d/343.,db0-loss,p,'screen',.003,.563,shot=key,frame=f,source='original synthesis',bird=bird['label'])
 # Two low breaths under the stall awning and a rustle against the manger.
 for f,k in [(39,'bridge'),(118,'market')]:
  s=INDEX[k];t,d,p,loss=locate(s,f,(29.816,-247.34,.77))
  a=friction(.511,117,1318)+friction(.511,62,264)*1.32
  effect('foley','ox breath',a,t+d/343.-.076,-18.9-loss,p,'open',.094,.516,shot=k,frame=f)
 print('DOMESTIC',hits,'hoof contacts, two lenses',flush=True)
domestic()
