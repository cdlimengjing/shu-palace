"""A forward crease that opens over the two knees as the attendant lowers the tray.
Validate in the local space of the pleated robe on every projected frame."""
from mathutils.bvhtree import BVHTree
def check_service_cloth():
 owner=D.objects['63 · 榭下奉茶']
 robe=next(o for o in owner.children if o.name.startswith('衣裾'))
 legs=[o for o in owner.children if o.name.startswith(('衣纹 · shin','衣纹 · thigh'))]
 assert len(legs)==4
 keys=robe.data.shape_keys
 assert keys.use_relative
 def curves(ob):
  anim=ob.animation_data
  assert anim
  bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
  return {(c.data_path,c.array_index):c for c in bag.fcurves}
 anim={o:curves(o) for o in [robe,*legs,keys]}
 def local(ob,t):
  def v(s):
   return [anim[ob][s,i].evaluate(t) if (s,i) in anim[ob] else q for i,q in enumerate(getattr(ob,s))]
  q=Quaternion(v('rotation_quaternion')) if ob.rotation_mode=='QUATERNION' else Euler(v('rotation_euler')).to_quaternion()
  return Matrix.LocRotScale(V(v('location')),q.normalized(),V(v('scale')))
 def coords(meshdata):
  a=np.empty(3*len(meshdata),'f')
  meshdata.foreach_get('co',a)
  return a.reshape(-1,3)
 def faces(mesh):
  return [tuple(p.vertices) for p in mesh.polygons]
 base=coords(keys.key_blocks[0].data)
 poses=[(coords(k.data)-base,anim[keys].get((k.path_from_id('value'),0)),k.value) for k in list(keys.key_blocks)[1:]]
 # Transfer load down an oblique panel from waist to hem. Keep the open bottom and original pleats.
 x,y,z=base.T
 middle=np.exp(-((z+.382)/.198)**2)
 panel=np.clip((-.006-y)/.137,0,1)
 panel=panel*panel*(3-2*panel)
 peak=np.exp(-((np.sqrt(.001+x*x)-.106)/.071)**2)
 shift=np.zeros_like(base)
 shift[:,1]=-panel*(.052+.029*peak)*middle
 shift[:,2]=.014*middle*panel
 shift[:,0]=.012*np.tanh(10*x)*middle*panel
 legdata=[(ob,coords(ob.data.vertices),faces(ob.data)) for ob in legs]
 dressfaces=faces(robe.data)
 def smooth(t):
  a=np.clip(t,0.,1.)
  return a*a*(3-2*a)
 memory=[]
 for f in range(1002,1141):
  p=base.copy()
  for delta,curve,value in poses:
   p+=delta*(curve.evaluate(f) if curve else value)
  trans=local(robe,f).inverted()
  vs=[];fs=[]
  for ob,arr,polys in legdata:
   mx=np.asarray(trans@local(ob,f))
   ps=arr@mx[:3,:3].T+mx[:3,3]
   offset=len(vs)
   # Ends below the hem are uncovered by design.
   fs.extend([tuple(a+offset for a in poly) for poly in polys if np.max(ps[list(poly),2])>-.587])
   vs.extend(ps.tolist())
  bv=BVHTree.FromPolygons(vs,fs)
  def hits(pos):
   q=BVHTree.FromPolygons(pos.tolist(),dressfaces)
   return len(q.overlap(bv))
  amount=float(.182+.818*(smooth((f-1048.)/31)-smooth((f-1096.)/32)))
  a=hits(p)
  b=hits(p+shift*amount)
  memory.append([f,amount,a,b])
 note('PANEL',len(memory),'occluded',sum(a>0 for f,u,a,d in memory),'after',[(f,d) for f,u,a,d in memory if d][:12])
 if any(d for f,u,a,d in memory):raise AssertionError('drape still needs adjustment')
 key=robe.shape_key_add(name='俯身 · 褶随膝展',from_mix=False)
 key.data.foreach_set('co',(base+shift).ravel())
 for f,u,a,d in memory:
  key.value=u
  key.keyframe_insert(data_path='value',frame=f)
 for md in robe.modifiers:
  if md.type=='SUBSURF':md.render_levels=2
 p=root/'records/tea_pleats.json'
 p.write_text(json.dumps(dict(actor=owner.name,mesh=robe.name,domain='raw leg triangles above -0.587m in skirt space',first=1009,last=1128,columns=['frame','weight','sourceIntersectionPairs','correctedIntersectionPairs'],timeline=memory),ensure_ascii=False),encoding='utf8')
check_service_cloth()
