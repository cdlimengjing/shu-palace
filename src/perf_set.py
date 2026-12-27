from pathlib import Path
src=Path(__file__).resolve().parent
script=(src/'dressing_room.py').read_text('utf8').split("for module in unit.split")[0]
script=script.replace("tags+=['承运殿 · ','额枋'","tags+=['菱花','门窗','帘栊','雀替','彩画 · 门钉','格扇 · ','五抹格扇','外廊','鎏金','铜缸','宫缸','承运殿 · ','额枋'")
exec(compile(script,'room','exec'),globals())
S.render.engine='CYCLES'
for o in S.objects:
 if o.type=='CAMERA' and o!=S.camera:o.hide_render=True
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.frame_set(817 if key=='column' else 53)
note('CAM',S.camera.location,S.camera.data.lens,S.camera.data.dof.focus_distance)
b.ops.wm.save_as_mainfile(filepath=str(root/'work/performance'/(key+'.blend')),compress=False)
