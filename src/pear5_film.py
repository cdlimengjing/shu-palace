from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
out=root/'work/triposr/v5Final/film';out.mkdir(exist_ok=True)
gpu();S.render.use_persistent_data=True;S.cycles.samples=16;S.cycles.adaptive_min_samples=6;S.cycles.adaptive_threshold=.035
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
for f in range(1,145):
 dst=out/f'{f:04d}.png'
 if dst.exists() and dst.stat().st_size>10000:continue
 S.frame_set(f);S.camera=D.objects['全身 · 跟随' if f<73 else '檐下 · 看客' if f<108 else '檐下 · 伸手']
 S.render.filepath=str(dst);b.ops.render.render(write_still=True)
