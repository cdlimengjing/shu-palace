from pathlib import Path
import bpy as b,os,sys
root=Path(__file__).resolve().parents[1]
assert b.app.version==(5,3,0)
for im in b.data.images:
 if im.source=='SEQUENCE':
  im.filepath='//water/R0001.png'
  assert Path(b.path.abspath(im.filepath)).is_file()
 if im.users and im.source=='FILE' and im.filepath:assert im.packed_file,im.name
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA';p.refresh_devices()
for d in p.devices:d.use=d.type=='CUDA'
print('Linux53',b.app.build_hash,[(d.name,d.type,d.use)for d in p.devices],flush=True)
assert any(d.use for d in p.devices)
f=root/'src/pear5_city.py'
src=f.parent
code=f.read_text('utf8').replace('assert len(rows)==1059',"assert len(rows)==1059;run('cast6_mount');run('cast6_stride')").replace("runpy.run_path(str(root/'src/pear5_progress.py'))","pass")
code=code.replace("if 'cpu' in args else 'OPTIX'","if True else 'OPTIX'")
code=code.replace("exec(compile(raw,'casting_pass'", """raw=raw.replace('else:gpu();S.cycles.denoising_use_gpu=True',"else:S.cycles.device='GPU';S.cycles.denoising_use_gpu=False")
exec(compile(raw,'casting_pass'""")
exec(compile(code,str(f),'exec'),globals())
