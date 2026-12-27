"""Progressive rehearsal build. Use a copy, keeping original production files untouched."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
C.preferences.filepaths.save_version=0
args=['edition']+sys.argv[sys.argv.index('--')+1:]
name=args[1]
assert name.startswith('JinCheng-R') and '/' not in name and '\\' not in name
for part in args[2:]:
 if part!='skip':run(part)
S.frame_set(682)
note('REHEARSAL',len(S.objects),'objects',sum(len(me.polygons) for me in D.meshes if me.users),'faces',len(D.materials),'materials')
if 'skip' not in args:b.ops.wm.save_as_mainfile(filepath=str(root/(name+'.blend')),compress=True,relative_remap=True)
note('SAVED',name)
