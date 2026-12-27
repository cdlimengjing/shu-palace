"""Source-clock cast for the five-second stone lion crossing. Use dormant close-up V5 bodies with their own cloth materials."""
def lion_cast():
 roles={int(n.split(' · ')[0]):D.objects[inst] for n,inst,*_ in rows if n.split(' · ')[0].isdigit() and inst in D.objects}
 # 116–124 are a different group, timed for the later reverse towards the city.
 # They would otherwise hold their first pose throughout this shot.
 cast={}
 for num,donor in zip(range(16,29),[35,36,37,39,41,38,34,116,117,118,119,120,121]):
  actor=roles[num];base=roles[donor]
  src_arm=next(p for p in actor.instance_collection.objects if p.type=='ARMATURE')
  rig=next(p for p in base.instance_collection.objects if p.type=='ARMATURE')
  assert len(src_arm.data.bones)==len(rig.data.bones)==20
  for old in src_arm.data.bones:
   assert np.max(np.abs(np.array(old.matrix_local)-np.array(rig.data.bones[old.name].matrix_local)))<.0001,old.name
  ad=rig.animation_data_create()
  ad.action=src_arm.animation_data.action
  ad.action_slot_handle=src_arm.animation_data.action_slot_handle
  actor.instance_collection=base.instance_collection
  base.hide_render=True
  actor.hide_render=False
  for part in actor.instance_collection.objects:
   if part.get('v5part') in ('果行 · 围腰','钱囊 · 抽绳'):part.hide_render=True
  cast[num]=actor
 note('LION CAST',len(cast),[o.parent.name for o in cast.values()])
 return cast
lion_people=lion_cast()

