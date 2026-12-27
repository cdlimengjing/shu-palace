"""Cross-platform paths and device check. Fails closed on unavailable GPU."""
import sys,os,bpy as b
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assert b.app.version==(5,3,0)
for im in b.data.images:
 if im.source=='SEQUENCE':
  im.filepath='//water/R0001.png'
  assert Path(b.path.abspath(im.filepath)).is_file()
 if im.users and im.source=='FILE':assert im.packed_file,im.name
p=b.context.preferences.addons['cycles'].preferences
backend=None
for kind in ('OPTIX','CUDA'):
 try:
  p.compute_device_type=kind;p.refresh_devices()
  for d in p.devices:d.use=d.type==kind
  if any(d.use for d in p.devices):backend=kind;break
 except Exception:pass
print('Linux53',b.app.build_hash,backend,[(d.name,d.type,d.use) for d in p.devices],flush=True)
assert backend
if os.environ.get('SHU_VARIANT') in ('handfinish','threshold'):
 args=sys.argv[sys.argv.index('--')+1:]
 exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
 run(os.environ['SHU_VARIANT'])
f=root/'src/expose.py'
src=f.read_text(encoding='utf8')
old="else:gpu();S.cycles.denoising_use_gpu=True"
assert old in src
src=src.replace(old,"else:S.cycles.device='GPU';S.cycles.denoising_use_gpu=True")
exec(compile(src,str(f),'exec'),globals())
