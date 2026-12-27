from pathlib import Path
import bpy as b,os,sys
root=Path(__file__).resolve().parents[1]
assert b.app.version==(5,3,0)
for im in b.data.images:
 if im.source=='SEQUENCE':im.filepath='//water/R0001.png'
 if im.users and im.source=='FILE' and im.filepath:assert im.packed_file,im.name
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='CUDA';p.refresh_devices()
for d in p.devices:d.use=d.type=='CUDA'
print('Linux53',b.app.build_hash,[(d.name,d.type,d.use)for d in p.devices],flush=True)
assert any(d.use for d in p.devices)
f=root/'src/cast6_shot.py'
content=f.read_text('utf8').replace("raw=path.read_text('utf8')", """raw=path.read_text('utf8').replace(';gpu()',";S.cycles.device='GPU';S.cycles.denoising_use_gpu=False").replace('锦城雨歇·第五版群像·分色.blend','city.blend')""")
exec(compile(content,str(f),'exec'),globals())
