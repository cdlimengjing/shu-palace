"""Short rooted filaments for the parts of the face that actually move.
Barycentric carrier data are subdivided on the same limit surface as skin."""
def plant():
 from mathutils.bvhtree import BVHTree
 rng=random.Random(1198743);un=rng.uniform;nr=rng.gauss
 S.frame_set(82)
 me=face.data
 keys=list(me.shape_keys.key_blocks)[1:]
 for k in keys:k.mute=True
 for j,(_,diff,vals) in enumerate(face_motion):data3(me,'位移'+str(j),diff)
 mod=face.modifiers[-1];mod.levels=2
 C.view_layer.update()
 ev=face.evaluated_get(C.evaluated_depsgraph_get());mesh=ev.to_mesh(preserve_all_data_layers=True,depsgraph=C.evaluated_depsgraph_get())
 rest=pts0(ev)*1000. if len(ev.data.vertices)==len(mesh.vertices) else np.array([v.co[:] for v in mesh.vertices])*1000.
 ramps=[]
 for j in range(len(face_motion)):
  block=np.empty(rest.size,'f')
  mesh.attributes['位移'+str(j)].data.foreach_get('vector',block)
  ramps.append(block.reshape(-1,3))
 ramps=np.asarray(ramps)
 mesh.calc_loop_triangles()
 tri0=np.empty(len(mesh.loop_triangles)*3,'i')
 mesh.loop_triangles.foreach_get('vertices',tri0)
 tri=tri0.reshape(-1,3)
 region=rest[tri].mean(1)
 tri=tri[(region[:,1]<-32.)&(region[:,2]<46.)]
 tree=BVHTree.FromPolygons(rest.tolist(),tri.tolist(),all_triangles=True)
 ev.to_mesh_clear()
 for k in keys:k.mute=False
 for j in range(len(face_motion)):me.attributes.remove(me.attributes['位移'+str(j)])
 mod.levels=1
 C.view_layer.update()
 def car(x,z):
  return tree.ray_cast(V((x,-142.,z)),V((0.,1.,0.)),113.)
 def pt0(x,z):
  a=car(x,z)
  return None if a[0] is None else a[0]
 colors=[material('须 · %02d'%j,c,.613-.031*j) for j,c in enumerate(['170e09','241913','36251b','453226','50392a','644b36','91826c'])]
 lidmat=material('眼梢 · 墨','231812',.506)
 seam=material('眼睑 · 退红','623c30',.506)
 wet=Shader('睑水 · 反光','623a34',.337)
 wet.set('Coat Weight',.213);wet.set('Coat Roughness',.211)
 # Rafts of four-sided fine tubes. One deforming carrier per root.
 M=Mesh();support=[];counts=[];roots=[];lashes=[];types=[]
 def link(spot,carrier,count,kind):
  support.append(carrier);roots.append(tuple(spot));counts.append(count);types.append(kind)
 def strand(x,z,length,width,lift,radius,kind):
  h,n,ind,d=car(x,z)
  if h is None:return
  if kind=='chin' and h.y>-78.:return
  if kind=='brow' and (h.y>-82. or h.z<9.):return
  mat=rng.choices(colors,weights=(22,36,23,11,5,2,1))[0]
  segs=6 if kind!='stubble' else 4
  tip=pt0(x+width,z+length)
  if tip is None:tip=h+V((width,2.4,length))
  ty=min(h.y+1.81,tip.y-.38)
  wave=nr(.01,.29)
  rec=[];rs=[]
  for t in np.linspace(0,1,segs):
   xx=x+width*t+wave*sin(t*3.67)
   zz=z+length*t+(nr(.04,.04)+.216)*sin(pi*t)
   if kind=='moustache':zz+=.52*sin(t*pi)
   if kind=='brow':zz+=.84*sin(t*pi)
   p=pt0(xx,zz)
   yy=h.y+(ty-h.y)*t-(lift*1.14)*sin(pi*.87*t)+.113*(1.-t)
   if p is not None and t>0.:yy=min(p.y-.103-.29*sin(t*pi),yy)
   rec.append(V((xx,yy,zz))*.001)
   rs.append(radius*(.88+.187*sin(t*pi)-.814*t*t)*.001)
  M.tube(rec,rs,mat,4,cap=False)
  link(h,ind,len(rec)*4,kind)
 for s in (-1,1):
  # Sparse upper lip, little islands at the sides of the mouth.
  for j in range(276):
   x=un(1.7,28.3)
   z=-50.81-.329*x+nr(-1.3,1.12)
   if x<5.4 and rng.random()<.54:continue
   strand(s*x,z,un(-8.58,-4.57)-.075*x,s*(un(.47,3.8)+x*.126),un(.756,1.48),un(.038,.074),'moustache')
  for j in range(417):
   x=un(.11,30.)
   z=nr(-99.+8.44*(x/30.)**1.5,2.56)
   ln=un(1.04,7.46)*(1.-.566*(x/30.)**1.42)
   strand(s*x,z,-ln,s*nr(.18+x*.023,.97),un(.43,1.32),un(.031,.063),'chin')
  for j in range(54):
   x=abs(nr(0,3.29))
   strand(s*x,nr(-81.42,.88),un(-5.46,-1.7),s*un(-1.,1.33),un(.41,.718),un(.025,.051),'stubble')
  for j in range(451):
   x=un(15.,58.)
   z=nr(-95.+.69*(x-13.),7.11)
   if x<30. and z>-78.:continue
   strand(s*x,z,un(-1.87,-.57),s*un(-.42,1.1),un(.14,.41),un(.017,.041),'stubble')
  for j in range(228):
   x=un(12.6,50.75)
   z=12.83+4.18*sin(pi*(x-13.)/40.)+.087*(x-15.)+nr(-.91,1.46)
   tendency=max(0.,min(1.,(x-12.)/29.))
   strand(s*x,z,un(1.,5.6)-tendency*5.7,s*un(3.1,7.28),un(.39,.84),un(.027,.051),'brow')
 # Smooth arc at the visible margin. Each lash tracks its eyelid through
 # the blink; old-fashioned ink contours would stay suspended over the eye.
 for side,ids in zip((-1,1),rings):
  for upper in (True,False):
   order=[24,25,26,27,0,1,2,3,4,5,6,7] if upper else [21,20,19,18,17,16,15,14,13,12,11,10,9]
   e=P[ids[3,order]]
   for kk in range(83 if upper else 39):
    u=un(.018,.976);c=u*(len(e)-1);i=int(c);a=c-i
    p=e[i]*(1.-a)+e[i+1]*a
    x=p[0]
    z=p[2]+(un(.178,.423) if upper else un(-.582,-.287))
    start,normal,h,d=car(x,z)
    if start is None or start.y>p[1]+1.37:continue
    edge=sin(pi*u)**.52
    length=edge*(un(2.94,5.64) if upper else un(1.14,2.42))
    vec=V((side*(u*.58+nr(.03,.16)),-.84,-.23 if upper else -.61))*length
    bend=un(.52,1.44) if upper else un(-.96,-.41)
    points=[];base=len(M.v);r=un(.028,.052) if upper else un(.016,.039)
    for t in np.linspace(0.,1.,6):
     points.append((start+vec*t+V((.0,.078-.37*sin(pi*t),bend*t*t-.32*sin(pi*t))))*.001)
    M.tube(points,np.array([.81,1.,.92,.74,.46,.106])*r*.001,lidmat,4,cap=False)
    link(start,h,24,'upper_lash' if upper else 'lower_lash')
    if upper:lashes.append((base,len(M.v),length))
   # Tear meniscus catches the small source only on a glancing view.
   line=[];index=[]
   if not upper:
    for u in np.linspace(.075,.98,39):
     v=u*(len(e)-1);i=int(v);a=v-i
     q=e[i]*(1-a)+e[i+1]*a
     pt,no,h,d=car(q[0],q[2]-.27)
     if pt is None:continue
     if pt.y>q[1]+1.1:continue
     line.append((pt+V((0,-.045,.049)))*.001);index.append((pt,h))
    if len(line)>5:
     M.tube(line,.000085,wet.m,5,cap=False)
     for pt,h in index:link(pt,h,5,'waterline')
 assert sum(counts)==len(M.v)
 ob=M.finish('梨摊 · 睫眉与唇髭',parent=sceneunit)
 # Re-evaluate the exact carrier position under each expression using
 # barycentric coordinates on the subdivided limit surface.
 a,b,c=rest[tri[support]].transpose(1,0,2).astype(float)
 def dot(u,v):return np.sum(u*v,axis=1)
 u=b-a;v=c-a;w=np.array(roots)-a
 aa=dot(u,u);ab=dot(u,v);bb=dot(v,v);wa=dot(w,u);wb=dot(w,v)
 bot=np.maximum(aa*bb-ab*ab,1.e-16)
 s=(bb*wa-ab*wb)/bot;t=(aa*wb-ab*wa)/bot
 weights=np.c_[1.-s-t,s,t]
 error=np.max(np.linalg.norm(a+s[:,None]*u+t[:,None]*v-roots,axis=1))
 assert error<.002,(error,weights.min(),weights.max())
 basis=pts0(ob);ob.shape_key_add(name='发根')
 for j,(name,diff,vals) in enumerate(face_motion):
  offset=(ramps[j][tri[support]]*weights[:,:,None]).sum(1)
  coords=basis+np.repeat(offset,counts,axis=0)*.001
  if j in (0,1):
   for j0,j1,length in lashes:
    dr=np.repeat(np.linspace(0.,1.,6),4)
    d=.001*length*dr*(.76 if j==0 else .44)
    coords[j0:j1,2]-=d;coords[j0:j1,1]+=.31*d
  rigkey(ob,name,coords,vals)
 # Eyelid closure has a contact shadow where the lash roots meet. Sample
 # against the physical upper lid rather than keeping a fixed line.
 for side,ids in zip((-1,1),rings):
  order=[24,25,26,27,0,1,2,3,4,5,6,7]
  e=P[ids[3,order]]
  uu=np.linspace(.01,.999,46)
  roots2=[];w2=[]
  for u in uu:
   v=u*(len(e)-1);i=int(v);a=v-i
   q=e[i]*(1-a)+e[i+1]*a
   spot,no,h,d=car(q[0],q[2]+.36)
   if spot is None or spot.y>q[1]+1.25:continue
   p0,p1,p2=rest[tri[h]]
   wt=np.linalg.lstsq(np.c_[p1-p0,p2-p0],np.array(spot)-p0,rcond=None)[0]
   vf=np.array([1.-wt.sum(),*wt])
   w2.append(np.sum(ramps[:,tri[h]]*vf[None,:,None],axis=1))
   roots2.append(np.array(spot)+[0.,-.094,-.078])
  if len(roots2)<5:continue
  line2=Mesh();s2=np.linspace(.0,1.,len(roots2))
  line2.tube(.001*np.array(roots2),.000155*(.12+.88*np.sin(pi*s2)**.31),lidmat,5,cap=False)
  dark=line2.finish('睫缘 · 上睑',parent=sceneunit);base=pts0(dark);dark.shape_key_add(name='睑边基准')
  for j,(name,diff,vals) in enumerate(face_motion):
   q=base+np.repeat(np.array(w2)[:,j],5,axis=0)*.001
   if j==0:q[:,1]-=.00018
   rigkey(dark,name,q,vals)
 from collections import Counter
 report=dict(counts=dict(Counter(types)),bindErrorMm=float(error))
 (out/'fibres.json').write_text(json.dumps(report,indent=2))
 note('植根',report)
 S.frame_set(97)
plant()
