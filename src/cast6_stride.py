"""Adapt the approved H3.5 walk to straight paths in travelled metres.
Re-use the pitch and swing timing from the trial, together with the WBDS pelvis and toe curves.
Recompute the plant pivot against the actual shoes. Keep chest, book and all hand matrices intact.
"""
def stride6():
 import math
 from mathutils import Quaternion
 def sm(a,l,r):
  u=max(0.,min(1.,(a-l)/(r-l)));return u*u*(3-2*u)
 ns=dict(root=root,sm=sm,np=np,json=json)
 exec(compile((root/'src/pear2_trace.py').read_text('utf8'),'wbds','exec'),ns)
 trace=json.loads((root/'work/triposr/v5Final/track.json').read_bytes())
 pitch={}
 for sign,start,stop in [(-1,0.,28.7),(1,14.6,42.4)]:
  series=[t for t in trace if t['side']==sign]
  pitch[sign]=np.interp(np.linspace(start,stop,201),[t['frame'] for t in series],[t['pitch']for t in series]);pitch[sign][-1]=pitch[sign][0]
 phase=np.asarray(ns['dsets']['31C']['data'])
 def curves(o):
  ad=o.animation_data
  if not ad or not ad.action:return {}
  return {(f.data_path,f.array_index):f for l in ad.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for f in bag.fcurves}
 def coord(c,path,default,f):
  return [c[path,i].evaluate(f) if (path,i) in c else x for i,x in enumerate(default)]
 def tr(v):return Matrix.Translation(v)
 def rot(a,k='Z'):return Matrix.Rotation(a,4,k)
 def pivot(a,q,m):return tr(q)@m@tr(-a)
 def ik(a,c,d,u,v):
  diff=c-a;L=diff.length;axis=diff.normalized();normal=(d-axis*d.dot(axis)).normalized()
  t=(u*u-v*v+L*L)/(2*L)
  return a+axis*t+normal*sqrt(max(.000025,u*u-t*t))
 def bake(rig,o,body,num,row):
  rest={bn.name:bn.matrix_local.copy() for bn in rig.data.bones}
  j={bn.name:bn.head_local.copy() for bn in rig.data.bones}
  parent={bn.name:bn.parent.name if bn.parent else None for bn in rig.data.bones}
  def aim(n,a,tip,mat):
   t=rig.data.bones[n].tail_local-j[n]
   return pivot(j[n],a,(mat.to_3x3()@t).rotation_difference(tip-a).to_matrix().to_4x4()@mat)
  def localpose(n,f):
   path='pose.bones["'+n+'"].'
   return Matrix.LocRotScale(V(coord(fc,path+'location',(0,0,0),f)),Quaternion(coord(fc,path+'rotation_quaternion',(1,0,0,0),f)).normalized(),V((1,1,1)))
  base=o.parent
  if not base:return
  c=curves(base);fc=curves(rig)
  if not fc:return
  lo,hi=int(row[3]),int(row[4]);fs=list(range(lo,hi+1))
  if hi-lo>420 or hi-lo<24:return
  pp=np.array([coord(c,'location',base.location,f)for f in fs])
  scale=base.scale.x
  delta=pp[-1]-pp[0];L=np.linalg.norm(delta)
  if L<.55 or np.ptp(pp[:,2])>.021:return
  path=(pp-pp[0])@(delta/L)/scale
  if np.min(np.diff(path))<-.0002 or np.max(abs(np.diff(path)))>.065:return
  if np.max(np.linalg.norm((pp-pp[0])-path[:,None]*scale*(delta/L),axis=1))>.047:return
  if any(k[0].startswith('rotation') for k in c): 
   yaw=np.array([coord(c,'rotation_euler',base.rotation_euler,f)[2] for f in fs])
   if np.ptp(yaw)>.12:return
  if (base.rotation_euler.to_matrix()@V((0,-1,0))).dot(V(delta).normalized())<.986:return
  step=min(.578,max(.398,.512*sqrt(row[5]/(.9*scale))))*(.976 if num in [58,60,79] else 1)
  p=np.empty((len(body.data.vertices),3),'f');body.data.vertices.foreach_get('co',p.ravel())
  sole={k:p[(p[:,0]*k>0)&(p[:,2]<.043)] for k in (-1,1)}
  if min(len(x)for x in sole.values())<4:return
  pre=[];out={};original_chest=[];yawbase=.216 if num==58 else (num*.413)%2
  for f,distance in zip(fs,path):
   q=distance/step+yawbase
   obs=[float(np.interp(((q+.071)%2)*100,np.arange(201),phase[:,i])) for i in range(5)]
   pelvic=rot(obs[3]/.236+.037*cos(q*pi))@rot(-obs[4]/.267,'Y')
   hip=V((-1.12*obs[2],-.64*obs[0],.894+.73*obs[1]))
   bound=.92;feet={}
   for sign,suf in [(-1,'.R'),(1,'.L')]:
    u=(q-(sign==1))%2;swing=max(0.,(u-1.18)/.82)
    tilt=float(np.interp(u*100,np.arange(201),pitch[sign]))
    frac=float(ns['dynamics'](sign,u,0)[0]) if swing else 0
    stride=.72*frac+.28*sm(swing,0,1)
    lift=.021*sin(pi*swing)**.94+.0038*sin(2*pi*swing)+.0215*sin(pi*swing)**2*exp(-((swing-.687)/.112)**2)
    footmark=V((sign*(.076+.012*sin(pi*swing)**2),step*(u-.492-2*stride),lift))
    sole0=sole[sign];ank=j['Foot'+suf]
    radius=float(sole0[:,1].min() if tilt>0 else sole0[:,1].max())
    about=V((0,radius,0))
    foot=tr(footmark)@rot(sign*.077)@tr(about)@rot(tilt,'X')@tr(-about)@tr(V((-ank.x,-ank.y,0)))
    foot[2][3]+=lift-float(np.min(sole0@np.array(foot[2][:3])+foot[2][3]))
    low=foot@ank
    feet[suf]=(low,foot)
    hipoffset=pelvic@(j['Thigh'+suf]-j['Hips'])
    v=hip+hipoffset-low
    bound=min(bound,low.z-hipoffset.z+sqrt(max(.05,(.832-.004)**2-v.x*v.x-v.y*v.y)))
   pre.append((f,hip,pelvic,feet,bound))
   old=Matrix.Identity(4)
   for n in ('Hips','Spine','Chest'):
    old=old@rest[n]@localpose(n,f)@rest[n].inverted()
   original_chest.append(old)
  raw=np.array([x[1] for x in pre]);cap=np.array([x[-1] for x in pre])
  weights=np.exp(-.5*(np.arange(-4,5)/1.53)**2);weights/=weights.sum()
  goal=np.array([np.convolve(np.pad(r,4,mode='edge'),weights,'valid') for r in raw.T]).T
  cap-=np.linalg.norm(goal[:,:2]-raw[:,:2],axis=1)*.43
  y=np.minimum(cap,goal[:,2]);d2=np.diff(np.eye(len(raw)),n=2,axis=0);kernel=d2.T@d2
  for _ in range(190):y=np.minimum(cap,y-.0106*((y-goal[:,2])+5.7*kernel@y))
  prev={};ankles=[]
  for ix,(f,hip,pel,feet,bound) in enumerate(pre):
   H=V((goal[ix,0],goal[ix,1],y[ix]))
   chest=original_chest[ix]
   pose={'Hips':pivot(j['Hips'],H,pel),'Chest':chest}
   pose['Spine']=pivot(j['Spine'],pose['Hips']@j['Spine'],pel.lerp(chest.to_quaternion().to_matrix().to_4x4(),.56))
   for sign,suf in [(-1,'.R'),(1,'.L')]:
    th,sh,ft=[n+suf for n in ('Thigh','Shin','Foot')]
    a=pose['Hips']@j[th];ank,foot=feet[suf]
    knee=ik(a,ank,V((sign*.08,-1,0)),(j[sh]-j[th]).length,(j[ft]-j[sh]).length)
    pose[th]=aim(th,a,knee,pel);pose[sh]=aim(sh,knee,ank,rot(sign*.05));pose[ft]=foot
    ankles.append(ank.z)
   for n,mat in pose.items():
    par=parent[n];r=rest[n]
    loc,quat,_=(r.inverted()@(pose[par].inverted() if par else Matrix.Identity(4))@mat@r).decompose()
    if n in prev and quat.dot(prev[n])<0:quat.negate()
    prev[n]=quat
    for ch,values in [('location',loc),('rotation_quaternion',quat)]:
     out.setdefault(('pose.bones["'+n+'"].'+ch),[]).append(tuple(values))
  ad=rig.animation_data;slot=ad.action_slot_handle;ad.action=ad.action.copy();ad.action_slot_handle=slot
  bag=next(bag for l in ad.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==slot)
  for curve in list(bag.fcurves):
   if curve.data_path in out:bag.fcurves.remove(curve)
  for channel,vals in out.items():
   for ix,col0 in enumerate(np.array(vals).T):
    curve=bag.fcurves.new(data_path=channel,index=ix)
    curve.keyframe_points.add(len(fs));curve.keyframe_points.foreach_set('co',np.c_[fs,col0].astype('f').ravel());curve.update()
  o['试走迁移']=True;note('STRIDE6',row[0],len(fs),step,max(ankles),np.min(y),np.max(y))
 cases={r[0]:r for r in rows}
 for ob in list(S.objects):
  label=ob.get('源位')
  if label not in cases or '六代体貌' not in ob:continue
  row=cases[label]
  if row[-1]!='近' or row[5]<.48:continue
  num=int(label.removeprefix('西次间 · ').removeprefix('门里 · ').split(' · ')[0])
  if num in (34,35,36,37,38,61,62):continue
  rig=next(p for p in ob.instance_collection.objects if p.type=='ARMATURE')
  body=next(p for p in ob.instance_collection.objects if p.get('六代部件','').startswith('六代·'))
  bake(rig,ob,body,num,row)
 C.view_layer.update()
stride6()
