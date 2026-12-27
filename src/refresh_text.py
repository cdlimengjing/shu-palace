from pathlib import Path
import bpy,sys
root=Path(__file__).resolve().parents[1]
source=Path(bpy.data.filepath)
assert source.name=='蜀王府·场景.blend' and source.parent==root
bpy.context.preferences.filepaths.save_version=0
for key in ('select_take.py','puddles.py','sound.py','foley.py'):
 tx=bpy.data.texts.get(key)
 if tx is not None:
  tx.clear()
  tx.from_string((root/'src'/key).read_text(encoding='utf-8'))
  tx.current_line_index=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'work'/'checkedScene.blend'),relative_remap=False,compress=True)
