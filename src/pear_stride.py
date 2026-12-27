"""Fukuchi, Fukuchi, Duarte · WBDS31walkO02Cmkr · CC BY 4.0
Phase aligned pelvic motion for a new path and ground contacts. All targets
are in the 3D world. The hip, knee and tilt are solved for the actual shoes.
"""
phase_data=json.loads((root/'work/performance/phase.json').read_bytes())['31C']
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
  pos=path[i]+Rz(yaw[i])@V((s*(.109+.013*sm(q,5.1,8.)),0.,0.));angle=yaw[i]+s*.054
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
  swing=max(0.,min(1.,(u-1.207)/.793))
  stop=event>=(7 if s>0 else 8)
  if stop:swing=0.
  final=1-sm(event,5.,8.)
  toe=.357*(1.-sm(event,4.,7.))
  landing=-.157*final
  phase=sm(swing,0.,1.)
  pitch=landing*(1-sm(u,.0,.194))+toe*sm(u,.886,1.207)
  if swing>0:
   pitch=toe*(1-sm(swing,.04,.849))+.229*max(0.,sin(pi*sm(swing,0.,.77)))**1.5-.157*(1.-sm(event+2,5.,8.))*sm(swing,.51,.915)
  away=sample(q,5 if s==-1 else 6)
  elev=(sin(pi*swing)**1.47)*(.051+.228*max(0.,away))*(1.-.216*sm(event,4.,7.))
  stride=phase-.034*sin(2*pi*swing)*sin(pi*swing)
  dir0=dir0+(dir1-dir0)*stride
  r=Rz(dir0)
  plant=center.lerp(nxt,stride)+r@V((s*.014*sin(pi*swing)**2,0.,elev))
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
 trail={};stats=[];prev={}
 for f in range(-1,147):
  q=poseframe(f)
  k=1.-sm(q,6.09,8.32)
  turn=heading(q-.27)
  heading0=Rz(turn)
  ft={s:foot(q,s) for s in (-1,1)}
  center=pathat(min(7.5,q-.459))
  center=center.lerp((marks[7]+marks[8])*.5,sm(q,7.16,8.35))
  center.z=.5*(ft[-1][2].z+ft[1][2].z)-.5*sum(.052*sin(pi*v[5])**1.47 for v in ft.values())
  side0=-.87*sample(q,2)*k+.011*sm(f,110,138)
  z0=.881+.684*sample(q,1)*k+.0031*sin(f*.119)-.007*sm(q,7.25,8.42)
  pelvic=Rz(turn+sample(q,3)/.252*k)@Ry(-sample(q,4)/.285*k)
  hup=V((0.,0.,.907))
  hipcenter=center+heading0@V((side0,-sample(q,0)*.62*k,z0))
  diff=0.
  for s in (-1,1):
   a=hipcenter+pelvic@(joints['Thigh'+side(s)][0]-hup);ankle=ft[s][0]
   u,v=points(q,s,a,ankle)
   diff=max(diff,a.z-ankle.z-sqrt(max(.0,(u+v-.0038)**2-(a.x-ankle.x)**2-(a.y-ankle.y)**2)))
  hipcenter.z-=diff
  mats={'Hips':pivot(hup,hipcenter,pelvic)}
  swing=sin(pi*(q+.454))
  gesture=sm(f,80,113)-sm(f,119,145)
  shoulders=Rz(turn-.076*swing*k-.067*gesture)@Ry(.026*sin(pi*(q-.118))*k+.011*gesture)@Rx(.064+.046*gesture+.008*sin(.135*f))
  spine=joints['Spine'][0]
  mats['Spine']=pivot(spine,mats['Hips']@spine,shoulders)
  gaze=heading(q+.406)-turn
  glance=-.159*pulse(f,26.,13.)+.321*sm(f,91.,122.)-.284*pulse(f,103.,9.2)
  sight=Rz(turn+gaze*.868+glance)@Rx(.024+.103*pulse(f,50.,13.)+.135*pulse(f,105.,8.5)+.055*pulse(f,118.,4.7)-.033*sm(f,116,132))@Ry(.022*sin(.116*f)+.032*gesture)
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
   x0=s*.256*sin(pi*(q+.344))*k
   a0=.084-x0+.039*sin(.18*f+s*1.6)+.047*sm(f,104,121)
   e0=.304-.069*sin(pi*(q+.196))*s*k-.032*sm(f,104,125)+.033*sin(.114*f)
   out0=-s*(.236+.023*cos(.182*f+s)+.009*sm(f,95,121))
   invite=(sm(f,96.,123.)-.31*sm(f,128.,147.)) if s==-1 else 0.
   a0-=.167*invite
   e0+=1.063*invite
   out0-=s*(.026+.164*invite)
   ra=shoulders@Rx(a0)@Ry(out0)
   rb=shoulders@Rz(-.423*invite)@Rx(a0-e0)@Ry(-.122*s) 
   elbow=shoulder+ra@V((0.,0.,-upper.length))
   wrist=elbow+rb@V((0.,0.,-fore.length))
   mats['UpperArm'+d]=pivot(joints['UpperArm'+d][0],shoulder,ra@rotate(upper,(0.,0.,-1.)))
   mats['Forearm'+d]=pivot(joints['Forearm'+d][0],elbow,rb@rotate(fore,(0.,0.,-1.)))
   mats['Hand'+d]=pivot(joints['Hand'+d][0],wrist,shoulders@Rz(-.493*invite)@Rx(.76*(a0-e0)+.044*cos(.23*f)-.555*invite)@Ry(-.072*s)@Rz(.112*s*sin(.11*f+s)-1.21*invite*sm(f,102.,118.)))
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
  shapes=[blink,(.038+.327*pulse(f,48,13))*(1.-blink),.07+.561*sm(f,94,130),.191+.288*sm(f,98,124),.25+.37*pulse(f,87,9),.43+.28*sm(f,101,132),.52+.403*sin(.122*f)]
  for o in live:
   if o.name.startswith('眸'):
    put(o,f,None,(.036+.126*pulse(f,47,10)-.021*sm(f,94,107),0.,-.092*pulse(f,22,10)-.073*pulse(f,80,16)-.173*pulse(f,100,8.5)+.022*sm(f,109,113)))
   if o.type!='MESH' or not o.data.shape_keys or o==cloth:continue
   for val,block in zip(shapes,list(o.data.shape_keys.key_blocks)[1:]):
    block.value=val;block.keyframe_insert(data_path='value',frame=f)
 (out/'track.json').write_text(json.dumps(stats,indent=1),encoding='utf8')
 note('TRACK',[(k,[round(a,2) for a in v]) for k,v in marks.items()],'reach correction',max(r['drop'] for r in stats))
travel()
