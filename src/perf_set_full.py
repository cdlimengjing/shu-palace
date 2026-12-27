"""Extract a single shot from the unmodified counter or room master.
Shares exposure profile, foliage, rain and every live actor with the production take.
Reads the input only. Write the reduced set as a separate local working file."""
from pathlib import Path
src=Path(__file__).resolve().parent
raw=(src/'expose.py').read_text('utf8').split('def take(key):')[0]
# This run sets up the dependency graph only, never takes the GPU lock or starts Cycles.
raw=raw.replace("if 'cpu' not in args:serial_gpu=gpu_exclusive()","").replace("else:gpu();S.cycles.denoising_use_gpu=True","else:S.cycles.denoising_use_gpu=True")
exec(compile(raw,'shot_setup','exec'),globals())
key=args[3];assert key in takes
row=takes[key];_,name,n,start,number=row[:5]
code=row[12] if len(row)>5 else 'sky' if number==12 else 'principal'
cam=D.objects['镜 · '+key] if len(row)>5 and row[5] is not None else normal[number]
S.camera=cam
setprofile(key,number,code)
run('set_holdout')
S.frame_set(start+n//2);S.camera=cam
note('VIEW',key,cam.name,S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure,S.render.motion_blur_shutter)
note('SAVE NEXT',key,len(S.objects))
filename=root/'work/performance'/((key+'wide' if 'fullshop' in args else key)+'.blend')
assert filename.resolve()!=Path(D.filepath).resolve()
b.ops.wm.save_as_mainfile(filepath=str(filename),compress=False,check_existing=False)
note('READY SET',key,filename.stat().st_size)
