"""Join the gripping hands to the higher-detail sleeves, with each actor's own cane animation."""
key='lion'
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
origin=take[3]
run('contact5_probe');run('contact5_join')
run('perf_hands')
def lion_hands():
 for num in (17,22,23,27):
  a=lion_people[num]
  p=sorted([p for p in a.parent.children_recursive if p.name.startswith('掌')],key=lambda o:o.name)[1]
  note('LION HAND',num,len(p.data.vertices))
  assert len(p.data.vertices)==1669
  parts={t.get('v5part'):t for t in a.instance_collection.objects}
  old=parts['手 · 五指.L'];old.hide_render=True
  p.hide_viewport=False
  p.material_slots[0].link='OBJECT';p.material_slots[0].material=old.material_slots[0].material
  connect(p,a,parts,'.L','side')
  # Name-based lookup in the usual joint adapter also supports the V5 bodies borrowed here.
  for obj in a.instance_collection.objects:
   if obj.name.startswith('袖中 · 腕骨.L'):obj.hide_render=True
lion_hands()
assert len(checks)==4
