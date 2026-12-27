"""Strip only hidden leaf meshes in a disposable, single-take exposure.
Do not touch instances, GN prototypes, light linking, rig ancestors, animated
visibility or modifiers. This module is never run while saving a master file."""
def compact():
 assert len([s for s in args[3:] if s in takes])==1
 keep=set()
 for g in D.collections:
  if g.name.startswith(('52a','50a')):keep.update(g.objects)
 for ng in D.node_groups:
  for n in ng.nodes:
   for sock in n.inputs:
    if sock.type=='OBJECT' and hasattr(sock,'default_value') and sock.default_value:keep.add(sock.default_value)
    if sock.type=='COLLECTION' and hasattr(sock,'default_value') and sock.default_value:keep.update(sock.default_value.all_objects)
 for ob in list(S.objects):
  if ob.parent:keep.add(ob.parent)
  if ob.instance_collection:keep.update(ob.instance_collection.all_objects)
  for mod in ob.modifiers:
   for prop in ('target','object','origin','texture_coords_object','offset_object'):
    ov=getattr(mod,prop,None)
    if ov:keep.add(ov)
  for c in ob.constraints:
   if hasattr(c,'target') and c.target:keep.add(c.target)
 if S.camera:keep.add(S.camera)
 omitted=[ob for ob in S.objects if ob.hide_render and ob.type=='MESH' and ob not in keep and ob in visited and ob.users==1]
 before=len(S.objects)
 for o in omitted:
  del visited[o];lodlinks.pop(o,None)
 D.batch_remove(ids=omitted)
 C.view_layer.update()
 note('ACTIVE SET',before,len(S.objects),len(omitted),len(keep))
compact()
