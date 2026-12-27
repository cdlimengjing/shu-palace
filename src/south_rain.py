"""Continue the wet bridge apron along the street. Long-lived crossfall,
a compacted central path and dirt shoulders share one C++ runoff field.
The stones are independent solids. Do not disturb the laden horse crossing."""
def wet_avenue():
 bed=np.fromfile(root/'records/rainway.f32','f').reshape((1601,427,5))
 assert np.isfinite(bed).all() and bed[:,:,1].min()>=0
 data=D.materials;rand=random.Random(981006);r=rand.uniform
 original=D.objects['城南 · 辙痕与补石']
 group(original.users_collection[0].name)
 def get(x,y):
  u=min(425.99999,max(0.,10*(x+21.3)));v=min(1599.99999,max(0.,10*(y+419.)))
  i=int(u);j=int(v);u-=i;v-=j
  return (1-v)*((1-u)*bed[j,i]+u*bed[j,i+1])+v*((1-u)*bed[j+1,i]+u*bed[j+1,i+1])
 def attr(me,name,values):
  a=me.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
  a.data.foreach_set('color',np.asarray(values,'f').ravel())
 def field(name,mask,z,mat,values=None):
  # Row-major grid, winding counter-clockwise when seen from above. Only
  # referenced points are stored. This also removes dry surface below stone.
  j,i=np.nonzero(mask)
  corner=j*427+i
  faces=corner[:,None]+np.array([0,1,428,427],dtype='i')
  used,back=np.unique(faces.ravel(),return_inverse=True)
  p=np.column_stack((-21.3+used%427*.1,-419.+used//427*.1,z.ravel()[used])).astype('f')
  me=D.meshes.new(name);me.vertices.add(len(p));me.vertices.foreach_set('co',p.ravel())
  me.loops.add(len(back));me.loops.foreach_set('vertex_index',np.asarray(back,'i'))
  me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',np.arange(0,len(back),4,dtype='i'))
  me.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
  me.materials.append(mat)
  me.update(calc_edges=True)
  if values is not None:attr(me,'城南 · 雨量和泥土',values.reshape(-1,4)[used])
  return obj(name,me)
 def surface_shader(liquid):
  t=Shader('城南 · 车辙细水' if liquid else '城南 · 压实湿土','514438',.65)
  p=t.pos();x,y,z=t.split(p)
  node=t.add('Attribute');node.attribute_name='城南 · 雨量和泥土'
  depth,track,soaked=t.split(node.outputs['Color'])
  add=lambda a,b:t.op('ADD',a,b)
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  inv=lambda a:t.op('SUBTRACT',1.,a)
  grit=t.noise(p,33.41,3,.581,.266)
  vein=t.noise(t.vec('MULTIPLY',p,(1.3,.81,.1)),2.61,5,.658,.57)
  scuff=t.noise(t.vec('MULTIPLY',p,(3.319,.697,.1)),1.582,4,.617,.72)
  land=t.noise(p,.482,5,.586,.361)
  gravel=t.remap(add(mul(vein,.373),mul(grit,.627)),.621,.741,.0,1.,True)
  value=t.mix(t.remap(land,.155,.777),'382f26','7b6954')
  value=t.mix(1,value,t.remap(add(mul(scuff,.67),mul(grit,.33)),.21,.794,.489,1.322),'MULTIPLY')
  value=t.mix(mul(.549,track),value,'493a2f')
  value=t.mix(mul(.426,gravel),value,'8c8271')
  dried=t.remap(t.op('ABSOLUTE',x),16.57,19.41,.0,.711,True)
  mask=add(add(mul(depth,.222),mul(soaked,.418)),add(mul(vein,.443),mul(track,.154)))
  wet=mul(t.remap(mask,.241,.643,.0,1.,True),inv(mul(.71,dried)))
  peat=t.mix(1,value,t.remap(wet,.0,1.,1.16,.542),'MULTIPLY')
  if liquid:
   t.set('Base Color',t.mix(.611,peat,'4c3e31'))
   t.set('IOR',1.333);t.set('Transmission Weight',.331)
   t.set('Roughness',t.remap(vein,.239,.72,.112,.228))
   t.set('Coat Weight',.371);t.set('Coat Roughness',.099)
   t.set('Coat IOR',1.333)
   n=t.add('TexImage');n.image=D.images['R0001.png'];n.interpolation='Linear'
   s=n.image_user;s.frame_start=1;s.frame_duration=480;s.use_cyclic=True;s.use_auto_refresh=True
   t.connect(n.inputs[0],t.vec('MULTIPLY',p,(1/10.5,1/10.5,1)))
   f=t.add('NormalMap');f.space='WORLD';f.inputs[0].default_value=.25;t.connect(f.inputs[1],n.outputs[0])
   norm=t.bump(vein,.27,.00141,f.outputs[0]);t.set('Coat Normal',norm)
  else:
   t.set('Base Color',peat)
   t.set('Roughness',t.remap(wet,.06,.966,.812,.433))
   t.set('Specular IOR Level',.211)
   t.set('Coat Weight',mul(.713,wet));t.set('Coat Roughness',t.remap(wet,.14,.87,.59,.193))
   relief=t.bump(add(mul(vein,.82),mul(scuff,.49)),.683,.0176)
   t.set('Coat Normal',relief)
   t.bump(add(grit,gravel),.381,.00452,relief)
  return t.m
 earth=surface_shader(False);liquid=surface_shader(True)
 # Apply the calculated height on the shoulders. The apron itself retains its individual paving.
 h,w,c,moist,stone=bed.transpose(2,0,1)
 X=np.arange(427)[None,:]*.1-21.3;Y=np.arange(1601)[:,None]*.1-419.
 def sat(v):return np.minimum(1.,np.maximum(0.,v))
 params=np.stack((sat(w/.005),c,sat(moist/.0083),np.ones_like(h)),axis=2)
 substrate=h-(.00841*stone+.00123*stone*np.cos(Y*.43)).astype('f')
 shoulder=np.abs(X)
 apron=7.2+12*np.clip((-Y-258)/-29+1,0,1)
 # Keep the original fully modelled bridge paving from y=-288.89 north.
 keep=((Y< -288.88)|(shoulder>apron-.85))&(Y< -259.3)
 def any4(q):return q[:-1,:-1]|q[1:,:-1]|q[:-1,1:]|q[1:,1:]
 keep_bed=keep&((stone<.93)|(shoulder>6.4)|(Y< -409.))
 soil=field('城南 · 车辙与路肩',any4(keep_bed),substrate,earth,params)
 threshold=.00162+.001786*stone+.00093*(1-c)+.00026*np.sin(3.861*X+1.917*Y)
 # Prevent coplanar rain sheets. At their rim each sheet closes below soil.
 waterz=h+w-sat((threshold-w+.000167)/.00092)*.00575
 waterz-=stone*.0008
 wetter=(w>threshold)&keep_bed&(stone<.731)&(Y< -260.)
 film=field('城南 · 沟洼连水',any4(wetter),waterz,liquid,params)
 slab=data['府前 · 吸水砂岩']
 ground=data['桥隙 · 渍泥砂']
 # Stone road. Each joint can drift laterally, but its neighbouring
 # stones use the same smooth map. Place occasional smaller replacement blocks.
 M=Mesh();paint=[]
 def drift(x,y):
  return x+.068*sin(.286*y+.73*x)+.021*cos(.49*x-.985*y)+.008*sin(3.632*x),y+.069*sin(.762*x+.187*y)+.027*cos(1.541*y+.37*x)+.01*sin(4.037*x+.17*y)
 def point(x,y,z,e,s,fresh):
  M.v.append((x,y,z));paint.append((e,s,fresh,1.))
 def block(x0,x1,y0,y1):
  nonlocal chipped
  dx=.5*(x1-x0);dy=.5*(y1-y0);xc=dx+x0;yc=dy+y0
  centre=get(xc,yc)
  damage=rand.random()**.714
  renewed=rand.random()<.117;fresh=r(.527,.877) if renewed else r(0,.122)
  g=r(.007,.022);dx-=g;dy-=r(.009,.019)
  a0=r(.017,.129)*(.466+.735*damage)
  corners=[]
  for j,(a,b0) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
   d=r(.58,1.204)*a0
   if rand.random()<.119:
    d+=r(.062,.115);chipped+=1
   d=min(d,.61*min(dx,dy))
   p=(xc+a*(dx-d),yc+b0*dy);q=(xc+a*dx,yc+b0*(dy-d))
   corners.extend([q,p] if j%2==0 else [p,q])
  side=.0
  if abs(xc)>5.69:side=min(1.,(abs(xc)-5.69)*.721)
  raise0=r(-.0026,.0031)+fresh*.00221-side*.00312
  tilt1=r(-.0031,.0031);tilt2=r(-.0036,.0036)
  offset=len(M.v);k=len(corners)
  for layer,(inside,drop,amount) in enumerate(((0,.097,1.),(.006,.0117,.918),(.021,.0017,.471),(.088,.0,.237))):
   for px,py in corners:
    sx=(px-xc)/dx;sy=(py-yc)/dy
    p,q=drift(px-sx*inside,py-sy*inside)
    z,depth,track,rain,d=get(p,q)
    z0=centre[0]*.667+.333*z+raise0+tilt1*sx+tilt2*sy
    basin=min(.982,.179+depth*155.+.193*rain*50.+.198*damage)
    point(p,q,z0-drop+r(-.00126,.0011),amount,min(1.,basin),fresh)
   if layer:M.bridge(offset+(layer-1)*k,offset+layer*k,k,slab,False)
  p,q=drift(xc,yc)
  mid=len(M.v);point(p,q,centre[0]+raise0-.0038*damage,.087,min(1.,.316+175*centre[1]+.155*damage),fresh)
  top=offset+3*k
  for i in range(k):M.poly((top+i,top+(i+1)%k,mid),slab,True)
  M.poly(tuple(range(offset,offset+k))[::-1],slab,False)
 count=0;chipped=0;ytop=-288.913;gaps=Mesh()
 while ytop>-411.9:
  height=r(.824,1.317);ybottom=ytop-height
  x0=-7.443+r(-.191,.416)+.314*cos(ytop*.533)
  end=7.317+r(-.287,.441)+.28*sin(ytop*.281)
  x=x0
  while x<end-.117:
   width=r(1.063,2.29) if rand.random()>.103 else r(.654,1.114)
   if x+width>end-.586:width=end-x
   block(x,x+width,ybottom,ytop);count+=1;x+=width
  ytop=ybottom
 assert len(paint)==len(M.v)
 # Reuse the original road name for the principal path.
 kill(original)
 path=M.finish('城南 · 辙痕与补石',uv=True)
 attr(path.data,'凿边与滞水',paint)
 # Fill beneath paving and between top surfaces with a fine damp aggregate.
 fill=field('城南 · 石罅填砂',any4((stone>.331)&(Y<-288.8)),h-.00697,ground)
 # Chips, straw and leaves are moved towards the margins by traffic and runoff.
 M=Mesh();fallen=Mesh();grass=Mesh()
 clay=data['缝中潮土'];piece=data['桥道 · 磨蚀']
 leaves=[m for m in data if m.name.startswith('落叶 ·')];greens=[data['叶脉 · '+str(k)] for k in (1,3,4,6,9,11)]
 assert leaves
 leafcount=0;chips=0;tufts=0
 for side in (-1,1):
  for k in range(3835):
   y=r(-409.36,-263.32)
   x=side*(r(6.84,8.242) if k%4 in (0,1) else r(15.614,20.427) if k%4==3 else r(8.541,15.461))
   z,w0,cc,ss,si=get(x,y)
   if si>.457 or y>-288.79 and abs(x)<8+max(0,y+287)*.54:continue
   h0=r(.012,.119)*(.516 if cc>.32 else 1.)
   M.ball((x,y,float(z)-h0*.047),(h0,h0*r(.54,1.42),h0*r(.216,.539)),rand.choice([clay,piece,ground,ground]),6,3)
   chips+=1
  for k in range(56):
   y=r(-382,-266)
   x=side*r(16.18,21.086)
   if k%3==1:x=side*r(7.39,9.12)
   for j in range(rand.randint(3,31)):
    u=x+r(-.92,.824);v=y+r(-1.37,1.42)
    z,d,cc,ss,si=get(u,v);z+=d+.001
    if v>-289 and abs(u)<8+max(0,v+287)*.566:continue
    a=r(0,tau);b0=r(.045,.162);wide=b0*r(.128,.268)
    dir0=V((cos(a),sin(a),0));norm0=V((-sin(a),cos(a),0))
    tip=V((u,v,z));cr=r(.002,.014)
    fallen.grid([[tip+dir0*b0*f+norm0*(g*wide*sin(pi*f))+V((0,0,cr*abs(g)*sin(pi*f)+.009*f*f)) for g in (-1,0,1)] for f in (.027,.33,.671,.978)],rand.choice(leaves),True)
    leafcount+=1
  for k in range(247):
   y=r(-394,-264.14)
   if min(abs(y-v) for v in (-290.38,-324.52,-358.66,-392.8))<4.86:continue
   x=side*(r(19.744,21.03) if k%3 else r(15.862,17.219))
   if k%3==0 and min(abs(y-v) for v in (-279,-301.76,-313.14,-335.9,-347.28,-370.04,-381.42,-404.18))<2.56:continue
   for v0 in range(rand.randint(7,29)):
    u=x+r(-.217,.223);v=y+r(-.34,.324)
    z=float(get(u,v)[0])-.014
    a=r(0,tau);h0=r(.064,.277);w0=r(.004,.017);lean=r(.351,1.146)
    grass.grid([[(u+h0*lean*e*e*cos(a)-g*w0*(1-e*.92)*sin(a),v+h0*lean*e*e*sin(a)+g*w0*(1-e*.92)*cos(a),z+h0*e*(1-.551*e*e*lean)) for g in (-1,1)] for e in (0.,.47,.864,1.)],rand.choice(greens),True)
    tufts+=1
 M.finish('城南 · 路边石屑');fallen.finish('城南 · 风落叶');grass.finish('城南 · 路肩杂草')
 report=dict(blocks=count,chipped=chipped,roadFaces=len(path.data.polygons),shoulderFaces=len(soil.data.polygons),waterFaces=len(film.data.polygons),grass=tufts,fallenLeaves=leafcount,chips=chips)
 note('SOUTH APPROACH',report)
 (root/'records/avenue-surface.json').write_text(json.dumps(report,indent=1))
wet_avenue()
