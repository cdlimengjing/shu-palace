"""Lighter, uneven hair at the temples and topknot. Anchor each wisp
in the real hair envelope. Only free ends respond to a change in pitch."""
def strands():
 from mathutils.bvhtree import BVHTree
 assert key in ('fruit','column','library','terrace')
 if key!='fruit':return
 h=D.objects['面 · 果摊主人']
 me=h.data
 hair=[i for i,m in enumerate(me.materials) if m.name.startswith(('鬓发','发根'))]
 faces=[p.vertices[:] for p in me.polygons if p.material_index in hair and max(me.vertices[j].co.z for j in p.vertices)>.004]
 shell=BVHTree.FromPolygons([v.co[:] for v in me.vertices],faces)
 group(h.users_collection[0].name)
 M=Mesh();weight=[];n=0
 rng=random.Random(931177)
 u=rng.uniform;nr=rng.gauss
 palette=[material('梳髻 · 散丝 '+str(i),c,.456+i*.028) for i,c in enumerate(('221914','2c211c','3b2b21','48372c','655447','897a63'))]
 def emit(row,w,shade,slack):
  nonlocal n
  w*=u(.83,1.31)
  t=np.linspace(0,1,len(row))
  M.tube(row,(.93+.26*np.sin(pi*t)-.87*t**2)*w,shade,4,cap=False)
  weight.extend(np.repeat(t**2,4)*slack);n+=1
 def cast(s,z,y):
  o=V((s*.145,y,z));pt,no,j,d=shell.ray_cast(o,V((-s,0,0)),.109)
  return None if pt is None else pt
 # Break up the hard edge around the ear. Place clusters along the
 # two different arcs rather than covering the cheek with a full beard.
 for side in (-1,1):
  for j in range(49 if side<0 else 56):
   y=u(-.037,.019)
   bottom=-.025+u(-.011,.010)+.39*abs(y+.018)+.096*side*y
   start=cast(side,u(.022,.048),y)
   if start is None:continue
   end=cast(side,.008,y)
   if end is None:end=start+V((.001*side,.0,-.013))
   shift=V((u(.0015,.0048)*side,u(-.0038,.0038),.0))
   L=u(-.007,.011)
   for strand in range(rng.randint(2,5)):
    p=start+V((-.0008*side,nr(0,.00081),nr(0,.0013)))
    q=end+shift+V((nr(0,.00043),nr(0,.001),.0))
    r=V((end.x+side*u(.0018,.0041),q.y+u(-.006,.003),bottom+L+nr(0,.0029)))
    row=[p.lerp(q,t).lerp(q.lerp(r,t),t)+shift*sin(pi*t)*.46 for t in np.linspace(0.,1.,7)]
    emit(row,u(.000061,.000119),palette[rng.choice([0,0,1,1,2,2,3,4,5])],u(.2,1.1))
 # Scattered filaments lift from the gathered crown. Find the shell
 # from above and drape the wisps back along the direction of combing.
 def crown(x,y):
  return shell.ray_cast(V((x,y,.224)),V((0,0,-1)),.195)[0]
 for i in range(132):
  angle=u(0,tau)
  r0=u(.032,.061) if i<78 else u(.005,.031)
  x=cos(angle)*r0;y=sin(angle)*r0+(.009 if i<78 else .069)
  pt=crown(x,y)
  if pt is None or pt.z<.054:continue
  az=u(-.027,.023);depth=u(.015,.036)
  end=crown(x+az,y+depth)
  if end is None or abs(end.z-pt.z)>.043:continue
  offset=V((u(-.004,.003),u(-.004,.004),u(.0023,.0089)))
  for k in range(rng.choice([1,1,1,2,2,3])):
   sh=V((u(-.00079,.0012),u(-.0011,.0013),-.0007))
   row=[]
   for t in np.linspace(0.,1.,8):
    a=pt.lerp(end,t)+sh
    c=crown(a.x,a.y)
    if c and abs(c.z-a.z)<.013:a.z=max(c.z-.0004,a.z)
    a+=offset*sin(pi*t)*u(.91,1.11)
    row.append(a)
   emit(row,u(.000059,.000112),palette[rng.choice([0,0,1,2,2,3,4])],0.)
 if not n:return
 wisps=M.finish('梨摊 · 鬓边散发',parent=h)
 assert len(weight)==len(wisps.data.vertices)
 p=np.array([v.co[:] for v in wisps.data.vertices])
 d=np.array(weight)
 w=p[:,1];x=p[:,0]
 fall=np.stack((.000803*np.sin(w*97.+x*14.),-.00181+.00071*np.sin(w*113.),.00078*np.cos(x*81.)),1)*d[:,None]
 wisps.shape_key_add(name='发根')
 k=wisps.shape_key_add(name='鬓丝 · 随颔',from_mix=False);k.slider_min=-1.2;k.slider_max=1.2
 k.data.foreach_set('co',np.ascontiguousarray(p+fall,'f').ravel())
 for f,v0 in [(13,0),(24,.108),(38,-.371),(53,.179),(62,.125),(71,.607),(77,.874),(83,-.181),(90,.038),(94,-.349),(99,.073),(104,.286),(116,-.086)]:
  k.value=v0;k.keyframe_insert(data_path='value',frame=f)
 note('STRAY HAIR',n,len(wisps.data.vertices))
strands()
