"""One foot set ahead of the other to reach the stones. Refit the trousers and the
leg bindings to the new knee, preserving the existing woven ridges and hips."""
def step(ctx):
 actor=ctx['actor'];height=ctx['height'];world=ctx['world'];iv=ctx['iv'];coords=ctx['coords']
 group(actor.users_collection[0].name)
 def select(prefix):return sorted([o for o in actor.children if o.name.startswith(prefix)],key=lambda o:o.name)
 code=(root/'src/actors.py').read_text('utf8');ns=globals().copy();exec(code[code.index('def twojoint'):code.index('def action')],ns)
 foot=select('履');upper=select('衣纹 · thigh');lower=select('衣纹 · shin');legs=select('布裤 · 连膝')
 assert len(foot)==len(legs)==len(lower)==2
 ink=Shader('雨后 · 麻线','6a5338',.739)
 dirt=Shader('雨后 · 鞋条','50432c',.621)
 R=random.Random(99563);last={};reach=[]
 # Keep the second foot behind the trunk. Settle the trailing heel under load.
 for i in [0,1]:
  shoe=foot[i];side=2*i-1
  terms=np.concatenate((np.linspace(-.068,.262,17,endpoint=False),np.linspace(.262,.659,45,endpoint=False),np.linspace(.659,.687,6,endpoint=False),np.linspace(.687,.846,28)))
  w=terms-.424;curve=np.where(abs(w)<.122,(w+.122)**2/.488,np.maximum(w,0))
  assert len(terms)*40==len(legs[i].data.vertices)
  # Local wear is tied to the leather, with speckled damp edges rather than lacquer.
  for j,m in enumerate(list(shoe.data.materials)):
   if m is None:continue
   n=m.copy();shoe.data.materials[j]=n
   t=Shader('',tree=n.node_tree);t.bs=next(u for u in t.nt.nodes if u.type=='BSDF_PRINCIPLED')
   a=t.bs.inputs['Base Color'];base=a.links[0].from_socket if a.is_linked else a.default_value[:]
   pt=t.tex();x,y,z=t.split(pt);blot=t.noise(pt,86.,4.7,.67,.316);grain=t.noise(pt,452.,3.2,.686,.181)
   mud=t.remap(t.op('ADD',z,t.op('MULTIPLY',blot,.101)),-.041,.039,.886,0.,True)
   tint=t.mix(t.remap(blot,.21,.76),'3c2c1e','73583f')
   t.set('Base Color',t.mix(mud,t.mix(1.,base,t.remap(grain,.21,.78,.712,1.22),'MULTIPLY'),tint))
   t.set('Roughness',t.remap(blot,.22,.751,.477,.851));t.bump(grain,.339,.00051)
  M=Mesh();count=76
  # The wet edge of the stitched sole.
  for j in range(count):
   def at(x):
    a=tau*x/count;u=(1+cos(a))*.5
    return (.0456*(1+.274*u)*sin(a)+side*.007*u,-.055-.1256*cos(a),-.055+max(0,u-.78)**2*.164)
   M.tube([at(j-.27),at(j),at(j+.31)],R.uniform(.00046,.00092),ink.m,5)
   if R.random()>.48:
    p=V(at(j));p.z+=R.uniform(-.011,.005);w0=R.uniform(.00087,.0032)
    M.ball(p,(w0,w0*.64,w0*.62),dirt.m,6,4)
  M.finish('鞋面 · 納底',parent=shoe)
  for ch in lower[i].children:
   if not ch.name.startswith('绑腿'):continue
   for j,material in enumerate(list(ch.data.materials)):
    m=material.copy();ch.data.materials[j]=m
    t=Shader('',tree=m.node_tree);t.bs=next(u for u in t.nt.nodes if u.type=='BSDF_PRINCIPLED')
    t.set('Base Color',t.mix(t.remap(t.noise(t.tex(),68.,3.35,.732,.13),.241,.74),'604934','b29464'));t.set('Roughness',.852)
  v=coords(shoe.data.vertices)
  keylist={int(kk.name[-4:]):kk for kk in legs[i].data.shape_keys.key_blocks if kk.name[-4:].isdigit()}
  old={f:[iv@world(oo,f) for oo in [lower[i],shoe]] for f in range(620,755)}
  for f in range(620,755):
   shin,ank=old[f];knee=shin.translation;start=ank.translation
   if len(upper)==2:hip=(iv@world(upper[i],f)).translation
   else:hip=(iv@world(select('交领短袍')[0],f)).translation+V((side*.087,0.,0.))
   # The shoe rocks about the metatarsal heads for a few frames, without sliding on the slab.
   pulse=lambda q,d:exp(-((f-q)/d)**2)
   pitch=(.056*pulse(645,6.1)+.094*pulse(684,6.36)+.077*pulse(726,8.2)) if i else .016*pulse(665,8.61)+.024*pulse(708,5.2)
   yaw=.255 if i else -.194
   centre=np.array([start.x+side*(.041 if i else .028),start.y+(.079 if i else -.049),.0])
   rest=Euler((0,0,yaw)).to_matrix();rot=Euler((pitch,.0,yaw));R1=rot.to_matrix()
   rock=np.array((rest-R1)@V((0.,-.126,-.077)))
   q=centre+np.array((rock[0],rock[1],0))
   sole=v@np.asarray(R1).T+q
   q[2]=.00031-np.min(sole[:,2]-height(sole[:,0],sole[:,1]))
   goal=V(q)
   mid=ns['twojoint'](hip,goal,V((side*.098,-1,0)),.424,.414)
   reach.append((hip-goal).length)
   if f in keylist:
    data=keylist[f].data;xyz=coords(data).reshape(-1,40,3)
    d=np.array(mid-knee);e=np.array(goal-start)
    delta=terms[:,None]*(d/.424)+curve[:,None]*((e-d)/.414-d/.424)
    xyz+=delta[:,None,:]
    data.foreach_set('co',np.ascontiguousarray(xyz,'f').ravel())
   if len(upper)==2:ns['alignbone'](upper[i],f,hip,mid,.424,last)
   ns['alignbone'](lower[i],f,mid,goal,.414,last)
   put(shoe,f,tuple(goal),rot)
  note('WEIGHT STANCE',shoe.name,len(keylist),len(upper),round(float(max(reach)),5))
 assert max(reach)<.837
