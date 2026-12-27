"""Folds tied to garment coordinates. Bias at the knee follows the planted step."""
def folded():
 def read(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2*t)
 def sus(o,n):
  m=next((v for v in o.modifiers if v.type=='SUBSURF'),None)
  if not m:m=o.modifiers.new('丝绵 · 细分','SUBSURF')
  m.render_levels=max(m.render_levels,n)
 def shader(o,damp):
  for i,m in enumerate(list(o.data.materials)):
   if '布匹' not in m.name:continue
   mod=m.copy();o.data.materials[i]=mod
   t=Shader('',tree=mod.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   old=t.bs.inputs['Base Color'].links[0].from_socket
   attr=t.add('Attribute');attr.attribute_name='经纬无漂移'
   pt=attr.outputs['Vector'];x,y,z=t.split(pt)
   blot=t.noise(pt,8.7,4.27,.618,.51)
   grain=t.noise(t.vec('MULTIPLY',pt,(1.,1.,.51)),94.1,3.8,.72,.24)
   fleck=t.noise(pt,712,2.7,.67,.035)
   uneven=t.mix(1.,old,t.remap(blot,.21,.78,.586,1.08),'MULTIPLY')
   if damp:
    stain=t.remap(t.op('ADD',z,t.op('MULTIPLY',grain,.051)),-.62,-.486,.614,0.,True)
    uneven=t.mix(stain,uneven,'242821')
   t.set('Base Color',t.mix(1.,uneven,t.remap(fleck,.22,.756,.822,1.074),'MULTIPLY'))
   t.set('Roughness',t.remap(blot,.212,.772,.62,.86))
   t.set('Sheen Weight',.174);t.set('Sheen Roughness',.591)
 def attr(o,xyz):
  at=o.data.attributes.get('经纬无漂移') or o.data.attributes.new('经纬无漂移','FLOAT_VECTOR','POINT')
  at.data.foreach_set('vector',np.ascontiguousarray(xyz,dtype='f').ravel())
 def hem(o):
  me=o.data;keys=me.shape_keys.key_blocks
  p=read(keys[0].data);attr(o,p)
  u=np.arctan2(p[:,0],-p[:,1])
  v=np.clip((.091-p[:,2])/(.091-p[:,2].min()),0,1)
  # A few long pleats fall from the waist. Knots and creases are bounded in material space.
  t=np.sin(u*2.7+.23)*np.cos(3*u)
  for num,k in enumerate(keys):
   q=read(k.data)
   phase=(num-1)*.201
   flutter=np.sin(phase-3.8*v+.62*t)+.33*np.cos(phase*1.82-3.3*v+u*3)
   line=10*u+1.16*np.sin(3*u+v)+.615*np.cos(6*u-1.6*v)+.31*t+.93*v+.42*v*flutter
   h=(.0136*np.cos(line)+.0065*np.sin(2*line+.53)+.0041*np.sin(7*u+v*5.7))
   h+=(.0021+.0041*(1.-v))*np.sin(43*v+3.*np.sin(2*u)+.72*flutter+.37*np.sin(8*u))
   h*=smooth(v/.32)*(.852+.34*v)
   # Angle-based radial deformation. The small extents preserve the underlying leg clearance.
   q[:,0]+=np.sin(u)*h+.0086*v*v*flutter
   q[:,1]-=np.cos(u)*h+.0072*v*v*np.sin(phase-2.8*v)
   q[:,2]+=.0111*v*v*np.sin(2.24*phase+u*2.0)+.004*v*np.sin(13*u+.88*flutter)
   send(k.data,q)
  sus(o,2);shader(o,True);me.update();note('CLOTH',o.name,len(keys),len(p))
 def sleeve(o,side):
  me=o.data;keys=me.shape_keys.key_blocks if me.shape_keys else []
  saved=read(keys[0].data if keys else me.vertices);attr(o,saved)
  if len(saved)%16:return
  n=32 if len(saved)%32==0 else 16
  r=len(saved)//n
  if r<15 or r>104:return
  u=np.tile(np.linspace(0,tau,n,endpoint=False),r)
  v=np.repeat(np.linspace(0,1,r),n)
  wave=np.sin(7*u+.732*side+5.33*v+.26*np.sin(4*u))
  elbow=np.exp(-((v-.52)/.173)**2)
  weights=smooth(v/.15)*(1-smooth((v-.84)/.12))
  # Fold the material radially around each animated arm section, including the lining.
  for ki,k in enumerate([me.vertices]+[q.data for q in keys]):
   q=read(k)
   a=q.reshape(r,n,3)
   radial=q-np.repeat(a.mean(axis=1),n,axis=0)
   scale=.053*wave+.094*elbow*np.cos(73*v+1.69*np.sin(u*2.)+.22*np.sin(ki*.24))
   scale+=.0237*np.cos(12*u+4.1*v+.37*side)
   q+=radial*(scale*weights)[:,None]
   # Drop the shoulder line gently into the sleeve rather than a round raised cap.
   if ki>=2 and key=='fruit' and 'tailored' not in args:
    top=1.-smooth((v-.027)/.32)
    q[:,0]-=side*(.015+.003*side)*top
    q[:,2]-=top*(.011+.0027*side)
    q-=radial*(top*(.085+.039*np.cos(4*u-.34)))[:,None]
   send(k,q)
  sus(o,2);shader(o,False);me.update()
  note('SLEEVE',o.name,r,n,len(keys))
 actorname={'column':'58 · 捧卷过廊','fruit':'05 · 果摊主人'}
 if key in ('market','bridge','side','servants','main8'):
  # Use only meshes with animated section rings and an independent datablock.
  prior={'market':[1,2,7,8,9],'bridge':[1,2,7,8,9],'side':[34,35,36,37,38],'servants':[61,62],'main8':[60]}[key]
  for number in prior:
   root0=next((it for it in S.objects if it.name.startswith('%02d · '%number) and it.type=='EMPTY'),None)
   if not root0:continue
   # Shape the trousers beneath a short coat. Keep the fullness at the knee,
   # and avoid a bent upper thigh punching through the front folds on toe-off.
   skirt0=next((ob for ob in root0.children if ob.name.startswith('衣裾')),None)
   if skirt0 and 'ease' in args:
    length=-min(v.co.z for v in skirt0.data.vertices)
    if length<.4:
     for leg0 in root0.children:
      if not leg0.name.startswith('衣纹 · thigh'):continue
      if leg0.data.users>1:leg0.data=leg0.data.copy()
      q=read(leg0.data.vertices)
      restore=smooth((q[:,2]-(length*.69-.025))/.143)
      q[:,0]*=.529+.471*restore;q[:,1]*=.463+.537*restore
      send(leg0.data.vertices,q);leg0.data.update()
     # Leave some ease in the lower half of the overcoat.
     for kk in skirt0.data.shape_keys.key_blocks:
      q=read(kk.data);v=smooth((.065-q[:,2])/.22)
      q[:,0]*=1.+.054*v;q[:,1]*=1.+.073*v
      send(kk.data,q)
     note('TROUSERS',number,length)
   for ob in root0.children_recursive:
    if ob.type!='MESH' or ob.hide_render or ob.data.users>1:continue
    if ob.name.startswith('衣裾') and ob.data.shape_keys and len(ob.data.shape_keys.key_blocks)>10 and min(v.co.z for v in ob.data.vertices)<-.43:hem(ob)
    if ob.name.startswith('通袖') and ob.data.shape_keys:sleeve(ob,1 if '左' in ob.name else -1)
 if key=='library':
  for o in D.objects['西次间 · 58 · 捧卷过廊'].children_recursive:
   if o.type!='MESH' or o.hide_render:continue
   if o.name.startswith('西次间 · 衣裾'):hem(o)
   if o.name.startswith('西次间 · 通袖'):sleeve(o,1 if '左' in o.name else -1)
 if key in actorname:
  parent=D.objects[actorname[key]]
  for o in parent.children_recursive:
   if o.type!='MESH':continue
   if o.name.startswith('衣裾') and key=='column':hem(o)
   if o.name.startswith('通袖'):sleeve(o,1 if '左' in o.name else -1)
folded()
