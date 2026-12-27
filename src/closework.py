"""Close studies under the arcade. Tailor the shoulder cap, softened edge of the hair,
tea service and folded lapels in the geometry, before lighting or image formation."""
import ast
from mathutils.bvhtree import BVHTree
def take_finish():
 # Reuse the sewing pattern of the attendant under the pavilion.
 text=(root/'src/handfinish.py').read_text(encoding='utf8')
 src=text[text.index('def lapels'):text.index(' # Smooth the elbows')]+""" return head
"""
 src+=text[text.index('def complexion'):text.index(' # For a carrier')]
 src=src.replace('range(1005,1133)','range(611,765)')
 exec(compile(src,'borrowed_seam','exec'),globals())
take_finish()
def cloth_lift(owner,table):
 sleeves=[o for o in owner.children if o.name.startswith('通袖')]
 checks=[]
 for ob in sleeves:
  keys=ob.data.shape_keys
  side=-1 if '左' in ob.name else 1
  for key in keys.key_blocks:
   if not key.name.startswith('通袖'):continue
   d=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',d)
   p=d.reshape(-1,32,3)
   mid=p.mean(axis=1,keepdims=True)
   u=np.linspace(0,1,len(p))[:,None,None]
   # Cloth comes off the torso as a continuation of the sloped shoulder.
   # The first rings stay hidden inside the body, then expand into a wide sleeve.
   g=np.exp(-((u-.043)/.168)**2)
   p[:]=mid+(p-mid)*(1-.128*g)
   p[:,:,0]-=side*.0285*g[:,:,0]
   p[:,:,2]-=.019*g[:,:,0]
   p[:4,:,0]-=side*np.array([.033,.027,.019,.011])[:,None]
   if table:
    # The back edge of the tabletop is at local y=-.4485. Let the cuff fall
    # outside that edge or settle against the top. Keep the wrist position.
    X,Y,Z=p.transpose(2,0,1)
    depth=.5*(1+np.tanh((.872-Z)*36))
    rim=.5*(1+np.tanh((.456-np.abs(X))*77))
    enough=np.logaddexp(0,(-.4252-Y)*51)/51
    Y+=depth*rim*enough
    trans=np.clip((-.391-Y)/.059,0,1)
    Z+=np.maximum(0,.818-Z)*trans*rim
    checks.append(int(np.count_nonzero((Y<-.44849)&(np.abs(X)<.4465)&(Z<.79901))))
   key.data.foreach_set('co',d)
  # No open upper sleeve end on the silhouette.
  end=ob.data
  first=next(p for p in end.polygons if max(p.vertices)<64)
  assert first
  for md in ob.modifiers:
   if md.type=='SUBSURF':md.render_levels=2
 if table:assert sum(checks)==0,checks
 note('SHOULDERS',owner.name,'sleeve poses checked against tabletop',len(checks),'intrusions',sum(checks))
def hairline(owner):
 head=next(o for o in owner.children if o.name.startswith('面 ·'))
 model=head.data
 rng=random.Random(7353+len(model.vertices));r=rng.uniform
 points=[v.co.copy() for v in model.vertices]
 skin=[p.vertices[:] for p in model.polygons if '面色' in model.materials[p.material_index].name]
 hair=[p.vertices[:] for p in model.polygons if '鬓发' in model.materials[p.material_index].name]
 hb=BVHTree.FromPolygons(points,hair)
 sb=BVHTree.FromPolygons(points,skin)
 lock=Mesh();dye=[D.materials['鬓发 · '+str(i)] for i in (0,1,2,3)]
 # A thin line of short separate hairs bridges skin and pulled-back locks.
 for j in range(415):
  a=r(-1.308,1.294);N=V((sin(a),-cos(a),0))
  def trace(tree,z,angle=a):
   n=V((sin(angle),-cos(angle),0))
   return tree.ray_cast(V((0,.014,z))+n*.212,-n,.213)[0]
  low=.018-.029*abs(sin(a))**3;high=.079
  if trace(hb,high) is None:continue
  for k in range(7):
   mid=(low+high)*.5
   if trace(hb,mid) is None:low=mid
   else:high=mid
  p=trace(sb,low-r(.001,.0071))
  q=trace(hb,high+.002)
  if p is None or q is None:continue
  if not .0002<(q-p).length<.016:continue
  v=r(.092,.191)*(1 if sin(a+.14)>0 else -1)
  w=trace(hb,high+r(.018,.031),a+v)
  if w is None or (w-q).length>.038:continue
  line=[p+N*.00015,p.lerp(q,.614)+N*r(.00017,.00167),q+N*.00058,q.lerp(w,.56)+N*.00118,w]
  lock.tube(line,[.000031,.000171,.000291,.000163,.000032],rng.choice(dye),4,False)
 # Gentle irregular eyebrows with tapered shafts. Shift hairs up and out at the brow ridge.
 for side in (-1,1):
  for i in range(114):
   t=r(.0,.964);x=side*(.014+.0412*t)
   z=.0137+.0051*sin(t*pi)-.0028*t+r(-.00191,.00182)
   p=sb.ray_cast((x,-.24,z),(0,1,0),.25)[0]
   v=sb.ray_cast((x+side*r(.0014,.0049),-.24,z+r(.0001,.00221)),(0,1,0),.25)[0]
   if p is None or v is None:continue
   lock.tube([p,p.lerp(v,.41)-V((0,.00113,0)),v-V((0,.00035,0))],[.000051,.000251,.000039],rng.choice(dye),4,False)
 if lock.f:lock.finish('近景 · 发际与眉梢',parent=head)
 # Break the straight, dark, continuous outline of the eye and add small irregularities through the cheeks.
 for j,m in enumerate(list(model.materials)):
  if '面色' not in m.name:continue
  new=m.copy();new.name='近景 · 皮肤浅纹';model.materials[j]=new
  t=Shader('',tree=new.node_tree);t.bs=next(k for k in t.nt.nodes if k.type=='BSDF_PRINCIPLED')
  inp=t.bs.inputs['Base Color'];prev=inp.links[0].from_socket if inp.links else inp.default_value[:]
  p=t.tex();x,y,z=t.split(p)
  freckles=t.noise(p,347.7,3.12,.599,.19)
  large=t.noise(p,32.41,4.3,.646,.21)
  base=t.mix(1,prev,t.remap(large,.24,.877,.918,1.133),'MULTIPLY')
  reg=t.remap(t.op('ABSOLUTE',t.op('ADD',z,.018)),.009,.035,.66,0,True)
  base=t.mix(t.op('MULTIPLY',reg,t.remap(freckles,.662,.773,.0,.588,True)),base,'744532')
  t.set('Base Color',base)
  t.set('Roughness',t.remap(large,.161,.843,.417,.693))
  t.set('Specular IOR Level',.283);t.set('Subsurface Weight',.179)
  t.set('Subsurface Scale',.0027)
  t.bump(t.noise(p,1021,2.16,.551,.137),.134,.000177)
