import bpy,sys,os,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
args=sys.argv[sys.argv.index('--')+1:]
dir,width,samples=args[:3];os.makedirs(dir,exist_ok=True)
s.render.resolution_x=int(width);s.render.resolution_y=int(width)*9//16;s.cycles.samples=int(samples)
s.render.compositor_device='GPU';s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.render.image_settings.file_format='BMP'
s.render.image_settings.color_mode='RGB'
for item in args[3:]:
 for i in (range(*map(int,item.split(':'))) if ':' in item else [int(item)]):
  path=os.path.abspath(f'{dir}/{i:04}.bmp')
  if os.path.isfile(path):continue
  t=time.perf_counter();s.frame_set(i);s.render.filepath=path;bpy.ops.render.render(write_still=True)
  print('DONE',i,s.camera.name,round(time.perf_counter()-t,3),flush=True)


