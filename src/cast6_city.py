"""Preserve shot-specific walk replacements before mounting the six cast types.
Use the V5 colour source blend as input. Example -- work/cast6/prints 1920 18 texlim economy skip tight clip street:97,121
"""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
opts=sys.argv[sys.argv.index('--')+1:]
route=next(x for x in opts[3:] if ':' in x)
unit,select=route.split(':')
if unit=='street':
 path=src/'rev5_street.py'
 code=path.read_text('utf8').replace("order=[97,121,109,1,66,132,103,115]+list(range(1,n+1))","""run('cast6_mount')
assert all('六代体貌' in subjects[label] for label in focus)
(out/'actors.json').write_text(S['群像分配'],encoding='utf8')
order=list(range(1,n+1)) if select=='all' else [int(k) for k in select.split(',')]""")
elif unit=='lion':
 path=src/'contact5_lion.py'
 code=path.read_text('utf8').replace("run('contact5_lion_hands')","run('contact5_lion_hands');run('cast6_mount')")
else:
 path=src/'pear5_city.py'
 code=path.read_text('utf8').replace('assert len(rows)==1059',"assert len(rows)==1059;run('cast6_mount')").replace("runpy.run_path(str(root/'src/pear5_progress.py'))","pass")
assert "run('cast6_mount')" in code
# Opening uses only distant crowd cycles. Never retime hidden close-up actors there.
if unit!='street':code=code.replace("run('cast6_mount')","run('cast6_mount');run('cast6_stride')")
exec(compile(code,str(path),'exec'),globals())