def better_pot():
 # Replace the angular handle and the filled spout with a smoothly curved, hollow mouth.
 old=D.objects['榭下 · 沏茶一壶双盏']
 tray=old.parent;assert tray.name.startswith('茶盘')
 text=(root/'src/everyday.py').read_text(encoding='utf8')
 sub=text[text.index(' M=Mesh();tea='):text.index(" # Side-handle")]
 sub+='''
 def hermite(values,steps=6):
  v=np.array(values);q=[]
  for k in range(len(v)-1):
   A,B,C,D=v[max(0,k-1)],v[k],v[k+1],v[min(len(v)-1,k+2)]
   for u in np.linspace(0,1,steps,endpoint=False):
    q.append(.5*(2*B+(C-A)*u+(2*A-5*B+4*C-D)*u**2+(-A+3*B-3*C+D)*u**3))
  return np.vstack(q+[v[-1]])
 h=hermite([(.018,.055,.106,.013),(.045,.086,.119,.01),(.068,.102,.124,.0084),(.089,.109,.115,.00774),(.098,.107,.096,.00773),(.096,.099,.074,.00833),(.072,.079,.049,.0091),(.036,.052,.043,.0112)])
 M.tube(h[:,:3],h[:,3].tolist(),tea,15)
 sp=hermite([(-.041,-.014,.062,.023),(-.066,-.033,.071,.021),(-.079,-.046,.086,.017),(-.094,-.057,.117,.0128),(-.112,-.067,.133,.011),(-.119,-.071,.138,.012)])
 a=len(M.v)
 M.tube(sp[:,:3],sp[:,3].tolist(),tea,24,False)
 k=len(M.v)-24
 q=np.array(M.v[k:])-sp[-1,:3]
 for i,(r,z) in enumerate([(.969,.00046),(.877,.0007),(.797,.0),(.719,-.0074),(.673,-.012),(.592,-.0177)]):
  idx=len(M.v);v=sp[-1,:3]+z*np.array([-.727,-.416,.55])
  M.v.extend((v+q*r).tolist());M.bridge(idx-24,idx,24,tea if i<4 else clay,True)
 M.poly(tuple(range(idx,idx+24)),mat('乌纱'))
'''
 sub+=text[text.index(' for x in [-.141,.14]'):text.index(" run('deck')")]
 ctx=dict(globals(),tray=tray,mat=lambda n:D.materials[n])
 exec('def build():\n'+sub+'\nbuild()',ctx)
 kill(old)
 next(q for q in tray.children if q.name.startswith('榭下 · 沏茶一壶双盏')).name='榭下 · 沏茶一壶双盏'
def close_finish():
 group('43｜西庑 · 收叶')
 man=D.objects['100 · 扫花径']
 ob=next(o for o in man.children if o.name.startswith('交领'))
 # Save the existing wrapped sash while replacing the two loose ends near the chest.
 result=lapels(man);complexion(result)
 for o in list(ob.children):
  if o.name.startswith('短褐 · 颈后'):o.hide_render=True;o.hide_viewport=True
 cloth_lift(man,False);hairline(man)
 group('19d｜东苑水榭')
 server=D.objects['63 · 榭下奉茶']
 cloth_lift(server,True);hairline(server);better_pot()
 # Minute movement in the wrists and shoulders has already been solved on the original clock.
 note('CLOSE WORK',len(S.objects))
close_finish()
