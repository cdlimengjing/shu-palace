"""Sight lines measured from each corneal centre. All coordinates in metres.
The lid follows the change of elevation, not the lateral saccade. The two eyes
fixate the same point. Shape coefficients are compacted together over the shot."""
def eyeline():
 pref='西次间 · ' if key=='library' else ''
 vendor=key=='fruit'
 maid=key=='terrace'
 h=D.objects[pref+'面 · '+('榭下奉茶' if maid else '果摊主人' if vendor else '捧卷过廊')]
 me=h.data
 def read(d):
  p=np.empty(len(d)*3,'f');d.foreach_get('co',p);return p.reshape(-1,3).astype(float)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 keys=me.shape_keys.key_blocks
 base=read(keys[0].data)
 regions=np.zeros(len(base),'i')
 for face in me.polygons:
  tag=me.materials[face.material_index].name
  for i,name in enumerate(('虹膜','眼白','面色','唇色','眉睫','鬓发'),1):
   if name in tag:regions[list(face.vertices)]=i;break
 x,y,z=base.T
 iris=regions==1;flesh=(regions==3)|(regions==4)
 assert iris.sum()==124,(iris.sum(),[m.name for m in me.materials])
 def ease(x):
  x=np.clip(x,0.,1.);return x*x*(3-2*x)
 def soft(u,v,w,d):return np.exp(-((np.abs(x)-u)/w)**2-((z-v)/d)**2)*ease((-.044-y)/.036)*flesh
 unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
 first=take[3];end=first+take[2]-1
 times=list(range(first-3,end+4))
 heads=[]
 for side in (-1,1):
  eye=base[(regions==2)&(x*side>0)].mean(0)
  ids=np.flatnonzero(iris&(x*side>0));glint=base[ids].mean(0)
  raw=(base[ids]-glint)*[1.024,.853,1.027]+[0,-.01156,0]
  heads.append((eye,ids,raw))
 # Retain eyelid and cheek animation. Retire translations applied in older poses.
 shift=np.zeros_like(base)
 if vendor:
  # Flesh settles under the zygoma, hollows toward the corners of the jaw.
  # Keep the attachment at the brow, mustache, tear line, and base of the ear.
  cheek=soft(.051,-.052,.026,.027)
  mass=soft(.051,-.031,.021,.017)
  jaw=soft(.042,-.082,.028,.018)
  wing=soft(.013,-.046,.009,.009)
  fold=soft(.021,-.059,.012,.021)*np.exp(-((abs(x)-(.014-.482*(z+.046)))/.0048)**2)
  shift[:,0]=np.sign(x)*(-.0038*cheek-.0025*jaw+.0006*mass+.00091*wing)
  shift[:,1]=.00403*cheek+.0022*jaw-.00086*mass+.00143*fold-.00105*wing
  shift[:,2]=-.0017*cheek+.00082*wing+.00089*np.sign(x)*soft(.019,-.074,.013,.012)
  # A few broken eyebrow hairs end high. Keep the brow bulk below them.
  brow=(regions==6)&(z>.008)&(z<.023)&(y<-.076)&(abs(x)<.058)
  shift[brow,2]=-.196*(z[brow]-.0159)+.00072*np.sin(x[brow]*183.)+.00064*np.sign(x[brow])
 else:
  shift[:,1]+=.00157*soft(.047,-.053,.023,.022)-.0008*soft(.034,-.025,.024,.016)
  shift[:,2]+=.0006*np.sign(x)*soft(.019,-.074,.015,.013)
  shift[:,0]+=.0016*np.sign(x)*soft(.038,-.086,.024,.017)
 # Reduce the area light reflected by the cornea. Preserve a point of light from the street.
 for m in me.materials:
  if '虹膜' in m.name or '眼白' in m.name:
   bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
   bs.inputs['Specular IOR Level'].default_value=.232 if '虹膜' in m.name else .17
   bs.inputs['Coat Weight'].default_value=.48 if '虹膜' in m.name else .283
   bs.inputs['Coat Roughness'].default_value=.107
   bs.inputs['Roughness'].default_value=.17 if '虹膜' in m.name else .292
 for data in [me.vertices]+[k.data for k in keys]:
  q=read(data)+shift
  for eye,ids,raw in heads:q[ids]=eye+raw
  send(data,q)
 base=read(keys[0].data)
 aim=[]
 def sm(a,b,f):return ease((f-a)/(b-a))
 def ramp(k,t):return float(np.interp(t,[s[0] for s in k],[s[1] for s in k]))
 def curve(ob,prop='location'):
  ad=ob.animation_data
  if not ad or not ad.action:return {}
  return {fc.array_index:fc for l in ad.action.layers for st in l.strips for ch in st.channelbags if ch.slot_handle==ad.action_slot_handle for fc in ch.fcurves if fc.data_path==prop}
 tracks={}
 def globalmat(o,t):
  if not o:return Matrix.Identity(4)
  def vec(p):
   q=tracks.setdefault((o,p),curve(o,p)) if (o,p) not in tracks else tracks[o,p]
   return V([q[i].evaluate(t) if i in q else v for i,v in enumerate(getattr(o,p))])
  rot=Quaternion(vec('rotation_quaternion')) if o.rotation_mode=='QUATERNION' else Euler(vec('rotation_euler')).to_quaternion()
  return globalmat(o.parent,t)@o.matrix_parent_inverse@Matrix.LocRotScale(vec('location'),rot,vec('scale'))
 if vendor:other=D.objects['面 · 问价'];item=D.objects['梨三枚 · 包纸']
 if maid:
  item=next(o for o in D.objects['63 · 榭下奉茶'].children if o.name.startswith('茶盘'))
  # The wet bridge is only about 29 degrees west of south. The original nod
  # looked beyond the returning attendants. Initiate the glance before turning.
  rot=curve(h,'rotation_euler')
  poses=np.array([[rot[i].evaluate(f) for i in range(3)] for f in times])
  for f,r in zip(times,poses):
   r[2]+=.466*(sm(1018.9,1032.8,f)-sm(1037.1,1073.3,f))+.024*(sm(1015,1018,f)-sm(1018,1025,f))
   r[0]+=.087*(1.-sm(1018,1027,f))-.04*(sm(1026,1033,f)-sm(1037,1052,f))+.081*(sm(1039,1057,f)-sm(1061,1089,f))
   r[1]+=.019*(sm(1020,1028,f)-sm(1030,1046,f))
   put(h,f,None,tuple(r))
 centers=[];samples=[];checks=[]
 for f in times:
  world=globalmat(h,f);inv=world.inverted()
  if vendor:
   # Eyes come up first. After checking the parcel, the vendor holds on one eye,
   # then the other as his chin falls. No looping oscillation.
   p=np.array(inv@globalmat(item,f)@V((.012,-.041,.144)))
   eyeoffset=-.021+.042*sm(82.,84.,f)-.02*sm(102,105,f)
   face=np.array(inv@globalmat(other,f)@V((eyeoffset,-.079,.001)))
   switch=sm(65.3,70.6,f)
   focus=p*(1.-switch)+switch*face
  elif maid:
   # Tray -> approaching party -> landing place. Interpolate angles rather
   # than distances so the distant moving target cannot pull the eyes early.
   bridge=np.asarray(inv@V((147.277,261.06+.024*(f-1028),2.667-.0117*(f-1028))))
   pot=np.asarray(inv@globalmat(item,f)@V((.097-.063*sm(1009,1018,f),-.029,.064)))
   surface=np.asarray(inv@globalmat(item.parent,f)@V((.049,-.68,.806)))
   near=pot+(surface-pot)*sm(1038,1051,f)
   u=sm(1015.64,1019.3,f)-sm(1038.7,1042.7,f)
   direction=unit(unit(near)*(1-u)+unit(bridge)*u)
   distance=1./((1.-u)/max(np.linalg.norm(near),.301)+u/np.linalg.norm(bridge))
   focus=direction*distance
  else:
   # Along the corridor he looks through a doorway, then back to the paving
   # just ahead. Wall and desk cameras share the same eye choreography.
   u=sm(780,784,f)-sm(802,806,f)
   if key=='library':u=sm(771,777,f)-sm(805,809,f)
   target=V((1.,0.,0.)) if key=='column' else world.to_quaternion()@V((0,-1.,0))
   direction=np.asarray(inv.to_quaternion()@target).copy()
   direction[1]=min(-.58,direction[1])
   gaze=np.array([.047+.201*u-.127*sm(839,842,f),-.976,-.158+.118*u-.041*sm(815,823,f)])
   if key=='column':
    gaze[0]+=.36*direction[0]*(1.-u);gaze[2]+=.31*direction[2]
   focus=gaze*2.5
  dst=base[iris].copy()
  arcs=[];offset=0
  for eye,ids,raw in heads:
   d=unit(focus-eye)
   pan=atan2(d[0],-d[1]);tilt=asin(d[2])
   tilt=np.clip(tilt,-.419 if maid else -.431 if vendor else -.23,.154 if maid else .143 if vendor else .196)
   pan=np.clip(pan,-.302,.302)
   # Eye fibres are slightly lower than the mathematical centre of the aperture.
   tilt-=.037 if vendor else .028
   rot=Euler((-tilt,0.,pan),'XYZ').to_matrix()
   dst[offset:offset+len(ids)]=eye+raw@np.array(rot).T
   offset+=len(ids);arcs.append([pan,tilt])
  samples.append((dst-base[iris]).flatten())
  checks.append([f,np.round(np.degrees(arcs),3).tolist(),np.round(focus,4).tolist()])
  centers.append(np.mean(arcs,axis=0))
 # Relative keys are a linear basis of rotations sampled at actual 24 fps.
 # Keep the coefficients within the Blender shape-key range at subframes.
 yy=np.array(samples)
 u,s,v=np.linalg.svd(yy,full_matrices=False)
 n=max(1,int((s>2e-6).sum()))
 error=float(abs((u[:,:n]*s[:n])@v[:n]-yy).max())
 note('SIGHT',key,len(times),'vectors',n,'error um',round(error*1e6,3))
 assert error<1.5e-6
 def new(title,by,values):
  k=h.shape_key_add(name=title,from_mix=False);k.slider_min=-2.;k.slider_max=2.
  send(k.data,base+by)
  for t,r in zip(times,values):
   k.value=float(r);k.keyframe_insert(data_path='value',frame=t)
 for i in range(n):
  coeff=u[:,i]*s[i];peak=max(.00001,abs(coeff).max())
  delta=np.zeros_like(base);delta[iris]=v[i].reshape(-1,3)*peak
  new('聚焦 · %02d'%i,delta,coeff/peak)
 # Light squint in the lower lid. Upper lids track vertical rotation.
 high=soft(.030,.0035,.015,.005)
 low=soft(.031,-.007,.014,.006)
 w=np.zeros_like(base);w[:,2]=.00146*high+.00035*low
 w[:,1]=-.00047*high
 new('聚焦 · 眼睑',w,[np.clip((r[1]+.06)/.38,-1.,.72) for r in centers])
 w=np.zeros_like(base);w[:,2]=.00133*low+.0015*soft(.042,-.029,.025,.02)-.00068*high
 w[:,1]=-.00162*soft(.041,-.028,.018,.02)-.00039*low
 if maid:
  w[:,2]+=(.00162+.00072*np.sign(x))*soft(.019,-.072,.009,.009)
  w[:,0]+=.00089*np.sign(x)*soft(.021,-.074,.013,.012)
  w[:,1]+=.00082*soft(.024,-.075,.012,.012)
 if vendor:
  # The left corner moves a fraction earlier than the right.
  w[:,2]+=(.00207+.00096*np.sign(x))*soft(.019,-.076,.012,.009)
  w[:,0]+=.00182*np.sign(x)*soft(.021,-.076,.011,.008)
  w[:,1]+=.0013*soft(.024,-.075,.012,.012)
 new('聚焦 · 眼下含笑',w,[(.63*sm(1022,1035,f)-.47*sm(1039,1058,f)) if maid else .84*sm(71.,88.,f)-.30*sm(92.,106.,f) if vendor else .31*(sm(775,788,f)-sm(801,819,f)) for f in times])
 ad=me.shape_keys.animation_data
 for layer in ad.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    if bag.slot_handle!=ad.action_slot_handle:continue
    for fc in bag.fcurves:
     if '聚焦 · ' in fc.data_path:
      for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 me.update()
 (out/'eyeline.json').write_text(json.dumps(dict(shot=key,fitMaxUm=error*1.e6,angles=checks)))
eyeline()
