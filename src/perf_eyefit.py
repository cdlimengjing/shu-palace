"""Calibrate visible cornea, gesture and sight line in actor space."""
from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'
for ob in list(S.objects):kill(ob)
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 d.objects=[n for n in a.objects if n.startswith((actor,'换重 · '+actor,'交领','束袖','通袖 · ','履','衣纹 · thigh','衣纹 · shin','面 · '+actor[5:],'面 · 问价','掌','衣裾','梳发','腕与里袖','卷底','所捧','书函 · ','市衣 · ','梨三枚','五指','束口','衣纹 · fore','梨 · ','雨光入棚','沿河 · 街光','卷边','叶 ·','云隙东光','镜 · '+key,'目光 · '+actor,'06 · 问价','目光 · 06','换重 · 06'))]
for o in d.objects:S.collection.objects.link(o)
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
out=root/'work/performance/bench'/key
out.mkdir(parents=True,exist_ok=True)
cam=D.objects['镜 · '+key];S.camera=cam
run('perf_motion')
run('perf_surface')
run('perf_direct')
if 'countenance' in args:run('perf_look')
h=D.objects['面 · '+actor[5:]]
a=h.data
def read(p):
 v=np.empty(len(p)*3,'f');p.foreach_get('co',v);return v.reshape(-1,3)
z=read(a.vertices)
labels=np.zeros(len(z),'i')
for p in a.polygons:labels[list(p.vertices)]=p.material_index
for i,m in enumerate(a.materials):
 v=z[labels==i];v=v[v[:,0]>0]
 if len(v):note(m.name,len(v),np.round((v.min(0),v.mean(0),v.max(0)),5).tolist())
 if '眼白' in m.name:
  c=np.linalg.lstsq(np.c_[v*2,np.ones(len(v))],(v**2).sum(axis=1),rcond=None)[0]
  note('EYE',c[:3],np.linalg.norm(v-c[:3],axis=1).mean())
 if '虹膜' in m.name:
  iris=i
  m1=v.mean(0)
  note('IRIS',m1,np.round(np.std(v,axis=0),7))
note('OTHER',[(w.name,w.parent.name if w.parent else '-',w.hide_render) for w in h.children])
note('TRACKS',[(k.name,np.round(np.ptp(read(k.data)-z,axis=0)*1e3,2).tolist()) for k in a.shape_keys.key_blocks])
note('EYE DIRECT',[(k.name,np.round(np.mean((read(k.data)-z)[(labels==iris)&(z[:,0]>0)],axis=0)*1e3,2).tolist()) for k in a.shape_keys.key_blocks])
for f in ([58,60,64,68,71,75,78,82,86,90,93,97,100,104,108,113] if key=='fruit' else [769,783,798,808,828,849,864]):
 S.frame_set(f)
 target=D.objects['面 · 问价' if key=='fruit' else '所捧 · 书函与手卷']
 tt=h.matrix_world.inverted()@target.matrix_world
 aim=tt@V((0,-.076,.002) if key=='fruit' else (0,0,.065))
 pkg=h.matrix_world.inverted()@D.objects['梨三枚 · 包纸' if key=='fruit' else '所捧 · 书函与手卷'].matrix_world@V((0,0,.117))
 note('XYZ',f,np.round(aim[:],3),np.round(pkg[:],3),np.round(h.matrix_world.to_euler()[:],3),np.round([k.value for k in a.shape_keys.key_blocks],2))
np.savez(out/'eyes.npz',p=z,m=labels,names=[m.name for m in a.materials])
if key=='fruit':
 pkg=D.objects['梨三枚 · 包纸']
 note('SHEET',[(m.name,sum(1 for p in pkg.data.polygons if p.material_index==i)) for i,m in enumerate(pkg.data.materials)],len(pkg.data.vertices),pkg.modifiers.keys())
 note('SHEET GRID',np.round(read(pkg.data.vertices)[[0,1,2,142,143,144,31*143-1]],5).tolist())
