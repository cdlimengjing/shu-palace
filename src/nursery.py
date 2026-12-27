# Prepare scan meshes once, applying all nested glTF transforms. Textures remain separate until final pack.
from pathlib import Path
import bpy as b, json, mathutils, os
root=Path(__file__).resolve().parents[1];os.chdir(root)
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
index={}
for src in sorted((root/'assets').glob('*/*.gltf')):
 slug=src.parent.name
 seen=set(b.data.objects)
 b.ops.import_scene.gltf(filepath=str(src),import_pack_images=False,merge_vertices=True)
 b.context.view_layer.update()
 objs=sorted((o for o in b.data.objects if o not in seen),key=lambda o:o.name)
 ids=[]
 for o in objs:
  if o.type!='MESH':continue
  m=o.data
  if m.users>1:o.data=m.copy();m=o.data
  m.transform(o.matrix_world);o.parent=None;o.matrix_world=mathutils.Matrix.Identity(4)
  vs=m.vertices
  a=mathutils.Vector(min(v.co[i] for v in vs) for i in range(3));c=mathutils.Vector(max(v.co[i] for v in vs) for i in range(3))
  pos=(a+c)*.5;pos.z=a.z
  m.transform(mathutils.Matrix.Translation(-pos));m.update()
  print('SCAN',slug,o.name,len(m.polygons),'base',tuple(round(v,3) for v in pos),'dims',tuple(round(v,3) for v in (c-a)),flush=True)
  m.name='scan.'+slug+'_'+str(len(ids));ids.append(m.name)
 index[slug]=ids
 for o in objs:
  if o.type!='MESH':b.data.objects.remove(o,do_unlink=True)
(root/'work/scans.json').write_text(json.dumps(index),encoding='utf8')
b.ops.wm.save_as_mainfile(filepath=str(root/'work/nursery.blend'),compress=True,relative_remap=True)
b.ops.file.make_paths_relative()
b.ops.wm.save_as_mainfile(filepath=str(root/'work/nursery.blend'),compress=True)
