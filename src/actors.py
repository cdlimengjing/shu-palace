from mathutils import Euler,Vector,Matrix
run('hems');run('sleeve')
contact_log=[]
castlist=[]
headpool={}
def profile(p):
 if p=='pond':
  def bridge(x,y):
   y-=GN
   if y<148.62:return .006
   if y<148.897:return .087
   return max(.208 if abs(y-155.6)>5 else .01,.092+.835*(1+cos(pi*max(-1,min(1,(y-155.6)/6.73)))))
  return bridge
 if p=='lane':return laneZ
 if p==.033:return lambda x,y:courtZ(x,y) if -88.78<y<-24.67 else .033
 if p=='bridge':
  def deck(x,y):
   return .563 if abs(y+222)<19.16 else max(.005,.563-.14*floor((abs(y+222)-19.16)/.36+1))
  return deck
 return lambda x,y:p
def twojoint(a,d,knee_dir,la,lb):
 u=d-a;l=max(.002,u.length);u/=l;n=knee_dir-u*knee_dir.dot(u);n.normalize()
 k=max(0,min(la,(la*la+l*l-lb*lb)/(2*l)))
 return a+u*k+n*sqrt(max(0.000035,la*la-k*k))
def alignbone(o,f,a,b,length,prior):
 z=(b-a).normalized()
 # A projected bone axis gives stable radial orientation, including when it passes vertical.
 y=V((1,0,0)) if abs(z.x)<.95 else V((0,1,0))
 x=(y-z*y.dot(z)).normalized();y=z.cross(x)
 rot=Matrix((x,y,z)).transposed().to_quaternion()
 if o in prior and prior[o].dot(rot)<0:rot.negate()
 prior[o]=rot
 put(o,f,tuple(a),rot,(1,1,(b-a).length/length))
