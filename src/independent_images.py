from pathlib import Path
import bpy as b,json
root=Path(__file__).resolve().parents[1]
free={}
for src in (root/'锦城雨歇·第五版群像·分色.blend',root/'work/cast6/ind/actors.blend'):
 with b.data.libraries.load(str(src),relative=False)as(a,l):l.images=list(a.images)
 print(src.name,len(l.images),flush=True)
 for im in l.images:
  if im and im.source=='FILE' and not im.packed_file and im.filepath:
   p=Path(b.path.abspath(im.filepath,library=im.library))
   print(im.name,im.filepath,p.is_file(),flush=True)
   if p.is_file():free[im.name]=str(p.resolve().relative_to(root))
(root/'work/cast6/links6.json').write_text(json.dumps(free,ensure_ascii=False),'utf8')
