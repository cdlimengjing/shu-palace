"""Light rehearsal rigs taken from the master file. No render, no scene writes to the original."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
stage=args[0]
scene=root/('work/performance/side.blend' if stage=='south' else 'JinCheng-Rcounter.blend')
collections={'south':('19b',),'east':('19d','43｜','19c','33｜'),'court':('43｜',),'garden':('19d',),'office':('19c','33｜')}[stage]
out=root/'work/performance'
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
with D.libraries.load(str(scene),link=False,relative=False) as (a,d):
 d.collections=[n for n in a.collections if n.startswith(collections)]
 d.objects=[n for n in a.objects if n in ('镜 · side','镜 · terrace','镜 · courtyard','镜 · library','08｜殿内浮香','11｜行过石桥')]
 d.worlds=[n for n in a.worlds if '天青' in n]
for g in d.collections:
 S.collection.children.link(g);note('ACT',g.name,len(g.all_objects))
for ob in d.objects:
 if ob.name not in S.objects:S.collection.objects.link(ob)
if d.worlds:S.world=d.worlds[0]
S.camera=D.objects.get('镜 · side') or next(o for o in S.objects if o.type=='CAMERA')
C.view_layer.update()
for ob in S.objects:
 if ob.type=='EMPTY' and ob.name[:2].isdigit():
  note('ACTOR',ob.name,tuple(round(p,6) for p in ob.location),ob.scale.x,ob.rotation_euler.z)
  if ob.name.startswith(('34 ','35 ','36 ','58 ','60 ','61 ','62 ','63 ','100 ')):
   note("COMPONENTS",[(o.name,o.data.name if o.type=='MESH' else o.type) for o in ob.children_recursive if o.type=='MESH'])
S.render.fps=24
b.ops.wm.save_as_mainfile(filepath=str(out/('rehearsal_'+stage+'.blend')),compress=False,check_existing=False)
note('FINISHED',stage,len(S.objects))
