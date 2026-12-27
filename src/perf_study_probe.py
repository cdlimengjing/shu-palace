from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
grp=D.collections['33｜西次间书具']
for o in grp.objects:
 if o.name.startswith(('西次间 · ','书阁 · 送册')):
  k=o.type=='MESH' and o.data.shape_keys
  note(o.name,o.parent and o.parent.name,(len(o.data.vertices),o.data.users,len(k.key_blocks) if k else '-') if o.type=='MESH' else '',round(o.rotation_euler.z,4))
for f in [747,765,790,818,846,868,890]:
 S.frame_set(f)
 for o in grp.objects:
  if o.name.startswith(('西次间 · 58','西次间 · 所捧','西次间 · 面')):
   note(f,o.name,tuple(round(p,4) for p in o.matrix_world.translation),tuple(round(p,4) for p in o.location))
