"""Use the bind-pose bones from the original CC0 topology to carry nail beds,
knuckle colour and minute creases through the set-down and the pear handoff.
Keep the same vertices, the wrist, the finger spacing and both shape keys."""
def fingers():
 source=(root/'src/ceramics.py').read_text(encoding='utf8')
 namespace={'root':root}
 exec(source[:source.index('def potter():')].replace('ids].copy(),faces','ids].copy(),faces,joints'),namespace)
 verts,fs,joints=namespace['potter_hand']()
 def unit(q):return q/max(.00001,np.linalg.norm(q))
 def dab(p,f,w):return np.exp(-np.sum(((p-f)/w)**2,axis=1))
 nail=np.full((len(verts),3),[4.,4.,-3.])
 colour=np.zeros((len(verts),3))
 # Local units for the small displacement patterns are millimetres.
 pt=verts*1000.;finger=joints*1000.
 for k,chain in enumerate(finger):
  end=chain[-1]
  t=unit(chain[-1]-chain[-2])
  n=np.array([1.,0,0] if k else [.038,0,1.])
  n=unit(n-t*(n@t));w=np.cross(t,n)
  if k>0:n=unit(n+w*(.179 if k<3 else .096));w=np.cross(t,n)
  a,b0,z=((pt-end)@np.array([t,w,n]).T).T
  length=(13.2,12.33,12.87,11.88,9.93)[k]
  width=(6.54,4.98,5.24,4.82,4.05)[k]
  choose=(abs(b0)<width*2.1)&(a>-22.6)&(a<4.6)&(z>-15)&(z<8.7)
  nail[choose,0]=(a[choose]+length*.5+(.28 if not k else .98))/(.5*length)
  nail[choose,1]=(b0[choose]+(.667 if not k else -.23))/width
  nail[choose,2]=z[choose]
  colour[:,0]+=dab(pt,end,np.array([18.4,14.9,17.2]))
  # Store metres from the crease on the back of *this* digit. Filter
  # surrounding fingers to prevent jumps across narrow interdigital gaps.
  for j,q in enumerate(chain[:3]):
   a1=unit(chain[min(3,j+1)]-chain[max(0,j-1)])
   x=(pt-q)@a1
   along=(pt-q)-x[:,None]*a1
   transverse=np.linalg.norm(along,axis=1)
   size=(15.52,11.8,10.51)[j]
   fall=np.exp(-((transverse/(size*1.04))**3+(x/(size*.824))**2))
   outward=np.clip((along@n+2.)/7.,.0,1.)
   colour[:,1]+=fall*(.31+.69*outward)
   colour[:,2]+=fall*(.47+.53*outward)*(.5+.5*np.cos(.934*x+.046*(along@w)))
 for ob in S.objects:
  if ob.type!='MESH' or not ob.name.startswith(('五指 · 承碗','五指 · 捧梨')):continue
  me=ob.data
  assert len(me.vertices)==len(pt) and len(me.polygons)==len(fs) and me.users==1
  if ob.name.startswith('五指 · 承碗'):
   # Work in bowl coordinates before release. Tuck the outside pads in a
   # fraction and curl the little finger just clear of the wooden support.
   # Preserve the original withdraw pose and analytic clock.
   key0=me.shape_keys.key_blocks[0];base=np.empty(3*len(pt),'f')
   key0.data.foreach_get('co',base);q=base.reshape(-1,3)
   sgn=1 if np.mean(q[:,0]*pt[:,0])>0 else -1
   b=q*np.array([sgn,1.,1.])+np.array([.096,.093,.051])
   xx,yy,zz=b.T
   d=np.hypot(xx,yy)
   floor=np.clip((.0168-zz)/.0156,0,1)
   lift=.000987*floor**2*(3.-2.*floor)
   height=np.array([0,.005,.009,.014,.019,.024,.03,.037,.045,.053,.064,.075,.085,.091,.095,.0974])
   width=np.array([.042,.042,.038,.041,.047,.054,.061,.067,.073,.078,.083,.086,.088,.089,.090,.089])
   curve=np.interp(zz,height,width)
   shift=np.interp(zz+lift,height,width)-curve
   touch=np.clip((.0168-(d-curve))/.0095,0,1)*np.clip((.0954-zz)/.0079,0,1)
   slip=(.00167 if sgn<0 else .001272)*touch*touch*(3.-2.*touch)
   scale=(shift-slip)/np.maximum(d,.01)
   q[:,2]+=lift;q[:,0]+=sgn*xx*scale;q[:,1]+=yy*scale
   key0.data.foreach_set('co',base);me.vertices.foreach_set('co',base);me.update()
  for key,vals in [('甲面',nail),('指骨',colour),('手背',verts)]:
   attr=me.attributes.new(key,'FLOAT_VECTOR','POINT')
   attr.data.foreach_set('vector',np.asarray(vals,'f').ravel())
  cp=me.materials[0].copy();cp.name='指节 · '+ob.name;me.materials[0]=cp
  t=Shader('',tree=cp.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  def raw(k):
   a=t.bs.inputs[k];return a.links[0].from_socket if a.is_linked else a.default_value[:]
  def attr(key):
   nd=t.add('Attribute');nd.attribute_name=key
   return nd.outputs['Vector']
  mul=lambda a,b:t.op('MULTIPLY',a,b)
  add=lambda a,b:t.op('ADD',a,b)
  sub=lambda a,b:t.op('SUBTRACT',a,b)
  power=lambda a,n:t.op('POWER',t.op('ABSOLUTE',a),n)
  x,y,z=t.split(attr('甲面'));tip,knuckle,span=t.split(attr('指骨'))
  p=attr('手背')
  skin_noise=t.noise(p,66.81,5,.653,.33)
  pore=t.noise(p,955.96,3,.664,.361)
  folds=t.noise(t.vec('MULTIPLY',p,(.464,2.663,.384)),227.85,3.876,.654,.296)
  mask=t.remap(z,.511,1.97,.0,1,True)
  plate=add(power(x,3.68),power(y,2.61))
  bed=mul(mask,t.remap(plate,.742,1.065,1.,0.,True))
  corner=mul(mask,t.remap(t.op('ABSOLUTE',sub(plate,1.032)),.061,.462,.842,.0,True))
  edge=mul(bed,t.remap(x,.812,.968,.0,.918,True))
  crease=mul(knuckle,t.remap(add(folds,mul(span,.028)),.559,.699,.0,.771))
  base=t.mix(mul(knuckle,.257),raw('Base Color'),'915941')
  base=t.mix(mul(tip,.213),base,'ab6352')
  base=t.mix(1,base,t.remap(skin_noise,.249,.73,.887,1.053),'MULTIPLY')
  base=t.mix(add(mul(.318,crease),mul(.297,corner)),base,'673927')
  shell=t.mix(t.remap(folds,.235,.693,.36,.689),'a36555','ce9480')
  base=t.mix(mul(.699,bed),base,shell)
  base=t.mix(mul(.532,edge),base,'dec2a0')
  t.set('Base Color',base);t.set('Roughness',t.mix(bed,t.remap(skin_noise,.281,.76,.47,.651),.336))
  t.set('Specular IOR Level',add(.276,mul(.122,bed)))
  t.set('Subsurface Weight',.187);t.set('Subsurface Scale',.00294)
  n=t.bump(sub(mul(.78,bed),corner),.564,.000492)
  n=t.bump(sub(pore,crease),.387,.000304,n)
  t.bump(folds,.167,.00031,n)
  subd=next(m for m in ob.modifiers if m.type=='SUBSURF');subd.render_levels=2
  note('PALM',ob.name,len(pt),int(np.sum((np.abs(nail[:,:2])<1).all(axis=1)&(nail[:,2]>1))))
fingers()
