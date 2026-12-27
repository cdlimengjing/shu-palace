"""Remove secondary protrusions, patch the market awnings and better articulate court roofs."""
def remove_old():
 # Only delete whole obsolete pieces from the old layer; retain the new occupied stalls and
 # the existing dwellings behind them. Avoid cutting an intersecting roof by a single face.
 def cut(name,test):
  o=D.objects[name];me=o.data
  bm=bmesh.new();bm.from_mesh(me)
  left=set(bm.verts);discard=[]
  while left:
   seed=left.pop();curr=[seed]
   for v in curr:
    for e in v.link_edges:
     w=e.other_vert(v)
     if w in left:curr.append(w);left.remove(w)
   pts=[o.matrix_world@v.co for v in curr]
   x,y,z=[.5*(max(a)+min(a)) for a in zip(*pts)]
   if test(abs(x),y,z,pts,curr):discard.extend(curr)
  note('Subtract',name,len(discard),len(bm.verts))
  bmesh.ops.delete(bm,geom=discard,context='VERTS')
  bm.to_mesh(me);bm.free();me.update()
 cut('里巷 · 署后小院与菜圃',lambda x,y,z,p,q:
   (x<20 and -412<y< -268.5) or (24.3<x<72 and any(abs(y-y0)<3.92 for y0 in [164,247,299])))
 def half(x,y,z,pts,curr):
  # Older, rigid stall canopy. These often intersected the new lower cloth.
  if y< -271 and 19.1<x<24.2 and 2.16<z<2.73 and len(curr)==8:
   return any(f.calc_area()>21. for v in curr for f in v.link_faces)
  return False
 # The old canopy posts are retained as ties for the improved canopies.
 A=D.objects['过街檐下']
 table={}
 R.seed(71978)
 for f in A.data.polygons:
  x,y,z=A.matrix_world@f.center
  if y>-271. or not (19.1<abs(x)<24.2) or not (2.16<z<2.76) or f.area<21.0:continue
  table[(copysign(1,x),round((y+279)/11.38))]=[x,y]
 cut('过街檐下',half)
 group('36｜后殿瓦作与坊肆')
 M=Mesh();poles=mat('雨痕老木');lash=mat('棕绳')
 # Pull the fabric back from the lower forward awning. A separate rope ridge now carries the front edge.
 for j,(x,y) in enumerate(table.values()):
  s=copysign(1,x)
  c=mat('篷布'+str(pick([0,1,3,4,5,6])))
  w=U(2.85,3.355);phase=U(0,tau)
  def surface(a,r):
   front=max(20.69,abs(x)-1.98)
   xx=front+(abs(x)+2.257-front)*a
   return (s*xx,y+w*r,2.819+.336*a-.125*sin(pi*a)-.133*cos(r*pi*.5)+.044*cos(13*r+phase+3.167*a)+.024*sin(23*r+4.41*a))
  M.grid([[surface(a,r) for r in np.linspace(-1,1,29)] for a in np.linspace(0,1,10)],c,True)
  for a in [0,1]:
   M.tube([surface(a,r) for r in np.linspace(-1,1,32)],.024,lash,5)
   for r in [-1,1]:
    p=V(surface(a,r))
    q=V((x+s*(a*2-1)*1.97,y+r*2.79,2.52+(a*2-1)*1.97*.14))
    M.rod(q,p,.047,poles,6)
    M.rod(p,p-V((0,0,.158)),.018,lash,5)
  for r in (-1,0,1):
   M.tube([surface(a,r) for a in np.linspace(0,1,9)],.021,lash,4)
 # Service doors and waterproof skirting on blank gables of the first two shops.
 for x,y,w,d,h in [(22.066,-252.633,.32,6.052,3.31),(30.055,-252.63,.26,5.431,3.28)]:
  M.box(x-.004,y,.221,.178,d+.272,.482,mat('砖砌'))
  M.box(x-.006,y,h-.31,.171,d+.145,.201,poles)
  for j in [-1,0,1]:
   v=y+j*d*.46
   M.box(x-.031,v,h*.493,.184,.221,h*.986,poles)
   M.rod((x-.076,v,.012),(x-.076,v,.377),.183,mat('阶石'),8)
  for v in [y-1.4,y+1.416]:
   M.box(x-.097,v,1.613,.112,1.566,1.225,mat('漆木 · 烟褐'))
   for j in range(9):
    M.box(x-.174,v+(j-4)*.168,1.613,.077,.091,1.23,poles)
   for z in (1.013,1.58,2.217):
    M.box(x-.162,v,z,.161,1.747,.111,poles)
  M.box(x-.109,y,2.408,.466,d-.148,.09,mat('筒瓦3'),(0,-.146,0))
 M.finish('街市 · 双层幌和山墙',uv=True)
 # Dark kiln-fired roof clay scatters most grazing light in a wet overcast sky.
 for m in D.materials:
  if not m.name.startswith(('筒瓦','孔雀绿琉璃','边垄 · 松花')) or not m.node_tree:continue
  t=Shader('',tree=m.node_tree);t.bs=next((n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if not t.bs:continue
  q=t.pos();wet=t.noise(q,1.646,5,.622,.306)
  t.set('Roughness',t.remap(wet,.219,.774,.392 if '筒' in m.name else .289,.768 if '筒' in m.name else .636))
  t.set('Coat Weight',.051 if m.name.startswith('筒瓦') else .211);t.set('Coat Roughness',.286)
  t.set('Specular IOR Level',.297)
 # Blend the grey earth between the pavers with the stone itself.
 t=Shader('檐内 · 旧石条','5b584e',.672)
 M0=D.materials.get('雨庭')
 p=t.pos();x,y,z=t.split(p)
 patch=t.noise(p,.429,5,.68,.131);v=t.noise(p,2.84,6,.661,.42)
 colour=t.mix(t.remap(v,.286,.684,.034,.676),'504d45','897f74')
 t.set('Base Color',t.mix(t.remap(patch,.261,.767,.03,.652),colour,'4c493f'))
 t.set('Roughness',t.remap(patch,.186,.791,.364,.822))
 t.bump(v,.359,.017)
 w=D.objects['宮垣 · 内外城及三桥'];me=w.data;me.materials.append(t.m)
 for f in me.polygons:
  p=w.matrix_world@f.center
  if p.z<.099 and me.materials[f.material_index]==M0 and abs(p.x)<99 and p.y>0:f.material_index=len(me.materials)-1
 note('awning panel count',len(table))
remove_old()
