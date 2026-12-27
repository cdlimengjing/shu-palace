from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:];key=args[0]
out=root/'work/performance'
cam=S.camera
if key=='column':run('perf_motion')
actor=D.objects['58 · 捧卷过廊' if key=='column' else '05 · 果摊主人']
head=next(o for o in actor.children_recursive if o.name.startswith('面 · '))
def vertices(o):
 a=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
for o in actor.children_recursive:
 if o.type!='MESH':continue
 if o==head or o.name.startswith(('卷底','五指','交领衣.','通袖 · ')):
  x=vertices(o)
  note(o.name,len(x),'limits',x.min(0).round(4),x.max(0).round(4))
  masks=np.zeros(len(x),'i')
  for face in o.data.polygons:masks[list(face.vertices)]=face.material_index
  for i,m in enumerate(o.data.materials):
   q=x[masks==i]
   if len(q):note(m.name,len(q),'lim',q.min(0).round(4),q.max(0).round(4))
  np.savez(out/(o.name+'.npz'),v=x,m=masks)
  if o==head:
   for f in (range(769,865,8) if key=='column' else range(18,114,8)):
    S.frame_set(f)
    note('GAZE',f,head.matrix_world.translation[:],np.round(tuple(head.matrix_world.to_euler()),2),[(k.name,round(k.value,2)) for k in o.data.shape_keys.key_blocks[1:]],np.round(cam.location[:],2))
    if key=='fruit':
     head2=D.objects['面 · 问价']
     note('CUSTOMER',f,np.round(head2.matrix_world.translation[:],3),np.round(tuple(head2.matrix_world.to_euler()),2))
    else:
     hand=D.objects['卷底 · 承托 左'];note('HAND',f,np.round(hand.matrix_world.translation[:],3),np.round((head.matrix_world.translation-cam.location).length,2))
note('world',S.world.name,'lenses',cam.data.lens)
for o in S.objects:
 if o.type=='LIGHT':note('LIGHT',o.name,o.data.type,round(o.data.energy,2),np.round(o.location[:],3))