def smooth01(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def action(name,xy,ground,facing,first,last,speed=0,role='pass',prop='',woman=False,color=2,edge=1,pants=6,hat=None,scale=1,years=.21,detail=0,seed=0,look=0,stride=1.16):
 # All positions and compound rotations below are actor-local. Facing zero points down -Y.
 R.seed(61351+seed*491+(111 if prop=='lead' else len(castlist))*41)
 if G.name.startswith("19d"):xy=(xy[0],xy[1]+GN)
 zfun=profile(ground)
 if hat is None:hat='woman' if woman else ('official' if role in ('uniform','service') else pick(['band','cap','bun']))
 cloth=bolts[color];trim=bolts[edge];leg=bolts[pants];sash=bolts[pick([6,14,18,22,25])]
 sex='female' if woman else 'male'
 sk=pick([2,3,5]) if woman else pick([0,1,4,5,6])
 skin=skins[sk];casual=not woman and role not in ('uniform','service','robe')
 formal=role=='uniform'
 costume='service' if woman else 'work' if casual else role
 a=radians(facing)
 P=V((xy[0],xy[1],0));Rz=Matrix.Rotation(a,3,'Z')
 back=Rz@V((0,1,0));sideaxis=Rz@V((1,0,0))
 z0=zfun(*xy)
 # Unique top node and names so a motion can be edited or removed independently.
 base=obj('%02d · %s'%(len(castlist)+1,name),pos=(xy[0],xy[1],z0),angle=a,scale=scale)
 def attach(o,parent=base):
  o.parent=parent
  return o
 if not detail:
  tag=(sex,hat,years>.54)
  if tag not in headpool:headpool[tag]=makehead(sex,years,skin,hat,sash,False,'发式 · '+hat)
  head=attach(instance(headpool[tag],(0,0,0)))
 else:head=attach(makehead(sex,years,skin,hat,sash,True,'面 · '+name))
 chest=attach(jacket(cloth,trim,sash,formal,woman,skin,casual))
 robe=attach(skirt(cloth,trim,costume,woman,detail))
 arms={};legs={};hands={};sleeves={}
 for side in [-1,1]:
  if detail:
   sleeve,guide=make_sleeve(cloth,trim,costume,side);sleeves[side]=(attach(sleeve),guide)
   arms[side]=[None,attach(reveal_arm(skin,costume))]
  else:arms[side]=[attach(garment_limb(k,cloth,trim,skin,costume,side,detail)) for k in ['upper','fore']]
  legs[side]=[attach(garment_limb(k,leg,bolts[4 if edge%2 else 13],skin,costume,side,detail)) for k in ['thigh','shin']]+[attach(shoe(leg,side,formal))]
  grip=(prop=='lead' and side==1) or (prop=='umbrella' and side==1) or (prop=='pole' and side==-1) or prop in ('parcel','broom')
  hands[side]=attach(hand(skin,side,grip))
 hold=None
 if prop=='broom':hold=attach(make_broom())
 if prop=='pole':
  hold=attach(carrying_pole());loads=[attach(burden(i==1)) for i in (-1,1)]
 if prop=='umbrella':hold=attach(umbrella(pick(parchment),U(.55,.659)))
 if prop=='parcel':hold=attach(parcel())
 if prop=='tray':hold=attach(tray())
 if prop in ['breakfast','pear']:
  pack=Mesh()
  if prop=='breakfast':
   pack.ball((0,0,.017),(.068,.053,.046),supper,19,9)
   for j in range(8):
    a=tau*j/8
    pack.tube([(.029*cos(a),.028*sin(a),.056),(.018*cos(a+.1),.017*sin(a+.1),.063),(.006*cos(a+.3),.005*sin(a+.3),.062)],.0035,supper,5)
   pack.grid([[(dx*.081,dy*.073,-.039+.017*(dx**2+dy**2)+.021*float(dx*dy>0)) for dx in [-1,-.5,0,.5,1]] for dy in [-1,-.5,0,.5,1]],paper)
  else:
   pack.ball((0,0,0),(.048,.044,.046),ochre,18)
   pack.rod((0,0,.036),(-.007,.003,.06),.0024,wood)
  hold=attach(pack.finish('手中蒸饼' if prop=='breakfast' else '所择青梨',uv=True))
 if prop=='satchel':
  hold=attach(parcel(),chest);hold.location=(.025,.202,.323)
  m=Mesh()
  for side in (-1,1):
   m.tube([(.051*side,.174,.423),(.127*side,.083,.511),(.163*side,.04,.55),(.151*side,-.073,.546),(.137*side,-.121,.432),(.143*side,-.116,.24),(.16*side,.021,.213),(.107*side,.174,.223)],.022,bolts[13],6)
  attach(m.finish('背绳'),chest)
 walking=bool(speed)
 fit=walking and (detail or not casual)
 if fit:prep=hem_origin(robe)
 speed=speed/scale
 period=min(1.54,max(.88,(.846 if speed<.669 else stride)*U(.934,1.053)/speed)) if walking else 1.0
 gait=U(0,1);pass_len=speed*period
 prior={};last_u={};stance_pos={};slip=0;stretch=0;footreach=0
 phase0=U(0,tau);phase1=U(0,tau)
 step=1 if detail==2 else (2 if walking or detail else 6)
 hand_side=1
 if prop=='pole':hand_side=-1
 # A few frames of lead and tail keep the shutter well-defined at cuts.
 for f in range(first-step*2,last+step*2+1,step):
  t=(f-first)/24
  # Phase and translation use the same clock, so an advancing body still
  # leaves each supporting foot at its world-space contact.
  flow=t+(.076 if role!='porter' else .041)*(sin(1.28*t+phase1)-sin(phase1))+.012*(cos(3.31*t+phase0)-cos(phase0)) if walking else t
  s=(flow/period+gait)%1;T=flow*tau/period+tau*gait
  br=sin(phase0+2.7*t);sway=sin(phase1+1.15*t)
  px=-speed*flow
  w=P+back*(px*scale)
  groundZ=zfun(w.x,w.y)
  put(base,f,(w.x,w.y,groundZ))
  feet={}
  for side in [-1,1]:
   u=(s+(0 if side==1 else .5))%1
   stance=.588
   x=side*(.085 if not woman else .069)
   if walking:
    q=max(0,(u-stance)/(1-stance))
    ty=pass_len*(u-stance*.5-smooth01(q))
    # Feet roll from heel to ball during the support phase. Swing is a smooth Hermite return.
    if u<=stance:
     pitch=-.122*(1-smooth01(u/.113))+.252*smooth01((u-.417)/.171)
     swing=0
    else:
     pitch=.252+.355*sin(pi*q)**1.6-.374*smooth01(q)
     swing=.063*sin(q*pi)**1.37
     x+=side*.024*sin(pi*q)**2
   else:
    ty=.052*side+.006;pitch=0;swing=0
   footpoint=w+back*(ty*scale)+sideaxis*(x*scale)
   z=zfun(footpoint.x,footpoint.y)
   yt=-.138 if pitch>0 else .054
   ankleY=ty+yt*(1-cos(pitch))-.077*sin(pitch)
   ankleZ=(z-groundZ)/scale+.077*cos(pitch)-yt*sin(pitch)+swing
   under=zfun(footpoint.x+back.x*yt*scale,footpoint.y+back.y*yt*scale)
   slope=0
   if ground=='pond':
    dx=.07
    zz1=zfun(footpoint.x+back.x*dx,footpoint.y+back.y*dx);zz0=zfun(footpoint.x-back.x*dx,footpoint.y-back.y*dx)
    slope=atan2(zz1-zz0,2*dx)
    ankleY=ty+yt*(1-cos(pitch+slope))-.077*sin(pitch+slope)
    ankleZ=(under-groundZ)/scale+.077*cos(pitch+slope)-yt*sin(pitch+slope)+swing
   ankle=V((x,ankleY,ankleZ))
   feet[side]=(ankle,pitch+slope,u)
   if walking and first<=f<=last:
    if side in last_u and u<last_u[side]:
     tau0=f-24*period*u/max(.76,1+(.076 if role!='porter' else .041)*1.28*cos(1.28*t+phase1)-.012*3.31*sin(3.31*t+phase0))
     contact_log.append([name,round(tau0,4),side,round(footpoint.x,4),round(footpoint.y,4),round(z,4),len(castlist)+1])
    last_u[side]=u
    if u<=stance:
     if side in stance_pos:slip=max(slip,(footpoint-stance_pos[side]).length)
     stance_pos[side]=footpoint
    else:stance_pos.pop(side,None)
  if walking:
   swayx=.023*sin(T-.128)
   shift=-.068*cos(T-.325)
   hipZ=.871-.01555*cos(2*T-.62)
   hipy=.007*sin(2*T+.13)
  else:
   swayx=.0115*sway;shift=.019*br;hipy=0;hipZ=.853+.0027*br
  # Both legs can determine the highest possible pelvis, including the planted leg on the arch.
  for side in (-1,1):
   ank=feet[side][0];dy=ank.y-(hipy+shift*.087*side)
   maxZ=ank.z+sqrt(max(.08,.834**2-dy*dy-(ank.x-swayx-side*.087)**2))
   hipZ=min(hipZ,maxZ)
  bend=.048+.008*br+(.027*cos(2*T+.31) if walking else .0)
  if prop in ('pole','satchel'):bend+=.107
  if role=='stall':
   reach=smooth01(.47+.484*cos(t*1.341+phase1)+.16*sin(t*.62+phase0))
   bend=.112+.427*reach;hipZ-=.034*reach
  if role=='custom':bend+=.101*(.5+.5*cos(1.316*t+phase1))
  if role=='uniform':bend-=.022
  if role=='sweep':
   sweep=sweep_motion(f,seed)
   bend=.305+.107*sweep[2]+.048*sweep[1]+.014*br
   swayx+=.054*sweep[0];hipy-=.037*sweep[2];hipZ-=.018*sweep[2];shift+=.038*sweep[0]
  if woman:bend*=.823
  pelvis=V((swayx,hipy,hipZ));hiprot=Euler((.0,-swayx*.73,shift)).to_matrix();paths={}
  for side in [-1,1]:
   thigh,shin,foot=legs[side];ank,pitch,u=feet[side]
   hip=pelvis+hiprot@V((side*.087,0,.0))
   knee=twojoint(hip,ank,V((side*.041,-1,0)),.424,.414)
   paths[side]=(hip-pelvis,knee-pelvis,ank-pelvis)
   alignbone(thigh,f,hip,knee,.424,prior);alignbone(shin,f,knee,ank,.414,prior)
   put(foot,f,tuple(ank),(pitch,.0,side*.067))
   if first<=f<=last:footreach=max(footreach,(hip-ank).length)
  bodyYaw=-shift*1.41+.017*sway
  if role in ('stall','custom'):bodyYaw+=.126*sin(1.78*t+phase1)
  if role=='sweep':bodyYaw+=.328*sweep[0]-.068
  bodyrot=Euler((bend,swayx*.876+(-.042 if prop=='pole' else .0),bodyYaw))
  brot=bodyrot.to_matrix()
  put(chest,f,tuple(pelvis),bodyrot)
  put(robe,f,tuple(pelvis),(.011,.0,shift*.47))
  if fit:hem_pose(robe,prep,f,t,br,-cos(T-.328),paths)
  else:
   keys=robe.data.shape_keys.key_blocks
   for k,v in enumerate([(-cos(T-.28)*.84 if walking else -.115),(.37*br+.213*sway),((.312+.351*sin(2*T-.51)) if walking else .01)]):
    key=keys[k+1];key.value=v;key.keyframe_insert(data_path='value',frame=f)
  eye=pelvis+brot@V((0,-.026,.709))
  # Head stabilization with independent gaze, breaths and small looks toward another person.
  headX=.041+.011*br+.018*cos(2*T+.59)*(1 if walking else 0)+bend*.28
  if role=='stall':headX=.127+.507*reach
  if role=='custom':headX=.174+.162*(.5+.5*br)
  if prop=='pole':headX+=.112
  lead=.45+.82*(.5+.5*sin(phase1))
  headZ=.338*bodyYaw+.065*sin(.86*t+phase1)+look*(smooth01((t-lead)/.61)-smooth01((t-lead-1.577)/.82))
  if role=='custom':headX+=.065*(sin(t*2.65+phase1)+.42*sin(t*4.23+phase1))
  if role=='service' and prop=='tray':headX+=.091+.063*sin(t*2.46+phase1)
  if not walking:headZ+=.082*sin(t*1.766+phase0)
  if role=='sweep':
   lift=.42*exp(-((f-704.)/10.38)**2) if seed==931 else .035
   headX=.636+.108*sweep[2]+.032*br-lift
   headZ=.56*sweep[0]+.104*sin(2.74*t+phase0)+.007-.72*lift
  put(head,f,tuple(eye),(headX,-.016*sway,headZ))
  ahand={}
  if prop=='lead':
   # Fold the near hand back to take the weight of a halter, clear of the hem.
   handrot=Euler((-.447-.076*sin(T+.137),.35,-.31))
   ahand[1]=(pelvis+brot@V((.276+.014*sway,.17+.037*cos(T-.27),.121+.023*br)),handrot)
  if prop=='broom':aim_broom(f,hold,ahand,sweep,pelvis,brot,scale)
  if prop=='pole':
   # Weight settles on one shoulder. Baskets lag pole acceleration and swing independently.
   anchor=pelvis+brot@V((-.154,-.016,.559))
   tilt=Euler((.017+.033*cos(T+.753)+.013*cos(2*T-.439),.013*br,.046*cos(T-.558)))
   mat=tilt.to_matrix()
   put(hold,f,tuple(anchor),tilt)
   for i,side in enumerate((-1,1)):
    p=anchor+mat@V((0,.843*side,-.096))
    put(loads[i],f,tuple(p),(.058*sin(T-.836)+side*.047*sin(t*4.091+phase0),-.052*sin(T-.86)+.032*sin(t*3.42+i),.103*side*sin(t*2.17+phase1)))
   hr=Euler((.043,1.641,-.075));ahand[-1]=(anchor+mat@V((.0,-.326,.006))-hr.to_matrix()@V((.033,0,-.079)),hr)
  if prop=='umbrella':
   h=pelvis+brot@V((.193,-.306,.299))
   put(hold,f,tuple(h),(.034+.035*br,-.164+.037*sway+.024*cos(T),.127*sin(t*1.08+phase0)))
   hr=Euler((-1.521,.126,.045))
   ahand[1]=(h-hr.to_matrix()@V((-.023,.0,-.083)),hr)
  if prop in ['breakfast','pear']:
   # Branching wrist targets remain locked to the shared weight.
   gest=.5+.5*cos(t*2.306+phase1)
   h=pelvis+brot@V((.023,-.317-.038*gest,.123+.16*gest+.022*br))
   put(hold,f,tuple(h),(.091*br,.113*sway,bodyYaw+.217*gest))
   for s1 in (-1,1):
    hr=Euler((-1.59+.312*br,.27*s1,-s1*.642))
    ahand[s1]=(h+V((s1*(.081 if prop=='breakfast' else .052),.066,-.028))-hr.to_matrix()@V((0,0,-.033)),hr)
  if prop in ['parcel','tray']:
   traymode=prop=='tray'
   p=pelvis+brot@V((0,-.296 if traymode else -.248,.225 if traymode else .231))
   put(hold,f,tuple(p),(.049*br,.024*sway,bodyYaw*.77))
   for side in [-1,1]:
    if traymode:
     hr=Euler((-1.565,side*1.421,-side*.416))
     ahand[side]=(p+V((side*.174,.066,-.031)),hr)
    else:ahand[side]=(p+V((side*.172,.063,-.056)),Euler((-1.417,side*.213,-side*.591)))
  for side in [-1,1]:
   upper,fore=arms[side];h=hands[side]
   shoulder=pelvis+brot@V((side*(.183 if woman else .191),-.003,.497))
   if side in ahand:
    wrist,handrot=ahand[side]
   elif role=='stall':
    offset=.51*(1+sin(t*2.464+side))
    wrist=pelvis+V((side*(.129+.087*offset),-.412-.241*reach,-.004+.138*(1-reach)+.031*offset))
    handrot=Euler((-.78-.37*offset,-.116*side,.24*side))
   elif role=='custom':
    gest=.5+.5*cos(t*1.966+phase1)
    wrist=pelvis+brot@V((side*(.125+.056*gest),-.216-.166*gest*(side>0),.064+.092*gest+.066*sin(2.635*t+phase0)))
    handrot=Euler((-1.342+.297*br,.173*side,-side*.672))
   elif role in ['uniform','serve'] or (role=='service' and not prop):
    wrist=pelvis+brot@V((side*.086,-.239,.197+side*.016+.009*br))
    handrot=Euler((-1.429,.047,side*-.988))
   else:
    swing=side*.183*cos(T-.427) if walking else .017*sin(t*1.24+side)
    wrist=pelvis+brot@V((side*(.238+.018*sway+.014*abs(swing)),swing-.092,-.026+.702*swing*swing+.004*sway))
    handrot=Euler((swing*1.36-.056,.114*side,.069*side))
   delta=wrist-shoulder
   if delta.length>.593:
    wrist=shoulder+delta.normalized()*.593
   stretch=max(stretch,(wrist-shoulder).length)
   elbow=twojoint(shoulder,wrist,V((side*.396,.45,-1.13)),.304,.276)
   if side in sleeves:sew(sleeves[side],f,shoulder,elbow,wrist,t)
   else:alignbone(upper,f,shoulder,elbow,.304,prior)
   alignbone(fore,f,elbow,wrist,.274,prior)
   put(h,f,tuple(wrist),handrot)
   if prop=='lead' and side==1:
    h['执缰']=True
    if first-2<=f<=last+2:
     knot=w+V((0,0,groundZ))+Rz@((wrist+handrot.to_matrix()@V((-.026,0,-.079)))*scale)
     h['缰%d'%f]=list(knot)
 castlist.append(dict(name=name,role=role,prop=prop,scale=scale,ageMix=years,footStrikeDrift_mm=round(slip*1000,3),reach_m=round(footreach,4),first=first,last=last,xy=xy,direction=facing,speed=speed*scale))
 return base
def end_cast():
 for o in headpool.values():kill(o)
 (root/'records/cast.json').write_text(json.dumps(castlist,ensure_ascii=False,indent=1),encoding='utf8')
 (root/'records/steps.json').write_text(json.dumps(contact_log,ensure_ascii=False),encoding='utf8')
 note('cast',len(castlist),'steps',len(contact_log),'max contact slip mm',max(a['footStrikeDrift_mm'] for a in castlist))
