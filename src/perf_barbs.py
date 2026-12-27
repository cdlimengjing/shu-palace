"""Waterline-only plumage and nape work. Metres in each mallard's local basis.
Neck, bill, blink, back and legs retain the original independent actions.
The near shot needs intermediate coverts and a soft line through the eye."""
def dabblers():
 flock=json.loads((root/'records/flock.json').read_bytes())['performance']
 def read(v):
  a=np.empty((len(v),3),'f');v.foreach_get('co',a.ravel());return a
 def assign_array(v,a):
  v.foreach_set('co',np.ascontiguousarray(a,dtype='f').ravel())
 def pigment(t,d,colors):
  result=colors[0][1]
  for (lo,_),(hi,val) in zip(colors,colors[1:]):
   result=t.mix(t.remap(d,lo,hi,0.,1.,True),result,val)
  return result
 def hood(i,head,male,rng):
  me=head.data;nv=37*36
  xyz=read(me.vertices)
  # Original cheek appliques sit inside the new continuous plumage.
  if not male:
   xyz[nv:nv+528,1]*=.806
   xyz[nv:nv+528,2]=.003+(xyz[nv:nv+528,2]-.003)*.83
  part=xyz[:nv]
  x,y,z=part.T
  heel=np.clip((-x-.003)/.049,0.,1.)
  part[:,0]-=(.0046+(.0042 if not male else .0009)+.0016*cos(1.74*i))*heel**1.8
  part[:,2]-=(.151+.022*sin(1.84*i))*np.clip(z-.014,0,.066)+.0016*heel
  part[:,2]-=.0013*np.clip((x-.014)/.016,0.,1.)*np.clip((z-.01)/.016,0.,1.)
  part[:,1]*=1.+.037*heel
  assign_array(me.vertices,xyz);me.update()
  t=Shader('雨凫 · 头羽 %d'%i,'705031',.473)
  p=t.tex();x,y,z=t.split(p)
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  def center(n):return add(n,-.5)
  f=t.noise(t.vec('MULTIPLY',p,(.363,1.22,1.94)),538.2,3.8,.727,.62)
  wisps=t.noise(t.vec('MULTIPLY',p,(.323,.981,1.493)),195.,4.67,.67,.491)
  cloud=t.noise(p,40.5,4.31,.538,.42)
  mottled=add(mul(f,.41),add(mul(wisps,.42),mul(cloud,.17)))
  if male:
   layer=t.add('LayerWeight')
   col=t.mix(t.remap(layer.outputs['Facing'],.17,.943),'11251f','15533f')
   col=t.mix(t.remap(cloud,.418,.846,.0,.499),col,'11253a')
   t.set('Metallic',.167);t.set('Coat Weight',.263)
   t.set('Sheen Weight',.071);t.set('Coat Roughness',t.remap(wisps,.23,.756,.196,.39))
  else:
   # A mottled crown and cheek flank the pale eyebrow and eye stripe.
   # The two sides use distinct grain. The actual eye is at (.0093, +/-.037, .0121).
   j=add(z,mul(x,.109))
   j=add(j,add(mul(center(wisps),.0191),mul(center(f),.01121)))
   bend=t.op('SINE',add(1.383,mul(x,42.31)))
   j=add(j,mul(bend,-.0031))
   j=add(j,.00101*cos(i))
   col=pigment(t,j,[(-.021,'a78356'),(.0001,'ba9667'),(.0057,'7c5331'),(.0091,'472f21'),(.0121,'35251b'),(.0176,'d1b081'),(.022,'d0ad76'),(.0262,'85603d'),(.035,'5c412a'),(.053,'402d1e')])
   ear=t.remap(add(x,mul(center(cloud),.019)),-.062,-.023,.962,.015,True)
   cheek=t.mix(t.remap(mottled,.427,.582),'684526','b08a5e')
   col=t.mix(ear,col,cheek)
   col=t.mix(t.remap(add(x,mul(center(f),.013)),.023,.044,.0,.793,True),col,'7c5631')
   speck=t.remap(mottled,.376,.492,.774,0.,True)
   col=t.mix(speck,col,'543821')
   t.set('Sheen Weight',.105)
   t.set('Coat Weight',.095)
  t.set('Base Color',t.mix(1.,col,t.remap(mottled,.29,.744,.612,1.368),'MULTIPLY'))
  t.set('Specular IOR Level',.229);t.bump(f,.26,.000138)
  mi=len(me.materials);me.materials.append(t.m)
  ids=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',ids)
  ids[:36*36+2]=mi
  me.polygons.foreach_set('material_index',ids);me.update()
 def nape(i,neck,male):
  # Blend the terminal four rings into the skull. The last ring is smaller
  # than the head in all three flexion shapes, including a feeding stretch.
  me=neck.data;shapes=me.shape_keys.key_blocks
  assert len(shapes)==3
  for k,key in enumerate(shapes):
   a=read(key.data).reshape(-1,30,3)
   assert len(a)==31
   point=np.array([(.133,0,.218),(.17,0,.143),(.207,0,.069)][k])
   for j in range(24,31):
    r=(j-24)/6
    c=a[j].mean(0)
    scale=1.-(.431 if k!=2 else .544)*r**1.73
    a[j]=(a[j]-c)*scale+c+(point-c)*(.64*r*r)
   for j in range(13,31):
    r=(j-13)/17;shape=sin(r*pi)**1.37
    c=a[j].mean(0)
    a[j]=(a[j]-c)*(1.-shape*(.038 if k!=2 else .132))+c
    a[j,:,2]+=.0048*shape*k*.5
   assign_array(key.data,a)
   if k==0:assign_array(me.vertices,a)
  me.update()
  if not male:
   for m in me.materials:
    if '凫羽' not in m.name:continue
    t=Shader('',tree=m.node_tree);t.bs=next(nd for nd in t.nt.nodes if nd.type=='BSDF_PRINCIPLED')
    prior=t.bs.inputs['Base Color'].links[0].from_socket
    p=t.tex();streak=t.noise(t.vec('MULTIPLY',p,(1.,1.15,.496)),276.,4.,.62,.39)
    grain=t.noise(t.vec('MULTIPLY',p,(1.24,1.27,.53)),478.,2.8,.63,.51)
    coat=t.mix(t.remap(streak,.294,.512,.717,.016,True),prior,'493423')
    coat=t.mix(t.remap(streak,.587,.71,.0,.336),coat,'c09e73')
    t.set('Base Color',t.mix(1.,coat,t.remap(grain,.274,.734,.762,1.178),'MULTIPLY'))
 def blend_body(index,ob,male):
  xyz=read(ob.data.vertices);rings=xyz[:37*28].reshape(37,28,3);x=rings[:,:,0].mean(axis=1)
  mid=rings[:,:,2].mean(axis=1)
  sid=rings[:,0,1];up=rings[:,7,2]-mid
  # The root row is nestled under the finer coverts. Keep long primaries
  # in their separate fan, along with the marked secondary feathers.
  cursor=37*28
  for k in range(374):
   stop=cursor+40
   if np.linalg.norm(xyz[cursor]-xyz[stop])<.0019:stop+=32
   elif not male:raise ValueError((cursor,stop,k))
   q=xyz[cursor:stop]
   r=np.interp(q[:,0],x,mid)
   y0=q[:,1]/np.interp(q[:,0],x,sid);z0=(q[:,2]-r)/np.interp(q[:,0],x,up)
   norm=np.maximum(np.sqrt(y0*y0+z0*z0),1.)
   k=.282+.718/norm
   q[:,1]*=k
   q[:,2]=(q[:,2]-r)*k+r
   cursor=stop
  # Nest the fan under the folded wingtips, retaining the curled male
  # feathers. Pull the bright shaft margins in from the silhouette.
  assert cursor+2*4256+11*72+(84 if male else 0)==len(xyz),(cursor,len(xyz))
  for side in range(2):
   for j in range(8):
    a=cursor+4256*side+93*j
    raw=xyz[a:a+40].reshape(8,5,3)
    for k in (0,1):
     margin=xyz[a+40+16*k:a+56+16*k].reshape(8,2,3)
     tip=raw[:,k*4,:]
     margin[:,0,:]=.38*margin[:,0,:]+.62*tip
     if male:margin[:,1,:]=.77*margin[:,1,:]+.23*tip
    xyz[a:a+93,2]+=.0043*np.clip((-xyz[a:a+93,0]-.098)/.135,0.,1.)
  u=cursor+2*4256
  tail=xyz[u:u+11*72]
  t=np.clip((-tail[:,0]-.139)/.11,0.,1.)
  tail[:,2]-=(.036 if not male else .026)*t*t
  tail[:,0]-=.0042*t
  if male:xyz[u+11*72:,2]-=.008
  assign_array(ob.data.vertices,xyz);ob.data.update()
  for m in ob.data.materials:
   name=m.name
   if '凫羽' not in name:continue
   if any(x in name for x in ('尾翎','翼镜','白颈')):continue
   target='735338' if not male else '90897c' if any(z in name for z in ('湿灰','芦白')) else '632f22' if '赤褐' in name else '3b3024'
   t=Shader('',tree=m.node_tree);t.bs=next(nd for nd in t.nt.nodes if nd.type=='BSDF_PRINCIPLED')
   c=t.bs.inputs['Base Color'].links[0].from_socket
   p=t.tex();a=t.noise(t.vec('MULTIPLY',p,(.39,1.47,1.57)),359.,3.8,.73,.291)
   c=t.mix(.199 if not male else .257,c,target)
   t.set('Base Color',t.mix(1.,c,t.remap(a,.217,.782,.653,1.361),'MULTIPLY'))
 def down(i,ob,male,rng):
  body=ob.parent;roll=read(ob.data.vertices)[:37*28].reshape(37,28,3)
  ab=roll.mean(axis=1);x=ab[:,0]
  assert x[0]<-.222 and x[-1]>.165 and np.min(np.diff(x))>0.
  yr=roll[:,0,1];zr=roll[:,7,2]-ab[:,2];mid=ab[:,2]
  # One bend along the breast with the outline of each tip picked up
  # by a second, paler grade in the actual barb material.
  rr=rng.random
  rows=36 if i in (0,1,2) else 25;cols=44 if i in (0,1,2) else 29
  ni,nj=np.mgrid[:rows,:cols];u,v=ni.ravel(),nj.ravel()
  n=len(u)
  dx=.312/rows
  center=-.153+(u+rr(n)*.916)*dx
  arc=-.453+(v+.132+rr(n)*.786)*4.049/(cols-.09)
  # A thicker patch lies at the front of the breast. The folded,
  # longer primaries must stay above this layer.
  span=(.018+.016*rr(n))*(1.-.312*np.clip((center-.086)/.067,0.,1.))
  bend=(rr(n)-.517)*.091+.031*np.cos(arc)
  width=(.0048+rr(n)*.0042)*(1.-.27*np.clip((center-.119)/.033,0.,1.))
  surface=.0036+.0023*rr(n)
  amps=(rr(n)-.5)*.11
  # Fine buff scapulars lie above the side contour, fading into the
  # dark coverts before reaching the blue speculum.
  N=n
  iu,iv=np.mgrid[:9,:21];iu=iu.ravel();iv=iv.ravel()
  extra=len(iu);n+=extra
  profile=1.-np.abs(iv/10.-1.)
  shoulder=np.concatenate([np.zeros(N),.65+.35*profile])
  center=np.concatenate([center,.07-.01163*iu-.0216*profile+.009*(rr(extra)-.5)])
  arc=np.concatenate([arc,.254+1.119*profile+.097*(rr(extra)-.5)+np.where(iv<=10,0.,np.pi-.508-2.238*profile)])
  span=np.concatenate([span,.04+.023*rr(extra)])
  bend=np.concatenate([bend,-.078*np.cos(arc[N:])+.053*(rr(extra)-.5)])
  width=np.concatenate([width,.0065+.00349*rr(extra)])
  surface=np.concatenate([surface,.004+.0016*rr(extra)])
  amps=np.concatenate([amps,(rr(extra)-.5)*.135])
  curve=[(0.,.07,.0002),(.31,.77,.0028),(.59,1.,.0048),(.833,.865,.0061),(1.,.24,.0067)]
  vertices=np.zeros((n,len(curve),5,3),'f')
  values=np.empty((n,len(curve),5,4),'f')
  variation=rr(n);tan=rr(n);fluct=rr(n)
  for j,(s,w,off) in enumerate(curve):
   for k,h in enumerate([-1.,-.753,.0,.743,1.]):
    ax=center-span*s+.0038*abs(h)**2*s**2+.00082*(rr(n)-.5)
    a=arc+bend*s+h*w*width/np.maximum(np.interp(ax,x,yr),.036)
    q=off*(-.1+surface/.00439)-.00167*h*h*s+(.00046*rr(n)-.00025)
    lift=np.clip((.158-center)/.063,.61,1.)
    q*=lift
    q+=shoulder*(.0052+.0116*s+.00416*sin(s*pi))
    vertices[:,j,k,0]=ax
    vertices[:,j,k,1]=(np.interp(ax,x,yr)+q)*np.cos(a)
    vertices[:,j,k,2]=np.interp(ax,x,mid)+(np.interp(ax,x,zr)+q)*np.sin(a)
    variation1=variation+.23*fluct
    if not male:
     # Dark shaft, lighter and irregular buff margin. Avoid plates.
     t=np.clip(.09+.45*variation1+.188*(tan-.5)+.244*(k in (0,4))+.168*(j==4)-.074*(k==2)+.052-.059*shoulder,.016,.972)
     c=np.array([.047,.023,.012])+(np.array([.408,.244,.117])-[.047,.023,.012])*t[:,None]**1.49
    else:
     warm=np.clip((center-.061+.012*(tan-.5)-.007*np.cos(arc))/.028,0.,1.)
     warm=warm*warm*(3.-2.*warm)
     c=np.array([.346,.313,.263])*(1.-warm[:,None])+np.array([.18,.049,.026])*warm[:,None]
     c*=(.641+.358*variation1+.084*(k in (0,4))+.055*(j==4)-.063*shoulder)[:,None]
    values[:,j,k,:3]=c*(1.+amps[:,None])
    values[:,j,k,3]=1.
  idx=np.arange(n*25).reshape(n,5,5)[:,:-1,:-1].ravel()
  faces=np.stack([idx,idx+5,idx+6,idx+1],axis=1)
  t=Shader('羽缘 · 叠绒 %d'%i,'887052',.56)
  color=t.add('VertexColor');color.layer_name='覆羽'
  p=t.tex();streak=t.noise(t.vec('MULTIPLY',p,(.417,1.341,1.567)),428.,3.81,.647,.512)
  hue=t.mix(1.,color.outputs[0],t.remap(streak,.25,.729,.532,1.384),'MULTIPLY')
  t.set('Base Color',hue);t.set('Coat Weight',.12);t.set('Specular IOR Level',.187)
  t.set('Coat Roughness',.213);t.set('Sheen Weight',.12);t.bump(streak,.184,.000139)
  cover=meshobj('近水 · 细羽',vertices.reshape(-1,3).tolist(),faces.tolist(),[t.m],smooth=True,parent=body,col=ob.users_collection[0])
  ca=cover.data.color_attributes.new(name='覆羽',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',values.ravel())
  cover.data.update()
  if i in (0,1,2,3):
   droplets=Mesh();wet=D.materials['池雨 · 喙边水珠']
   for k in range(20 if i in (0,2) else 12):
    j=int(rng.integers(N,n))
    a=arc[j]
    if abs(cos(a))>.869:continue
    pt=V(vertices[j,3,2]);r0=.000447+.00168*rr()**1.74
    zdir=V((.042,cos(a),sin(a))).normalized()
    droplets.ball(pt+zdir*(.318*r0),(r0,.848*r0,.674*r0),wet,9,5,zdir.to_track_quat('Z','Y').to_matrix())
   if droplets.v:droplets.finish('近水 · 凝珠',parent=body,col=ob.users_collection[0])
  return n
 count=0
 for i,rec in enumerate(flock):
  root_ob=D.objects[rec['name']];male='雄' in rec['name'] or '青首' in rec['name']
  body=next(o for o in root_ob.children if o.name.startswith('凫身'))
  neck=next(o for o in root_ob.children if o.name.startswith('凫颈'))
  head=next(o for o in root_ob.children_recursive if o.name.startswith('凫首 · 眉斑'))
  r=np.random.default_rng(1600193+89*i)
  hood(i,head,male,r)
  nape(i,neck,male)
  blend_body(i,body,male)
  count+=down(i,body,male,r)
 note('CONTOUR FEATHERS',count)
dabblers()
