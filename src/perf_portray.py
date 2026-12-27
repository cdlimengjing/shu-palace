"""One reversible alternate fitting for the man behind the pear counter.
All coordinates here are local to the original actor, measured in metres.
The same field retargets the head, tied hair, brow fibres, lips and beard.
The shoulder refit uses chest space. Leave his wrists and the folded paper fixed."""
def portray():
 assert key=='fruit'
 h=D.objects['面 · 果摊主人']
 def verts(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3).astype(float)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
 def g(v):return np.exp(-v*v)
 def plaster(o,field):
  # Carry the displacement through all blend shapes. This also keeps the
  # pre-existing closed-lid poses from picking up any additional strain.
  me=o.data;pos=verts(me.vertices)
  delta=field(pos)
  for ref in [me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []):
   send(ref,verts(ref)+delta)
  me.update()
 def head(p):
  x,y,z=p.T;a=np.abs(x);s=np.sign(x)
  front=smooth((-.015-y)/.066)
  def patch(u,v,w,d):return g((a-u)/w)*g((z-v)/d)*front
  eye=patch(.030,-.002,.021,.015)
  brow=patch(.032,.016,.027,.008)
  temple=patch(.060,.012,.023,.032)
  bridge=patch(.004,-.023,.008,.024)
  nose=patch(.012,-.041,.014,.015)
  chin=patch(.021,-.095,.043,.023)
  jaw=patch(.053,-.073,.024,.021)
  hollow=patch(.051,-.052,.019,.016)
  bone=patch(.042,-.030,.018,.012)
  alar=patch(.016,-.046,.005,.006)
  lip=patch(.013,-.076,.023,.011)
  cheekline=patch(.025,-.063,.018,.028)*g((a-(.0126-.605*(z+.043)-13.5*(z+.046)**2))/.0039)
  bag=patch(.029,-.009,.019,.0039)
  trough=patch(.029,-.014,.016,.0045)
  pinch=patch(.008,.015,.004,.014)
  # Small amount of asymmetry at the brow, zygomatic arch and jaw angle.
  dx=s*(.00125*eye+.0004*brow-.0018*temple-.0032*jaw-.00245*hollow-.00128*chin+.00084*bone+.00102*lip)
  dx+=.00070*bridge-.00042*nose+.00097*jaw
  dy=-.00193*bridge-.00164*brow+.00133*pinch-.00183*nose+.00117*alar
  dy+=.00222*temple+.00191*jaw+.00293*hollow-.00102*bone+.00202*cheekline-.00093*chin
  dy+=.00042*lip-.00117*bag+.0014*trough
  dz=.00045*bone-.00212*jaw-.00082*hollow+.00097*nose-.00232*chin-.00095*lip
  dz+=.00069*s*eye+.00054*s*jaw+(-.00087+.00097*s)*brow
  # The topknot on the original model rose ~76 mm above the skull.
  # Gather the loose coil backward, tighten its sides and tilt the binding.
  cap=smooth((z-.081)/.05)
  knot=smooth((z-.113)/.018)*smooth((y+.049)/.05)
  dx+=-.041*cap*x+knot*(.0058-.145*x+.00133*np.sin(y*91+z*109))
  dy+=.0023*cap+knot*(.019-.134*(y-.048)+.00156*np.sin(92*x+43*z))
  dz+=-.0053*cap+knot*(-.315*(z-.112)-.0067-.138*x+.00283*np.sin(67*x+24*y))
  return np.stack((dx,dy,dz),axis=1)
 if 'resculpt' in args:
  # Unlike the surrounding flesh the two sclerae move as rigid shells.
  me=h.data;which=np.zeros(len(me.vertices),'i')
  for f in me.polygons:which[list(f.vertices)]=f.material_index
  mask=np.isin(which,[2,3])
  def face(p):
   q=head(p);sg=np.sign(p[mask,0])
   q[mask]=np.stack((.00121*sg,-.00089+0.*sg,.00055*sg-.00048),1)
   return q
  plaster(h,face)
  for kid in h.children:
   if kid.type=='MESH' and kid.name.startswith(('梳发','鬓角','近景 · 发际')):plaster(kid,head)
  # The expression keys had three separate corner lifts. Reduce their
  # cumulative effect where the mouth is nearly hidden by his beard.
  keys=me.shape_keys.key_blocks
  rest=verts(keys[0].data)
  x,y,z=rest.T
  lower=g((z+.076)/.023)*smooth((-.022-y)/.056)
  for name,weight in [('抬眼与收颊',.65),('颊肌 · 回应',.43),('颊角 · 舒开',.25)]:
   k=keys.get(name)
   if not k:continue
   p=verts(k.data);send(k.data,p-(p-rest)*(weight*lower[:,None]))
  me.update()
 if 'cutcloth' not in args:return
 robe=D.objects['通裁 · 05 · 果摊主人']
 panel=D.objects['市衣 · 交领右衽 05']
 core=robe.parent
 def clothing(p):
  if 'straight' in args:return np.zeros_like(p)
  x,y,z=p.T;a=np.abs(x);s=np.sign(x)
  # Keep the collar, piping and the robe underneath on a shared displacement
  # field. Suppress the seam above the clavicle. Arms form two shallow planes.
  top=smooth((z-.264)/.201)
  near=smooth((y+.316)/.178)
  away=smooth((y+.395)/.166)
  sleeve=smooth((a-.128)/.136)
  u=smooth((a-.059)/.146)
  u0=smooth((a-.117)/.183)
  fold=smooth((-y-.009)/.086)*near
  crown=g((z-.487)/.104)
  bend=g((z-.403)/.142)
  shoulder=(.0147*u+.0158*u0+.0119*u0*crown)*top*near
  shoulder+=.0122*sleeve*bend*away
  dx=-s*(shoulder+.0029*s*top*u*near)
  dy=fold*top*(.0081*u+.0045*sleeve)
  dz=-near*(.0145+.0067*u+.0072*s*u)*top
  dz-=near*(.0052+.0092*s*u0)*g((z-.518)/.071)
  # The sleeve hangs from the arm, while its upper diagonal pulls tight.
  # Broad tension lines converge under the arm rather than concentric ripples.
  ax=(a-.178)+.123*(z-.38)+.0093*s
  tension=(.0085*g((ax-.031)/.022)-.0061*g((ax-.066)/.017)+.0045*g((ax-.084)/.012))*g((z-.416)/.116)
  tension+=.0052*g((ax+.028)/.017)*g((z-.36)/.133)
  under=away*g((z-.359)/.124)*sleeve
  dx+=s*under*(.0047*np.sin(z*45+y*16+1.6*s)-.00332*np.sin((z+.47*y)*81.1+2.3*s))
  dy-=tension*fold
  dy+=fold*g((z-.317)/.111)*(.0038*g((a-.12+.11*(z-.358))/.019)-.0047*g((a-.095+.28*(z-.36))/.022))
  dz-=under*(.0096-.0033*s)
  return np.stack((dx,dy,dz),1)
 # The neck has its own joints, and the sash stays on the waist.
 skin=np.zeros(len(core.data.vertices),bool)
 for f in core.data.polygons:
  if f.material_index==1:skin[list(f.vertices)]=True
 def lining(p):
  d=clothing(p)
  d[skin]=0.
  return d
 plaster(core,lining);plaster(panel,clothing)
 def ease_arm(p):
  assert len(p)==4586
  # The geometric inside of the elbow is the shortest cloth path. The
  # section indices below are material rings, so they cannot hop between
  # folds across successive frames.
  for r in p[1002:].reshape(2,56,32,3):
   left,right=7,32
   t=np.linspace(0,1,right-left+1)[:,None,None]
   axis=r[right].mean(0)-r[left].mean(0)
   axis/=np.linalg.norm(axis)
   d=(r[28]-r[10])@axis
   weight=1-smooth((d-.126)/.100)
   for _ in range(2):weight=.6*weight+.2*(np.roll(weight,-1)+np.roll(weight,1))
   old=r[left:right+1].copy()
   straight=(1.-t)*old[0]+t*old[-1]
   m=(.08+.847*weight)[None,:,None]
   r[left:right+1]=old+m*(straight-old)
   region=r[4:35]
   for _ in range(5):
    m0=(.068+.151*weight)[:,None]
    region[1:-1]+=m0*(region[2:]+region[:-2]-2.*region[1:-1])
  return p
 def creases(p):
  for side,r in zip((-1,1),p[1002:].reshape(2,56,32,3)):
   # Three independent compression folds at the bend. Work in the sleeve
   # rings that turn with the elbow. Do not mix the moving crease into
   # either the cuff opening or the underarm seam.
   hz=np.arange(56)[:,None]
   ang=np.arange(32)[None,:]*tau/32
   center=r.mean(1,keepdims=True)
   ray=r-center;ray/=np.maximum(1e-8,np.linalg.norm(ray,axis=2,keepdims=True))
   fold=smooth((hz-1.)/8.)*smooth((38.-hz)/7.)
   short=smooth((ray[:,:,0]*side+.63)/1.01)
   u=hz+.81*np.sin(ang*2.0-.33*side)+1.4*np.sin(ang+.83*side)
   def pleat(x,wide):
    return g((x-.667)/wide)-.724*g((x+1.36)/(.91*wide))
   line=pleat(u-12.5-1.6*side,1.53)*(.0048+.00227*np.cos(ang+side))
   line+=pleat(u-21.4+.85*side+.77*np.sin(ang*2.8),1.38)*(.0067-.0014*side)
   line+=pleat(u-28.2+1.70*np.sin(ang+.353*side),1.27)*.0042
   line+=.00216*np.sin(5*ang+hz*.28)*g((hz-14.)/10.)
   r+=ray*(line*fold*short)[:,:,None]
  return p
 # The moving garment is sewn from one shared mesh. Apply the warp in each
 # pose, then verify every adjacent surface on the same anatomical motion.
 for data in [robe.data.vertices]+[k.data for k in robe.data.shape_keys.key_blocks]:
  p=verts(data);delta=clothing(p)
  q=ease_arm(p+delta) if 'elbow' in args else p+delta
  send(data,creases(q) if 'gathers' in args else q)
 robe.data.update()
 rest=verts(robe.data.vertices)
 robe.data.attributes['经纬无漂移'].data.foreach_set('vector',np.ascontiguousarray(rest,'f').ravel())
 if 'auditcloth' in args:
  from mathutils.bvhtree import BVHTree
  cols=[tuple(f.vertices) for f in robe.data.polygons]
  top={i for i,f in enumerate(cols) if max(rest[j,2] for j in f)>.268 and max(rest[j,1] for j in f)>-.306}
  rows=[]
  for k in list(robe.data.shape_keys.key_blocks)[1:]:
   p=verts(k.data)
   tree=BVHTree.FromPolygons(p.tolist(),cols)
   pairs=[(u,v) for u,v in tree.overlap(tree) if u<v and (u in top or v in top) and not set(cols[u]).intersection(cols[v])]
   rows.append([k.name,len(pairs),pairs[:6]])
  (out/'clothcheck.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
  note('ALTERATIONS',len(rows),'max',max(rows,key=lambda a:a[1]),'bad frames',sum(bool(r[1]) for r in rows))
 note('REFIT',robe.name,len(robe.data.vertices))
portray()
