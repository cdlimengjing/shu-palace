"""Opening city shot. Rebuild crowd lifetimes and world-space paths in a disposable render session."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'pear5_city.py').read_text('utf8').split('def shoot(key,items):')[0],'city_setup','exec'),globals())
import collections,shutil
key='street'
_,name,n,start,number=takes[key][:5]
stop=start+n-1
assert (start,stop)==(1251,1382)
out=root/dest/key;out.mkdir(parents=True,exist_ok=True)
cam=D.objects['镜 · street'];S.camera=cam;setprofile(key,number,'street')
S.render.simplify_subdivision_render=1;S.render.use_motion_blur=False
S.cycles.texture_limit_render='256'
S.cycles.denoising_use_gpu=False;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.debug_use_compact_bvh=True
S.render.image_settings.compression=28
S.render.use_persistent_data='flush' not in args
def curves(o):
 ad=o.animation_data
 if not ad or not ad.action:return {}
 return {(fc.data_path,fc.array_index):fc for la in ad.action.layers for st in la.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves}
def disable(o):
 if ('hide_render',0) in curves(o):o.animation_data_clear()
 o.hide_render=True;o.hide_viewport=True
for label in hidden:
 disable(D.objects[label])
# Original positions remain authoritative for valid trajectories. Screen-space
# visibility cannot make an action authored for another camera valid.
active=[];expired=[];oldprops=[];prototypes={}
for label,inst,coll,lo,hi,speed,rate,lod in rows:
 o=D.objects[inst]
 if lod=='远' and rate>0:
  prototypes[round(rate*100),int(o['相位'])]=o.instance_collection
 if lod!='远' or lo>start or hi<stop:
  expired.append(label);disable(o)
  if lod!='远':
   for k in D.objects[label].children_recursive:
    if k.type in ('MESH','CURVE','CURVES') and k.name not in hidden:
     disable(k);oldprops.append(k.name)
  continue
 active.append((label,o,rate))
note('VALID',len(active),'OFF CLOCK',len(expired),'SEPARATE PROPS',len(oldprops))
frames=np.arange(start,stop+1)
seconds=np.arange(n)/24
traffic={};traces={};stalls=[];subjects={}
def stream(label,x,y,z):
 xy=np.column_stack([x,y])
 traces[label]=np.column_stack([x,y,z])
 if np.min(y)<-200 and np.max(y)>-326 and np.min(abs(x))<54:
  traffic[label]=xy
for label,o,rate in active:
 f=curves(o)
 if label.startswith(('行路','临铺')):
  p=np.array([[f['location',k].evaluate(int(t)) for k in range(3)] for t in frames])
  if label.startswith('行路'):
   assert rate>0 and not any(f['hide_render',0].evaluate(int(t))>.5 for t in frames)
   # Remove the old torso's bob on the contact plane, the V5 hips already move.
   x,y,z=p.T
   if -237<y[0]<-206 and 15<abs(x[0])<21:level=.564
   elif -247<y[0]<-242 and abs(x[0])<22:level=.020
   elif -289<y[0]<-248 and abs(x[0])<14:level=.018
   else:level=float(z.mean())
   o.animation_data_clear()
   o.location=p[0];o.location.z=level
   d=p[-1]-p[0];o.rotation_euler=(0,0,atan2(d[0],-d[1]));o.hide_render=False
   for j in (0,n-1):
    o.location=(x[j],y[j],level);o.keyframe_insert(data_path='location',frame=int(frames[j]))
   for fc in curves(o).values():
    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
   stream(label,np.linspace(x[0],x[-1],n),np.linspace(y[0],y[-1],n),np.full(n,level))
  else:
   stream(label,*p.T);stalls.append(o)
  subjects[label]=o
# Shape the bridge and forecourt traffic. The middle span is left to ceremonial passage.
new=[];clearance=[];rejected=[]
def lanes(zone,items):
 for x,y,dx,dy,rate in items:
  idx=len(new)+len(rejected)
  rate=int(rate)
  sc=[.970,1.022,.925,.984,.948,.993,.915,1.032,.961][idx%9]
  phase=(idx*3+idx//4)%4
  speed=rate*.01*sc
  norm=hypot(dx,dy);dx/=norm;dy/=norm
  a=atan2(dx,-dy)
  s=seconds*speed
  xx=x+dx*s;yy=y+dy*s
  path=np.column_stack([xx,yy])
  separation,other=min((float(np.linalg.norm(path-v,axis=1).min()),k) for k,v in traffic.items())
  stone=min(float(np.hypot(np.maximum(abs(abs(xx)-cx)-w,0),np.maximum(abs(yy-cy)-h,0)).min())for cx,cy,w,h in ((13.664,-252.91,1.126,1.083),(12.47,-248.732,1.081,1.372)))
  if separation<.83 or stone<.49:
   rejected.append((idx,other,separation,stone));continue
  label='片头 · '+zone+' %02d'%idx
  z=.564 if zone=='侧桥' else .020 if abs(x)<22 else .037
  pair=min(prototypes,key=lambda k:abs(k[0]-rate)*10+int(k[1]!=phase)*2+abs(k[1]-phase))
  sc*=rate/pair[0]
  o=D.objects.new(label,None);S.collection.objects.link(o)
  o.instance_type='COLLECTION';o.instance_collection=prototypes[pair]
  o.rotation_euler=(0,0,a);o.scale=(sc,)*3
  for j in (0,n-1):
   o.location=(xx[j],yy[j],z);o.keyframe_insert(data_path='location',frame=int(frames[j]))
  for fc in curves(o).values():
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
  stream(label,xx,yy,np.full(n,z));new.append(label);subjects[label]=o
  clearance.append(dict(name=label,closest=other,spacing=separation,stone=stone,velocity=speed,rig=o.instance_collection.name))
lanes('横街',[
 (-6.2,-246.57,1,.019,110),(-4.9,-246.30,1,.011,115),(-1.9,-246.56,1,-.027,125),
 (4.4,-246.37,1,.012,105),(3.1,-246.44,1,.009,100),(9.75,-246.44,1,-.016,125),
 (16.15,-246.41,1,.011,105),(17.65,-246.46,1,-.015,110),(21.2,-246.38,1,.02,100),
 (24.5,-245.49,-1,.014,110),(26.3,-245.33,-1,-.013,105),
 (20.8,-243.11,-1,-.027,95),(18.9,-243.15,-1,-.013,100),(14.6,-243.1,-1,.011,120),
 (7.4,-243.08,-1,.01,115),(6.1,-243.14,-1,.023,110),(-6.3,-243.16,-1,.025,90),
 (-13.33,-246.49,1,-.016,105),(-14.63,-246.36,1,-.012,110),(-21.7,-246.43,1,-.01,90),
 (33.4,-245.34,-1,-.017,100),(35.2,-245.41,-1,.009,105),(42.5,-246.43,1,.019,125)])
lanes('侧桥',[(19.64,-211.35,-.025,-1,125),(18.5,-212.29,.018,-1,110),(17.36,-235.44,-.009,1,125),
 (16.16,-233.91,.042,1,110),(18.93,-226.05,.011,-1,105),(17.94,-226.69,-.023,-1,105),
 (-19.8,-231.5,.008,1,115),(-19.1,-227.36,.018,1,110),(-16.09,-217.75,.019,-1,120),
 (-17.32,-215.45,.02,-1,100),(-19.68,-219.88,-.023,1,100)])
lanes('府前',[
 (-18.7,-251.9,.85,.67,110),(-19.65,-252.58,.85,.69,105),(-9.13,-256.35,-.246,1,110),
 (-7.36,-254.11,-.27,1,100),(-10.14,-259.65,1,.47,115),(-13.33,-258.18,.97,.56,120),
 (16.66,-247.97,.1,-1,115),(17.8,-248.46,.11,-1,120),(20.87,-251.21,-.81,.42,110),
 (9.89,-248.17,-.16,-1,120),(8.62,-249.25,-.2,-1,115),(10.58,-255.4,-.01,1,115),
 (1.20,-250.62,-1,.21,120),(-.39,-250.48,-1,.15,115),(-5.41,-248.21,1,-.42,110),
 (6.4,-256.18,-.97,.42,115),(5.4,-256.82,-.97,.46,110),(-3.43,-252.83,1,.113,125)])
note('INSERT',collections.Counter(k.split()[2] for k in new),'reject',rejected)
assert len(new)>=30
# Give the pairs under the awnings asynchronous looks and weight transfer.
for j,o in enumerate(stalls):
 offset=j*2.236
 for t in range(0,n+6,5):
  h=.5+.5*cos(.065*t+offset)
  o.delta_rotation_euler=(.077*h,.018*sin(t*.097+offset),.27*sin(t*.048+offset))
  o.keyframe_insert(data_path='delta_rotation_euler',frame=start+t)
# Hide unneeded proxy objects in the interactive dependency graph only for this process.
for ob in S.objects:
 if ob.hide_render and ob.type=='MESH' and not ob.animation_data and not ob.children and not ob.hide_viewport:ob.hide_viewport=True
cams=[]
for i in [1,34,67,100,n]:
 S.frame_set(start+i-1);S.camera=cam
 cams.append(np.asarray(cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()))
obs=[o for o in S.objects if o.type=='MESH' and not o.hide_render and not o.parent and not o.animation_data and cats.get(o,'')[:2] in ('14','16','17','50','41','44','46','51','52','53','54','60','61','62') and o.instance_type!='COLLECTION']
if obs:
 pts=np.stack([np.asarray(o.bound_box)for o in obs]);mats=np.stack([np.asarray(o.matrix_world) for o in obs])
 pts=np.concatenate([pts,np.ones((*pts.shape[:2],1))],axis=2)@mats.transpose(0,2,1)
 ok=np.zeros(len(obs),bool)
 for cp in cams:
  proj=pts@cp.T;u,v,_,w=proj.transpose(2,0,1);ext=1.38*w+45
  ok|=(w.max(1)>-18)&((u+ext).max(1)>0)&((v+ext).max(1)>0)&((u-ext).min(1)<0)&((v-ext).min(1)<0)
 for o,visible in zip(obs,ok):
  if not visible:o.hide_render=True;o.hide_viewport=True
 note('CULL',len(obs),int(sum(~ok)))
# Validate all planned trajectories before printing. Include shoulder clearance.
focus=[k for k,v in traffic.items() if -291<v[0,1]<-203 and abs(v[0,0])<28 and not k.startswith('临铺')]
pairs=[]
for i,k in enumerate(focus):
 for l in focus[:i]:
  gap=np.linalg.norm(traffic[k]-traffic[l],axis=1)
  pairs.append((float(gap.min()),k,l,int(gap.argmin()+1)))
pairs.sort()
travel={k:round(float(np.linalg.norm(traffic[k][120]-traffic[k][96])),3) for k in focus}
note('FOCUS',len(focus),min(travel.values()),max(travel.values()),'SPACING',pairs[:4])
assert min(travel.values())>.43 and pairs[0][0]>.60
(out.parent/'plan.json').write_text(json.dumps(dict(route=clearance,actors=focus,walk_m_4s_5s=travel,minimum=pairs[:12],expired=expired,retired_props=oldprops),ensure_ascii=False,indent=1),encoding='utf8')
order=[97,121,109,1,66,132,103,115]+list(range(1,n+1))
if 'audit' in args:order=[]
for i in dict.fromkeys(order):
 path=out/f'{i:04d}.png'
 if path.exists() and path.stat().st_size>200000 and path.read_bytes()[-8:]==b'IEND\xaeB\x60\x82':continue
 assert shutil.disk_usage(out).free>3*1024**3
 S.frame_set(start+i-1);S.camera=cam
 M=cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()
 check={}
 for label in focus:
  o=subjects[label];pt=o.matrix_world.translation
  assert not o.hide_render and np.linalg.norm(np.array(pt)-traces[label][i-1])<.001
  foot=M@pt.to_4d();head=M@(pt+V((0,0,1.69*o.scale.x))).to_4d()
  rig=next(r for r in o.instance_collection.objects if r.type=='ARMATURE')
  toe=rig.pose.bones['Foot.R'].head
  check[label]=[round(q,5) for q in (*pt,960*(1+foot.x/foot.w),540*(1-foot.y/foot.w),960*(1+head.x/head.w),540*(1-head.y/head.w),*toe)]
 with (out.parent/'poses.jsonl').open('a',encoding='utf8') as fp:
  fp.write(json.dumps(dict(frame=i,projection=np.array(M).tolist(),people=check),ensure_ascii=False)+'\n')
 S.render.filepath=str(path)
 b.ops.render.render(write_still=True)
 note('PRINT',i)
note('FINISHED',len(list(out.glob('*.png'))))
