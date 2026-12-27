"""Two small thrown cups with cobalt vine work under the glaze, and a burnished stoneware pot.
All dimensions are in the same tray space as the liquid. No screen-space textures."""
def fired(ctx):
 tray=ctx['tray'];ware=ctx['ware'];group(tray.users_collection[0].name)
 def pigment(seed):
  # Evaluate taper and wet edges along individual brush curves in unfolded clay coordinates.
  rng=np.random.default_rng(seed);U=rng.uniform
  W=1740;H=406
  a=np.zeros((H,W),np.float32)
  def stroke(curve,width,flow,leaf=False,tip=1.):
   points=np.asarray(curve)*np.array([W,H])
   length=np.linalg.norm(np.diff(points,axis=0),axis=1).sum()
   N=max(4,int(length/1.53))
   v=np.linspace(0,1,N);weight=np.column_stack(((1-v)**3,3*(1-v)**2*v,3*(1-v)*v**2,v**3))
   centers=weight@points
   speeds=np.sin(v*pi)**.65
   for k,(x,y) in enumerate(centers):
    power=speeds[k]
    r=width*(.204+power*.857 if leaf else .771+power*.257)*(1.+.037*sin(k*.31))
    size=ceil(r+2.31)
    dx=np.arange(round(x)-size,round(x)+size+1);dy=np.arange(max(0,round(y)-size),min(H,round(y)+size+1))
    dist=np.sqrt((dx[None,:]-x)**2+(dy[:,None]-y)**2)
    u=flow*np.clip((r+.93-dist)/1.8,0,1)**.938
    u*=.91+.08*sin(.104*k+seed)+.025*U(-1,1)
    if leaf:u*=1.-v[k]*.225
    key=np.ix_(dy,dx%W);a[key]=np.maximum(a[key],u)
  phi=U(0.,2*pi);x=np.arange(W)
  for j,(y,width,power) in enumerate([(.054,1.9,.76),(.168,2.4,.74),(.256,3.8,.93),(.278,1.54,.693),(.818,2.34,.859),(.841,4.1,.94),(.921,2.3,.807)]):
   y0=y*H+1.23*np.sin(6*pi*x/W+phi+.137*j)+.52*np.cos(18*pi*x/W+phi*j)
   r=width*(1+.127*np.sin(14*pi*x/W+phi+.869*j))
   line=power*np.clip((r+.82-abs(np.arange(H)[:,None]-y0))/1.61,0,1)
   a=np.maximum(a,line.astype('f'))
  # A continuously winding stem. The tips and petal angles vary between both cups.
  repeat=6
  for i in range(repeat):
   x0=(i+.034*sin(2*pi*i/repeat+phi))/repeat
   x1=(i+1+.034*sin(2*pi*(i+1)/repeat+phi))/repeat
   def p(x,y):return (x0+(x1-x0)*x,y)
   def brush(points,width,flow,leaf=False):stroke([p(x,y) for x,y in points],width,flow,leaf)
   lean=U(-.019,.032)
   brush([(0,.546),(.264,.981+lean),(.726,.127+lean),(1,.546)],2.68,.874)
   brush([(.073,.612),(.207,.546),(.223,.345),(.399,.394)],1.74,.918)
   # A pair of recurved leaves, each built up in two strokes.
   for fx,fy,sx,sy in [(.21,.455,-.108,-.113),(.219,.459,.124,-.124),(.31,.612,.11,.161),(.654,.476,-.094,-.137),(.824,.453,.071,-.149)]:
    dx=sx*U(.84,1.24);dy=sy*U(.88,1.063)
    brush([(fx,fy),(fx+.18*dx,fy+.661*dy),(fx+dx,fy+.67*dy),(fx+dx,fy+dy)],8.2,.92,True)
    brush([(fx,fy),(fx+.31*dx,fy+.392*dy),(fx+.594*dx,fy+.22*dy),(fx+dx,fy+dy)],4.6,.59,True)
   cx,cy=U(.627,.671),U(.608,.641)
   brush([(.513,.534),(.69,.373),(.797,.524),(cx,cy)],1.7,.724)
   for j in range(5):
    q=j*2*pi/5+U(-.14,.14)+phi;dx=.111*cos(q);dy=.139*sin(q)
    brush([(cx+.218*dx,cy+.218*dy),(cx+.7*dx-.227*dy,cy+.7*dy+.222*dx),(cx+dx-.098*dy,cy+dy+.09*dx),(cx+dx,cy+dy)],10.2,.837,True)
    brush([(cx+.32*dx,cy+.32*dy),(cx+.62*dx+.235*dy,cy+.62*dy-.186*dx),(cx+dx+.091*dy,cy+dy-.077*dx),(cx+dx,cy+dy)],4.08,.732,True)
   for j in range(7):
    q=j*2*pi/7;d=U(.015,.031)
    xx=cx+d*cos(q);yy=cy+d*1.14*sin(q)
    brush([(xx,yy)]*4,U(2.36,3.81),1.)
   for j in range(5):
    xx=.044+.017*j;yy=.437+.036*sin(j*.91+1.49)
    brush([(xx,yy)]*4,U(1.7,3.11),.926)
  soft=a
  for i in range(7):
   soft=soft*.36+.16*(np.roll(soft,1,1)+np.roll(soft,-1,1)+np.roll(soft,-1,0)+np.roll(soft,1,0))
  field=np.clip((.701*a+.424*soft)*rng.normal(1.,.049,a.shape),0,1).astype('f')
  rgba=np.ones((H,W,4),'f');rgba[:,:,:3]=field[:,:,None]
  im=D.images.new('蕉叶与缠枝 · '+str(seed),width=W,height=H,alpha=False,float_buffer=True)
  im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel());im.update()
  return im
 def pot():
  bm=bmesh.new();bm.from_mesh(ware.data)
  bad=set()
  for f in bm.faces:
   if f.material_index in (3,4):bad.update(f.verts)
  bmesh.ops.delete(bm,geom=list(bad),context='VERTS')
  # Slight ovality and turning ripples, keeping the open mouth and shaped handle.
  for v in bm.verts:
   x,y,z=v.co;y-=.022
   a=atan2(y,x)
   k=.00153*sin(3*a+1.3)+.00091*cos(2*a)+.0018*sin(517.*z+.9*cos(3*a))
   v.co.x*=1.+k;v.co.y=.022+y*(.9994+k)
  bm.to_mesh(ware.data);bm.free();ware.data.update()
  t=Shader('奉茗 · 朱泥细砂','834630',.397)
  pt=t.tex();x,y,z=t.split(pt);turn=t.vec('MULTIPLY',pt,(1.,1.,25.))
  mottled=t.noise(pt,94.,3.71,.69,.285)
  iron=t.noise(pt,1709.,2.85,.628,.651)
  ring=t.noise(turn,48.,4.,.651,.63)
  base=t.mix(t.remap(mottled,.27,.745),'693523','8a4c30')
  base=t.mix(t.remap(iron,.626,.721,.0,.472,True),base,'d99c67')
  base=t.mix(t.remap(iron,.235,.367,.314,.0,True),base,'351b16')
  t.set('Base Color',t.mix(1.,base,t.remap(ring,.259,.728,.846,1.069),'MULTIPLY'))
  t.set('Roughness',t.remap(mottled,.294,.746,.362,.49))
  t.set('Coat Weight',.174);t.set('Coat Roughness',.253)
  t.bump(t.op('ADD',iron,t.op('MULTIPLY',ring,.319)),.237,.000186)
  ware.data.materials[0]=t.m
  # The shallow thrown ridges carry the same clay, slightly darker where the surface has been rubbed.
  rim=Shader('奉茗 · 抛坯余棱','623421',.444)
  rim.set('Base Color',rim.mix(rim.remap(rim.noise(rim.tex(),142.,3.6,.68,.31),.241,.757),'532b20','7a3d25'))
  ware.data.materials[1]=rim.m
 def cup(x0,id):
  tex=Shader('奉茗 · 釉里青 '+str(id),'ccd5c8',.22)
  coord=tex.add('TexCoord').outputs['UV']
  sampled=tex.add('TexImage');sampled.image=pigment(374+id*57)
  tex.connect(sampled.inputs['Vector'],coord);sampled.extension='REPEAT';sampled.interpolation='Linear'
  pt=tex.tex()
  defects=tex.noise(pt,137.,3.2,.699,.233)
  pits=tex.noise(pt,1349.,2.5,.67,.22)
  fa=sampled.outputs['Color']
  blue=tex.mix(tex.remap(defects,.28,.7),'0c234a','173e69')
  ground=tex.mix(tex.remap(defects,.245,.751),'becabc','d6e2d4')
  tex.set('Base Color',tex.mix(tex.remap(fa,.004,.909,0.,1.,True),ground,blue))
  tex.set('Coat Weight',.597);tex.set('Coat Roughness',.141)
  tex.set('Roughness',tex.remap(pits,.257,.771,.185,.347));tex.bump(pits,.113,.000072)
  # Spin a closed, continuous section with a narrowing foot and a rounded lip.
  path=[(.0178,.00162),(.0195,.0014),(.020,.00028),(.0209,0.),(.02258,0.),(.02346,.00064),(.0238,.0022),(.0237,.0053),(.0228,.0092),(.0226,.0136),(.0236,.0159),(.0261,.0177),(.03,.0194),(.034,.0216),(.0377,.0243),(.0415,.0286),(.0446,.0332),(.047,.0388),(.0495,.0456),(.0511,.052),(.05238,.0604),(.05283,.0662),(.05276,.0682),(.05226,.0696),(.05124,.07064),(.05023,.07084),(.0491,.07063),(.04854,.07025),(.048,.07),(.046,.054),(.042,.039),(.032,.026),(.019,.023)]
  m=Mesh();n=128;seed=1.124+id*2.88
  m.lathe((0,0,0),path,tex.m,n,cap=True)
  for i,(x,y,z) in enumerate(m.v):
   a=tau*(i%n)/n
   ring=i//n;weight=np.clip((28-ring)/5.,0,1)
   k=weight*(.00327*sin(2*a+.21+seed)+.0023*cos(5*a+seed+z*13)+.0013*sin(7*a-36*z))
   m.v[i]=(x*(1.+k),y*(1.+k),z+.000117*weight*sin(3*a+seed)*np.clip(z/.018,0,1))
  ob=m.finish('奉茗 · 缠枝青花盏',parent=tray,pos=(x0,-.008,.0095))
  me=ob.data
  uv=me.uv_layers.new(name='盏腹 · 青花')
  for f in me.polygons:
   vid=list(f.vertices);angular=[v%n for v in vid];edge=max(angular)-min(angular)>n//2
   inside=len(vid)>4 or min(vid)//n>=25
   for ii,v in zip(f.loop_indices,vid):
    a=v%n;u=(n if a==0 and edge else a)/n
    vv=me.vertices[v].co.z/.071 if not inside else .983
    uv.data[ii].uv=(u+.197*id,vv)
  return ob
 pot()
 ob=[cup(x0,i) for i,x0 in enumerate([-.141,.14])]
 return ob
