"""South bank passers. Fit clothing and skullcap in bind space. Off-camera
lights at the counters must remain soft on a walker between the two shops."""
def fit_passers():
 global fitting_roles
 fitting_roles=tuple(o.name for o in D.objects if o.type=='EMPTY' and o.name.startswith(('01 · 挑菜入市','02 · 青衫伞客','04 · 买早食的行人','07 · 携包归家','08 · 并肩而行','09 · 过客','10 · 挑柴人','12 · 挑拣货物','13 · 买菜','14 · 街边攀谈','15 · 卖食','34 · 侧桥通行','35 · 侧桥通行','36 · 侧桥通行')))
 assert '02 · 青衫伞客' in fitting_roles
 run('market_cloth')
 del fitting_roles
 head=D.objects['面 · 青衫伞客']
 mesh=head.data;kb=mesh.shape_keys.key_blocks
 mats=[m.name for m in mesh.materials]
 def select(token):
  return sorted({i for f in mesh.polygons if token in mats[f.material_index] for i in f.vertices})
 def read(v):
  a=np.empty((len(v),3),'f');v.foreach_get('co',a.ravel());return a
 band=select('乌纱');hat=select('布匹 ·');iris=select('虹膜');pale=select('眼白');skin=select('面色');lip=select('唇色')
 ref=read(kb[0].data)
 x,y,z=ref.T
 def smooth(x):return (x*x*(3.-2*x))
 def ease(x):return smooth(np.clip(x,0,1))
 def fall(cx,cy,rx,ry):return np.exp(-((abs(x)-cx)/rx)**2-((z-cy)/ry)**2)*ease((-.046-y)/.032)
 change=np.zeros_like(ref)
 outer=ease((.027-y)/.086)*ease((.113-z)/.052)
 # Keep the rear under the brim. Raise the wool at the temples above the brow.
 for j in [band,hat]:
  change[j,1]-=(.0087+.0024*np.cos(87*x[j]))*outer[j]
  change[j,0]+=.0035*np.sign(x[j])*ease(np.abs(x[j])/.066)*ease((.086-z[j])/.048)
  change[j,2]+=(.0049+.0023*np.sin(62*x[j]))*outer[j]
 # Reduce the glassy reflections. Wet lower lids still carry a thin highlight.
 for m in mesh.materials:
  if '神色' not in m.name:continue
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  if '虹膜' in m.name:
   t.set('Specular IOR Level',.277);t.set('Coat Weight',.211)
   t.set('Roughness',.245);t.set('Coat Roughness',.127)
  if '眼白' in m.name:
   t.set('Base Color',col('a07f69'));t.set('Roughness',.323);t.set('Coat Weight',.26)
  if '面色' in m.name:
   base=t.bs.inputs['Base Color'].links[0].from_socket
   t.set('Base Color',t.mix(.216,base,'835739'));t.set('Subsurface Weight',.184)
  if '唇色' in m.name:
   base=t.bs.inputs['Base Color'].links[0].from_socket
   t.set('Base Color',t.mix(.261,base,'844839'))
 for s in [-1,1]:
  j=np.array([i for i in iris if x[i]*s>0]);centre=ref[j].mean(0)
  change[j]+=(ref[j]-centre)*np.array([.077,.10,.017])
  change[j,2]-=.00024;change[j,1]-=.000196
 change[skin,2]-=(.00095*fall(.031,.005,.013,.005))[skin]
 # As he sees the large baskets approaching, look down toward the narrow gap.
 aim=kb.get('视线跟随')
 if aim:
  for f,val in [(-1,.0),(18,-.149),(24,-.327),(39,-.292),(44,.19),(66,.21),(71,.846),(91,.727),(95,.402),(107,.517),(112,.821),(127,.887),(134,.722),(143,.337)]:
   aim.value=val;aim.keyframe_insert(data_path='value',frame=f)
 # Several other dark skullcaps in the same view have the same shallow brim.
 for person in ['07 · 携包归家','09 · 过客','34 · 侧桥通行','35 · 侧桥通行','36 · 侧桥通行']:
  o=D.objects.get(person)
  if not o:continue
  h=next((ch for ch in o.children_recursive if ch.name.startswith(('发式 · cap','面 · ','发式 · keeper'))),None)
  if not h:continue
  if h.data.users>1:h.data=h.data.copy()
  me=h.data
  mats=[m.name for m in me.materials];bandage=[n for n,m in enumerate(mats) if m.startswith(('乌纱','布匹 ·'))]
  if not any(m.startswith('乌纱') for m in mats):continue
  selected=sorted({i for f in me.polygons if f.material_index in bandage for i in f.vertices})
  ref0=read(me.vertices);x0,y0,z0=ref0.T;mask=ease((.036-y0)/.078)*ease((.116-z0)/.058)
  if not selected:continue
  delta=np.zeros_like(ref0)
  delta[selected,1]-=(.0115+.0027*np.cos(75*x0[selected]))*mask[selected]
  delta[selected,0]+=.0052*np.sign(x0[selected])*ease(np.abs(x0[selected])/.063)*ease((.083-z0[selected])/.043)
  delta[selected,2]+=.0052*mask[selected]
  for dat in [me.vertices]+([k.data for k in me.shape_keys.key_blocks] if me.shape_keys else []):
   vert=read(dat);vert+=delta;dat.foreach_set('co',vert.ravel())
  me.update()
 for dat in [mesh.vertices]+[k.data for k in kb]:
  a=read(dat);a+=change
  dat.foreach_set('co',a.ravel())
 mesh.update()
 key=head.shape_key_add(name='过客 · 避雨眯眼',from_mix=False)
 s=read(kb[0].data)
 move=fall(.031,.006,.013,.006)*.00103-fall(.031,-.006,.016,.004)*.00076
 s[skin,2]-=move[skin]
 s[skin,2]-=(fall(.030,.017,.027,.006)*.00132)[skin]
 s[skin,2]+=(fall(.043,-.024,.021,.013)*.00169)[skin]
 for i in (skin,lip):
  s[i,2]+=(.00141*fall(.016,-.080,.014,.008)*(1+.32*np.sin(x*118)))[i]
 key.data.foreach_set('co',s.ravel())
 for f,val in [(-3,.112),(22,.32),(51,.25),(73,.721),(98,.524),(116,.677),(132,.821),(147,.66)]:
  key.value=val;key.keyframe_insert(data_path='value',frame=f)
 # Stem, canopy and end beads share one deformation. Individual ribs keep
 # the fabric attached at the hem on both sides of each gore.
 cane=next(o for o in D.objects['02 · 青衫伞客'].children_recursive if o.name.startswith('油伞'))
 for v in cane.data.vertices:
  x0,y0,z0=v.co
  if z0<.53:continue
  r=hypot(x0,y0);a=atan2(y0,x0);w=min(1.,r/.604)
  v.co.z+=w*w*(.007*sin(3*a+.32)+.0031*cos(5*a+.1)+.0012*sin(17*a-.11))
  v.co.x+=w*(.0049*sin(6*a-.4)+.0034*sin(3*a))
  v.co.y+=w*(.0046*cos(7*a+.51)+.0044*sin(3*a+.145))
 cane.data.update()
 # Mark sources in Watts so the exposure can switch from close lighting
 # to spill in the street without changing the counter take.
 for o in D.objects:
  if o.type=='LIGHT' and o.name.startswith('沿河 · 街光'):
   if '原灯功率' not in o.data:o.data['原灯功率']=o.data.energy
 note('PASSERS',len(iris),len(band),len(hat))
fit_passers()
