from pathlib import Path
import sys
import bpy as b
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
C.preferences.filepaths.save_version=0
for part in ('surfaces','air','cameras','site','hydro','temple','patina','town','precinct','greenery','aquatic','shop','ground','people','atmos','objects','polish'):
 if (root/'src'/(part+'.py')).exists() and '-'+part not in args:run(part)
note('finish',len(S.objects),'objects',sum(len(me.polygons) for me in D.meshes if me.users),'faces',len(D.materials),'materials')
S.frame_set(88)
for area in C.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.clip_end=45000;a.overlay.show_overlays=False;a.shading.color_type='MATERIAL'
if 'save' in args or 'final' in args:
 # Convert the short plaques to their actual outlines. The finished file carries
 # no redistributable system font and has no dependency on a local font path.
 C.view_layer.update()
 dep=C.evaluated_depsgraph_get()
 for tt in [o for o in S.objects if o.type=='FONT']:
  glyph=D.meshes.new_from_object(tt.evaluated_get(dep),depsgraph=dep,preserve_all_data_layers=True)
  op=obj(tt.name+' · 刻字',glyph,col=tt.users_collection[0]);op.matrix_world=tt.matrix_world
  op.hide_render=tt.hide_render;kill(tt)
 path='JinCheng.blend' if 'final' in args else 'work/check.blend'
 S.render.filepath='//frames/'
 for o in list(D.texts):
  if o.name.endswith(('.py','.json','.md')):D.texts.remove(o)
 for f in sorted((root/'src').glob('*.py'))+sorted((root/'src').glob('*.cpp'))+[root/'records/shots.json']:
  D.texts.load(str(f),internal=True)
 b.ops.outliner.orphans_purge(do_recursive=True)
 b.ops.wm.save_as_mainfile(filepath=str(root/path),compress=True,relative_remap=True)
 b.ops.file.make_paths_relative()
 if 'final' in args:
  b.ops.file.pack_all()
  for pic in D.images:
   if pic.source=='SEQUENCE':pic.filepath='//water/R0001.png'
 b.ops.wm.save_as_mainfile(filepath=str(root/path),compress=True)
 note(path)
if 'test' in args:run('render')
