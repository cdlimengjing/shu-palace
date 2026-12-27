"""Rebuild the bare wrist from the original twenty-edge MPFB seam to the animated V5 inner cuff."""
from collections import Counter
joins=[];checks=[];printing=[]
def connect(p,actor,parts,side,key=key):
 for x in actor.instance_collection.objects:
  if x.name.startswith('袖中 · 腕骨'+side):x.hide_render=True
 for m in p.modifiers:m.show_viewport=False
 p.hide_render=True
 arm=parts['卖梨人 · 全身骨架']
 fore=parts['腕与衬袖'+side]
 fs=[tuple(face.vertices) for face in p.data.polygons if max(face.vertices)<1669]
 edges=[(a,b) for face in fs for a,b in zip(face,face[1:]+face[:1])]
 count=Counter(tuple(sorted(e)) for e in edges)
 rim={a:b for a,b in edges if count[tuple(sorted((a,b)))]==1}
 assert len(rim)==20,(p.name,len(rim))
 ids=[min(rim)]
 while rim[ids[-1]]!=ids[0]:ids.append(rim[ids[-1]])
 assert len(ids)==20
 rows=6;start=1669;prev=ids
 for h in range(rows):
  idx=list(range(start+h*20,start+h*20+20))
  fs.extend((prev[(j+1)%20],prev[j],idx[j],idx[(j+1)%20]) for j in range(20))
  prev=idx
 fs.append(tuple(prev[::-1]))
 me=D.meshes.new('闭合腕掌');me.from_pydata([(0.,0.,0.)]*(start+rows*20),[],fs,shade_flat=False)
 ob=D.objects.new('接腕 '+p.name,me);S.collection.objects.link(ob)
 ob.parent=p;me.materials.append(p.material_slots[0].material)
 mod=ob.modifiers.new('皮肤','SUBSURF');mod.levels=1;mod.render_levels=1
 sub=arm.data.bones['Forearm'+side]
 w=arm.data.bones['Hand'+side].head_local
 axis=(sub.head_local-w).normalized()
 if key in ['terrace','main8','servants']:
  raw=(root/'src/ceramics.py').read_text('utf8')
  ns=globals().copy();exec(raw[raw.index('def potter_hand()'):raw.index('def potter():')],ns)
  rawv=ns['potter_hand']()[0];u=np.clip((rawv[:,1]+.009)/.038,0,1)
  trim=.046 if key=='terrace' else .058
 def adjust(g):
  q=p.evaluated_get(g);v=np.empty((len(q.data.vertices),3),'f');q.data.vertices.foreach_get('co',v.ravel())
  v=v[:start].astype(float)
  if key=='craft' and side=='.R' and S.frame_current in [15,16,18]:
   # Keep a tenth of a millimetre of clearance at the bowl's fired ridge.
   W=np.array(prop.evaluated_get(g).matrix_world.inverted()@q.matrix_world)
   X=v@W[:3,:3].T+W[:3,3]
   pad=np.exp(-np.sum(((X-[-.0805,.019,.062])/[.015,.014,.011])**2,axis=1))
   X[:,0]-=.00018*pad
   v=(X-W[:3,3])@np.linalg.inv(W[:3,:3]).T
  H=q.matrix_world.inverted()@actor.evaluated_get(g).matrix_world@fore.evaluated_get(g).matrix_world
  dst=np.array(H@(w+axis*.066))
  ax=np.array((H.to_3x3()@axis).normalized())
  pts=v[ids];center=pts.mean(0)
  if key in ['terrace','main8','servants']:
   v-=(u*u*(3-2*u)*trim)[:,None]*ax
   pts=v[ids];center=pts.mean(0)
  if key in ['terrace','main8','servants','side','courtyard']:
   H0=np.array(prop.evaluated_get(g).matrix_world.inverted()@q.matrix_world)
   X=v@H0[:3,:3].T+H0[:3,3]
   if key in ['side','courtyard']:
    z=X[:,2]
    if key=='side':
     # Turned grip and twine are thicker than the shaft.
     safe=np.interp(z,[-.159,-.147,-.103,-.063,-.050,.047,.070,.40],[.0185,.0225,.0186,.0186,.0178,.0174,.013,.013])
    else:
     safe=np.interp(z,[.42,.51,.63,.85,1.20,1.49],[.0186,.0179,.0166,.0164,.0165,.0166])
     for ht in [.478,.839,1.204,1.398]:
      safe=np.maximum(safe,.0189-.0032*np.clip((abs(z-ht-.006)-.014)/.016,0,1))
    X[:,:2]*=np.maximum(1,safe/np.maximum(np.linalg.norm(X[:,:2],axis=1),1e-6))[:,None]
   elif key!='terrace' or S.frame_current<=1102:
    # Preserve the underside grip. Pull the proximal rings behind the raised lip.
    d=X[:,1]-.1355;h=-.0095-X[:,2]
    corner=np.exp(-((d/.014)**2+(h/.014)**2))
    protect=np.clip((.223-np.abs(X[:,0]))/.005,0,1)*np.clip((rawv[:,1]+.045)/.026,0,1)
    free=np.maximum(0,(.012-d-h)*.51*corner**.72)+np.maximum(0,.0036-np.maximum(d,h))
    X[:,1]+=protect*free;X[:,2]-=protect*free
    # Hold the last row of the wrist outside the back edge even at maximum
    # pronation. Extra clearance compensates for the subdivision stencil.
    guard=np.clip((.226-abs(X[:,0]))/.008,0,1)*np.clip((X[:,1]-.050)/.046,0,1)
    d=X[:,1]-.1355;h=-.0095-X[:,2]
    band=np.exp(-((d/.016)**2+(h/.017)**2))
    t=np.clip(.5+(d-h)/.036,0,1)
    shift=np.maximum(0,.003-np.maximum(d,h))*1.89+.008*band
    X[:,1]+=guard*t*shift;X[:,2]-=guard*(1-t)*shift
   v=(X-H0[:3,3])@np.linalg.inv(H0[:3,:3]).T
   pts=v[ids];center=pts.mean(0)
  rr=pts-center
  n=np.linalg.svd(rr)[2][-1]
  if n@(center-v.mean(0))<0:n=-n
  # Position the inner cuff relative to the actual edge of the hand. The
  # forearm drives both the lining and the outer cloth with graded weights.
  armspace=q.matrix_world.inverted()@actor.evaluated_get(g).matrix_world@arm.evaluated_get(g).matrix_world
  dr=center+.058*ax+.006*n-dst
  pose=arm.evaluated_get(g).pose.bones[sub.name]
  baseM=armspace@pose.parent.matrix@sub.parent.matrix_local.inverted()@sub.matrix_local
  newloc=baseM.inverted()@(armspace@pose.head+V(dr))
  forebone=arm.pose.bones[sub.name]
  forebone.location=newloc
  forebone.keyframe_insert(data_path='location',frame=S.frame_current)
  dst+=dr
  off=dst-center;distance=np.linalg.norm(off)
  assert distance<.245,(p.name,distance,center,dst)
  new=[v]
  # Six tapered, smoothly reoriented rings meet just inside the cuff.
  radius=rr-np.outer(rr@n,n)
  for t in [.10,.26,.45,.65,.85,1.]:
   bend=t*t*(3-2*t)
   rot=np.array(V(n).rotation_difference(V(ax)).to_matrix())
   local=rr*(1-bend)+(radius@rot.T)*bend
   local*=1+.19*t
   mid=center+t*off+min(distance,.075)*t*(1-t)*((1-t)*n-t*ax)
   new.append(mid+local)
  whole=np.vstack(new)
  if key in ['main8','servants'] or (key=='terrace' and S.frame_current<=1098):
   # The new rings share the corner exclusion of the palm. A rounded 24 mm
   # corner keeps edges between sparse control vertices off the tray.
   outer=whole@H0[:3,:3].T+H0[:3,3]
   dy=outer[:,1]-.1355
   dz=-outer[:,2]-.0095
   r=np.clip((.231-np.abs(outer[:,0]))/.011,0,1)*np.clip((outer[:,1]-.064)/.027,0,1)
   reach=np.maximum(0,(.019-np.maximum(np.abs(dy-dz),.0))*.59+.0028-np.maximum(dy,dz))
   outer[:,1]+=r*reach
   outer[:,2]-=r*reach
   whole=(outer-H0[:3,3])@np.linalg.inv(H0[:3,:3]).T
  me.vertices.foreach_set('co',np.ascontiguousarray(whole,'f').ravel());me.update()
  return round(float(np.linalg.norm(dr)*1000),2)
 joins.append(adjust)
 tag={'craft':'陶肆 · 正在放下的青碗','fruit':'梨三枚 · 包纸','courtyard':'竹帚','side':'油伞','column':'所捧','library':'所捧'}.get(key,'茶盘')
 prop=next(x for x in actor.parent.children_recursive if x.type=='MESH' and x.name.removeprefix('西次间 · ').startswith(tag))
 if key not in ('main8','terrace','servants','side','courtyard'):
  checks.append((ob,prop,actor,fore,axis,w))
  return
 # Evaluate the subdivided pad, then bend the few vertices along the tray lip.
 # Transfer the final mesh without an extra smoothing pass in the renderer.
 ob.hide_render=True
 final=D.objects.new('接腕成形 '+p.name,D.meshes.new('指腹成形'))
 S.collection.objects.link(final);final.parent=p
 def drape(g):
  a=ob.evaluated_get(g);m=a.data
  if len(final.data.vertices)==0:
   final.data=D.meshes.new_from_object(a,depsgraph=g)
  T=np.asarray(prop.evaluated_get(g).matrix_world.inverted()@a.matrix_world)
  x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
  z=x@T[:3,:3].T+T[:3,3]
  if key in ['courtyard','side']:
   # Correct the slight inward rounding of the fingers after subdivision.
   h=z[:,2]
   if key=='courtyard':
    clear=np.interp(h,[.43,.57,.632,.86,1.12,1.48],[.0188,.0168,.01585,.0157,.0159,.016])
    for ht in [.478,.839,1.204,1.398]:
     clear=np.maximum(clear,.0182-.003*np.clip((abs(h-ht-.006)-.009)/.012,0,1))
   else:
    clear=np.interp(h,[-.159,-.147,-.103,-.063,-.050,.047,.070,.40],[.0185,.0225,.0186,.0186,.0175,.017,.013,.013])
   z[:,:2]*=np.maximum(1,clear/np.maximum(np.linalg.norm(z[:,:2],axis=1),1e-6))[:,None]
  elif key!='terrace' or S.frame_current<=1101:
   d=z[:,1]-.1355;h=-z[:,2]-.0095
   falloff=np.clip((.232-np.abs(z[:,0]))/.010,0,1)*np.clip((z[:,1]-.057)/.027,0,1)
   level=np.maximum(0,(.022-abs(d-h))*.52)+.002
   push=falloff*np.maximum(0,level-np.maximum(d,h))
   z[:,1]+=push;z[:,2]-=push
  x=(z-T[:3,3])@np.linalg.inv(T[:3,:3]).T
  final.data.vertices.foreach_set('co',np.ascontiguousarray(x,'f').ravel())
  final.data.update()
 printing.append(drape)
 checks.append((final,prop,actor,fore,axis,w))
def fit_wrists(i):
 g=C.evaluated_depsgraph_get()
 lengths=[fn(g) for fn in joins]
 note('SEAM MM',i,lengths)
 C.view_layer.update()
 if printing:
  g=C.evaluated_depsgraph_get()
  for fn in printing:fn(g)
  C.view_layer.update()
