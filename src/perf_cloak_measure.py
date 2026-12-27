from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 names=[n for n in a.objects if n.startswith((actor,'换重 · '+actor,'交领','通袖 · ','面 · '+actor[5:]))]
 d.objects=names
for o in d.objects:S.collection.objects.link(o)
S.frame_set(98 if key=='fruit' else 814)
target=D.objects[actor]
relevant=target.children_recursive
chest=next(o for o in relevant if o.name.startswith('交领'))
note(chest.name,chest.parent.name,len(chest.data.vertices),[m.name for m in chest.data.materials])
note('FIT',chest.data.shape_keys,[(m.type,m.name) for m in chest.modifiers])
q=np.array([v.co[:] for v in chest.data.vertices][:1092]).reshape(-1,52,3)
note('ROWS',q.mean(1)[:,2].round(3),q.max(1)[:,0].round(3))
note('FACE LOOPS',[(q.index,q.vertices[:],q.material_index) for q in list(chest.data.polygons)[1039:1045]])
for sleeve in [o for o in relevant if o.name.startswith('通袖')]:
 note("CLOTH",[(m.type,m.name) for m in sleeve.modifiers],len(sleeve.data.vertices),len(sleeve.data.polygons),sleeve.data.polygons[0].vertices[:])
 ks=sleeve.data.shape_keys.key_blocks
 k=min([v for v in ks if v.name[-4:].isdigit()],key=lambda v:abs(int(v.name[-4:])-S.frame_current))
 q=np.empty(len(k.data)*3,'f');k.data.foreach_get('co',q)
 t=np.asarray(chest.matrix_world.inverted()@sleeve.matrix_world)
 q=q.reshape(-1,32,3)@t[:3,:3].T+t[:3,3]
 note(sleeve.name,sleeve.parent.name,k.name,sleeve.data.name,[m.name for m in sleeve.data.materials],len(ks),t.round(3).tolist())
 for i in [0,2,3,4,5,7,9,12,16,19,23]:
  a=q[i]*1e3
  note(i,'mm',a.mean(0).round(1),a.min(0).round(1),a.max(0).round(1))
