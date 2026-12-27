"""Facial variations on the seven nearest roles. No camera-space texture.
Preserve gaze, blink, carrying and breath. Very slight shifts at the corners of
the mouth, nose and brow help break bilateral symmetry on the scan topology."""
def living_faces():
 from mathutils.bvhtree import BVHTree
 def read(a):
  q=np.empty(len(a)*3,'f');a.foreach_get('co',q)
  return q.reshape(-1,3).astype(float)
 def write(a,v):a.foreach_set('co',np.asarray(v,'f').ravel())
 # Individual size of lid opening, inclination of the nose and changes of expression.
 names={'蒸饼摊主':(.186,-1,.7,False),'果摊主人':(.265,1,1.09,True),'问价':(.166,-1,.99,False),
        '榭下奉茶':(.158,1,.64,False),'扫花径':(.221,-1,.96,False),'捧卷过廊':(.148,1,.76,False),'青衫伞客':(.166,-1,.85,False)}
 for name,(lift,direction,q0,age) in names.items():
  head=D.objects.get('面 · '+name)
  if not head or head.name not in S.objects or not head.data.shape_keys:continue
  group(head.users_collection[0].name)
  me=head.data;keys=me.shape_keys.key_blocks
  pos=read(keys[0].data);mask=np.zeros(len(pos),'i')
  for f in me.polygons:
   matname=me.materials[f.material_index].name
   if '面色' in matname or '皮肤浅纹' in matname or '唇色' in matname:mask[list(f.vertices)]=1
   elif '瞳' in matname:mask[list(f.vertices)]=2
   elif '白睛' in matname:mask[list(f.vertices)]=3
  x,y,z=pos.T
  left=pos[(mask==2)&(x>0)].mean(0)
  globe=pos[(mask==3)&(x>0)].mean(0)
  assert np.isfinite(globe).all() and np.isfinite(left).all()
  pupil=np.zeros_like(pos)
  for sg in (-1,1):
   idx=np.flatnonzero((mask==2)&(x*sg>0))
   pupil[idx]=(pos[idx]-pos[idx].mean(0))/np.array([.00516,.00168,.00518])
  me.attributes.new('虹膜坐标','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(pupil,'f').ravel())
  alive=np.clip((-.039-y)/.032,0,1)*(mask==1)
  def area(xc,zc,w,h):return np.exp(-((abs(x)-xc)/w)**2-((z-zc)/h)**2)*alive
  cheek=area(.043,-.031,.021,.028)
  nose=area(.006,-.036,.014,.019)
  mouth=area(.02,-.069,.009,.009)
  lips=area(.009,-.069,.014,.006)
  orbit=area(globe[0],globe[2],.022,.015)
  side=np.sign(x)*direction
  # All poses are displaced consistently around the closed lid line.
  shift=np.zeros_like(pos)
  shift[:,0]=direction*q0*(.00161*nose+.00062*lips)
  shift[:,1]=q0*(-.00097*cheek-.00033*side*cheek+.0004*mouth)
  shift[:,2]=q0*(.00064*side*cheek+.00107*side*mouth+.00043*side*orbit)
  lid=np.clip((.0175-abs(abs(x)-globe[0]))/.007,0,1)*np.clip((.012-abs(z))/.006,0,1)*np.clip((globe[1]-y-.0026)/.0057,0,1)*(mask==1)
  for data in [me.vertices]+[k.data for k in keys]:
   vv=read(data)+shift
   dz=vv[:,2]-.0001
   vv[:,2]+=np.clip(dz+.00091,-.0036,.0052)*lid*lift
   write(data,vv)
  # A variation in upper cheek tension, led by the eyes, with no lip-sync.
  if name in ('问价','果摊主人','蒸饼摊主','榭下奉茶','扫花径'):
   frame={'问价':38,'果摊主人':60,'蒸饼摊主':36,'榭下奉茶':1036,'扫花径':658}[name]
   k=head.shape_key_add(name='颊肌 · 回应',from_mix=False);v=read(keys[0].data)
   v[:,1]-=.0016*cheek+.00087*lips
   v[:,2]+=.00131*cheek+.00169*mouth+.00063*lips+.00041*side*lips
   v[:,0]+=.00087*mouth*np.sign(x)
   write(k.data,v)
   for f,value in [(-24,0.),(-9,.13),(-4,.327),(2,.681),(11,.427),(22,.813),(37,.61),(51,.21),(69,.071),(83,0.)]:
    k.value=value;k.keyframe_insert(data_path='value',frame=frame+f)
  me.update()
  for i,m in enumerate(list(me.materials)):
   white='白睛' in m.name;iris='瞳' in m.name
   complexion='面色' in m.name or '皮肤浅纹' in m.name
   lip='唇色' in m.name
   if not (white or iris or complexion or lip):continue
   mod=m.copy();mod.name='神色 · '+name+' · '+('眼白' if white else '虹膜' if iris else '面色' if complexion else '唇色')
   me.materials[i]=mod
   t=Shader('',tree=mod.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   def link(key):
    slot=t.bs.inputs[key]
    return slot.links[0].from_socket if slot.is_linked else slot.default_value[:]
   mul=lambda a,b:t.op('MULTIPLY',a,b)
   add=lambda a,b:t.op('ADD',a,b)
   sub=lambda a,b:t.op('SUBTRACT',a,b)
   sq=lambda a:mul(a,a)
   if iris:
    node=t.add('Attribute');node.attribute_name='虹膜坐标';u,v,w=t.split(node.outputs['Vector'])
    rr=t.op('SQRT',add(sq(u),sq(w)));angle=t.op('ARCTAN2',w,u)
    fibre=t.noise(t.combine(mul(angle,1.72),rr,.19),7.541,2.33,.587,.35)
    color=t.mix(t.remap(fibre,.25,.74),'21150f','5a3c25')
    color=t.mix(t.remap(rr,.673,.912),color,'140f0c')
    t.set('Base Color',t.mix(t.remap(rr,.386,.469),'0b0808',color))
    t.set('Coat Weight',.742);t.set('Coat Roughness',.093)
    t.set('Roughness',.143);t.set('Specular IOR Level',.541)
   elif white:
    t.set('Base Color',t.mix(.539,link('Base Color'),'d8bfad'));t.set('Roughness',.247)
    t.set('Coat Roughness',.069);t.set('Coat Weight',.5)
   elif lip:
    t.set('Base Color',t.mix(.247,link('Base Color'),'a26755' if age else 'ad6f5e'))
    t.set('Subsurface Weight',.213);t.set('Subsurface Scale',.00183)
    t.set('Specular IOR Level',.303)
   else:
    p=t.tex();x0,y0,z0=t.split(p);ax=t.op('ABSOLUTE',x0)
    front=t.remap(y0,-.025,-.084,.0,1.,True)
    def patch(cx,cz,w,h):
     return mul(front,t.remap(add(sq(mul(sub(ax,float(cx)),1./w)),sq(mul(sub(z0,cz),1./h))),0.,1.,1.,0.,True))
    micro=t.noise(p,783.,3.25,.592,.338)
    fade=t.noise(p,138.9,4.63,.654,.51)
    large=t.noise(p,42.82,3.9,.651,.266)
    pit=t.remap(micro,.662,.787,0,.671)
    under=patch(globe[0],-.0074,.024,.0071)
    brow=patch(globe[0],.016,.024,.0064)
    bead=patch(.040,-.028,.029,.018)
    nosewing=patch(.010,-.039,.019,.014)
    corner=patch(.010,-.045,.006,.004)
    stubble=patch(.019,-.083,.04,.023)
    crease=mul(patch(.022,-.056,.017,.023),t.remap(t.op('ABSOLUTE',sub(ax,add(.011,mul(-.592,add(z0,.038))))),.0003,.0032,.393,.0,True))
    moisture=add(mul(.61,nosewing),mul(.57,patch(.0,.025,.029,.032)))
    hue=t.mix(t.remap(large,.24,.773),'925844' if age else 'a56753','bb835f' if age else 'cea182')
    base=t.mix(.226,link('Base Color'),hue)
    base=t.mix(mul(.253,under),base,'583832')
    base=t.mix(mul(.466 if age else .231,brow),base,'53372c')
    base=t.mix(mul(.19,add(bead,nosewing)),base,'b56045')
    base=t.mix(add(mul(.763,corner),mul(.57 if age else .287,crease)),base,'51291b')
    if age:base=t.mix(mul(stubble,.477),base,'44332c')
    freckles=t.remap(add(mul(fade,.674),mul(large,.326)),.638,.726,.0,.473)
    base=t.mix(mul(add(mul(.768,bead),.193),freckles),base,'6c422f')
    t.set('Base Color',t.mix(1,base,t.remap(micro,.268,.736,.903,1.083),'MULTIPLY'))
    t.set('Subsurface Weight',.247);t.set('Subsurface Scale',.00358)
    t.set('Specular IOR Level',.304)
    t.set('Roughness',sub(t.remap(fade,.163,.769,.413,.627),mul(.104,moisture)))
    t.bump(sub(1,add(pit,mul(12.,crease))),.352,.000281)
  note('PORTRAIT',head.name,globe.round(4),len(keys))
living_faces()
