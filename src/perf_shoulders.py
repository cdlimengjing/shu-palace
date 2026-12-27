"""One tailored animated surface for the upper robe, from collar through both elbows.
The outer sleeves and the bodice join at shared vertices. Keep the existing wrists,
overlap at the robe front, book, parcel, lining and trim on their original clocks."""
def tailored():
 from mathutils.bvhtree import BVHTree
 raw=(root/'src/paper_rain.py').read_text('utf8')
 ns=globals().copy()
 exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world,curves=ns['at'],ns['curves']
 which={'fruit':'05 · 果摊主人','column':'58 · 捧卷过廊','library':'西次间 · 58 · 捧卷过廊','terrace':'63 · 榭下奉茶'}[key]
 who=D.objects[which]
 kids=who.children_recursive
 chest=next(o for o in kids if ('交领短袍' in o.name or '交领衣' in o.name) and o.type=='MESH')
 sleeves=sorted((o for o in kids if '通袖 · ' in o.name),key=lambda x:x.name)
 group(who.users_collection[0].name)
 def vertices(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3).astype(float)
 def ease(x):
  x=np.clip(x,0.,1.);return x*x*(3-2*x)
 def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),.0000001)
 def space(o,f):
  # All garment transforms below their common parent. Avoid subtracting city coordinates.
  if o.parent==chest.parent:
   def at(q):
    a=curves(q)
    def prop(name):return V([a[name,i].evaluate(f) if (name,i) in a else x for i,x in enumerate(getattr(q,name))])
    return q.matrix_parent_inverse@Matrix.LocRotScale(prop('location'),Euler(prop('rotation_euler')).to_quaternion(),prop('scale'))
   if chest.rotation_mode!='QUATERNION' and o.rotation_mode!='QUATERNION':
    return np.asarray(at(chest).inverted()@at(o))
  return np.asarray(world(chest,f).inverted()@world(o,f))
 assert len(sleeves)==2 and not chest.data.shape_keys
 bodice=chest.data;core=vertices(bodice.vertices)[:1092].copy()
 assert bodice.polygons[1041].vertices[-1]==1091
 lightcloth=key=='terrace' and 'raiment' in args
 if lightcloth:
  run('perf_pavsilk')
  linen_body(core)
 first=take[3];end=first+take[2]-1
 if lightcloth:cuffs=linen_survey(who,space,vertices,first,end)
 sel={};paths={};openings={};cut=set();position={};edges={}
 anchor=first+(take[2]//2 if key!='fruit' else 61)
 for o in sleeves:
  k0={int(k.name[-4:]):k for k in o.data.shape_keys.key_blocks if k.name[-4:].isdigit()}
  local={}
  for f,k in k0.items():
   if not first-6<=f<=end+6:continue
   T=space(o,f)
   local[f]=vertices(k.data).reshape(-1,32,3)@T[:3,:3].T+T[:3,3]
  if key in ('library','terrace'):
   # The chamber has a stretched action clock. The water pavilion has a pose every other frame.
   # Use the evaluated
   # garment track rather than the frame printed in a copied key's name.
   table=curves(o.data.shape_keys)
   clock=table['eval_time',0];poses=sorted((r.frame,r) for r in k0.values())
   stamp=np.array([p[0] for p in poses]);v0=np.array([vertices(r.data).reshape(-1,32,3) for _,r in poses])
   local={}
   for t0 in range(first-3,end+4):
    T=space(o,t0)
    a0=np.interp(clock.evaluate(t0),stamp,np.arange(len(stamp)))
    j=min(len(stamp)-2,int(a0))
    data=v0[j]+(v0[j+1]-v0[j])*(a0-j)
    local[t0]=data@T[:3,:3].T+T[:3,3]
   note('SLEEVE CLOCK',clock.evaluate(first),clock.evaluate(end),len(local))
  q=local[min(local,key=lambda x:abs(x-anchor))]
  s=int(np.sign(q[3,:,0].mean()))
  assert s in (-1,1) and s not in sel
  assert abs(q[3,:,2].mean()-.497)<.045,(o.name,q[3].mean(0))
  sel[s]=o;paths[s]=local
  a=7 if s>0 else 35;b0=a+10
  lo=12;hi=18
  cut.update([r*52+j for r in range(lo,hi) for j in range(a,b0)])
  # Boundary follows the winding of the removed side faces.
  ring=[lo*52+j for j in range(a,b0)]+[i*52+b0 for i in range(lo,hi)]+[hi*52+j for j in range(b0,a,-1)]+[i*52+a for i in range(hi,lo,-1)]
  assert len(set(ring))==32
  A=core[ring]
  for _ in range(2):A=.55*A+.225*(np.roll(A,1,axis=0)+np.roll(A,-1,axis=0))
  core[ring]=A;openings[s]=np.array(ring)
  # Count from the armhole to an undisturbed ring before the elbow. Transport
  # its angular coordinates to find a seam winding that does not change in motion.
  stop=14
  ext=unit(q[stop+1].mean(0)-q[stop-2].mean(0))
  u=unit(q[stop]-q[stop].mean(0))
  normals=np.array([s*1.,-.178,-.014]);normals=unit(normals)
  transported=u@np.array(V(ext).rotation_difference(V(normals)).to_matrix()).T
  w=unit(A-A.mean(0))
  energy=[np.sum((w-np.roll(transported,d,axis=0))**2) for d in range(32)]
  roll=energy.index(min(energy));position[s]=roll
  assert energy[roll]<14,(energy[roll],s)
  note('SEAM ALIGN',key,s,roll,round(energy[roll],3),len(local))
 # Reuse the stock materials for the cuffs. One fabric coordinate system follows the main piece.
 top=sel[1].data.materials[0]
 materials=[top];polygons=[];indices=[]
 def add(face,m=0):
  if not isinstance(m,int):
   if m not in materials:materials.append(m)
   m=materials.index(m)
  polygons.append(tuple(face));indices.append(m)
 for i in range(1042):
  if i not in cut:add(bodice.polygons[i].vertices[:])
 cursor=len(core)
 # Use 12 transition bands. Do not retain duplicate faces from the original sleeve cap.
 steps=12
 rolled='turnback' in args
 # Return the hem inward along the arm. Give the turned edge its own
 # thickness. The previous single cap produced serrations after subdivision.
 welt=[(.0015,.997),(.0023,.983),(.0023,.962),(.0018,.942),(.0006,.927),(-.0038,.918),(-.010,.902),(-.018,.88),(-.029,.811),(-.038,.59),(-.043,.39),(-.047,.18)]
 if rolled:
  lining=Shader('袖里 · 靛灰旧绢','a38c69' if key=='terrace' else '443830' if key=='fruit' else '21242a',.834)
  stitch=Shader('袖口 · 回折','906a53' if key=='terrace' else '67574a' if key=='fruit' else '4a5051',.76)
  for t in (lining,stitch):
   uv=t.tex();fiber=t.noise(uv,461.,3.4,.644,.33);t.bump(fiber,.31,.00032)
  if lightcloth:
   t=lining;att=t.add('Attribute');att.attribute_name='经纬无漂移'
   uv=att.outputs['Vector'];speck=t.noise(uv,144.,3.82,.647,.444)
   crossing=t.noise(t.vec('MULTIPLY',uv,(.11,1.,1.)),481.,3.7,.67,.29)
   tint=t.mix(t.remap(speck,.178,.831),'584536','b79e75')
   t.set('Base Color',t.mix(1.,tint,t.remap(crossing,.22,.73,.752,1.22),'MULTIPLY'))
   t.bump(crossing,.43,.00051);t.set('Sheen Weight',.13)
   welt=welt[:5]+[(-.0038,.918),(-.009,.901),(-.017,.88),(-.025,.853),(-.034,.811),(-.044,.75),(-.054,.68),(-.063,.587),(-.075,.44),(-.081,.31),(-.087,.167),(-.089,.09)]
 for s in (-1,1):
  o=sel[s];shift=position[s];ring=openings[s]
  prev=ring
  for i in range(steps):
   v=np.arange(cursor,cursor+32);cursor+=32
   for j in range(32):add((prev[j],prev[(j+1)%32],v[(j+1)%32],v[j]))
   prev=v
  edges[s]=(cursor-steps*32,cursor)
  jump=cursor-32-stop*32
  def remap(a):return jump+32*(a//32)+(a%32+shift)%32
  for p in o.data.polygons:
   if min(p.vertices)<stop*32 or (rolled and len(p.vertices)>8):continue
   mat=0 if p.material_index==0 else o.data.materials[p.material_index]
   add([remap(a) for a in p.vertices],mat)
  cursor+=(47-stop-1)*32
  if rolled:
   for ir in range(len(welt)):
    now=np.arange(cursor,cursor+32);prev=now-32
    for j in range(32):
     add((prev[j],prev[(j+1)%32],now[(j+1)%32],now[j]),o.data.materials[1 if lightcloth else o.data.polygons[-1].material_index] if ir<2 else stitch.m if ir<5 else lining.m)
    cursor+=32
   add(now,lining.m)
 use=np.array(sorted({j for p in polygons for j in p}))
 ids=np.empty(cursor,int);ids[use]=np.arange(len(use))
 polygons=[tuple(int(ids[j]) for j in p) for p in polygons]
 def drape(s,f):
  q=paths[s][f].copy()
  q=np.roll(q,position[s],axis=1)
  A=core[openings[s]];a=A.mean(0);ar=A-a
  B=q[stop];bn=B.mean(0);br=B-bn
  # A garment pulled forward by a lifted arm forms a diagonal seam into the axilla.
  u=unit(B.mean(0)-q[3].mean(0))
  amt=np.clip((-u[1]-.14)/.76,0,1)
  t=np.arange(1,steps+1)[:,None,None]/steps
  pos=A[None,:,:]*(1-t)+B[None,:,:]*t
  radial=unit(ar[None,:,:]*(1-t)+br[None,:,:]*t)
  diagonal=unit(np.array([s,0.,.913]))
  dr=np.maximum(-.44,radial@diagonal)
  tight=np.clip(radial[:,:,0]*s+.74*radial[:,:,2],-.62,1.)
  crease=np.sin(np.arange(32)[None,:]*tau/32*5+5.73*t[:,:,0]+s*.727)+.42*np.sin(8.76*t[:,:,0]+np.arange(32)[None,:]*tau/32*9)
  fm=sin((f-first)*.208+s*4.4)
  cloth=(.0027+.0004*fm)*crease+.00183*np.sin(13.45*t[:,:,0]+np.arange(32)[None,:]*tau/32*3+s*3.)
  dist=np.sin(pi*t)**.89
  pos+=dist*(radial*(.0085*dr[:,:,None]+.0035+cloth[:,:,None]))
  if key=='terrace':
   # The upper arm slopes from the outer clavicle into the elbow, eased over a
   # narrower armhole. Keep the unweighted, hanging surface under the elbow.
   pos[:,:,0]+=s*dist[:,:,0]*(.014+.009*tight-.008*amt)
   pos[:,:,2]+=dist[:,:,0]*(.016+.009*tight-.014*amt)
  else:
   pos[:,:,0]+=s*dist[:,:,0]*(.025+.016*tight-.013*amt)
   pos[:,:,2]+=dist[:,:,0]*(.023+.019*tight-.018*amt)
  pos[:,:,1]-=dist[:,:,0]*(.009+.011*amt)
  all0=np.vstack([pos,q[stop+1:]])
  # Reduce one hard shoulder-to-sleeve turn while keeping the pleats at the elbow.
  z=np.vstack([A[None,:,:],all0])
  for _ in range(3):
   z[1:steps+2]+=.197*(z[:steps+1]+z[2:steps+3]-2*z[1:steps+2])
  # Relax the compressed underarm in both directions of the cloth grid. Keep
  # gathered lines on top, where the edge is in tension rather than compression.
  sm=z[:steps+3]
  mix=.103+.749*(1.-ease((sm[1:-1,:,2]-.318)/.131))
  for _ in range(28):
   sm[1:-1]+=mix[:,:,None]*(.25*(sm[:-2]+sm[2:]+np.roll(sm[1:-1],1,axis=1)+np.roll(sm[1:-1],-1,axis=1))-sm[1:-1])
  v=z[1:]
  xx,yy,zz=v.transpose(2,0,1)
  # Soft nonpenetration envelope below the armhole. A laden forearm cannot disappear
  # into the crossed front, even if its centre line clears the chest.
  rx=np.interp(zz,[.10,.15,.18,.20,.245,.31,.40,.48,.53,.568],[.176,.192,.208,.204,.202,.202,.211,.229,.211,.135])
  ry=np.interp(zz,[.10,.15,.18,.20,.245,.31,.40,.48,.53,.568],[.138,.147,.162,.151,.152,.153,.163,.152,.123,.093])
  if key=='terrace':rx*=.877;ry*=.996
  r=np.sqrt((xx/rx)**2+(yy/ry)**2)+1e-8
  step=ease((np.arange(len(v))[:,None]+1)/3.)
  fac=np.maximum(0,(1-r)/r)*step*ease((.445-zz)/.101)
  v[:,:,:2]*=(1.+fac[:,:,None])
  for _ in range(4):sm[1:-1]+=.53*mix[:,:,None]*(.25*(sm[:-2]+sm[2:]+np.roll(sm[1:-1],1,axis=1)+np.roll(sm[1:-1],-1,axis=1))-sm[1:-1])
  if key in ('column','library','terrace'):
   t1=z[:31]
   # A carried volume compresses the inside of the elbow. Gathers remain on the
   # visible outer cuff. The armpit has to let the extra length of cloth spread.
   r=1.-ease((np.abs(t1[1:-1,:,0])-.239)/.071)
   r*=1.-ease((np.abs(t1[1:-1,:,1])-.052)/.066)
   r*=1.-ease((t1[1:-1,:,2]-.322)/.087)
   for _ in range(24):
    t1[1:-1]+=.894*r[:,:,None]*(.25*(t1[:-2]+t1[2:]+np.roll(t1[1:-1],1,axis=1)+np.roll(t1[1:-1],-1,axis=1))-t1[1:-1])
  if lightcloth:linen_arm(v,s,f)
  if rolled:
   original=v[-1].copy()
   # Smooth the pinches at the wrist but preserve the orientation of the forearm.
   for r in range(1,11):
    ring=v[-r];level=.66*(1.-ease((r-2.)/8.))
    for j in range(2):
     ring+=level*.5*(np.roll(ring,1,axis=0)+np.roll(ring,-1,axis=0)-2.*ring)
   p=v[-1];mid=p.mean(0)
   axis=unit(mid-v[-11].mean(0))
   # The hanging bottom stretches a little. Tangential ripples
   # along the seam relax into the elbow, also while the arm is raised.
   rr=p-mid
   a0=np.arange(32)*tau/32
   d=np.array([0.,0.,-1.]);d-=axis*np.dot(axis,d)
   fold0=.036*np.sin(3*a0+s*.47)+.019*np.sin(5*a0-1.31*s)+.015*np.cos(7*a0+1.54)
   offset=rr*fold0[:,None]+d[None,:]*(.0047+.075*(rr@d))[:,None]
   offset+=np.outer(.00124*np.cos(a0*4+s)+.00142*np.sin(a0*3+1.7),axis)
   for r in range(1,16):v[-r]+=offset*(1.-ease((r-1)/14))
   if lightcloth and 'fitwrist' in args:
    cuffs(v,s,f)
    axis=unit(v[-1].mean(0)-v[-9].mean(0))
   mid=v[-1].mean(0);rr=v[-1]-mid
   if lightcloth and 'fitwrist' in args:inner=cuffs(v,s,f,welt)
   else:inner=np.array([mid+axis*dist0+rr*scale for dist0,scale in welt])
   v=np.vstack((v,inner))
  return v.reshape(-1,3)
 common=sorted(set(paths[-1]).intersection(paths[1]))
 assert min(common)<=first and max(common)>=end
 def pose(f):
  q=np.vstack((core,drape(-1,f),drape(1,f)))
  assert len(q)==cursor
  return q[use]
 guide=pose(min(common,key=lambda x:abs(x-anchor)))
 robe=meshobj('通裁 · '+which,guide.tolist(),polygons,materials,idx=indices,smooth=True,uv=True,parent=chest)
 robe['裁片']='衣身开袖窿，两边各嵌三十二针，双袖和上衣连成一体。'
 attr=robe.data.attributes.new('经纬无漂移','FLOAT_VECTOR','POINT')
 attr.data.foreach_set('vector',np.ascontiguousarray(guide,'f').ravel())
 if lightcloth:linen_mat(robe,who,chest)
 bm=bmesh.new();bm.from_mesh(robe.data);bm.normal_update()
 gaps=sum(1 for e in bm.edges if not e.is_manifold or not e.is_contiguous)
 volume=bm.calc_volume(signed=True);bm.free()
 note('BODY',len(guide),len(polygons),'volume',round(volume,6),'open/bad edges',gaps)
 assert gaps==0 and volume>.03
 if 'probeweave' in args:
  # For intersections, count nonadjacent pairs terminating in the new shoulder region only.
  shoulder=set(ids[i] for s in (-1,1) for i in range(*edges[s]))
  keep={i for i,p in enumerate(polygons) if shoulder.intersection(p)}
  numbers=[];locations=[]
  for f in common:
   if f<first or f>end:continue
   a=pose(f)
   tree=BVHTree.FromPolygons(a.tolist(),polygons)
   pairs=[(u,v) for u,v in tree.overlap(tree) if u<v and (u in keep or v in keep) and not set(polygons[u]).intersection(polygons[v])]
   numbers.append([f,len(pairs),pairs[:6]])
   locations.extend([a[list(polygons[u])].mean(0) for u,v in pairs])
  if locations:note('BODY HIT',np.round(np.percentile(np.asarray(locations),[0,25,50,75,100],axis=0),3).tolist())
  (out/'seams.json').write_text(json.dumps(numbers))
  note('WEAVE COLLISIONS',max(numbers,key=lambda x:x[1]),'nonzero',sum(1 for p in numbers if p[1]))
 for o in sleeves:o.hide_render=True
 # Keep all collar, crossed front and waist details from the original fine model.
 new=bodice.copy();bm=bmesh.new();bm.from_mesh(new)
 bmesh.ops.delete(bm,geom=list(bm.verts)[:1092],context='VERTS')
 bm.to_mesh(new);bm.free();chest.data=new
 mod=robe.modifiers.new('垂衣','SUBSURF');mod.levels=1;mod.render_levels=2
 k=robe.shape_key_add(name='裁衣');robe.data.shape_keys.use_relative=False;k.interpolation='KEY_LINEAR'
 for f in common:
  k=robe.shape_key_add(name='抬臂 %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',np.ascontiguousarray(pose(f),'f').ravel())
  robe.data.shape_keys.eval_time=k.frame;robe.data.shape_keys.keyframe_insert(data_path='eval_time',frame=f)
 for c in curves(robe.data.shape_keys).values():
  for pt in c.keyframe_points:pt.interpolation='LINEAR'
tailored()
