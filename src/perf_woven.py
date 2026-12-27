"""Close counter. The folded cross-collar shares its line with the lining;
keep stitched edges attached in garment coordinates. Study fabrics after
the vendor has worked in the rain. No screen-space ageing or overlays."""
def woven():
 from mathutils.bvhtree import BVHTree
 assert key=='fruit'
 h=D.objects['面 · 果摊主人']
 robe=D.objects['通裁 · 05 · 果摊主人']
 panel=D.objects['市衣 · 交领右衽 05']
 core=robe.parent
 def verts(d):
  p=np.empty(3*len(d),'f');d.foreach_get('co',p);return p.reshape(-1,3).astype(float)
 def send(d,x):d.foreach_set('co',np.ascontiguousarray(x,dtype='f').ravel())
 def smooth(t):
  t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
 def g(v):return np.exp(-v*v)
 def shade(m):
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  sl=t.bs.inputs['Base Color']
  return t,sl.links[0].from_socket if sl.links else sl.default_value[:]
 def binding(ob,index):
  me=ob.data;m=me.materials[index].copy();me.materials[index]=m
  return shade(m)
 def coord(t):
  attr=t.add('Attribute');attr.attribute_name='经纬无漂移'
  return attr.outputs['Vector']
 def softmaterial(ob,index,style):
  t,base=binding(ob,index);pt=coord(t) if ob==robe else t.tex()
  x,y,z=t.split(pt);xx=t.op('ABSOLUTE',x)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  outer=t.noise(pt,8.35,4.32,.68,.5)
  mid=t.noise(pt,43.,4.7,.67,.15)
  yarn=t.noise(t.vec('MULTIPLY',pt,(1.,.61,.12)),577.,3.2,.64,.823)
  weft=t.noise(t.vec('MULTIPLY',pt,(.19,.25,1.)),510.,3.68,.64,.414)
  f=t.noise(pt,136.,3.64,.693,.17)
  if style=='robe':
   # Sizing, uneven sun bleach and a faint darker strip below the cuff.
   low=t.remap(add(z,mul(mid,.031)),.245,.071,.0,.58,True)
   grey=t.mix(t.remap(outer,.217,.782),'473c2b','998566')
   rgb=t.mix(.243,base,grey)
   browning=mul(t.remap(y,-.087,-.301,.0,.71,True),t.remap(outer,.33,.79,.59,.22,True))
   rgb=t.mix(add(low,browning),rgb,'4c4131')
   rgb=t.mix(t.remap(f,.623,.786,0.,.26),rgb,'58452e')
   sp=t.remap(mid,.262,.739,.724,1.098)
   rgb=t.mix(1.,rgb,sp,'MULTIPLY')
  elif style=='under':
   rgb=t.mix(.72,base,t.mix(t.remap(outer,.172,.812),'846f53','c5b594'))
  elif style=='neck':
   rgb=t.mix(.41,base,t.mix(t.remap(outer,.17,.81),'44372e','66513d'))
   sweat=t.remap(add(z,mul(mid,.031)),.529,.627,0.,.38,True)
   rgb=t.mix(sweat,rgb,'392d24')
  elif style=='hem':
   rgb=t.mix(.393,base,t.mix(t.remap(outer,.166,.824),'352d26','675443'))
  else:rgb=t.mix(.46,base,'978566')
  thread=add(mul(yarn,.53),mul(weft,.47))
  rgb=t.mix(1.,rgb,t.remap(thread,.224,.753,.751,1.237),'MULTIPLY')
  rgb=t.mix(t.remap(mid,.158,.296,.183,.0),rgb,'53432c')
  t.set('Base Color',rgb);t.set('Roughness',t.remap(outer,.182,.791,.673,.925))
  t.set('Specular IOR Level',.236);t.set('Sheen Weight',.092)
  n=t.bs.inputs['Normal']
  t.bump(thread,.364,.00048,n.links[0].from_socket if n.links else None)
  return t
 def cloth():
  # The straight undercollar of the first fit was visible as a wide bright
  # cylinder. Let the forward edge fall where the crossed inner wrap starts.
  me=core.data;sh=verts(me.vertices)
  assert len(sh)==1836
  u=sh[120:216];l=smooth((u[:,2]-.499)/.069)
  front=smooth((.011-u[:,1])/.073)
  u[:,0]*=1.-.139*l
  u[:,1]+=.004*l;u[:,1]*=1.-.133*l
  u[:,2]-=l*(.0047+.0128*front)
  send(me.vertices,sh);me.update()
  S.frame_set(97);C.view_layer.update()
  ev=robe.evaluated_get(C.evaluated_depsgraph_get());solid=ev.to_mesh()
  tree=BVHTree.FromPolygons([v.co[:] for v in solid.vertices],[p.vertices[:] for p in solid.polygons])
  ev.to_mesh_clear()
  ec=core.evaluated_get(C.evaluated_depsgraph_get());collar=ec.to_mesh()
  inside=BVHTree.FromPolygons([v.co[:] for v in collar.vertices],[p.vertices[:] for p in collar.polygons if p.material_index in (1,2)])
  ec.to_mesh_clear()
  def innerhit(x,z):
   org=V((x,-.19,z));dr=V((0,1,0))
   ahead=[t.ray_cast(org,dr,.194)[0] for t in (tree,inside)]
   return min((p for p in ahead if p is not None),key=lambda p:p.y,default=None)
  # Each half is a ruled strip with cord, piping and hand stitches. A
  # continuous section carries all of them from the back into the crossover.
  me=panel.data;q=verts(me.vertices);m=0
  strips=[]
  for s,n in ((-1,93),(1,157)):
   a=q[m:m+n*15].reshape(n,15,3);m+=n*15
   old=a.copy();stop=53
   for i in range(stop):
    for j in range(15):
     v=j/14
     if i<=20:
      angle=pi-(pi/2)*i/20
      xx=s*(.069+.021*v)*sin(angle)
      yy=-.005-(.066+.026*v)*cos(angle)
      zz=.5945-.038*v+.0017*sin(4*angle+.122*v)+.002*xx
      pt=np.array([xx,yy,zz])
     else:
      t=(i-20)/(stop-20);r=1.-t
      p0=a[20,j];p3=old[stop,j]
      p1=np.array([p0[0]-.0008*s,p0[1]-.044,p0[2]-.002])
      p2=np.array([p3[0]+s*(.026+.004*v),p3[1]+.021,p3[2]+.045])
      pt=r**3*p0+3*t*r*r*p1+3*r*t*t*p2+t**3*p3
     x,y,z=pt
     fold=.00093*sin(22.7*v+1.23*sin(i*.137)+s)+.00085*sin(.295*i+5.6*v)
     if i<=39:
      hit=tree.ray_cast(V((x,y,.658)),V((0,0,-1)),.210)[0]
      if hit:
       amount=1.-smooth((i-24.)/15.)
       pt[2]+=max(.0,hit.z+.0029-z)*amount
     if i>=24:
      hit=tree.ray_cast(V((x,-.172,pt[2])),V((0,1,0)),.175)[0]
      if hit:
       pt[1]-=max(0.,pt[1]-hit.y+.0039)*smooth((i-24.)/14.)
     norm=np.asarray([pt[0],pt[1]+.005,.014])
     pt+=norm/np.linalg.norm(norm)*fold
     a[i,j]=pt*(1.-smooth((i-48.)/5.))+old[i,j]*smooth((i-48.)/5.)
   for _ in range(4):
    a[1:stop-1]=.232*(a[:stop-2]+a[2:stop])+.536*a[1:stop-1]
   # Preserve clearance over the shoulder and at the inner jacket cross.
   xx,yy,zz=a.transpose(2,0,1)
   snug=g((np.abs(xx)-.080)/.016)*g((yy+.061)/.016)*g((zz-.551)/.014)
   a[:,:,1]-=.00245*snug
   a[:,:,2]+=.00104*snug
   for i in range(36,74):
    f0=smooth((i-36.)/9.)*(1.-smooth((i-65.)/8.))
    for j in range(15):
     p=a[i,j]
     hit=innerhit(p[0],p[2])
     if hit:
      need=.0049+.00083*sin(pi*j/14.)+(.00341*smooth((i-41.)/17.) if s>0 else 0.)
      p[1]-=f0*max(.0,p[1]-hit.y+need)
   delta=a-old
   for j,nn in ((0,7),(14,7),(1,6),(13,5)):
    t=q[m:m+n*nn].reshape(n,nn,3);m+=n*nn
    t+=delta[:,j,None,:]
    # The piping is thread, not a second braid.
    center=t.mean(1,keepdims=True)
    t[:]=center+(t-center)*(.69 if j in (0,14) else .57)
   for i in range(30,n-2,2):
    q[m:m+4]+=delta[i,3];q[m+4:m+8]+=.43*delta[i,3]+.57*delta[i+1,3];m+=8
   strips.append(a.copy())
  assert m==len(q)
  send(me.vertices,q);me.update()
  softmaterial(panel,0,'neck')
  inner=softmaterial(panel,1,'under')
  softmaterial(panel,2,'other')
  softmaterial(core,2,'under')
  # A separate undershirt that crosses in the same direction. Short
  # stitches and the returning selvage stop below the forelap.
  group(panel.users_collection[0].name)
  M=Mesh();cloth0=me.materials[1]
  for side,a,last in ((-1,strips[0],67),(1,strips[1],70)):
   band=[]
   for i in range(21,last):
    under=a[i,0]
    t=smooth((i-21.)/12.)
    toward=(under-a[i,4]);toward/=max(1.e-6,np.linalg.norm(toward))
    points=[]
    for j in range(10):
     v=j/9.
     p=under+(.0156*v-.002)*t*toward
     p[1]+=.0029+.00047*sin(11.*v+.63*i+side)
     if i>=30:
      touch=innerhit(p[0],p[2])
      if touch:
       offset=(.00243 if side<0 else .00378)+.00018*sin(v*pi)+.00112*g((p[2]-.541)/.028)
       near0=smooth((i-38.)/8.)
       p[1]=min(p[1],touch.y-offset)*(1.-near0)+near0*(touch.y-offset)
     p[1]+=smooth((i-last+6)/5.)*(.021 if side<0 else .017)
     p[2]-=.0032*smooth((i-last+10)/9.)
     points.append(V(p))
    band.append(points)
   M.grid(band,cloth0,True,False,side<0)
   M.tube([r[-1] for r in band],.00056,cloth0,6)
  M.finish('梨摊 · 里衽压边',parent=core)
  for j in [0,1,5,3]:softmaterial(robe,j,'robe' if j==0 else 'hem')
  # A separate diagonal turn of the underwrap at the throat. The thin
  # cloth sits outside the neck and under both diagonal lapels.
  M=Mesh();band=[]
  undercloth=softmaterial(core,2,'other')
  for i in range(61):
   u=i/60.;row=[]
   xx=-.049+.090*u
   z1=.578-.041*u+.00242*sin(2.83*u)+.0014*cos(11.3*u)
   for j in range(31):
    z=z1-.085*(j/30.)
    touch=innerhit(xx,z)
    if touch:y=touch.y-.00186
    else:y=-.072
    y+=.00022*sin(6.7*u+.093*j)+.00027*sin(4.2*j/30.+1.68*u)
    y+=.008*smooth((abs(xx)-.031)/.014)+.013*smooth((.505-z)/.014)
    row.append(V((xx,y,z)))
   band.append(row)
  M.grid(band,core.data.materials[2],True,False,True)
  M.tube([r[0] for r in band],.00061,core.data.materials[2],6)
  M.finish('梨摊 · 里衫叠领',parent=core)
  note('COUNTER CLOTH',m)
 def fingers():
  for ob in D.objects['05 · 果摊主人'].children_recursive:
   if not ob.name.startswith('五指 · 捧梨'):continue
   t,old=binding(ob,0)
   def attr0(k):
    u=t.add('Attribute');u.attribute_name=k;return u.outputs['Vector']
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   xp,yp,zp=t.split(attr0('甲面'))
   hot,bone,span=t.split(attr0('指骨'))
   p=attr0('手背')
   a=t.op('POWER',t.op('ABSOLUTE',xp),3.64)
   b=t.op('POWER',t.op('ABSOLUTE',yp),2.59)
   plate=add(a,b)
   mask=t.remap(zp,.491,1.98,0.,1.,True)
   tip=mul(mask,t.remap(plate,.686,1.092,1.,.0,True))
   dirt=mul(mul(mask,t.remap(xp,.551,.939,0.,1.,True)),t.remap(plate,.83,1.282,1.,.0,True))
   grain=t.noise(p,154.,4.7,.64,.31)
   beds=t.mix(t.remap(grain,.274,.678),'714637','b8926a')
   rgb=t.mix(mul(tip,.509),old,beds)
   rgb=t.mix(mul(dirt,.373),rgb,'51321d')
   rgb=t.mix(mul(.18,bone),rgb,'764a30')
   rgb=t.mix(t.remap(grain,.261,.396,.127,.0),rgb,'603b26')
   t.set('Base Color',rgb)
   t.set('Subsurface Weight',.123);t.set('Subsurface Scale',.00167)
   t.set('Roughness',t.mix(tip,t.remap(grain,.212,.779,.504,.701),.452))
   t.set('Specular IOR Level',add(.233,mul(tip,.085)))
 def skin():
  # Reduce over-bright vermilion and specular graphics. Pigment remains
  # attached to undeformed tissue when he nods, squints and answers.
  for m in h.data.materials:
   if not any(w in m.name for w in ('面色','唇色','眼白','虹膜')):continue
   t,old=shade(m)
   at=t.add('Attribute');at.attribute_name='肌理平展';v=at.outputs['Vector']
   x,y,z=t.split(v);xx=t.op('ABSOLUTE',x)
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   sub=lambda a,b:t.op('SUBTRACT',a,b)
   sq=lambda q:mul(q,q)
   def zone(u,v,sx,sz):
    return mul(t.remap(y,-.017,-.057,0.,1.,True),t.remap(add(sq(mul(sub(xx,u),1/sx)),sq(mul(sub(z,v),1/sz))),0.,1.,1.,0.,True))
   if '唇色' in m.name:
    dry=t.noise(t.vec('MULTIPLY',v,(1.,.4,.28)),1040,3.8,.66,.29)
    mottled=t.noise(v,178.,4.2,.62,.48)
    tone=t.mix(t.remap(z,-.084,-.076),'89503c','5d3426')
    tone=t.mix(t.remap(xx,.011,.021,.0,.48,True),tone,'44231b')
    tone=t.mix(.805,old,tone)
    tone=t.mix(1.,tone,t.remap(mottled,.242,.755,.742,1.108),'MULTIPLY')
    t.set('Base Color',tone);t.set('Roughness',t.remap(dry,.173,.773,.493,.709))
    t.set('Specular IOR Level',.21);t.set('Subsurface Weight',.085);t.set('Subsurface Scale',.0012)
    t.bump(dry,.39,.00041)
   elif '面色' in m.name:
    daub=t.noise(v,66.,4.1,.69,.32)
    grit=t.noise(v,244.,4.6,.64,.4)
    cheek=zone(.041,-.027,.049,.043)
    chin=zone(.021,-.085,.043,.031)
    lip=zone(.009,-.078,.021,.008)
    nose=zone(.004,-.027,.014,.028)
    brow=zone(.037,.013,.031,.011)
    cheek0=t.mix(t.remap(daub,.31,.662),'80563f','b6865d')
    rgb=t.mix(mul(cheek,.185),old,cheek0)
    rgb=t.mix(mul(lip,.412),rgb,'77402f')
    rgb=t.mix(mul(brow,.187),rgb,'583328')
    rgb=t.mix(mul(mul(chin,.231),grit),rgb,'3f3124')
    rgb=t.mix(t.remap(grit,.279,.427,.126,.0,True),rgb,'4c3325')
    rgb=t.mix(1.,rgb,t.remap(daub,.152,.852,.895,1.088),'MULTIPLY')
    t.set('Base Color',rgb)
    spec=t.remap(grit,.258,.754,.384,.658)
    t.set('Roughness',sub(spec,mul(nose,.081)))
    t.set('Specular IOR Level',.307);t.set('Subsurface Weight',.113)
   elif '眼白' in m.name:
    t.set('Coat Weight',.156);t.set('Roughness',.257)
   else:
    t.set('Coat Weight',.146);t.set('Coat Roughness',.082);t.set('Roughness',.196)
    t.set('Specular IOR Level',.138)
 if 'plain' not in args:cloth()
 skin()
 fingers()
woven()
