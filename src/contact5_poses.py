"""Restore item-space MPFB finger animation beneath the V5 garment and skin."""
def refit():
 bynum={'craft':11,'fruit':5,'column':58,'library':58,'courtyard':100,'terrace':63,'servants':62,'main8':60,'side':36}
 who=bynum[key]
 actor=next(x for x in S.objects if x.get('源位') and ('%02d · '%who)in x['源位'])
 base=actor.parent
 parts={p.get('v5part'):p for p in actor.instance_collection.objects}
 prefix={11:'五指 · 承碗',5:'五指 · 捧梨',58:'卷底 · 承托'}.get(who,'掌')
 palms=sorted([p for p in base.children_recursive if p.name.removeprefix('西次间 · ').startswith(prefix)],key=lambda p:p.name)
 if who==58:palms.sort(key=lambda p:'左'in p.name)
 note('POSE',base.name,[(p.name,len(p.data.vertices),p.parent.name)for p in palms])
 assert len(palms)==2
 for p in palms:p.hide_viewport=False
 C.view_layer.update()
 if who==11:
  dish=D.objects['陶肆 · 正在放下的青碗'];dish.hide_render=dish.hide_viewport=False
  assert dish.animation_data and dish.animation_data.action
 if who==100:
  # Preserve both grip locations and the bristles. Shorten only the free
  # length of bamboo above the top hand, including the last joint.
  shaft=next(o for o in base.children_recursive if o.name.startswith('竹帚'))
  shaft.data=shaft.data.copy()
  def shorten(verts):
   x=np.empty((len(verts),3),'f');verts.foreach_get('co',x.ravel())
   x[:,2]-=.038*np.clip((x[:,2]-1.338)/.094,0,1)
   verts.foreach_set('co',x.ravel())
  shorten(shaft.data.vertices)
  if shaft.data.shape_keys:
   for block in shaft.data.shape_keys.key_blocks:shorten(block.data)
  shaft.data.update()
 if who in [36,100,62]:run('perf_hands')
 if who==63:
  args.extend(['withdraw','settle','gather']);run('perf_tea')
 if who in [60,62]:run('perf_bearers')
 if who==5:run('perf_wrap')
 for p in list(actor.instance_collection.objects):
  if p.get('v5part') in ('果行 · 围腰','钱囊 · 抽绳') and who in [11,5,58,63,100,60,62]:p.hide_render=True
 for p,side in zip(palms,['.R','.L']):
  if who==36 and side=='.R':continue
  oldhand=parts['手 · 五指'+side];oldhand.hide_render=True
  p.hide_render=False;p.hide_viewport=False
  p.material_slots[0].link='OBJECT';p.material_slots[0].material=oldhand.material_slots[0].material
  for m in p.modifiers:
   if m.type=='SUBSURF':m.levels=m.render_levels=1
  connect(p,actor,parts,side)
  note('CONTACT',p.name,len(p.data.vertices),side)
 if who==62:
  lead=next(x for x in S.objects if x.get('源位','').startswith('61 · '))
  p=sorted([p for p in lead.parent.children_recursive if p.name.startswith('掌')],key=lambda o:o.name)[1]
  assert len(p.data.vertices)==1669
  leadparts={x.get('v5part'):x for x in lead.instance_collection.objects}
  oldhand=leadparts['手 · 五指.L'];oldhand.hide_render=True
  p.hide_viewport=False
  p.material_slots[0].link='OBJECT';p.material_slots[0].material=oldhand.material_slots[0].material
  connect(p,lead,leadparts,'.L','side')
 if 'check' in args and who==11:run('grip_test')
refit()
