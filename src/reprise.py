from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
run('handfinish')
if 'gate' in args or 'column' in args:run('threshold')
f=root/'src/expose.py'
exec(compile(f.read_text(encoding='utf8'),str(f),'exec'),globals())
