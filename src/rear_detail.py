"""Architectural study of the wings and rear enclosures. Preserve hall centres,
platforms, openings and column grids. Do not assign an archaeological date to a detail."""
import ast,subprocess,struct,io

def rear_joinery():
 R.seed(164231)
 chamber=group('46c｜后寝 · 檐廊格扇')
 mat=D.materials
 dark,wood,earth,ink,shade,verm,slate,bright=(mat[n] for n in ['老漆木','雨痕老木','营柱 · 深褐','漆木 · 烟褐','乌纱','营柱 · 旧绛','花基 · 砂石 2','望板 · 赭'])
 shaders=['孔雀绿琉璃','瓦垄 · 青釉','瓦垄 · 深碧','边垄 · 松花','勾头 · 窑青','脊瓦 · 翠褐','望板 · 赭','彩作 · 青灰','彩作 · 绛','彩作 · 白粉','旋彩','青枋','鎏金','筒瓦1']
 ns=dict(zip('green bluegreen pinegreen edgegreen greenware bronzetile redwood paint edgered cream teal blue gold tile'.split(),(mat[n] for n in shaders)))
 ns.update(globals())
 for key,material in zip('green bluegreen pinegreen edgegreen greenware bronzetile redwood paint edgered cream teal blue gold tile'.split(),shaders):ns[key]=mat[material]
 ns['rgreen']=[mat[shaders[i]] for i in [0,0,1,1,2,4,1,0,2]]
 data=(root/'src/temple.py').read_text(encoding='utf8')
 tree=ast.parse(data)
 tree.body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in ('tile_roof','bracket_set')]
 exec(compile(tree,'tile_profiles','exec'),ns)
 tile=ns['tile_roof'];bracket=ns['bracket_set']()
 deep=mat['瓦垄 · 深碧'];jade=mat['脊瓦 · 翠褐']
 blocks=[];tiles=[];screens=0
 paper=[]
 for j,(a,c) in enumerate([('6b5644','b99f76'),('8b7052','dbc49a'),('9c8668','decaa2'),('615342','ae9371')]):
  t=Shader('后殿竹纸 · '+str(j),a,.829)
  p=t.pos()
  tex=t.noise(t.vec('MULTIPLY',p,(1,.885,.511)),1.92,4.1,.61,.391)
  t.set('Base Color',t.mix(t.remap(tex,.211,.779),a,c));t.set('Specular IOR Level',.148)
  t.set('Emission Color',col(c));t.set('Emission Strength',.039 if j in (1,2) else .013)
  paper.append(t.m)
 def office(name,x,y,w,d,h,n,pl,sg=0):
  nonlocal screens
  o=next(o for o in D.objects if o.name.split('.')[0]==name and abs(o.location.x-x)<.1 and abs(o.location.y-y)<.1)
  if o.data.users>1:o.data=o.data.copy()
  assert o.data.users==1
  k=min(h/7,1.2);top=h+pl
  rz=o.rotation_euler.z
  # Cut the two original massing roofs away. Preserve the old clerestory, eave-level beams and all painted supports.
  me=o.data
  oldfaces=len(me.polygons)
  bm=bmesh.new();bm.from_mesh(me)
  delete=[]
  for face in bm.faces:
   m=me.materials[face.material_index].name
   z=face.calc_center_median().z
   if m=='孔雀绿琉璃' or (
    m in ('楠木','旋彩','朱漆') and
    (z>top+4.44*k or z>top+.69*k and (abs(face.calc_center_median().y)>d/2-.27 or abs(face.calc_center_median().x)>w/2-.27))):
    delete.append(face)
  bmesh.ops.delete(bm,geom=delete,context='FACES')
  bm.to_mesh(me);bm.free();me.update()
  assert oldfaces-len(me.polygons)>512
  # The small paper lights are lit by the overhang. A few lights have wooden shutters drawn.
  for p in paper:me.materials.append(p)
  idx={u.name:i for i,u in enumerate(me.materials)}
  clear=h-.8*k;step=w/n
  material={(j,s):pick([0,1,1,2,2,3]) for j in range(n) for s in [-1,1]}
  for poly in me.polygons:
   if me.materials[poly.material_index].name!='窗纱':continue
   j=min(n-1,max(0,int((poly.center.x+w/2)/step)))
   poly.material_index=idx[paper[material[j,1 if poly.center.y>0 else -1]].name]
  M=Mesh();front=verm if not sg else earth
  for s in [-1,1]:
   plane=s*(.5*d-min(1.25,.15*d))
   for j in range(n):
    ox=(j+.5)*step-w*.5
    offset=U(-.008,.008)
    def B(a,b,z,width,dp,high,m):
     M.box(ox+a,plane+s*b+offset,pl+z,width,dp,high,m)
    if s==-1 and abs(ox)<.1:
     # Deep central passage. Half-open solid leaves are hinged on the inside of the jambs.
     B(0,-.003,.044,step,.32,.126,dark)
     B(0,-.022,clear-.105,step+.12,.383,.278,front)
     for t in (-1,1):
      B(t*(step*.5-.092),0,.5*clear,.193,.321,clear,front)
      alpha=t*U(1.09,1.49)
      v=step*.443
      cx=t*(step*.5-.157)-t*cos(alpha)*v*.5
      cy=plane+.072+sin(abs(alpha))*v*.5
      M.box(cx,cy,pl+.49*clear,v,.16,clear*.949,front,-alpha)
      for row in (.183,.669,.908):
       M.box(cx-.096*sin(alpha),cy-.096*cos(alpha),pl+row*clear,v,.094,.113,ink,-alpha)
     continue
    screens+=1
    lower=.305*clear;upper=.915*clear;span=upper-lower;screen=.84*step
    B(0,.122,lower,screen+.22,.188,.167,front)
    B(0,.115,upper,screen+.193,.18,.143,dark)
    for k1 in (-1,1):
     B(k1*.5*screen,.13,clear*.489,.144,.182,.906*clear,front)
    # Broad framing rails and thin vertical tracery, joined in four panels per bay.
    for ip in range(1,16):
     width=.109 if ip%4==0 else .048
     B((ip/16-.5)*screen,.126,lower+.5*span,width,.102,span,ink if ip%4 else front)
    for ip in range(1,9):
     B(0,.127,lower+ip/9*span,screen,.071,.052 if ip not in [2,7] else .101,dark if ip in [2,7] else wood)
    for ip in range(4):
     cx=screen*((ip+.5)*.25-.5);wi=screen*.238
     B(cx,.09,.492*lower,wi,.124,lower*.706,earth if sg else dark)
     B(cx,.157,.492*lower,wi-.135,.023,lower*.706-.146,bright if not sg else wood)
     if material[j,s]==0 and (ip==0 or ip==3):
      B(cx,.167,lower+.5*span,wi,.056,span,earth)
      for dz in [.146,.871]:B(cx,.207,lower+dz*span,wi,.04,.092,ink)
     for a in (-1,1):
      B(cx+.398*wi*a,.182,lower*.499,.036,.021,lower*.617,front)
   # Exposed purlins and brackets. Secondary wings have a smaller, simpler order.
   for bj in range(2*n+1):
    xx=(bj/(2*n)-.5)*w
    sc=k*(.831 if bj%2 else .993)
    orient=rz+(0 if s<0 else pi)
    if sg and bj%2:continue
    ab=V((x,y,top+.061))+Matrix.Rotation(rz,3,'Z')@V((xx,s*d/2,0))
    instance(bracket,ab,orient,sc,name='后殿 · 柱头铺作')
    if not bj%2:
     for dl,rad,colour in [(-.647,.348,deep),(-.721,.353,bright),(-.855,.352,ink)]:
      M.lathe((xx,s*d/2,top+dl*k),[(rad*k,-.046),(rad*k,.046)],colour,12)
   for j in range(1,round(d/3)):
    ab=V((x,y,top+.05))+Matrix.Rotation(rz,3,'Z')@V((s*.5*w,(j/round(d/3)-.5)*d,0))
    instance(bracket,ab,rz+s*.5*pi,.941*k,name='后殿 · 柱头铺作')
   # Concealed stone apron to the short walls. Keep seal and drip line at the base.
   for dz,depth,height,m in [(.18,.48,.378,slate),(.474,.429,.184,ink),(clear-.236,.442,.264,front)]:
    M.box(s*(w*.5-.9),0,pl+dz,depth,d-2*min(1.25,.15*d),height,m)
  f=M.finish(name+' · 后檐格扇',(x,y,0),rz,uv=True)
  blocks.append((2,1234,.96,f.data))
  def roofsets(label,W,D,z,high,half):
   start=len(chamber.objects)
   tile(label,x,y,W,D,z,high,half,0)
   return list(chamber.objects)[start:]
  if not sg:
   under=roofsets(name+' · 次檐',w+5.6*k,d+5.6*k,top+1.23*k,h*.57,True)
   upper=roofsets(name+' · 殿顶',w+.7*k,d+.7*k,top+4.68*k,h*.86,False)
   # Fill any narrow gap between the two runs behind the fascia.
   rail=Mesh()
   for s in (-1,1):
    rail.box(0,s*(d/2-2.44*k),top+3.065*k,w-4.68*k,.263*k,1.27*k,front)
    rail.box(s*(w/2-2.44*k),0,top+3.063*k,.273*k,d-4.73*k,1.35*k,front)
   rail.finish(name+' · 檐内夹层',(x,y,0),uv=True)
   for me0 in {a.data for a in under+upper}:blocks.append((1,1100+y,.982,me0))
  else:
   if not tiles:
    cluster=roofsets('寝庑 · 偏殿',w+4.2*k,d+4.2*k,top+1.27*k,min(d*.44,h*.8),False)
    for t in cluster:
     tiles.append((t.data,t.rotation_euler.z,t.name.split('.')[0]))
     t.rotation_euler.z+=rz
    for me0 in {a.data for a in cluster}:blocks.append((1,1799,.873,me0))
   else:
    for me0,a,nm in tiles:instance(me0,(x,y,0),a+rz,name=nm)
  note('REAR HALL',o.name,x,y,oldfaces,len(me.polygons),len(chamber.objects))
 for name,y,w,d,h,n in [('圜殿',89,49,24,8,9),('存心殿',164,53,25,8.2,9),('寝殿',240,45,19,7,9),('后寝',313,36,16,6,7)]:
  office(name,0,y,w,d,h,n,2)
 for s in [-1,1]:
  for y in [85,162,245,316]:office('配殿',63*s,y,43,11,5.1,9,1,s)
 kill(bracket)
 # Reinstate short stretches of wall next to the five gates. Side wickets leave service routes open.
 paths=json.loads((root/'records/rear.json').read_bytes())
 other=json.loads((root/'records/private.json').read_bytes())
 route=[]
 for x,y,u,v,*extra in paths['walks']:
  route.extend([(x+u*t,y+v*t) for t in np.linspace(-.018,1.03,41)])
 for record in other['performers']:
  route.extend([q[1:3] for q in record['points']])
 route=np.array(route)
 closest=999
 for yy in [58,132,200,279,344]:
  M=Mesh()
  for side in [-1,1]:
   def through(start,end):
    nonlocal closest
    cx=side*(start+end)*.5
    gap=np.linalg.norm(np.maximum(np.abs(route-[cx,yy])-[.5*(end-start),.41],0),axis=1)
    closest=min(closest,float(gap.min()))
    for z0,depth,h,m in [(1.904,.772,4.014,mat['宫墙']),(.246,.941,.692,mat['砖砌']),(.63,.987,.102,slate),(3.927,1.001,.173,front0),(4.102,1.256,.227,deep),(4.286,.914,.197,deep),(4.456,.368,.177,jade)]:
     M.box(cx,yy,z0,end-start,depth,h,m)
   front0=mat['朱漆']
   through(4.023,11.207);through(14.18,23.03)
   for t in [-1,1]:
    M.box((12.69+t*1.45)*side,yy,1.884,.227,.719,3.88,earth)
    M.box(12.69*side,yy+t*.476,3.82,3.91,.211,.264,ink)
    M.beam((12.69*side,yy+t*.939,4.025),(12.69*side,yy,4.548),.147,.135,wood)
    M.face([(12.69*side+u*2.045,yy+t*1.19*v,4.654-.662*v) for u,v in [(-1,0),(1,0),(1,1),(-1,1)]],deep)
   M.box(12.69*side,yy,4.627,4.322,.273,.296,deep)
   M.box(12.69*side,yy,3.61,3.18,.561,.287,verm)
   M.box(12.69*side,yy,-.04,3.19,2.88,.121,slate)
  f=M.finish('寝院 · 随墙小门',(0,0,0),uv=True)
  blocks.append((4,882+yy,.997,f.data))
 assert closest>.602,closest
 note('CLOSURES',closest,'PANELS',screens)
 # The small workrooms at two partitions formerly intersected the transverse wall.
 # Recess the entire outbuilding, including its gable and the shadow fascia, from that wall.
 source=D.objects['礼仪庭与内外署院'].data
 assert source.users==1
 array=np.empty((len(source.vertices),3),'f')
 source.vertices.foreach_get('co',array.ravel())
 H=Mesh()
 ends=np.empty((len(source.edges),2),'i');source.edges.foreach_get('vertices',ends.ravel())
 centers=[]
 for y in [135.,211.,282.,354.]:
  for x in (-67.,-40.,40.,67.):
   mask=(np.abs(array[:,0]-x)<12.5)&(np.abs(array[:,1]-y)<5.34)&(array[:,2]>-.61)
   # Move complete connected elements only, never a corner of a neighbouring asset.
   hit=mask[ends]
   broken=hit[:,0]^hit[:,1]
   if np.any(broken):raise AssertionError(('component split',x,y,int(broken.sum())))
   sub=array[mask]
   assert len(sub)>160
   if y in (135.,282.):
    damp= .511 if y==135 and abs(x)>54 else .636
    # North boundary is unchanged except at the base of the narrower side dais.
    end=y+(2.541 if damp==.511 else 4.872)
    if damp==.511:damp=.407
    sub[:,1]=end+(sub[:,1]-(y+4.92))*damp
    sub[:,2]*=.833 if damp<.5 else .919
    assert sub[:,1].min()>(133.13 if y==135. else 280.21)
    array[mask]=sub
   # Read the actual extents from the continuous, hand-deformed blocks.
   cen=(float(sub[:,1].max())+float(sub[:,1].min()))*.5
   height=np.percentile(sub[:,2],71.)
   span=np.ptp(sub[:,1]);limit=np.max(np.abs(sub[:,0]-x))
   if span<4.:assert y==135 and abs(x)==67
   w=limit-.591;d=span*.465
   ht=min(height,sub[:,2].max()*.678)
   centers.append([x,y,cen,float(w),float(d),float(ht)])
   def B(x1,y1,z,a,b,h,m):H.box(x+x1,cen+y1,z,a,b,h,m)
   for s in [-1,1]:
    fy=s*d
    if d>2.1 or s==1:
     B(0,fy,ht*.164,2*w,.21,.162,earth)
     B(0,fy,ht*.79,2*w,.187,.191,ink)
     for j in range(5):
      c0=w*(j-2)*.399;v=w*.286
      if j==2:
       B(c0,fy,ht*.378,v*.864,.203,ht*.787,ink)
       for f in [-1,1]:
        B(c0+f*v*.276,fy+.113*s,ht*.365,v*.273,.12,ht*.721,wood)
       continue
      B(c0,fy,ht*.485,v,.208,ht*.435,pick([shade,earth,ink]))
      for f in [-1,1]:
       B(c0,fy+s*.122,ht*(.485+.207*f),v+.138,.104,.112,bright)
      for i in range(-4,5):B(c0+i*v*.111,fy+s*.123,ht*.482,.074,.085,.434*ht,wood)
    B(s*(w+.036),0,ht*.19,.21,2*d,.224,ink)
    B(s*(w+.047),0,ht*.721,.21,2*d,.181,ink)
    for t in [-1,1]:
     B(s*(w+.042),t*.374*d,ht*.453,.199,.601*d,.347*ht,ink)
     for kk in range(-2,3):B(s*(w+.147),t*.374*d+kk*.113*d,ht*.449,.103,.079,.362*ht,wood)
 source.vertices.foreach_set('co',array.ravel());source.update()
 H.finish('寝院 · 庑房板窗',uv=True)
 # Run the original C++ joinery solver on each new tile and screen prototype, once per shared mesh.
 binary=io.BytesIO()
 binary.write(struct.pack('<III',0x4a433031,0,len(blocks)))
 for mode,seed,scale,me in blocks:
  n=len(me.vertices)
  binary.write(struct.pack('<IIIf',mode,n,seed,scale))
  coords=np.empty(n*3,'f')
  me.vertices.foreach_get('co',coords);binary.write(coords.tobytes())
 inp=root/'work/rear-warp.in';out=root/'work/rear-warp.out'
 inp.write_bytes(binary.getvalue())
 executable=root/'work'/('joinery.exe' if os.name=='nt' else 'joinery')
 child=subprocess.run([str(executable),str(inp),str(out)],capture_output=True,check=True)
 message=child.stdout.decode().strip()
 note('REAR JOINERY',message)
 with out.open('rb') as f:
  for _,_,_,me in blocks:
   a=np.frombuffer(f.read(len(me.vertices)*12),dtype='<f4')
   assert np.isfinite(a).all()
   me.vertices.foreach_set('co',a);me.update()
  assert f.read(1)==b''
 document=dict(courts=5,major=4,wings=8,lights=screens,serviceWings=centers,minPassageGap_m=closest,solver=message,
   facets=sum(len(m.polygons) for m in {o.data for o in chamber.objects if o.type=='MESH'}))
 (root/'records/rear_detail.json').write_text(json.dumps(document,ensure_ascii=False,indent=1),encoding='utf8')
 note('REAR DETAILS',len(chamber.objects),document['facets'])
rear_joinery()
