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
 def foot(q,s):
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
   pitch=pitch*.743*sm(u,.78,1.024)*(1-sm(event,4.,7.))
   pitch=pitch*(1-sm(u,1.84,2.))+land*.805*(1.-sm(event+2,5.,8.))*sm(u,1.84,2.)
  stride=0. if swing==0 else .83*r+.17*sm(swing,0.,1.)
  elev=(.009*sin(pi*swing)+min(.025,h)*.58*sm(swing,.0,.11)*(1-sm(swing,.74,.98)))*(1.-.30*sm(event,4.,7.))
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
  side0=-1.24*observed(q,2)*k+.024*sm(f,109.,133.)-.009*sm(f,132.,146.)
  z0=.897+.775*observed(q,1)*k+.0015*sin(f*.119)+.001*sm(q,7.25,8.42)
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
 for j,f in enumerate(fs):
  q,k,turn,ft,hipcenter,pelvic,diff=pre[f]
  hipcenter=V((target[j,0],target[j,1],y[j]))
  diff=raw[j,2]-y[j]
  mats={'Hips':pivot(hup,hipcenter,pelvic)}
  swing=sin(pi*(q+.454))
  gesture=sm(f,80,113)-sm(f,119,145)
  shoulders=Rz(turn-.102*swing*k-.093*gesture-.042*pulse(f,100,10)+.035*pulse(f,125,10))@Ry(.033*sin(pi*(q-.11))*k+.026*gesture-.015*sm(f,109,137))@Rx(.085+.054*gesture+.008*sin(.135*f)-.015*cos(2*pi*q)*k)
  spine=joints['Spine'][0]
  mats['Spine']=pivot(spine,mats['Hips']@spine,shoulders)
  gaze=heading(q+.406)-turn
  glance=-.159*pulse(f,26.,13.)+.321*sm(f,91.,122.)-.284*pulse(f,103.,9.2)
  sight=Rz(turn+gaze*.868+glance)@Rx(.021+.083*pulse(f,50.,13.)+.013*cos(2*pi*q-.52)*k+.135*pulse(f,105.,8.5)+.055*pulse(f,118.,4.7)-.033*sm(f,116,132))@Ry(.012*sin(.116*f)+.028*gesture-.012*sin(pi*q)*k)
  mats['Head']=pivot(neck,mats['Spine']@neck,sight)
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
   # The elbow trails the shoulder. The forearm swings in opposition
   # to the support leg, with a different period for the settling hand.
   shoulder=mats['Spine']@joints['UpperArm'+d][0]
   upper=joints['UpperArm'+d][1]-joints['UpperArm'+d][0]
   fore=joints['Forearm'+d][1]-joints['Forearm'+d][0]
   x0=s*(.231 if s==1 else .275)*sin(pi*(q+.391))*k
   a0=.063-x0+.022*sin(.18*f+s*1.6)+.028*sm(f,104,121)
   e0=.324+.102*sin(pi*(q+.191))*s*k+.06*sm(f,104,125)+.026*sin(.114*f)
   out0=-s*(.186+.015*cos(.182*f+s)+.008*sm(f,95,121))
   invite=(sm(f,96.,123.)-.31*sm(f,128.,147.)) if s==-1 else 0.
   a0-=.167*invite
   e0+=1.063*invite
   out0-=s*(.024+.130*invite)
   ra=shoulders@Rx(a0)@Ry(out0)
   rb=shoulders@Rz(-.423*invite)@Rx(a0-e0)@Ry(-.118*s) 
   elbow=shoulder+ra@V((0.,0.,-upper.length))
   wrist=elbow+rb@V((0.,0.,-fore.length))
   mats['UpperArm'+d]=pivot(joints['UpperArm'+d][0],shoulder,ra@rotate(upper,(0.,0.,-1.)))
   mats['Forearm'+d]=pivot(joints['Forearm'+d][0],elbow,rb@rotate(fore,(0.,0.,-1.)))
   mats['Hand'+d]=pivot(joints['Hand'+d][0],wrist,shoulders@Rz(-.493*invite)@Rx(.81*(a0-e0)+.065*s*sin(pi*(q+.075))*k-.444*invite)@Ry(-.072*s)@Rz(.112*s*sin(.11*f+s)-1.21*invite*sm(f,102.,118.)))
   delay=s*.624*sin(pi*(q+.189))*k+.102*sin(.31*f+s)*k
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
  blink=min(1.,sum(1.09*pulse(f,k0,1.68) for k0 in (39.,93.,118.)))
  shapes=[blink,(.038+.327*pulse(f,48,13))*(1.-blink),.033+.78*sm(f,103,129)-.158*sm(f,133,145),(.104+.476*sm(f,99,124))*(1.-blink),.164+.44*pulse(f,85,8)+.39*pulse(f,114,10),.43+.28*sm(f,101,132),.52+.403*sin(.122*f)]
  for o in live:
   if o.name.startswith('眸'):
    put(o,f,None,(.036+.126*pulse(f,47,10)-.021*sm(f,94,107),0.,-.092*pulse(f,22,10)-.073*pulse(f,80,16)-.173*pulse(f,100,8.5)+.022*sm(f,109,113)))
   if o.type!='MESH' or not o.data.shape_keys or o==cloth:continue
   for val,block in zip(shapes,list(o.data.shape_keys.key_blocks)[1:]):
    block.value=val;block.keyframe_insert(data_path='value',frame=f)
 (out/'track.json').write_text(json.dumps(stats,indent=1),encoding='utf8')
 note('TRACK',[(k,[round(a,2) for a in v]) for k,v in marks.items()],'reach correction',max(r['drop'] for r in stats))
travel()
