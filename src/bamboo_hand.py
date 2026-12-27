"""The blue-robed passer holds the shaft in shaft space; only the wrist is
driven by the sleeve. The old grip transform remains available for rig editing."""
def grip_bamboo():
 from mathutils.bvhtree import BVHTree
 sys.path.insert(0,str(root/'src'))
 from closed_grip import knit_hand
 actor=D.objects['02 · 青衫伞客']
 cane=next(o for o in actor.children_recursive if o.name.startswith('油伞'))
 hands=sorted([o for o in actor.children_recursive if o.name.startswith('掌')],key=lambda x:x.name)
 ref=D.objects['五指 · 承碗']
 upper=hands[-1];lower=hands[0]
 template=upper.data.materials[0]
 group(upper.users_collection[0].name)
 assert len(hands)==2 and cane.parent==upper.parent
 source=(root/'src/ceramics.py').read_text(encoding='utf8')
 ns={'root':root}
 exec(source[:source.index('def potter():')].replace('ids].copy(),faces','ids].copy(),faces,joints'),ns)
 rest,faces,joints=ns['potter_hand']()
 dest,weights,digit=knit_hand(rest,joints)
 def add_hand(name,p,faces):
  me=D.meshes.new(name)
  me.from_pydata(p.tolist(),[],faces,shade_flat=False);me.update();assert not me.validate()
  # Transfer the nail and crease coordinates painted on the same base mesh.
  for label in ['甲面','指骨','手背']:
   pts=ref.data.attributes[label].data
   arr=np.empty(3*len(pts),'f');pts.foreach_get('vector',arr)
   me.attributes.new(label,'FLOAT_VECTOR','POINT').data.foreach_set('vector',arr)
  skin=ref.data.materials[0].copy();skin.name='手背 · 伞客'
  t=Shader('',tree=skin.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  raw=t.bs.inputs['Base Color'].links[0].from_socket
  t.set('Base Color',t.mix(.247,raw,'b67b58'))
  me.materials.append(skin)
  ob=obj(name,me);sm=ob.modifiers.new('指节细分','SUBSURF');sm.levels=1;sm.render_levels=2
  return ob
 grip=add_hand('凭伞 · 握竹',dest,faces);grip.parent=cane
 # Keep the swinging hand unglued from the sleeve, with a small natural bend.
 x,y,z=rest.T
 free=np.column_stack((-x,-z,y))
 other=add_hand('凭伞 · 垂手',free,[f[::-1] for f in faces])
 other.parent=lower
 for o in hands:
  o.hide_render=True;o.hide_viewport=True;o['retired_skin']=True
 def curves(o):
  a=o.animation_data
  return {(c.data_path,c.array_index):c for c in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves}
 tracks={o:curves(o) for o in [upper,cane]}
 def at(o,t):
  def v(s):
   return [tracks[o][s,i].evaluate(t) if (s,i) in tracks[o] else x for i,x in enumerate(getattr(o,s))]
  q=Quaternion(v('rotation_quaternion')) if o.rotation_mode=='QUATERNION' else Euler(v('rotation_euler')).to_quaternion()
  return Matrix.LocRotScale(V(v('location')),q.normalized(),V(v('scale')))
 basis=grip.shape_key_add(name='握伞');keys=grip.data.shape_keys;keys.use_relative=False
 a=np.column_stack((x,-z,y))
 peak=0
 for f in range(-3,145):
  T=at(cane,f).inverted()@at(upper,f)
  assert T.translation.y>.066
  point=dest*(1-weights[:,None])+(a@np.array(T.to_3x3()).T+np.array(T.translation))*weights[:,None]
  peak=max(peak,float(np.abs(point-dest).max()))
  k=grip.shape_key_add(name='伞柄 %04d'%f,from_mix=False);k.interpolation='KEY_LINEAR'
  k.data.foreach_set('co',np.asarray(point,'f').ravel())
  keys.eval_time=k.frame;keys.keyframe_insert(data_path='eval_time',frame=f)
 # Visible knots in the shaft. Dark, overlaid lacquer where the shaft enters the palm.
 wood=cane.data.materials[0].copy();wood.name='伞骨 · 熏竹'
 t=Shader('',tree=wood.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
 slot=t.bs.inputs['Base Color']
 base=slot.links[0].from_socket if slot.is_linked else slot.default_value[:]
 p=t.tex();grain=t.noise(t.vec('MULTIPLY',p,(19,19,1)),19.,3,.611,.327)
 t.set('Base Color',t.mix(.46,t.mix(1,base,t.remap(grain,.23,.76,.398,1.21),'MULTIPLY'),'905521'))
 t.set('Roughness',t.remap(grain,.21,.71,.316,.572))
 cane.data.materials[0]=wood
 bm=bmesh.new();bm.from_mesh(cane.data)
 twine=next(i for i,m in enumerate(cane.data.materials) if '棕绳' in m.name)
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==twine and f.calc_center_median().z<0],context='FACES')
 bm.to_mesh(cane.data);bm.free();cane.data.update()
 knot=Mesh()
 line=[]
 for a in np.linspace(.0,2*pi*18,441):
  z0=-.135+a*.068/(2*pi*18)
  taper=np.interp(z0,[-.147,-.102,.047],[.021,.016,.015])
  r=taper+.00061+.00018*cos(3.74*a)
  line.append((r*cos(a),r*sin(a),z0+.00022*sin(2.1*a)))
 knot.tube(line,.00181,cane.data.materials[twine],7)
 # Soft, worn edge of the undersleeve. The hand is narrower than the sleeve opening.
 lining=next(o for o in actor.children_recursive if o.name=='腕与里袖.003')
 mat0=lining.data.materials[0].copy();mat0.name='细葛 · 伞客袖里';lining.data.materials[0]=mat0
 cloth=Shader('',tree=mat0.node_tree)
 cloth.bs=next(n for n in cloth.nt.nodes if n.type=='BSDF_PRINCIPLED')
 sock=cloth.bs.inputs['Base Color'];raw=sock.links[0].from_socket if sock.is_linked else sock.default_value[:]
 cloth.set('Base Color',cloth.mix(.551,raw,'74604a'))
 md=next(m for m in lining.modifiers if m.type=='SUBSURF');md.render_levels=2
 for v in lining.data.vertices:
  x0,y0,z0=v.co
  a=atan2(y0,x0)
  k=1+(.046*sin(6*a+3*z0)+.026*cos(11*a+11*z0))*(.54+.46*sin(74*z0))
  v.co.x*=k*.888;v.co.y*=k*.848
  v.co.z+=.0034*cos(4*a+57*z0)
 lining.data.update()
 for o in actor.children_recursive:
  if not o.name.startswith('通袖'):continue
  solid=o.modifiers.new('翻缝 · 袖里','SOLIDIFY');solid.thickness=.00213;solid.offset=-1.
 
 for i,h in enumerate([-.052,.179,.433,.661]):
  r=.0157 if i==0 else .0113 if i<3 else .0123
  knot.lathe((0,0,h),[(r*.97,-.0051),(r+.0007,-.0032),(r+.001,-.00165),(r,.0),(r+.00051,.0013),(r*.97,.0045)],wood,21,cap=False)
 knot.finish('凭伞 · 竹节',parent=cane)
 # At full subdivision, check each finger's closest approach. Because the shaft
 # is the parent this clearance is invariant while the wrist moves.
 sub=grip.modifiers[0];sub.levels=2
 C.view_layer.update();m=grip.evaluated_get(C.evaluated_depsgraph_get()).data
 vv=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',vv.ravel())
 rx=np.linalg.norm(vv[:,:2],axis=1);dist=1000*rx-np.interp(vv[:,2],[-.102,.047],[16.,15.])
 gaps=[float(np.min(dist[np.abs(vv[:,2]-z)<.008])) for z in [.028,.008,-.011,-.029]]
 note('SHAFT',len(m.vertices),len(keys.key_blocks),gaps,float(dist.min()),peak)
 faces2=[tuple(f.vertices) for f in m.polygons]
 tree=BVHTree.FromPolygons(vv,faces2)
 collisions=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(faces2[a]).intersection(faces2[b])]
 note('KNUCKLES',len(collisions),np.round(np.mean(vv[list(faces2[collisions[0][0]])],0),5) if collisions else '')
 if collisions:
  a=np.asarray([vv[list(faces2[i])].mean(0) for i,j in collisions])
  note('bounds',np.round(a.min(0),5),np.round(a.max(0),5))
 shaft=BVHTree.FromPolygons([v.co for v in cane.data.vertices],[f.vertices[:] for f in cane.data.polygons if f.center.z<.124])
 touch=len(shaft.overlap(tree))
 note('SHAFT-TRIANGLES',touch)
 assert min(gaps)>=0. and max(gaps)<.4 and len(collisions)==0 and touch==0
 sub.levels=1
 (root/'records/bamboo.json').write_text(json.dumps(dict(mode='palm in shaft space, handed animation at wrist',frames=148,shaftIntersections=touch,collisionPairs=len(collisions),minimum_mm=float(dist.min()),fingerGaps_mm=gaps,peak=peak),indent=1))
grip_bamboo()
