"""Close insert in the west court. Project flexible ends onto surveyed triangles.
All deformation and leaf travel are sampled in the gardener's local frame."""
def west_sweep():
 from mathutils.bvhtree import BVHTree
 raw=(root/'src/paper_rain.py').read_text('utf8')
 ns=globals().copy();exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world,curves=ns['at'],ns['curves']
 actor=D.objects['100 · 扫花径'];group(actor.users_collection[0].name)
 brush=next(o for o in actor.children if o.name.startswith('竹帚'))
 leaves=sorted([o for o in actor.children if o.name.startswith('收叶 · 随帚')],key=lambda o:o.name)
 assert len(leaves)==35
 floor=np.load(root/'work/performance/floor-west.npz')
 u0,v0,pitch,z=[floor[i] for i in ('u0','v0','pitch','z')]
 iv=world(actor,643).inverted()
 def height(x,y):
  a=np.clip((x-u0)/pitch,0,z.shape[1]-1.001)
  b=np.clip((y-v0)/pitch,0,z.shape[0]-1.001)
  i=np.asarray(a,dtype='i');j=np.asarray(b,dtype='i');dx=a-i;dy=b-j
  return ((1.-dx)*z[j,i]+dx*z[j,i+1])*(1.-dy)+((1.-dx)*z[j+1,i]+dx*z[j+1,i+1])*dy
 def soft(t):
  a=np.clip(t,0.,1.);return a*a*(3-2*a)
 def pose(o,f,pos):
  k=o.shape_key_add(name='束篾 %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',np.ascontiguousarray(pos,'f').ravel())
  o.data.shape_keys.eval_time=k.frame;o.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
 def coords(data):
  p=np.zeros(3*len(data),'f');data.foreach_get('co',p);return p.reshape(-1,3)
 def rub():
  p=coords(brush.data.vertices)
  brush.shape_key_add(name='干篾');brush.data.shape_keys.use_relative=False
  # The wet root of each fibre is held by the binding. The light tips trail a reversal,
  # fan out under pressure and become briefly tangent to the patio.
  fall=soft((.246-p[:,2])/.216);spread=np.clip(p[:,0]/.147,-1.,1.)
  u,v,h=p.T;delta=0.;proof=[];touch={}
  for f in range(624,752):
   A=np.asarray(iv@world(brush,f));rest=p@A[:3,:3].T+A[:3,3]
   m=rest.copy()
   vx=((iv@world(brush,f+.45)).translation.x-(iv@world(brush,f-.45)).translation.x)*24/.9
   surface=height(rest[:,0],rest[:,1])
   old=rest[:,2]-surface
   # Deflection due to the velocity of the hand and lost vertical extension.
   press=max(0.,min(1.,(.033-float(A[2,3]))/.034))
   delta=.548*delta+.452*max(-.071,min(.071,-vx*(.011+.023*press)))
   deflect=fall*(delta+.48*np.sqrt(np.maximum(0.,-old)*.108)*np.tanh(-vx*3.48))
   m[:,0]+=deflect+fall*press*.014*spread
   m[:,1]+=fall*(.0075*press*np.sin(17.*u+21*v)+.19*deflect)
   plane=height(m[:,0],m[:,1])
   rise=m[:,2]-plane
   # The final few mm come to rest slightly before the bottom of the swing.
   extra=.0045*press*fall
   d=rise-extra
   m[:,2]=plane+.00038+.5*(d+np.sqrt(d*d+.000009))
   m[:,2]=rest[:,2]+fall*(m[:,2]-rest[:,2])
   gap=m[:,2]-plane
   q=(m-A[:3,3])@np.linalg.inv(A[:3,:3]).T
   pose(brush,f,q)
   mask=(h<.029)&(gap<.011)
   touch[f]=m[mask,:2]
   paths[f]=np.column_stack([m[h<.029,:2],gap[h<.029]])
   proof.append([f,float(old.min()),float(gap.min()),int(mask.sum()),float(vx)])
  for ch in curves(brush.data.shape_keys).values():
   for pt in ch.keyframe_points:pt.interpolation='LINEAR'
  note('CONTACT TIPS',np.round(np.array(proof).min(0),5),np.round(np.array(proof).max(0),4))
  assert min(a[2] for a in proof)>-.00015
  (out/'tips.json').write_text(json.dumps(proof))
  return touch
 def leafwork(touches):
  rnd=random.Random(38491);U=rnd.uniform
  scatter=random.Random(907497);seeds=[]
  actions=[];colours=['794326','80532e','917047','73512c','6d5f31','584720','796a37','683f24','8d743c','5d5424','828438','b48947','91532c','5d6129','5c4926']
  pigments=[]
  for j,dye in enumerate(colours):
   t=Shader('雨后 · 庭叶 '+str(j),dye,.392)
   p=t.tex('Generated')
   noise=t.noise(t.vec('MULTIPLY',p,(1.,.51,.112)),24.3,4.91,.713,.39)
   blot=t.noise(p,3.8,4.34,.728,.23)
   hue=t.mix(t.remap(blot,.152,.8,.125,.79),dye,'44251d' if j%3!=2 else 'b38941')
   vein=t.remap(blot,.228,.74,.05,.766)
   t.set('Base Color',t.mix(1.,hue,t.remap(noise,.267,.719,.77,1.211),'MULTIPLY'))
   t.set('Roughness',t.remap(blot,.18,.77,.226,.572));t.set('Coat Weight',.255)
   t.bump(noise,.19,.00024)
   pigments.append(t.m)
  stem=Shader('积雨 · 叶柄','624629',.477).m
  veins=Shader('庭叶 · 筋络','947040',.59).m
  strokes=[(632,651),(671,691),(710,733)]
  for i,ob in enumerate(leaves):
   a0,z0=strokes[i%3]
   X,Y,Z=(iv@world(ob,a0-3)).translation
   end=(iv@world(ob,z0+8)).translation
   angle=(iv@world(ob,a0-3)).to_euler().z
   distance=lambda f:1.55 if not len(touches[f]) else float(np.min(np.sum((touches[f]-[X,Y])**2,axis=1))**.5)
   # Damp leaves adhere, some only loosen on the second or third pass.
   if 'wash' in args:
    # Select a clump at the actual fan edge as the bristles pass, avoiding the straight
    # centreline. A second blow loosens the older, adherent layer near one side.
    mids=[f for f in range(a0+1,z0-1) if len(touches[f])>85]
    # Spread the thirty-five blades over the swept arc, including its higher corners.
    for attempt in range(26):
     tf=scatter.choice(mids)
     pts=touches[tf]
     edge=scatter.choice((.021,.067,.145,.43,.69,.934,.981))
     pt=pts[np.argsort(pts[:,1])[int(edge*(len(pts)-1))]]
     off=scatter.uniform(-.027,.023)
     x0=pt[0]+off*.541
     y0=pt[1]+off*(1 if edge>.5 else -1)
     if all((x0-u)**2+2.21*(y0-v)**2>.0055*(1-attempt/27.) for u,v in seeds):break
    X,Y=x0,y0;seeds.append((float(X),float(Y)))
   candidates=[f for f in range(a0,z0+1) if distance(f)<.028]
   fr=(candidates[0] if candidates else min(range(a0,z0+1),key=distance))
   if distance(fr)>.044 and len(touches[fr]):
    pts=touches[fr];c=pts[np.sum((pts-[X,Y])**2,axis=1).argmin()]
    Y=.28*Y+.72*c[1]
   X1,Y1=end[:2]
   X1=max(-.835,min(-.509,X1*.66-.186));Y1=.38*Y1+.62*Y
   if 'wash' in args:
    X1=scatter.gauss(-.662,.074);Y1=scatter.gauss(-.863,.099)*.81+.19*Y
    X1=min(-.475,max(-.821,X1))
   decay=U(.603,.923);a1=U(-1.413,1.813)
   drag=U(.0004,.007) if i%7 else U(.016,.039)
   # A thin curled blade with the central rib and four pairs of secondary veins.
   half=U(.033,.065);width=half*U(.277,.576);curl=U(.002,.012);twist=U(.06,.56);seed=U(0,tau)
   if 'wash' in args:
    half*=scatter.uniform(.614,1.039);width*=scatter.uniform(.597,.978)
    curl*=scatter.uniform(.343,.889);twist*=.59
    drag*=scatter.uniform(.446,.871)
   def pt(x,v):
    y=width*v*(.013+max(0.,1.-abs(x)**1.66)**.696)*(1.+.037*sin(32*x+v))
    return V((x*half,y+.14*half*x*x+sin(7*x+seed)*.002,curl*(x**2+.644*v*v)+y*x*twist+.0018*sin(4.1*x+seed)+.00031*cos(9.3*x+.94*v)))
   m=Mesh();dye=pigments[i%len(pigments)]
   m.grid([[pt(t,v) for v in np.linspace(-1.,1.,9)] for t in np.linspace(-1.,1.,18)],dye,True)
   up=V((0,0,.00026))
   m.tube([pt(t,0)+up for t in np.linspace(-1.21,.932,17)],np.linspace(.00081,.000149,17).tolist(),stem,5)
   for sign in (-1,1):
    for x in (-.77,-.479,-.194,.164,.42):
     m.tube([pt(x+.312*t,sign*t*.897)+up for t in np.linspace(0,1,6)],np.linspace(.000219,.000064,6).tolist(),veins,4)
   temp=m.finish('新叶 · 扫动',uv=True,parent=actor)
   ob.data=temp.data;kill(temp)
   ob.animation_data_clear()
   # Keep the underside above the true paving at every contact.
   ps=np.asarray(m.v)
   dur=max(3,z0+4-fr);lastx=X
   for f in range(fr-2,z0+8):
    u=min(1.,max(0.,(f-fr)/dur))
    edge=touches[min(z0,max(fr,f))]
    bx=min(X,float(np.percentile(edge[:,0],12))-.004) if len(edge) else X
    progress=soft(u/.253)
    to=soft((u-.419)/.581)
    a=X+(bx-X)*progress
    x=min(lastx,a*(1-to)+X1*to);lastx=x
    y=Y+(Y1-Y)*u+.006*sin(2*pi*u)*cos(seed)
    q=Euler((sin(pi*u)*(twist-.13),sin(u*pi)*.232*cos(seed),angle+a1*soft(u)))
    v=ps@np.asarray(q.to_matrix()).T
    dz=-min(v[:,2]-height(x+v[:,0],y+v[:,1]))+.00054
    rise=dz+drag*sin(pi*u)**1.437+(.0037 if 'wash' in args else .009)*to*decay
    put(ob,f,(x,y,float(rise)),q)
   for ch in curves(ob).values():
    for pt0 in ch.keyframe_points:pt0.interpolation='LINEAR'
   actions.append([i,fr,round(distance(fr)*1000,3)])
  note('LEAVES',len(actions),'contact mm',np.percentile(np.array(actions)[:,2],[0,50,95,100]))
  (out/'foliage.json').write_text(json.dumps(actions))
  if seeds:(out/'contacts-west.json').write_text(json.dumps(seeds))
 def macro():
  cam.animation_data_clear();cam.data.animation_data_clear()
  cam.data.shift_x=cam.data.shift_y=0;cam.data.lens=48.2
  cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5.1;cam.data.dof.aperture_blades=9;cam.data.dof.focus_object=None
  for f in range(624,679):
   t=(f-628)/36;passage=soft((f-630)/26)
   p=world(actor,f)@V((.688-.689*t,-2.712+.112*t,.359-.037*t))
   recovery=soft((f-651.)/14.) if 'wash' in args else 0.
   b=world(actor,f)@V((.15-.627*passage+.317*recovery,-.793,.142+.043*t))
   eye=world(actor,f)@V((.483-.948*passage+.771*recovery,-.804,.053))
   direction=(b-p).normalized()
   put(cam,f,tuple(p),direction.to_track_quat('-Z','Y').to_euler())
   cam.data.dof.focus_distance=(eye-p).dot(direction);cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
  note('INSERT',cam.name)
 paths={};touched=rub()
 leafwork(touched)
 if 'marks' in args:
  scope=globals().copy()
  exec((root/'src/perf_brushmarks.py').read_text('utf8'),scope)
  scope['aftercare'](locals())
 if 'stance' in args:
  scope=globals().copy()
  exec((root/'src/perf_gardener.py').read_text('utf8'),scope)
  scope['step'](locals())
 if 'low' in args:macro()
west_sweep()
