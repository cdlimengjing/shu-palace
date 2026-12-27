"""A single turned body, brush-work under the glaze, an abraded wooden trivet.
The botanical strokes are original and interpretive, not a specific excavated bowl.
Axial and angular coordinates are attached to the mesh, including the seam."""
def potter_surface(): 
 rng=random.Random(329911);r=rng.uniform
 ob=D.objects['陶肆 · 正在放下的青碗']
 me=ob.data
 assert me.users==1
 group(ob.users_collection[0].name)
 # The original separate tubes read as metal wire when seen at macro scale.
 # Preserve the exact outer and inner profiles, heel and lower foot ring.
 vertices=[v.co.copy() for v in me.vertices[:72*31]]
 faces=[];ids=[];coordinates=[]
 for p in me.polygons:
  if p.material_index==2:continue
  f=p.vertices[:]
  assert max(f)<72*31
  faces.append(f);ids.append(p.material_index)
  seam=len(f)==4 and any((j%72)==71 for j in f) and any((j%72)==0 for j in f)
  for j in f:
   u=(j%72)/72
   if seam and j%72==0:u=1.
   coordinates.extend((u,vertices[j].z*10))
 new=D.meshes.new('陶肆 · 窑口及彩笔')
 new.from_pydata(vertices,[],faces)
 new.materials.append(me.materials[0])
 glaze=me.materials[1].copy();glaze.name='陶肆 · 釉里青花'
 new.materials.append(glaze)
 new.polygons.foreach_set('material_index',np.array(ids,'i'))
 new.polygons.foreach_set('use_smooth',np.ones(len(ids),'?'))
 new.update()
 uv=new.uv_layers.new(name='转坯')
 uv.data.foreach_set('uv',np.asarray(coordinates,'f'))
 ob.data=new
 if me.users==0:D.meshes.remove(me)
 # Millimetres along an unrolled frieze, tempering the strong blue.
 # A softly loaded brush leaves ridged and broken ends to individual leaves.
 W=3328;H=600
 field=np.zeros((H,W),np.float32)
 def stroke(pts,rr,opacity):
  for (x,y),radius,d in zip(pts,rr,opacity):
   s=int(1.6*radius)+2;cx=int(x);cy=int(y)
   a=max(0,cy-s);b=min(H,cy+s+1)
   if b<=a:continue
   xs=np.arange(cx-s,cx+s+1)
   ang=(((xs-x)/radius)**2+((np.arange(a,b)-y)[:,None]/radius)**2)
   ink=np.clip((1.423-ang)*1.234,0.,1.)*d
   field[a:b,xs%W]=np.maximum(field[a:b,xs%W],ink)
 def stem(a,b,c,w,d=.85,taper=.0,leaf=False):
  dist=np.linalg.norm(np.subtract(c,a))+np.linalg.norm(np.subtract(c,b))*.35
  grid=np.linspace(.0,1.,max(9,int(dist/1.17)))
  xy=[((1-u)**2*a[0]+u*u*c[0]+2*u*(1-u)*b[0],(1-u)**2*a[1]+u*u*c[1]+2*u*(1-u)*b[1]) for u in grid]
  radius=[w*((.05+.95*sin(pi*u)**.772) if leaf else (1-taper*u)*(.912+.084*sin(5*u+1.1)))+.16 for u in grid]
  stroke(xy,radius,[d*(.94+.06*sin(4.83*u)) for u in grid])
 for height,weight,phase,level in [(77,2.34,.53,.691),(295,2.26,1.8,.747),(307,4.21,1.77,.796),(503,3.28,.78,.75),(519,4.71,.683,.865),(559,1.67,1.9,.767)]:
  u=np.linspace(0,tau,2541)
  stroke([(W*a/tau,height+2.146*sin(a+phase)+1.381*cos(2*a-.491)+.642*sin(5*a+phase)) for a in u],[weight*(1+.171*sin(3*a+.862)+.163*cos(a*9+phase)) for a in u],[level*(1+.056*sin(a*8+phase)+.041*cos(14*a)) for a in u])
 n=11
 knots=[(int(i*W/n+r(-9,9)),402+r(-8,8)) for i in range(n)];knots.append((knots[0][0]+W,knots[0][1]))
 for k in range(n):
  A,B=knots[k],knots[k+1];span=B[0]-A[0]
  joint=(A[0]+span*.5,399+r(-7,10))
  for sign in (-1,1):
   a=A if sign>0 else B
   c=joint
   bend=r(84.,109.)*sign
   middle=(.54*a[0]+.46*c[0],a[1]+bend)
   weight=r(2.62,4.39)
   if sign<0:a,c=c,a
   stem(a,middle,c,weight,r(.691,.91))
   for where in (.243,.683):
    x,y=[(1-where)**2*a[j]+2*where*(1-where)*middle[j]+where**2*c[j] for j in (0,1)]
    v=r(0,1)
    stem((x,y),(x+21.,y-44.*sign),(x+r(36,57),y-sign*r(43.,68.)),r(6.15,9.22),r(.51,.75),leaf=True)
    stem((x+.49,y),(x+18,y+sign*14),(x+r(27.,42.),y+sign*r(13.,28.)),r(3.67,5.98),r(.379,.719),leaf=True)
   base=(A[0]+span*(.257 if sign==1 else .753),404+5.*sign)
   for j in range(3):
    x=base[0]+j*11.92;y=base[1]+sign*(.2+8.2*sin(j*1.886))
    stroke([(x,y)],[r(2.13,4.)],[r(.44,.93)])
 # Bind a scalar pigment field to the unwrapped stoneware, evaluate all
 # scattering, pooling, pinholes and roughness at the real mesh surface.
 im=D.images.new('陶肆 · 落笔与分水',width=W,height=H,alpha=False,float_buffer=False)
 im.colorspace_settings.name='Non-Color'
 pixels=np.ones((H,W,4),np.float32);pixels[:,:,:3]=field[:,:,None]
 im.pixels.foreach_set(pixels.ravel());im.update();im.pack()
 t=Shader('',tree=glaze.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 def input0(name):
  a=t.bs.inputs[name]
  return a.links[0].from_socket if a.is_linked else a.default_value[:]
 p=t.tex();x,y,z=t.split(p);u=t.tex('UV')
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 n=t.noise(p,101.22,4.71,.63,.237)
 salt=t.noise(p,632.,4.336,.669,.418)
 pool=t.noise(t.vec('MULTIPLY',p,(1.,1.,.227)),18.,4.71,.596,.36)
 dot=t.noise(p,226.,3,.68,.617)
 v=t.vec('ADD',u,t.combine(mul(n,.00238),mul(dot,.00453),0.))
 tex=t.add('TexImage');tex.image=im;tex.extension='REPEAT';tex.interpolation='Cubic';t.connect(tex.inputs[0],v)
 geometry=t.add('NewGeometry')
 xform=t.add('VectorTransform');xform.vector_type='NORMAL';xform.convert_from='WORLD';xform.convert_to='OBJECT'
 t.connect(xform.inputs[0],geometry.outputs['Normal'])
 dir=t.vec('DOT_PRODUCT',xform.outputs[0],t.vec('NORMALIZE',t.combine(x,y,0)))
 outside=t.remap(dir,-.122,.21)
 ox=t.remap(tex.outputs[0],.0,.81,.0,1.0)
 blue=mul(mul(ox,add(.052,mul(.946,outside))),t.remap(salt,.252,.662,.795,1.07))
 iron=t.remap(add(mul(salt,.44),mul(dot,.56)),.68,.808,.0,.933)
 micro=t.remap(n,.278,.734,.377,.885)
 dye=t.mix(micro,'0c1931','2b4a63')
 colour=t.mix(mul(n,.277),input0('Base Color'),'c3c7b5')
 colour=t.mix(blue,colour,dye)
 colour=t.mix(iron,colour,'644333')
 t.set('Base Color',colour)
 t.set('Roughness',add(t.remap(pool,.217,.793,.181,.326),mul(iron,.264)))
 t.set('Coat Weight',.31);t.set('Coat Roughness',t.remap(salt,.21,.79,.086,.213))
 t.bump(t.op('SUBTRACT',1.,iron),.311,.000173,input0('Normal'))
 # The top board has shallow dents and different darkening at the ends.
 stand=D.objects['窑口 · 器座']
 top=stand.data.materials[1].copy();stand.data.materials[1]=top
 top.name='窑口 · 水渍杉案'
 t=Shader('',tree=top.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 middle=np.mean([v.co[:] for v in stand.data.vertices[-16:-8]],axis=0)
 p=t.vec('SUBTRACT',t.tex(),tuple(middle));x,y,z=t.split(p)
 long0=t.vec('MULTIPLY',p,(.092,1,1.))
 long1=t.vec('MULTIPLY',p,(.253,1,1.))
 rings=t.noise(long0,185.78,4.761,.623,.35)
 fibre=t.noise(long0,544.23,2.89,.63,.536)
 chip=t.noise(long1,61.11,6.,.72,.478)
 scuff=t.noise(p,8.2,5.1,.632,.36)
 abs0=lambda a:t.op('ABSOLUTE',a)
 wear=add(t.remap(abs0(y),.115,.133,.0,.571),t.remap(abs0(x),.141,.179,.0,.701))
 age=t.remap(add(mul(.56,scuff),mul(chip,.44)),.447,.696,.033,.64)
 ring=t.remap(t.op('ABSOLUTE',t.op('SUBTRACT',t.vec('LENGTH',t.combine(add(x,.072),add(y,.032),0)),.0431)),.0008,.0047,.52,.0)
 old=t.mix(t.remap(rings,.216,.797,.0,.779),'321d10','996744')
 brown=t.mix(.783,input0('Base Color'),old)
 brown=t.mix(age,brown,'412918')
 brown=t.mix(1.,brown,t.remap(fibre,.237,.731,.74,1.246),'MULTIPLY')
 brown=t.mix(mul(wear,chip),brown,'8f6a47')
 brown=t.mix(mul(ring,t.remap(scuff,.269,.687)),brown,'2c190e')
 t.set('Base Color',brown);t.set('Roughness',t.remap(scuff,.26,.74,.492,.81))
 t.bump(add(mul(chip,.39),fibre),.434,.000736)
 # Round only the load bearing timbers. The top cloth remains paper thin.
 stand.modifiers.clear()
 top_board=[v for v in stand.data.vertices[-16:-8]]
 for vtx in top_board:
  vtx.co.x+=r(-.0015,.0013);vtx.co.y+=r(-.0014,.0012)
 bmod=bevel(stand,.00237,4).modifiers[-1]
 # Do not let the narrow hidden cloth clamp the apron and board bevels.
 weight=stand.data.attributes.new('bevel_weight_edge','FLOAT','EDGE')
 for e in stand.data.edges:
  i=min(e.vertices)
  weight.data[e.index].value=.0 if i>=72 else .847 if i>=64 else .658
 bmod.limit_method='WEIGHT';bmod.use_clamp_overlap=False
 for shop in ('摊头 · 陶器','摊头 · 果蔬','摊头 · 早食'):
  so=D.objects[shop]
  for i,m in enumerate(list(so.data.materials)):
   if m.name=='杉木横板':so.data.materials[i]=top
  if shop=='摊头 · 陶器':bevel(so,.00263,3)
 # Four recessed pegs through the table and two rubbed scratches.
 M=Mesh()
 for sx in (-1,1):
  for sy in (-1,1):
   q=V((middle[0]+.147*sx+r(-.003,.003),middle[1]+.1*sy+r(-.005,.004),.8488))
   M.lathe(q,[(.0037,-.0011),(.00382,.00037),(.00327,.00051)],D.materials['雨痕老木'],11)
 for h in range(23):
  x0=middle[0]+r(-.174,.121);y0=middle[1]+r(-.115,.126)
  length=r(.005,.041);rise=r(-.012,.012)
  M.tube([(x0+length*u,y0+rise*u+.000418*sin(pi*u),.84908) for u in np.linspace(0,1,7)],[.00002+.00019*sin(u*pi) for u in np.linspace(0,1,7)],D.materials['雨痕老木'],4,False)
 M.finish('窑口 · 榫钉与旧痕',uv=True)
 note('TURNED BOWL',len(faces),middle,im.size[:],bool(im.packed_file))
potter_surface()
