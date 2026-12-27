"""Verify the physical surface separately on a lightweight scene."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=['skip']
m=Mesh();m.box(0,0,0,1,1,1,material('双水 · 浅影'));m.finish('回字水池 · 随风',(155,275,-.25))
src=(root/'src/wavebind.py').read_text(encoding='utf8')
exec(compile(src[:src.index('def pond_camera()')]+'real_wake()','wavebind.py','exec'),globals())
