actor=D.objects['02 · 青衫伞客']
for ob in actor.children_recursive:
 if ob.type!='MESH':continue
 me=ob.data
 note('STUDY',ob.name,ob.parent.name,len(me.vertices),[m.name for m in me.materials],[md.name for md in ob.modifiers],len(me.shape_keys.key_blocks) if me.shape_keys else 0)
 if ob.name.startswith("面 · "):
  for j,m in enumerate(me.materials):
   if m.name.startswith(('神色','布匹','乌纱','眉睫')):
    verts_on_eye={i for f in me.polygons if f.material_index==j for i in f.vertices}
    if len(verts_on_eye)>0:
     a=np.asarray([list(me.vertices[i].co) for i in verts_on_eye])
     note('HEAD',m.name,len(a),a.min(0).round(4),a.max(0).round(4))
