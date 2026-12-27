def skin(part,rig):
 part.parent=rig;mod=part.modifiers.new('保持体积','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
coll=D.collections.new('六代 · 同台');s.collection.children.link(coll)
rigs=[]
for i,(o,acc) in enumerate(near):
 r=arm.copy();r.data=arm.data.copy();coll.objects.link(r);r.name=names[i]+' · 动作'
 for t in arm.children:
  if t==base:continue
  p=t.copy();p.parent=r;coll.objects.link(p)
 for t in [o,acc]:
  if t:coll.objects.link(t);skin(t,r)
 o.data.shape_keys.animation_data_create().action=base.data.shape_keys.animation_data.action
 r.location.x=(i-2.5)*.954;rigs.append(r)
for c in list(s.collection.children):
 if c!=coll:s.collection.children.unlink(c)
cam=s.camera;cam.data.ortho_scale=5.99
for f in range(1,145):
 s.frame_set(f);cam.location.x-=.019;cam.location.z+=.052;cam.keyframe_insert('location',frame=f)
s.render.resolution_x=2688;s.render.resolution_y=1040
s.frame_set(62)
s['说明']='六种体貌，横向同台。各人共用同一段试走作对照。正式群像独立路径及步速。'
s.render.filepath='//六人试走/'
s.cycles.samples=8
b.ops.wm.save_as_mainfile(filepath=str(dst/'六人同台·同步试走.blend'),compress=True)
pr=C.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
for dev in pr.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
for f in (62,24,128):
 s.frame_set(f);s.render.filepath=str(work/f'test{f}.jpg');b.ops.render.render(write_still=True)
