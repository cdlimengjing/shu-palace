import bpy,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
s.timeline_markers.clear()
s.render.use_compositing=False
s.render.resolution_x=2400;s.render.resolution_y=2700;s.render.resolution_percentage=100
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
s.cycles.samples=14;s.cycles.max_bounces=2
s.camera.location=(0,130,1120)
s.camera.animation_data_clear()
s.camera.rotation_euler=(0,0,0)
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=900
s.render.filepath=os.path.abspath('survey.png')
bpy.ops.render.render(write_still=True)
print('geo',sum(len(me.polygons) for me in bpy.data.meshes),len(bpy.data.objects),len(bpy.data.materials))
print('unpacked images',[(x.name,x.filepath) for x in bpy.data.images if x.source=='FILE' and not x.packed_file])
