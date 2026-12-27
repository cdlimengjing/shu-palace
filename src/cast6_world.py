"""Non-destructive city master with the six H3.5 variants mounted on the existing timeline."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
import shutil,csv
from collections import Counter
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else root/'阶段交付/六代群像'
dst.mkdir(exist_ok=True,parents=True)
rows=json.loads(D.texts['五代·roles.json'].as_string());assert len(rows)==1059
run('cast6_mount')
run('cast6_stride')
rec={a[0]:a for a in cast_six_result}
assert len(rec)==1059
S['近景试走数']=sum(bool(o.get('试走迁移')) for o in S.objects)
assert S['近景试走数']>=22
assert rec['西次间 · 58 · 捧卷过廊'][1]==rec['58 · 捧卷过廊'][1]
assert rec['门里 · 43 · 侧廊移步'][1]==rec['43 · 侧廊移步'][1]
with (dst/'群像分配.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['角色位','体貌母版','景别','起帧','止帧','原速','步频或变速幅度','集合'])
 for n,inst,old,a,z,speed,h,lod in rows:
  ob=D.objects[inst];c=ob.instance_collection;model=rec[n][1]
  assert ob['六代体貌']==model
  assert len([p for p in c.objects if p.get('六代部件','').startswith('六代·')])==1
  arm=next(x for x in c.objects if x.type=='ARMATURE')
  assert arm.animation_data and arm.animation_data.action
  for p in c.objects:
   if p.get('六代部件'):assert p.modifiers[-1].object==arm
  if lod=='近':assert sum(p.get('v5part','').startswith('手 · 五指')for p in c.objects)==2
  w.writerow([n,model,lod,a,z,round(speed,5),h,c.name])
S.name='锦城雨歇 · 六代群像'
S['群演数']=len(rec)
S['共用模型']='六种体貌，近中远三级网格。平地近景按路程采用试走步态，保留手指与持物骨架。特写取用各自的修订镜头。'
S.render.filepath='//六代画面/'
S.frame_set(62);S.camera=D.objects['01｜汲市晨炊']
C.preferences.filepaths.save_version=0
file=dst/('锦城雨歇·独立六人·群像重绑定.blend' if 'independent' in sys.argv else '锦城雨歇·六代群像·试走修订.blend')
free=shutil.disk_usage(dst).free
note('SPACE',free)
assert free>4.65e9 and not file.exists()
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,copy=True,relative_remap=True)
note('SAVED SIX',file.stat().st_size)
