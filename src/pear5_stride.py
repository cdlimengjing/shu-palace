"""Fukuchi, Fukuchi, Duarte · WBDS31walkO02Cmkr · CC BY 4.0
Phase aligned pelvic motion for a new path and ground contacts. All targets
are in the 3D world. The hip, knee and tilt are solved for the actual shoes.
"""
phase_data=json.loads((root/'work/performance/phase.json').read_bytes())['31C']
run('pear2_trace')
def travel():
 global trail,marks,stats,place
 from mathutils import Quaternion
 data=np.array(phase_data['data'])
 # Contact zero and one are right and left respectively. A shortened
 # closing step takes the actor's weight on both legs.
 frames=np.array([-28.,-14.,0.,14.6,28.7,42.4,55.8,69.7,84.,99.,115.,134.,151.])
 indexes=np.arange(-2,11)
 yaw=np.radians([86.,85.,84.,81.,77.,71.,62.,49.,33.,15.,-4.,-4.,-4.])
 step_lengths=[.512,.521,.53,.519,.539,.508,.464,.353,.229,.038,0.,0.]
 path=[V((-2.63,.675,.0))]
 for j,d0 in enumerate(step_lengths):
  ang=(yaw[j]+yaw[j+1])*.5
  path.append(path[-1]+V((sin(ang)*d0,-cos(ang)*d0,0.)))
 def heading(q):return float(np.interp(q,indexes,yaw))
 def pathat(u):
  a=min(len(path)-3,max(1,int(floor(u))+2));k=u-a+2.
  v0=.5*(path[a+1]-path[a-1]);v1=.5*(path[a+2]-path[a])
  return path[a].lerp(path[a+1],sm(k,0.,1.))+v0*(k*(1-k)**2)-v1*(k*k*(1.-k))
 ground={}
 def contact(q,s):
  i=min(12,max(0,int(q+2)))
  pos=path[i]+Rz(yaw[i])@V((s*(.071+.033*sm(q,4.91,7.88)),0.,0.));angle=yaw[i]+s*.083
  if ground_height:
   if (i,s) not in ground:ground[i,s]=ground_height(pos,angle,s)
   pos.z=ground[i,s]
  return pos,angle
 if ground_height:
  fit_path([(*contact(i,(-1 if i%2==0 else 1)),(-1 if i%2==0 else 1)) for i in range(-1,9)])
  ground.clear()
  place=arm.matrix_world.copy()
 marks={i:contact(i,-1 if i%2==0 else 1)[0] for i in range(-1,9)}
 def sample(q,i):return float(np.interp(q%2.,np.arange(201)/100,data[:,i]))
 def poseframe(f):
  # Half cycles, cubic time warp for gentle slowing near the counter.
  i=max(1,min(len(frames)-3,int(np.searchsorted(frames,f))-1))
  u=(f-frames[i])/(frames[i+1]-frames[i])
  m1=2*(frames[i+1]-frames[i])/(frames[i+1]-frames[i-1])
  m2=2*(frames[i+1]-frames[i])/(frames[i+2]-frames[i])
  return float(indexes[i]+u+u*(1-u)*((1-u)*(m1-1)+u*(1-m2)))
 def pivot(a,q,rot):return T(q)@rot@T(-a)
 def map_bone(bone0,a,q,frame):
  rest,tip,_=joints[bone0]
  return pivot(rest,a,rotate(frame.to_3x3()@(tip-rest),q-a)@frame)
 def lower(k,f,q):
  return sm(q,k,f)
 def foot(q,s,filtering=True):
  # At toe off, the toe stays at the same point as the heel rises.
  # At heel strike the opposite edge is the pivot. During flight both
  # edges clear the floor. No treadmill displacement is added.
  d=side(s);off=(1 if s==1 else 0)
  event=floor((q-off)/2.)*2+off
  event=min(event,7 if s>0 else 8)
  center,dir0=contact(event,s);nxt,dir1=contact(event+2,s)
  u=q-event
  swing=max(0.,min(1.,(u-1.18)/.82))
  stop=event>=(7 if s>0 else 8)
  if stop:swing=0.
  r,pitch,h,land=dynamics(s,u,event)
  fall=1.-sm(event,5.,8.)
  if u<.32:
   pitch=(pitch*.62+.38*land*(1-sm(u,0.,.21)))*.805*(1-sm(u,.145,.29))*fall
  elif u<.78 or stop:pitch=0.
  else:
   if u<1.24:
    pitch=dynamics(s,u+.065*(1-sm(u,.98,1.24)),event)[1]
   pitch=pitch*.629*sm(u,.78,1.024)*(1-sm(event,4.,7.))
   pitch=pitch*(1-sm(u,1.84,2.))+land*.805*(1.-sm(event+2,5.,8.))*sm(u,1.84,2.)
  # Keep contact and heel strike, fair the interior of the swing.
  if filtering and .775<u<1.88 and not stop:
   vals=[foot(q+delta,s,False)[4] for delta in (-.14,-.07,.07,.14)]
   fair=(vals[0]+2*vals[1]+3*pitch+2*vals[2]+vals[3])/9
   pitch+=(fair-pitch)*sm(u,.775,.98)*(1-sm(u,1.66,1.88))
  stride=0. if swing==0 else .72*r+.28*sm(swing,0.,1.)
  elev=(.011*sin(pi*swing)+min(.025,h)*.61*sm(swing,.0,.11)*(1-sm(swing,.74,.98)))*(1.-.30*sm(event,4.,7.))
  if filtering and 0<swing<1:
   elev=.021*sin(pi*swing)**.94+.0038*sin(2*pi*swing)+.0215*sin(pi*swing)**2*pulse(swing,.687,.112)
   elev*=(1.-.39*sm(event,4.,7.))
  dir0=dir0+(dir1-dir0)*stride
  r=Rz(dir0)
  plant=center.lerp(nxt,stride)+r@V((s*.012*sin(pi*swing)**2,0.,elev))
  dist=float(solepts[s][:,1].max()) if pitch<0 else float(solepts[s][:,1].min())
  at=V((0.,dist,0.))
  rest=joints['Foot'+d][0].copy();rest.z=0.
  mat=T(plant)@r@T(at)@Rx(pitch)@T(-at)@T(-rest)
  low=float(np.min(solepts[s]@np.asarray(mat[2][:3])+mat[2][3]))
  mat[2][3]+=plant.z-low-.00034
  ankle=mat@joints['Foot'+d][0]
  return ankle,mat,plant,dir0,pitch,swing,event
 def points(q,s,new_hip,ankle):
  suffix=side(s);a,b,_=joints['Thigh'+suffix];c=joints['Shin'+suffix][1]
  lens=((b-a).length,(c-b).length)
  return lens
 def solve(a,c,d,u,v):
  axis=c-a;L=axis.length;axis.normalize()
  vec=(d-axis*d.dot(axis)).normalized()
  t0=(u*u-v*v+L*L)/(2.*L)
  return a+axis*t0+vec*sqrt(max(.000018,u*u-t0*t0))
 rest={n:b0.matrix_local.copy() for n,b0 in arm.data.bones.items()}
 trail={};stats=[];prev={};pre={}
 slowdata=np.array(dsets['31S']['data'])
 def observed(q,i):
  a=sm(q,3.,6.5)
  return sample(q+.071,i)*(1-a)+a*float(np.interp((q+.071)%2.,np.arange(201)/100,slowdata[:,i]))

 for f in range(-1,147):
  q=poseframe(f)
  k=1.-sm(q,6.09,8.32)
  turn=heading(q-.27)
  heading0=Rz(turn)
  ft={s:foot(q,s) for s in (-1,1)}
  center=pathat(min(7.5,q-.492))
  center=center.lerp((marks[7]+marks[8])*.5,sm(q,7.16,8.35))
  # Transfer support from one planted foot to the other; ignore airborne height.
  ix=max(-1,min(7,int(floor(q+.40))))
  center.z=marks[ix].z+(marks[ix+1].z-marks[ix].z)*sm(q-ix,.71,1.34)
  side0=-1.19*observed(q,2)*k-.012*pulse(f,88,9)+.033*sm(f,103.,129.)-.011*sm(f,129.,149.)
  z0=.896+.75*observed(q,1)*k-.006*pulse(f,98,8)+.0015*sin(f*.119)+.001*sm(q,7.25,8.42)
  pelvic=Rz(turn+observed(q,3)/.236*k+.037*cos(q*pi)*k)@Ry(-observed(q,4)/.267*k)
  hup=V((0.,0.,.907))
  hipcenter=center+heading0@V((side0,-observed(q,0)*.67*k,z0))
  diff=0.
  for s in (-1,1):
   a=hipcenter+pelvic@(joints['Thigh'+side(s)][0]-hup);ankle=ft[s][0]
   u,v=points(q,s,a,ankle)
   diff=max(diff,a.z-ankle.z-sqrt(max(.0,(u+v-.0038)**2-(a.x-ankle.x)**2-(a.y-ankle.y)**2)))
  pre[f]=(q,k,turn,ft,hipcenter,pelvic,diff)
 # Smooth constrained cubic trajectories. Vertical motion must stay below
 # both extended-leg bounds. Preserve support foot positions at every frame.
 fs=list(pre)
 raw=np.array([pre[f][4] for f in fs])
 bound=raw[:,2]-np.array([pre[f][6] for f in fs])
 ker=np.arange(-4,5);wt=np.exp(-.5*(ker/1.53)**2);wt/=wt.sum()
 target=np.array([np.convolve(np.pad(r,4,mode='edge'),wt,'valid') for r in raw.T]).T
 safe=bound-np.linalg.norm(target[:,:2]-raw[:,:2],axis=1)*.41
 d2=np.diff(np.eye(len(raw)),n=2,axis=0)
 y=np.minimum(safe,target[:,2])
 for it in range(330):
  grad=(y-target[:,2])+5.7*d2.T@(d2@y)
  y=np.minimum(y-.0106*grad,safe)
 # Damped angular followers; integrate in eight substeps, in seconds.
 springs={}
 def lag(name,goal,omega,damping=.81):
  value,speed=springs.get(name,(goal,0.))
  for _ in range(8):
   speed+=((goal-value)*omega**2-2*damping*omega*speed)/192.
   value+=speed/192.
  springs[name]=(value,speed)
  return value
 looks=[]
 for j,f in enumerate(fs):
  q,k,turn,ft,hipcenter,pelvic,diff=pre[f]
  hipcenter=V((target[j,0],target[j,1],y[j]))
  diff=raw[j,2]-y[j]
  mats={'Hips':pivot(hup,hipcenter,pelvic)}
  # Resolve the changing forward tangent over pelvis, waist and ribcage.
  swing=sin(pi*(q+.436))
  gesture=sm(f,85,110)-.72*sm(f,119,145)
  breath=.45+.327*sin(.085*f-.67)+.163*pulse(f,111,8)
  lung=cloth.data.shape_keys.key_blocks['胸廓 · 吸气'];lung.value=breath;lung.keyframe_insert(data_path='value',frame=f)
  lean=.055+.035*k+.082*pulse(f,106,10)+.014*sm(f,104,144)+.017*breath-.012*cos(2*pi*q)*k
  yaw0=heading(q+.012)-turn
  nod=.054*pulse(f,88,4.7)+.043*pulse(f,122,5.7)-.023*pulse(f,132,5.)
  meeting=sm(f,53,75)
  glance=sm(f,93,105)-sm(f,109,120)
  nod+=.181*glance+.039*pulse(f,116,3.8)-.023*pulse(f,126,5)
  shopper=V((1.69,-3.22,1.595))
  refPoint=hipcenter+Rz(heading(q+.60)-.103*pulse(f,23,9))@V((0.,-4.1,.64-.525*pulse(f,40,9)))
  show=V((.28,-2.32,.90))
  headAim=refPoint.lerp(shopper,meeting).lerp(show,glance)
  eyeAim=refPoint.lerp(shopper,sm(f,50,56)).lerp(show,sm(f,93,97)-sm(f,108,112))
  rib=lag('ribs',-.084*swing*k+.64*yaw0-.126*gesture+.079*sm(f,111,132),34)
  sway=.028*sin(pi*(q-.21))*k+.037*gesture-.041*sm(f,108,136)-.033*pulse(f,74,14)
  spine=joints['Spine'][0]
  waist=Rz(turn+.326*rib)@Ry(.43*sway)@Rx(lean*.53)
  shoulders=Rz(turn+rib)@Ry(sway)@Rx(lean)
  mats['Spine']=pivot(spine,mats['Hips']@spine,waist)
  mats['Chest']=pivot(thorax,mats['Spine']@thorax,shoulders)
  eyesBase=mats['Chest']@neck+V((0.,0.,.154))
  delta=headAim-eyesBase
  look_yaw=atan2(delta.x,-delta.y)
  steer=lag('head',max(-.546,min(.56,look_yaw-turn))*.83,32,.89)
  pitch=.029+nod+.129*pulse(f,40,9)+.009*cos(2*pi*q-.59)*k-.034*sm(f,110,121)
  sight=Rz(turn+steer)@Rx(pitch)@Ry(.016*sin(.116*f)+.047*gesture-.01*sin(pi*q)*k-.036*pulse(f,77,8))
  mats['Head']=pivot(neck,mats['Chest']@neck,sight)
  eyeSpace=(mats['Head']@T(BASE)@Matrix.Scale(1.055,4)).inverted()@eyeAim
  for sg,lab,pt in [(1,'Purse',pouch),(-1,'Belt',knot)]:
   phase=sin(pi*(q+.27))
   tip=lag(lab,(-.123*sg*phase+.029*sin(2*pi*q))*k-.08*pulse(f,94,6),13 if sg>0 else 17,.49)
   roll=lag(lab+'roll',.105*sin(pi*q)*k-.11*pulse(f,85,8),12,.57)
   mats[lab]=pivot(pt,mats['Hips']@pt,pelvic@Rx(min(.034,tip-.012))@Ry(roll))
  for s in (-1,1):
   d=side(s);footbone='Foot'+d
   ank,fm,pin,theta,angle,air,event=ft[s]
   hip=mats['Hips']@joints['Thigh'+d][0]
   u,v=points(q,s,hip,ank)
   ref=Rz(theta*.61+turn*.39)
   knee=solve(hip,ank,ref@V((s*.072,-1.,0.)),u,v)
   mats[footbone]=fm
   mats['Thigh'+d]=map_bone('Thigh'+d,hip,knee,ref)
   mats['Shin'+d]=map_bone('Shin'+d,knee,ank,ref)
   # Shoulder girdle leads hand. Forearm follows on a different time scale.
   lead=(sm(f,94.,115.)-.53*sm(f,124.,146.)) if s==-1 else 0.
   invite=(sm(f,99.,119.)-.48*sm(f,128.,148.)) if s==-1 else 0.
   reach=(sm(f,105.,124.)-.457*sm(f,131.,148.)) if s==-1 else 0.
   lift=.021*s*sin(pi*(q-.22))*k+.073*lead-.026*pulse(f,132,7)
   anchor=joints['Clavicle'+d][0]
   blade=shoulders@Rz(-.081*swing*k-.102*lead)@Ry(-s*lift)
   mats['Clavicle'+d]=pivot(anchor,mats['Chest']@anchor,blade)
   shoulder=mats['Clavicle'+d]@joints['UpperArm'+d][0]
   upper=joints['UpperArm'+d][1]-joints['UpperArm'+d][0]
   fore=joints['Forearm'+d][1]-joints['Forearm'+d][0]
   amp=1.-sm(q,4.52,7.98)
   phase=s*sin(pi*(q+.548))
   a0=lag('arm'+d,.134-(.213 if s==1 else .242)*phase*amp+.021*sin(.18*f+s*1.6)+.072*pulse(f,94,6)-.22*lead-.05*pulse(f,104,6)+.041*sm(f,115,134),27,.73)
   e0=lag('bend'+d,.393+.152*s*sin(pi*(q+.227))*amp+.059*sm(f,83,115)+.042*sin(.114*f)+1.008*invite+.067*pulse(f,113,5)+.086*pulse(f,100,4),28,.78)
   out0=-s*(.217+.017*cos(.182*f+s)-.013*sm(f,103,127)+.038*pulse(f,78,7)+.035*pulse(f,10,5)+.024*pulse(f,24,4)+.026*pulse(f,81,12)+(.054*pulse(f,78,5.) if s<0 else .015*pulse(f,36,6.))+.131*lead)
   ra=shoulders@Rx(a0)@Ry(out0)
   rb=shoulders@Rz(-.69*invite)@Rx(a0-e0)@Ry(-.162*s)
   elbow=shoulder+ra@V((0.,0.,-upper.length))
   wrist=elbow+rb@V((0.,0.,-fore.length))
   mats['UpperArm'+d]=pivot(joints['UpperArm'+d][0],shoulder,ra@rotate(upper,(0.,0.,-1.)))
   mats['Forearm'+d]=pivot(joints['Forearm'+d][0],elbow,rb@rotate(fore,(0.,0.,-1.)))
   hang=lag('wrist'+d,.87*(a0-e0)+.022-.27*reach,32,.65)
   palm=lag('palm'+d,.099*s*sin(.11*f+s)-1.278*reach-.071*pulse(f,120,5)*reach+.241*s*(1-reach),30,.63)
   mats['Hand'+d]=pivot(joints['Hand'+d][0],wrist,shoulders@Rz(-.731*invite)@Rx(hang)@Ry(-.097*s)@Rz(palm))
   # Shift the connected wrist loops along the current local forearm vector.
   direction=(mats['Hand'+d]@Rz(.09*s)).to_3x3().inverted()@(elbow-wrist).normalized()
   for key,val in zip(wrist_keys[s],direction-V((0,0,1))):
    key.value=val;key.keyframe_insert(data_path='value',frame=f)
   delay=lag('hem'+d,s*.798*sin(pi*(q+.306))*k+.112*sin(.31*f+s)*k,19,.58)
   kk=cloth.data.shape_keys.key_blocks['随步 · '+d]
   kk.value=delay;kk.keyframe_insert(data_path='value',frame=f)
   stats.append(dict(frame=f,side=s,x=round(pin.x,6),y=round(pin.y,6),height=round(pin.z,6),yaw=round(theta,6),pitch=round(angle,6),swing=round(air,6),event=event,drop=round(diff,6),knee=tuple(knee),ankle=tuple(ank)))
  for name,mat in mats.items():
   pb=arm.pose.bones[name]
   par=joints[name][2]
   local=rest[name].inverted()@(mats[par].inverted() if par else Matrix.Identity(4))@mat@rest[name]
   loc,rot,_=local.decompose()
   if name in prev and prev[name].dot(rot)<0:rot.negate()
   prev[name]=rot.copy()
   pb.rotation_mode='QUATERNION'
   pb.location=loc;pb.rotation_quaternion=rot
   pb.keyframe_insert(data_path='location',frame=f,group=name)
   pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=name)
  trail[f]=[hipcenter,mats['Head']@BASE,turn,q]
  blink=min(1.,sum(pulse(f,c,1.13 if f<c else 1.81)for c in (34.,94.,139.)))
  smile=.019+.27*sm(f,68,84)-.257*sm(f,85,101)+.804*sm(f,107,123)-.46*sm(f,128,148)
  shapes=[blink,.0,smile,(.052+.61*smile+.091*pulse(f,41,9))*(1.-blink),.147+.62*pulse(f,74,6)+.414*pulse(f,113,8)+.134*breath,.26+.36*smile+.128*breath,breath]
  gazeLog={}
  down=0.
  for o in live:
   if not o.name.startswith('眸'):continue
   rel=eyeSpace-o.location
   # Target in each globe's local rest frame; accommodate lids and limit excursion.
   az=atan2(rel.x,-rel.y)+.015*(sm(f,80,82)-sm(f,88,90))-.013*sm(f,127,129)
   el=-atan2(rel.z,hypot(rel.x,rel.y))
   angles=(max(-.159,min(.282,el)),0.,max(-.32,min(.32,az)))
   put(o,f,None,angles);down+=max(.0,angles[0])
   gazeLog[o.name]=angles
  shapes[1]=min(.69,down*.913)*(1.-blink)
  looks.append([f,list(eyeAim),gazeLog])
  for o in live:
   if o.type!='MESH' or not o.data.shape_keys or o==cloth:continue
   for val,block in zip(shapes,list(o.data.shape_keys.key_blocks)[1:]):
    block.value=val;block.keyframe_insert(data_path='value',frame=f)
 (out/'gaze.json').write_text(json.dumps(looks))
 (out/'track.json').write_text(json.dumps(stats,indent=1),encoding='utf8')
 note('TRACK',[(k,[round(a,2) for a in v]) for k,v in marks.items()],'reach correction',max(r['drop'] for r in stats))
travel()
