"""Body mechanics and gaze over the heel/toe solve. Do not retime a foot in contact.
Add the thorax as an editable transform at each moving pelvis and stabilise the
head on its own clock. Preserve both hands and their load in a common local frame."""
def sidestep():
 import collections
 read=lambda name:json.loads((root/'records'/(name+'.json')).read_bytes())
 notes=sum((read(f) for f in ['cast','court_cast','entry_cast']),[])
 marks=collections.defaultdict(list)
 for nm,fr,s,x,y,z,who in sum((read(f) for f in ['steps','court_steps','entry_steps']),[]):
  marks[who].append([fr,s,x,y,z])
 report=[];allchildren=collections.defaultdict(list)
 for ob in list(S.objects):
  if ob.parent:allchildren[ob.parent].append(ob)
 def bind(p,name,children):
  node=obj(name,parent=p,col=p.users_collection[0])
  for child in children:
   assert child.parent==p
   child.parent=node
  return node
 def fcurves(ob):
  ad=ob.animation_data
  return {fc.array_index:fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves if fc.data_path=='location'}
 def append(node,fr,piv,angles,amount):
  rot=Euler(angles);p=V(piv)
  put(node,fr,tuple(p-rot.to_matrix()@p+V(amount)),rot)
 def smooth(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
 def pulse(x,a,b,d=.39):return smooth((x-a)/d)*(1-smooth((x-b)/d))
 def phases(steps,f):
  k=max(0,min(len(steps)-2,int(np.searchsorted(steps[:,0],f))-1))
  t=(f-steps[k,0])/(steps[k+1,0]-steps[k,0])
  return pi*(t+k+(steps[0,1]<0))
 # Return natural eye contact to people sharing a route. Hands and sleeves follow
 # one reference transform so the cup, bundle or umbrella handle cannot slide.
 for i,r in enumerate(notes,1):
  rootname=r.get('object') or '%02d · %s'%(i,r['name'])
  if i==11 and rootname not in D.objects:rootname='11 · 陶肆伙计'
  actor=D.objects[rootname]
  if i in (63,100,11):continue # reserved performances with contact against fixed surfaces
  kids=allchildren[actor];upper=[o for o in kids if not o.name.startswith(('履','衣裾','衣纹 · thigh','衣纹 · shin'))]
  head=next((o for o in upper if o.name.startswith(('面 · ','发式 · '))),None)
  chest=next((o for o in upper if o.name.startswith(('交领','短褐'))),None)
  if not head or not chest:raise ValueError((i,[a.name for a in kids]))
  legs=[o for o in kids if o.name.startswith('履')]
  assert len(legs)==2
  hips=fcurves(chest);eyes=fcurves(head)
  assert len(hips)==3 and len(eyes)==3
  moving=bool(r['speed']);steps=np.array(sorted(marks[i])) if moving else None
  if moving:assert len(steps)>=2,i
  first=r['first'];last=r['last'];dur=(last-first)/24
  start=first-3;end=last+3
  # Roll, stride asymmetry and a delayed turn under an actual load.
  loaded=r['prop'] in ('tray','parcel','pole','umbrella','satchel')
  heavy=r['prop']=='pole';tray=r['prop']=='tray'
  R.seed(10389066+i*53)
  attend=bind(actor,'目光 · '+rootname,[head])
  upper.remove(head);upper.append(attend)
  spine=bind(actor,'换重 · '+rootname,upper)
  swing=U(.84,1.19)*(.636 if tray else .838 if loaded else 1.)
  phi=U(.0,tau);psi=U(.0,tau);asym=U(-.137,.129)
  take=U(.142,.527)*dur;close=take+U(.43,1.195)
  sign=pick([-1,1]);watch=sign*U(.105,.306)
  if r['role']=='uniform':watch*=.523
  if i==58:take=.851;close=1.912;watch=-.309
  if i==61:take=3.966;close=5.297;watch=.257
  if i==62:take=1.083;close=2.446;watch=-.181
  if i==60:take=.772;close=1.772;watch=.216
  if i in (76,77,78,79,80,96,97,109,110):sign=1 if i%2 else -1;watch=sign*abs(watch)
  if i in (3,4,5,6):watch*=.363
  nr=0;extent=0.;step=1 if moving else 3
  for f in range(start,end+step,step):
   t=(f-first)/24.
   nod=pulse(t,take,close,.523 if moving else .861)
   turn=pulse(t,take+.167,close+.193,.606)
   look=watch*nod;attention=watch*turn
   breath=.583*sin(1.889*t+psi)+.307*sin(3.241*t+phi)
   a=phases(steps,f) if moving else 0
   lean=.0164*breath+.0121*sin(.876*t+phi)+.081*abs(attention)
   lean+=.0359 if moving and not tray else .0187 if tray else .0
   twist=attention*.255+.0096*sin(t*2.046+phi)
   shift=.0143*sin(1.654*t+psi)
   u=dz=0.
   if moving:
    weight=sin(a-.263)
    impulse=exp(-((a%pi-.526)/.713)**2)
    swing0=swing*(1.+asym*weight)
    twist+=swing0*(.05*cos(a-.541)+.0172*sin(2*a-.51))
    shift+=swing0*(.0321*weight+.0114*sin(2*a+psi))
    lean+=swing0*(.0141*cos(2*a-.989)+.0142*sin(a+.801))
    u=.0049*weight
    dz=-.0057*cos(2*a-.62)-.0038*impulse
    if heavy:lean+=.0384;shift-=.017
    if i in (61,62):
     h=steps[:,4];slope=np.interp(f,steps[:,0],np.gradient(h)/.479)
     lean+=max(-.067,min(.085,slope*.301))
   else:
    shift+=.018*sin(t*.947+phi)
    lean+=.009*sin(t*1.953+psi)
   pivot=V(tuple(hips[k].evaluate(f) for k in range(3)))
   append(spine,f,pivot,(lean,shift,twist),(u,0.,dz))
   eye=V(tuple(eyes[k].evaluate(f) for k in range(3)))
   # Settle the eye-line before the shoulders. The throat travels with the collar.
   tilt=.018*cos(t*3.027+psi)+.047*nod-.47*lean
   if moving:
    tilt-=.0153*cos(2*a-.759)
    if loaded:tilt+=.053+.072*pulse(t,close+.788,close+1.608,.537)
   if i==58:tilt+=.063*(1.-nod)-.121*nod
   if i==61:tilt+=.087*pulse(t,1.253,3.237,.813)
   append(attend,f,eye+V((0,0,-.061)),(tilt,-.729*shift+.0184*breath,look-.564*twist),(0,0,0.))
   extent=max(extent,abs(shift),abs(twist));nr+=1
  report.append(dict(id=i,root=rootname,walking=moving,stanceCount=len(marks[i]),start=first,end=last,samples=nr,peak=round(extent,5),glance=[round(take,4),round(close,4),round(watch,4)]))
  assert all(o.parent==actor for o in legs)
 if 'skip' not in args:(root/'records/stride.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
 note('WEIGHT TRANSFER',len(report),sum(r['walking'] for r in report),sum(r['stanceCount'] for r in report))
sidestep()
