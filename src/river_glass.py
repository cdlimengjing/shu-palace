"""Advect a pair of anti-stretching coordinate frames through the C++ velocity
map. The larger moving swells are geometry. The millimetric reflection detail
and rain normal are evaluated independently. No change to the basin material."""
def make_jinshui():
 t=Shader('金水 · 分流与清浊','42523d',.076);t.set('Transmission Weight',.502);t.set('IOR',1.333)
 p=t.pos();x,y,z=t.split(p)
 v=t.add('Attribute');v.attribute_name='流速与剪切';ux,uy,wake=t.split(v.outputs['Vector'])
 vel=t.combine(ux,uy,0.)
 # Mottling under the water changes the balance of grey sky and green silt.
 # No white emission. The rippling arches are real traced reflections.
 at=t.value('(frame-241)/24')
 # A single translation is well behaved near the uniform centre, but would
 # overstretch at the pier. Crossfade two bounded displacements in shear.
 def cycle(offset):
  q=t.op('FRACT',t.op('ADD',t.op('MULTIPLY',at,.388),offset))
  a=t.op('MULTIPLY',t.op('SUBTRACT',q,.5),1/.388)
  s=t.vec('SUBTRACT',p,t.vec('SCALE',vel,a))
  s=t.vec('ADD',s,(7.168*offset,18.136*offset,0))
  return s,q
 coord,alpha=cycle(0)
 coord2,_=cycle(.5)
 fade=t.remap(t.op('ABSOLUTE',t.op('SUBTRACT',alpha,.5)),.024,.47,.0,1.,True)
 def shear(scale,octaves,drag,bias,warp=0.):
  def value(v):
   v=t.vec('MULTIPLY',v,drag)
   return t.noise(v,scale,octaves,bias,warp)
  a,b0=value(coord),value(coord2)
  return t.op('ADD',a,t.op('MULTIPLY',fade,t.op('SUBTRACT',b0,a)))
 cloud=shear(.69,3,(.278,1.29,.6),.561,.27)
 filaments=shear(3.94,3,(.38,1.34,1.),.506,.28)
 glints=shear(8.93,2,(.859,1.33,1.),.471,.15)
 # A short train of hydraulic wrinkles can be seen at the sides of the wake.
 p0=t.vec('SUBTRACT',p,t.vec('SCALE',(.429,.013,0),at))
 swell=t.noise(t.vec('MULTIPLY',p0,(1.43,.638,.3)),1.937,3.11,.493,.291)
 broken=t.remap(wake,.004,.72,.0,1.,True)
 turb=t.op('MULTIPLY',broken,t.remap(filaments,.267,.77,.15,1.,True))
 bed=t.noise(p,.131,3,.52,.31)
 dirt=t.mix(t.remap(bed,.27,.71,.04,.97),'25382f','5d5c42')
 dirt=t.mix(t.remap(cloud,.321,.716,.0,.426),dirt,'758062')
 t.set('Base Color',t.mix(turb,dirt,'798269'))
 t.set('Roughness',t.op('ADD',t.remap(cloud,.23,.79,.024,.065),t.op('MULTIPLY',.062,turb)))
 # Suppress rain beneath the stone decks, retaining overspray at the edges.
 ax=t.op('ABSOLUTE',x)
 under=t.op('MINIMUM',t.op('SUBTRACT',ax,4.48),t.op('SUBTRACT',t.op('ABSOLUTE',t.op('SUBTRACT',ax,18.0)),3.55))
 openSky=t.remap(under,-.37,.34,.018,1.,True)
 # Carry the recent impact centres slowly downstream. World-space normals
 # retain the sign and scale of the rain solver even next to the current.
 n=t.add('TexImage')
 n.image=next(i for i in D.images if i.filepath.replace(chr(92),'/').endswith('R0001.png') and i.source=='SEQUENCE')
 user=n.image_user;user.frame_start=1;user.frame_duration=480;user.use_cyclic=True;user.use_auto_refresh=True
 rain=t.vec('SUBTRACT',p,t.vec('SCALE',(.316,0.,0.),at))
 t.connect(n.inputs[0],t.vec('SCALE',rain,1./10.5))
 nm=t.add('NormalMap');nm.space='WORLD';t.connect(nm.inputs[0],t.op('MULTIPLY',.789,openSky));t.connect(nm.inputs[1],n.outputs[0])
 # A second, smaller impact distribution near the surface. Offset in time
 # and in space so the same wavelet never reinforces itself.
 extra=t.add('TexImage');extra.image=n.image
 iu=extra.image_user;iu.frame_start=-158;iu.frame_duration=480;iu.use_auto_refresh=True;iu.use_cyclic=True;iu.frame_offset=0
 fine=t.vec('ADD',t.vec('SCALE',rain,1./6.489),(1.184,-3.714,0))
 t.connect(extra.inputs[0],fine)
 perturb=t.vec('MULTIPLY',t.vec('SUBTRACT',extra.outputs[0],(.5,.5,1.)),(1.28,1.28,.28))
 merged=t.vec('NORMALIZE',t.vec('ADD',nm.outputs[0],t.vec('SCALE',perturb,openSky)))
 no=t.bump(swell,.562,.0144,merged)
 no=t.bump(filaments,t.remap(wake,0.,.852,.369,.774),.0074,no)
 t.bump(glints,t.remap(wake,0.,1.,.188,.531),.00311,no)
 return t.m
def velocity_attribute(me,v):
 if me.attributes.get('流速与剪切') is not None:me.attributes.remove(me.attributes['流速与剪切'])
 me.attributes.new('流速与剪切','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.ascontiguousarray(v,dtype='f').ravel())
def outer_water(mt):
 # The single mesh also contains the stonework. Only its existing water
 # faces are assigned this shader. Garden pools do not share this slot.
 me=D.objects['桥腹 · 分券与水下基底'].data
 idx=next(i for i,m in enumerate(me.materials) if m and m.name=='双水 · 浅影')
 me.materials[idx]=mt
 vel=np.zeros((len(me.vertices),3),dtype='f')
 for f in me.polygons:
  if f.material_index!=idx or abs(f.normal.z)<.75:continue
  x,y,z=f.center
  # N and W/E arms are a quieter continuation in this reconstruction.
  vel[list(f.vertices)]=(.418,0,.014) if y<-202 else (.193,0,.015) if y>457 else (.0,-.257,.017)
 velocity_attribute(me,vel)
