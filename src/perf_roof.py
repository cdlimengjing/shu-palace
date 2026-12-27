"""An individually warped, solid fired ceramic replaces the flat backing and
the separately attached tubes only where the close lens sees them. The glazed tile
from the hot press and the rain clock share the same physical point in space."""
def press():
 fp=root/'work/performance/ceramic.f32'
 with fp.open('rb') as f:
  N,W,H,K=np.fromfile(f,'<i4',count=4).tolist()
  X=np.fromfile(f,'<f4').reshape(N,H,W,K)
 assert N==12 and K==6
 tiles=sorted([o for o in S.objects if o.name.startswith('缠枝勾头 · 窑口') and not o.hide_render],key=lambda o:o.location.x)
 assert len(tiles)>20, len(tiles)
 group(tiles[0].users_collection[0].name)
 Rand=random.Random(938421)
 # A field of clay, faint lead glaze variation, mineral deposits on protected areas.
 t=Shader('滴水 · 青绿窑变','354939',.32)
 A=t.add('Attribute');A.attribute_name='hearth'
 relief,biscuit,wash=t.split(A.outputs['Color'])
 p=t.pos();local=t.tex('Object')
 tx,ty,tz=t.split(local)
 a=lambda x,y:t.op('ADD',x,y)
 m=lambda x,y:t.op('MULTIPLY',x,y)
 inv=lambda x:t.op('SUBTRACT',1.,x)
 kiln_seed=t.add('ObjectInfo').outputs['Random']
 low=t.noise(p,7.1,5.25,.693,.473)
 sediment=t.noise(p,101.,4.67,.66,.28)
 salt=t.noise(p,527.,3.461,.722,.282)
 vein=t.noise(t.vec('MULTIPLY',p,(1.,.61,.216)),81.3,4.545,.659,.363)
 oxide=t.remap(a(m(sediment,.762),m(salt,.238)),.668,.797,.0,.952,True)
 clear=m(a(.21,m(wash,.79)),t.remap(vein,.173,.701,.37,.928))
 fine=t.add('TexVoronoi');fine.voronoi_dimensions='3D';fine.feature='DISTANCE_TO_EDGE'
 t.connect(fine.inputs['Vector'],t.vec('ADD',p,t.combine(m(salt,.00091),0.,m(sediment,.00164))))
 fine.inputs['Scale'].default_value=123.1
 crack=m(t.remap(fine.outputs[0],.003,.022,1.,0.),t.remap(low,.453,.792,.01,.37))
 layer=t.mix(t.remap(low,.267,.776,.09,.952),'203e35','54705a')
 layer=t.mix(1.,layer,t.remap(kiln_seed,0,1,.704,1.175),'MULTIPLY')
 layer=t.mix(t.remap(a(m(relief,.667),m(vein,.342)),.3,.819,.04,.57),layer,'688572')
 grime=m(m(t.remap(low,.241,.707,.913,.0),inv(m(relief,.59))),inv(clear))
 layer=t.mix(m(.562,grime),layer,'3f3726')
 layer=t.mix(1.,layer,t.remap(vein,.26,.72,.829,1.132),'MULTIPLY')
 layer=t.mix(crack,layer,'282d1e')
 layer=t.mix(oxide,layer,'503626')
 exposed=t.mix(t.remap(salt,.345,.686,.114,.959),'562f1d','95653f')
 t.set('Base Color',t.mix(t.remap(biscuit,.05,.79),layer,exposed))
 t.set('IOR',1.494)
 t.set('Roughness',a(t.remap(a(m(low,.619),m(clear,.387)),.142,.773,.449,.184),a(m(biscuit,.379),m(grime,.24))))
 t.set('Coat Weight',m(inv(biscuit),a(.138,m(.54,clear))))
 t.set('Coat Roughness',t.remap(sediment,.166,.81,.051,.244))
 t.bump(a(a(m(vein,.46),m(salt,.387)),a(m(crack,-.85),m(oxide,-.43))),.315,.00045)
 if 'kilndark' in args:
  # Weathered lead glaze. Coherent broad highlights live only on wet drainage paths.
  # At the angle of this lens a polished coating used to reflect the entire bright sky.
  t.set('IOR',1.47);t.set('Specular IOR Level',.228)
  t.set('Roughness',a(t.remap(a(m(low,.619),m(clear,.387)),.142,.773,.637,.386),a(m(biscuit,.227),m(grime,.157))))
  t.set('Coat Weight',m(inv(biscuit),a(.023,m(.218,m(clear,wash)))))
  t.set('Coat Roughness',t.remap(sediment,.166,.81,.197,.384))
  t.set('Coat IOR',1.366)
  clayshade=t.mix(1.,exposed,'b58a78','MULTIPLY')
  edge=t.mix(t.remap(a(m(biscuit,.62),m(salt,.368)),.423,.763),layer,clayshade)
  t.set('Base Color',t.mix(1.,edge,t.remap(m(vein,.83),.211,.612,.707,1.14),'MULTIPLY'))
  t.bump(a(a(m(vein,.48),m(salt,.553)),a(m(crack,-.97),m(oxide,-.48))),.483,.00103)
 glaze=t.m
 # Preserve the circular cap and surrounding battens. Remove the old trim on the exposed skirt.
 offset=H*W
 row,colx=np.mgrid[0:H-1,0:W-1];j=(row*W+colx).ravel()
 front=np.column_stack([j,j+W,j+W+1,j+1]).tolist()
 perimeter=np.r_[np.arange(0,W*(H-1),W),np.arange((H-1)*W,H*W-1),np.arange(H*W-1,W-1,-W),np.arange(W-1,0,-1)]
 assert len(set(perimeter))==2*(W+H-2)
 memo={};tips=[];centres=[]
 def tile(ix):
  if ix in memo:return memo[ix]
  points=X[ix].reshape(-1,K)
  x,z,y=points[:,:3].T
  vs=np.stack((.111+.001*x,-.001*y,-.0052-.001*z),axis=1)
  # Thrown clay at the outer edges rolls into the thicker rear backing.
  boundary=vs[perimeter];centre=np.array([.111,-.083,-.077])
  loops=[perimeter];arrays=[vs]
  lo=offset;facets=front.copy()
  attributes=[points[:,3:6]]
  for n,(shrink,dist) in enumerate(((.0008,.00164),(.0102,.0123),(.0257,.0191),(.044,.0205))):
   q=boundary+(centre-boundary)*np.array([shrink,.0,shrink])
   q[:,1]=boundary[:,1]+dist
   if n>1:q[:,1]=np.maximum(q[:,1],-.1055)
   prev=loops[-1];cur=np.arange(lo,lo+len(prev))
   facets+=np.column_stack((np.roll(prev,-1),prev,cur,np.roll(cur,-1))).tolist()
   arrays.append(q);loops.append(cur);lo+=len(prev)
   attributes.append(points[perimeter,3:6]*np.array([.23,1,.14]))
  arrays.append(centre[None,:]);attributes.append(np.zeros((1,3)))
  facets+=np.column_stack((np.roll(cur,-1),cur,np.full(len(cur),lo))).tolist()
  me=D.meshes.new('滴水 · 同模异烧 %02d'%ix)
  me.from_pydata(np.vstack(arrays).tolist(),[],facets)
  me.polygons.foreach_set('use_smooth',np.ones(len(facets),'?'));me.update()
  me.materials.append(glaze)
  attr=me.attributes.new('hearth','FLOAT_VECTOR','POINT')
  attr.data.foreach_set('vector',np.ascontiguousarray(np.vstack(attributes),'f').ravel())
  me.update()
  assert not me.validate(verbose=False)
  memo[ix]=me
  return me
 def attach():
  # Short return into the curved pan tile, partially visible under the rolled top lip.
  n=24;m0=Mesh()
  for side in range(2):
   for j in range(6):
    v=j*.2
    for i in range(n+1):
     u=i*2./n-1.
     m0.v.append((.111+.097*u,-.098+.235*v,-.009+.046*v+.014*u*u-(.019 if side else 0)))
  def t0(s,j,i):return (s*6+j)*(n+1)+i
  for s in range(2):
   for j in range(5):
    for i in range(n):
     q=[t0(s,j,i),t0(s,j,i+1),t0(s,j+1,i+1),t0(s,j+1,i)]
     m0.poly(q[::-1] if s else q,glaze,True)
   ic=n if s else 0
   for j in range(5):
    q=[t0(0,j,ic),t0(0,j+1,ic),t0(1,j+1,ic),t0(1,j,ic)]
    m0.poly(q[::-1] if s else q,glaze,True)
   jc=5*s
   for i in range(n):
    q=[t0(0,jc,i),t0(1,jc,i),t0(1,jc,i+1),t0(0,jc,i+1)]
    m0.poly(q[::-1] if s else q,glaze,True)
  tmp=m0.finish('瓦沟 · 返口',uv=True)
  data=tmp.data;kill(tmp)
  return data
 backer=attach() if 'kilndark' in args else None
 # Each piece preserves its parent transform, including kiln tilt and the original rain connection.
 caps={};closest=[];specimens=[]
 for i,ob in enumerate(tiles):
  if not -23.6<ob.location.x<-.2:continue
  old=ob.data
  pts=[v.co.copy() for v in old.vertices if v.co.z<-.176 and v.co.x>.088 and v.co.y<-.105]
  if not pts:continue
  tip=min(pts,key=lambda v:(ob.matrix_world@v).z)
  if old not in caps:
   cap=old.copy()
   bm=bmesh.new();bm.from_mesh(cap)
   oldtrim=[v for v in bm.verts if v.co.y<-.078]
   bmesh.ops.delete(bm,geom=oldtrim,context='VERTS')
   bm.to_mesh(cap);bm.free()
   caps[old]=cap
  ob.data=caps[old]
  which=(7*i+Rand.randint(0,3))%N
  # The wet edge meets the same parent-local position as the former glaze nib.
  geo=tile(which)
  edge=(H-1)*W+(W-1)//2
  delta=tip-geo.vertices[edge].co
  panel=obj('水流 · 莲瓣滴水',geo,pos=tuple(delta),parent=ob)
  if backer is not None:obj('滴水 · 压茬',backer,pos=tuple(delta),parent=ob)
  at=(ob.matrix_world@(delta+geo.vertices[edge].co))
  closest.append(((ob.matrix_world@tip)-at).length)
  tips.append(at);centres.append((ob,geo,delta))
  specimens.append([ob.name,which,list(at),list(delta)])
 assert len(specimens)>40
 # Additional mount where the upper clay nose turns back under the pan tile.
 # Hide no supporting timber or round cap. The small ridge below the new edge
 # is the far-distance flat proxy and is removed only at detailed tiles.
 for ob in list(S.objects):
  if 'kilndark' in args and ob.name.startswith(('瓦唇 · 细珠','滴水 · 茶褐微迹')):ob.hide_render=True
  if ob.name!='承运殿 · 十一间 · 下 · 滴水' or ob.hide_render:continue
  wt=ob.matrix_world
  if wt.to_3x3()[0][0]<.95:continue
  data=ob.data.copy();bm=bmesh.new();bm.from_mesh(data)
  candidates=[];bm.verts.ensure_lookup_table()
  for f in bm.faces:
   if len(f.verts)!=5:continue
   p=wt@f.calc_center_median()
   if not -18.57<p.y<-18.43 or not 14.54<p.z<15.2:continue
   if min(abs(p.x-tip.x) for tip in tips)>.059:continue
   # Original mesh uses one pentagonal sheet and two eight-vertex trims.
   n=min(v.index for v in f.verts)
   vs=[bm.verts[j] for j in range(n,n+21)]
   assert all((wt@v.co-p).length<.182 for v in vs)
   candidates.extend(vs)
  assert len(candidates)==21*len(tips), (len(candidates),len(tips))
  if candidates:
   bmesh.ops.delete(bm,geom=candidates,context='VERTS')
   bm.to_mesh(data);ob.data=data
   note('REPLACED FLAT TRIM',ob.name,len(candidates))
  bm.free()
 glass=D.materials.get('檐泉 · 折光')
 if glass:
  glints=Mesh()
  for ob,geo,delta in centres:
   if not -22.4<ob.location.x<-6.7:continue
   w=ob.matrix_world
   for k in range(Rand.randint(8,21)):
    row=Rand.randrange(19,H-11);col=Rand.choice([Rand.randrange(8,W-9),int(W*.50+Rand.gauss(0,6))])
    i=row*W+col
    v=geo.vertices[i];r=Rand.uniform(.00049,.00226)
    local=v.co+delta+v.normal*(r*.0228)
    glints.ball(w@local,(r,r*.771,r*Rand.uniform(.95,1.66)),glass,8,4)
  if glints.f:glints.finish('瓦面 · 未落清露')
 # Splintered grain and streaks that taper on the underside of the boards.
 patina=set()
 for ob in S.objects:
  if ob.name not in ('承运殿 · 十一间 · 下 · 飞檐','望板 · 木钉与椽头'):continue
  for i,mat in enumerate(list(ob.data.materials)):
   if ob.data.name in patina:break
   if mat is None or '鎏金' in mat.name or not mat.node_tree:continue
   if ob.name.startswith('承运殿') and i>6:continue
   new=mat.copy();ob.data.materials[i]=new
   t=Shader('',tree=new.node_tree)
   t.bs=next((v for v in t.nt.nodes if v.type=='BSDF_PRINCIPLED'),None)
   if not t.bs:continue
   def old0(k):
    ip=t.bs.inputs[k]
    return ip.links[0].from_socket if ip.is_linked else ip.default_value
   p=t.pos();xx,yy,zz=t.split(p)
   vertical=t.noise(t.vec('MULTIPLY',p,(1.,1.,.181)),37.,5.42,.66,.29)
   dark=t.noise(t.vec('MULTIPLY',p,(.31,.91,1.32)),62.21,6,.717,.464)
   fine=t.noise(t.vec('MULTIPLY',p,(.103,.89,1.74)),264.,4,.723,.387)
   grain=t.noise(p,7.931,4.36,.652,.44)
   smear=t.remap(a(m(.62,vertical),m(.38,grain)),.468,.752,.0,.616,True)
   age=t.remap(a(m(.43,grain),m(.57,dark)),.581,.746,.0,1.,True)
   worn=t.remap(a(m(.58,fine),m(.42,age)),.586,.791,.0,.915,True)
   c0=t.mix(1.,old0('Base Color'),t.remap(fine,.273,.717,.739,1.11),'MULTIPLY')
   c0=t.mix(m(.61,smear),c0,'312318')
   c0=t.mix(worn,c0,t.mix(dark,'3b241b','947052'))
   t.set('Base Color',c0)
   t.set('Roughness',t.mix(.48,old0('Roughness'),t.remap(vertical,.197,.747,.324,.821)))
   t.bump(a(m(fine,.36),m(worn,-.67)),.297,.00117,old0('Normal') if t.bs.inputs['Normal'].is_linked else None)
  patina.add(ob.data.name)
 note('PRESS',len(specimens),len(memo),'mould samples',N*W*H,'max contact error mm',round(max(closest)*1000,7))
 (out/'ceramic.json').write_text(json.dumps(dict(width=W,height=H,variants=len(memo),error_m=max(closest),points=specimens),ensure_ascii=False),encoding='utf8')
press()
