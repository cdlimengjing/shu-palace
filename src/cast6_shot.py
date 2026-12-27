"""Run local shots through the existing corrected blocking and grip pass, then mount the new bodies."""
import sys
from pathlib import Path
src=Path(__file__).resolve().parent
unit=sys.argv[sys.argv.index('--')+1]
fix=unit in 'craft fruit courtyard column library main8 terrace side servants'.split()
path=src/('contact5_render.py' if fix else 'pear5_feature.py')
raw=path.read_text('utf8')
if not fix:
 raw=raw.replace("out=work/'film'/key","out=root/'work/repair5'/args[4]/key").replace("runpy.run_path(str(root/'src/pear5_progress.py'))","pass")
raw=raw.replace("S.render.image_settings.color_depth='8'", """run('cast6_mount');run('cast6_stride')
(out/'actors.json').write_text(S['群像分配'],encoding='utf8')
S.render.image_settings.color_depth='8'
S.cycles.texture_limit_render='2048' if 'tight' not in args else '1024'
if 'auditbody' in args:run('contact5_body')""").replace('fit_wrists(i);measure_contact(i)',"""fit_wrists(i);measure_contact(i)
 if 'auditbody' in args:body_contact(i)""")
exec(compile(raw,str(path),'exec'),globals())
