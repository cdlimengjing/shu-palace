"""Short encounters on the market road and at the two bridges.
World space route changes are distributed through swing, held still in support.
Overground pelvis data CC BY 4.0, Fukuchi, Fukuchi & Duarte, doi:10.6084/m9.figshare.5722711.v6."""
def ensemble():
 def sm(a,b,f):
  u=min(1.,max(0.,(f-a)/(b-a)));return u*u*(3-2*u)
 def hill(q,w,f):return exp(-((f-q)/w)**2)
 def fo(o,prop):
  if not o.animation_data or not o.animation_data.action:return {}
  ad=o.animation_data
  return {fc.array_index:fc for layer in ad.action.layers for st in layer.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves if fc.data_path==prop}
 def motion(o,frames):
  fc=fo(o,'location');p=o.location.copy()
  return {f:V([fc[i].evaluate(f) if i in fc else p[i] for i in range(3)]) for f in frames}
 def bind(o,n):
  now=obj(n,parent=o.parent,col=o.users_collection[0]);o.parent=now
  return now
 def pivot(ob,f,p,angles,extra=(0.,0.,0.)):
  rot=Euler(angles)
  put(ob,f,tuple(p-rot.to_matrix()@p+V(extra)),rot)
 refs=json.loads((root/'work/performance/phase.json').read_bytes())
 library={k:np.array(v['data']) for k,v in refs.items()}
 records=json.loads((root/'records/steps.json').read_bytes())
 cast=json.loads((root/'records/cast.json').read_bytes())
 scope=globals().copy()
 exec((root/'src/hems.py').read_text('utf8'),scope)
 act=(root/'src/actors.py').read_text('utf8')
 exec(act[act.index('def twojoint'):act.index('def action')],scope)
 raw=(root/'src/ground.py').read_text('utf8')
 exec(raw[raw.index('bed=np.fromfile'):raw.index('def roughblock')],scope)
 walk=scope['laneZ']
 actors={'market':{1:'36S',2:'31C',7:'36C',8:'31S',9:'31C'},'bridge':{1:'36S',2:'31C',7:'36C',8:'31S',9:'31C'},
  'side':{34:'31S',35:'36C',36:'31C',37:'36S',38:'31S'},'servants':{61:'31C',62:'31S'},'main8':{60:'36S'},'library':{58:'31S'}}
 stats={}
 for who,ref in actors.get(key,{}).items():
  name='%02d · %s'%(who,cast[who-1]['name'])
  pref='西次间 · ' if key=='library' else ''
  if key=='library':records=json.loads((root/'records/west_steps.json').read_bytes())
  a=D.objects[pref+name];spine=D.objects[pref+'换重 · '+name]
  up=next(o for o in spine.children if o.name.startswith(pref+'交领'))
  head=next(o for o in spine.children_recursive if o.name.startswith((pref+'面 · ',pref+'发式 · ')))
  robe=next(o for o in a.children if o.name.startswith(pref+'衣裾'))
  legs=[[o for o in sorted(a.children,key=lambda o:o.name) if o.name.startswith(pref+pre)] for pre in ('履','衣纹 · thigh','衣纹 · shin')]
  assert all(len(o)==2 for o in legs)
  load=who in (1,7,60,58,62)
  first=take[3];end=first+take[2]-1
  times=range(first-3,end+4)
  path=motion(a,times);shoulder=motion(up,times);look=motion(head,times)
  stance=[motion(o,times) for o in legs[0]]
  base=[motion(o,times) for o in legs[1]]
  # Compensate for residual torso swing in the older animation.
  body=bind(spine,'步 · 腰骨 '+name);gaze=bind(head,'步 · 先看路 '+name)
  steps=[(f,s) for _,f,s,*_,n in records if n==who]
  assert all(c!=d for (_,c),(_,d) in zip(steps,steps[1:]))
  for k in range(5):
   steps.insert(0,(2*steps[0][0]-steps[1][0],-steps[0][1]))
   steps.append((2*steps[-1][0]-steps[-2][0],-steps[-1][1]))
  stamps=np.array([v[0] for v in steps]);phases=np.arange(len(stamps))+int(steps[0][1]>0)
  def measure(f):
   t=np.interp(f,stamps,phases);index=t%2*100;lo=min(199,int(index))
   return t,library[ref][lo]+(index-lo)*(library[ref][lo+1]-library[ref][lo])
  def route(f):
   # Offsets across and along the traffic direction. A little less reach for a heavy load.
   if who==1:return V((-.053*hill(40,22,f)-.177*sm(74,129,f),.064*sm(76,123,f),0.))
   if who==2:return V((-.043*hill(42,19,f)-.149*sm(90,132,f),.037*sm(90,118,f),0.))
   if who==7:return V((-.084*hill(66,25,f)-.062*sm(88,121,f),-.057*hill(45,28,f),0.))
   if who==8:return V((.046*hill(51,26,f)+.104*hill(87,21,f),.014*sm(72,113,f),0.))
   if who==9:return V((.048*hill(71,23,f)-.103*sm(83,126,f),-.045*sm(44,81,f),0.))
   if who==34:return V((.127*sm(244,302,f)-.062*sm(305,359,f),0,0))
   if who==35:return V((-.17*sm(245,292,f)+.134*sm(292,351,f),0,0))
   if who==36:return V((.134*sm(268,323,f),0,0))
   if who in [37,38]:return V(((.078 if who==37 else -.061)*hill(284,31,f),0,0))
   if who==58:return V((-.048*hill(825,25,f)-.016*sm(774,807,f),.017*sm(774,824,f),0))
   if who in [61,62]:return V(((.124 if who==61 else -.116)*sm(1130 if who==61 else 1148,1191,f),0,0))
   return V((.052*hill(891,19,f),0,0))
  travel=a.rotation_euler.to_matrix();sz=a.scale.x
  def plan(n,side):
   ticks=[f for f,s in steps if s==side]
   i=min(max(0,int(np.searchsorted(ticks,n)-1)),len(ticks)-2);lo=ticks[i];hi=ticks[i+1]
   # Delay the change of line until the heel has risen. At heel strike there is no more lateral movement.
   return route(lo+3.1).lerp(route(hi+3.1),sm(lo+.61*(hi-lo),hi-.5,n))
  prior={};trail=[];h0=scope['hem_origin'](robe)
  lock={}
  for f in times:
   at,_=measure(f)
   for i in [0,1]:
    ratio=(at-i)%2;t0=int(floor((at-i)/2))
    if .23<ratio<.845:
     pos=path[f]+travel@(stance[i][f]*sz)
     lock.setdefault((i,t0),[]).append(tuple(pos))
  lock={k:V(np.median(v,axis=0)) for k,v in lock.items()}
  # Resolve the ankle and support limits first. The bridge surface rises by
  # more than 35 cm per metre near its steepest point.
  assembly={};heights=[];limits=[];solecheck=[]
  arch=who in (61,62) and 'arch' in args
  if arch:
   geo=[np.array([v0.co[:] for v0 in sh.data.vertices]) for sh in legs[0]]
   pitchkeys=[fo(sh,'rotation_euler') for sh in legs[0]]
   def hdeck(y):
    d=y-(155.6+GN)
    a=np.maximum(np.where(np.abs(d)>5.,.208,.01),.092+.835*(1.+np.cos(np.pi*np.clip(d/6.73,-1,1))))
    return np.where(y<148.62+GN,.006,np.where(y<148.897+GN,.087,a))
  for f in times:
   rg=route(f);p=path[f]
   phase,m=measure(f);vx,dy,sway,turn,bank=m[:5]
   v=shoulder[f];t=(f-first)/24.
   amp=.754 if load else .936
   if who in [61,62]:amp*=.72
   dh=V((-sway*amp-.632*v.x,-vx*amp*.67-.23*v.y,amp*.68*dy-.47*(v.z-.866)))
   # Keep a softly bent stance on inclines and allow the shoulders to settle under load.
   if who==1:dh.z-=.0061
   anchors=[];feet=[];support=[]
   for i in [0,1]:
    s=i*2-1;old=stance[i][f];delta=plan(f,s)
    ankle=old+(delta-rg)/sz
    h=base[i][f]+dh
    h.z-=s*bank*.328;h.y+=s*turn*.201
    fr=(phase-i)%2
    toe=int(floor((phase-i)/2))
    if (i,toe) in lock:
     w0=sm(.164,.238,fr)-sm(.831,.925,fr)
     error=lock[i,toe]-(p+travel@(old*sz));error.z=0.
     ankle+=(travel.transposed()@error)*(w0/sz)
    # Change lift only in swing, never displace a planted ankle to mimic a bounce.
    air=sin(pi*max(0.,min(1.,(fr-1.202)/.784)))**2
    ankle.z+=air*(.004*sin(phase*pi+who)+.082*m[5+i])
    if who<=9:
     today=p+travel@(old*sz)
     later=today+travel@delta
     local=walk(later.x,later.y)-walk(today.x,today.y)
     ankle.z+=np.clip(local,-.012,.012)/sz
    if arch:
     pose=Euler([pitchkeys[i][j].evaluate(f) if j in pitchkeys[i] else legs[0][i].rotation_euler[j] for j in range(3)])
     q=geo[i]@np.asarray(travel@pose.to_matrix()).T*sz+np.asarray(p+travel@(rg+ankle*sz))
     ground=hdeck(q[:,1])
     gap=(q[:,2]-ground).min()
     lift=.0016+.059*sz*sin(pi*min(1.,max(0.,(fr-1.176)/.824)))**1.41
     ankle.z+=(lift-gap)/sz
     if .16<fr<.84:solecheck.append((gap,lift))
    anchors.append(h);feet.append(ankle);support.append(round(float(fr),3))
   dz=max(0.,max(h.z-a0.z-sqrt(max(.05,.8356**2-(h.x-a0.x)**2-(h.y-a0.y)**2)) for h,a0 in zip(anchors,feet)))
   z=p.z+sz*(v.z+dh.z)
   heights.append(z);limits.append(z-sz*dz)
   assembly[f]=(rg,p,phase,m,vx,dy,sway,turn,bank,v,t,dh,anchors,feet,support,dz)
  if arch:
   # Quadratic smoothing of world-space hip height with strict per-frame reach caps.
   # The active-set solve anticipates changes of slope and preserves heel timing.
   h=np.array(heights);cap=np.array(limits)-.00062
   n=len(h);D2=np.diff(np.eye(n),n=2,axis=0)
   A=np.eye(n)+82.*D2.T@D2
   active=np.zeros(n,bool);x=h.copy()
   for _ in range(3*n):
    free=~active;x[active]=cap[active]
    x[free]=np.linalg.solve(A[np.ix_(free,free)],h[free]-A[np.ix_(free,active)]@x[active])
    violation=x-cap
    if violation.max()>1.e-9:
     active[violation.argmax()]=True;continue
    forces=h-A@x;forces[free]=0.
    if forces.min()<-1.e-8:
     active[forces.argmin()]=False;continue
    break
   assert np.all(x<=cap+1.e-7)
   before=abs(np.diff(limits,2)).max();after=abs(np.diff(x,2)).max()
   note('DECK',who,'max second difference mm',round(before*1000,3),'to',round(after*1000,3),'raw sole mm',np.round(np.array(solecheck)[:,0].min()*1000,2),np.round(np.array(solecheck)[:,0].max()*1000,2))
   (out/('arch-%02d.json'%who)).write_text(json.dumps(dict(first=times[0],source=heights,reach=limits,fit=x.tolist(),support=solecheck)))
  for kf,f in enumerate(times):
   rg,p,phase,m,vx,dy,sway,turn,bank,v,t,dh,anchors,feet,support,dz=assembly[f]
   if arch:dz=(heights[kf]-x[kf])/sz
   dh.z-=dz;origin0=v+dh;limbs={};positions=[]
   for i in [0,1]:
    s=i*2-1;ankle=feet[i];h=anchors[i];h.z-=dz
    knee=scope['twojoint'](h,ankle,V((s*(.071+.12*abs(m[7+i])),-1,0)),.424,.414)
    limbs[s]=(h-origin0,knee-origin0,ankle-origin0)
    scope['alignbone'](legs[1][i],f,h,knee,.424,prior)
    scope['alignbone'](legs[2][i],f,knee,ankle,.414,prior)
    put(legs[0][i],f,tuple(ankle))
    positions.append(list(p+travel@(rg+ankle*sz)))
   put(a,f,tuple(p+travel@rg));put(robe,f,tuple(origin0))
   scope['hem_pose'](robe,h0,f,t,.81*sin(2.94*t+.68*who),np.clip((feet[1].y-feet[0].y)/.58,-1,1),limbs)
   stepdir=(route(f+2).x-route(f-2).x)*5.84
   twist=-1.52*turn+.52*stepdir
   notice=pitch=lean=0.
   if who==1:
    notice=-.187*hill(109,16,f)+.034*hill(51,10,f);pitch=.064*hill(71,11,f)
    lean=.037*hill(98,18,f)
   if who==2:
    notice=-.186*hill(83,14,f)+.213*hill(121,16,f)
    pitch=.041*hill(79,15,f)+.097*hill(97,9,f)-.064*hill(122,8,f)
    lean=-.025*hill(126,13,f)
   if who in [7,8]:
    notice=(.191 if who==7 else -.174)*hill(38 if who==7 else 47,19,f)
    pitch=.068*hill(71,11,f)
   if who==9:notice=.124*hill(87,13,f);pitch=.079*hill(76,8,f)
   if who in (34,35,36):
    notice=(.19 if who!=36 else -.18)*hill(297+who%3*9,15,f)
    pitch=.075*hill(256,12,f)-.036*hill(320,12,f)
   if who==58:
    notice=-.205*hill(791,18,f)+.098*hill(841,20,f)
    pitch=.082*hill(786,13,f)-.038*hill(812,13,f)+.053*hill(842,12,f)
   if who==60:
    notice=.121*hill(892,18,f)-.118*hill(914,9,f)
    pitch=.105*hill(877,14,f)-.034*hill(900,13,f)
   if who==61:notice=.212*hill(1215,17,f);pitch=.089*hill(1172,16,f)
   if who==62:notice=-.177*hill(1209,17,f);pitch=.063*hill(1156,14,f)
   pivot(body,f,v,(lean-.33*vx,.44*bank+1.32*sway,twist+.193*notice),tuple(dh))
   pivot(gaze,f,look[f]+V((0,0,-.074)),(pitch-.78*lean,-.79*sway-.22*bank,notice-.39*twist),(0.,0.,(-.19*dh.z if not arch else -.17*dy)))
   trail.append([f,round(dz,5),[round(x0,5) for x0 in rg],support,positions,[round(v0,5) for v0 in p+travel@rg],round(max((h-a0).length for h,a0 in zip(anchors,feet)),5)])
  slips=[]
  for t1,t2 in zip(trail,trail[1:]):
   for side in range(2):
    if .25<t1[3][side]<.767 and .25<t2[3][side]<.82:
     slips.append((V(t1[4][side])-V(t2[4][side])).xy.length*1.e3)
  note('ACTOR',who,ref,'support drift mm',round(max(slips,default=0),4),'adjust',max(r[1] for r in trail),'reach',max(r[-1] for r in trail))
  assert max(r[-1] for r in trail)<.836 and max(slips,default=0)<.12
  stats[name]=dict(ref=ref,slip_mm=max(slips,default=0),samples=trail)
 (out/'ensemble.json').write_text(json.dumps(stats,ensure_ascii=False,separators=(',',':')),encoding='utf8')
ensemble()
