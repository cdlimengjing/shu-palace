"""Preview an extra set of decorations on a copy in memory. No .blend written."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
parts=sys.argv.pop(sys.argv.index('--')+1).split(',')
args=['edition','proof']
for part in parts:
 if part and part.replace('_','').isalnum():run(part)
S.frame_set(682)
exec(compile((root/'src/expose.py').read_text(encoding='utf8'),'expose.py','exec'),globals())
