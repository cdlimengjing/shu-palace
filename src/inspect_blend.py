"""Read-only asset, camera, animation and frame range check for the saved edition."""
import bpy as b, os, json, sys, hashlib
from pathlib import Path
root=Path(b.data.filepath).parent
S=b.context.scene;D=b.data
def record(i):
 p=Path(b.path.abspath(i.filepath)).resolve() if i.filepath else None
 return {'name':i.name,'path':i.filepath if i.source=='SEQUENCE' else str(p.name) if p else None,'source':i.source,'packed':bool(i.packed_file),'available':bool(p and p.exists())}
images=[record(i) for i in D.images if i.users and i.source in ['FILE','SEQUENCE','MOVIE']]
missing=[i for i in images if not i['available'] and not i['packed']]
loose=[i for i in images if not i['packed'] and i['source']!='SEQUENCE']
seq=[i for i in images if i['source']=='SEQUENCE']
problems=[]
for i in range(1,481):
 p=root/'water'/('R%04d.png'%i)
 if not p.exists() or p.stat().st_size<=1024:problems.append(i)
iswake=any(i['path'].endswith('Q0001.png') for i in seq)
hasFlock=any('/shoal/' in i['path'].replace(chr(92),'/') for i in seq)
wavefolder='shoal' if hasFlock else 'wakes'
if iswake:
 spec=json.loads((root/'records'/('shoal.json' if hasFlock else 'wake.json')).read_bytes())
 for i,sha in enumerate(spec['sha256'],1):
  p=root/'water'/wavefolder/('Q%04d.png'%i)
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=sha:problems.append(p.name)
 assert len(spec['sha256'])==256 and ('游凫 · 群波' if hasFlock else '双凫 · 尾波') in D.objects['回字水池 · 随风'].modifiers
active=[o for o in S.objects if o.type=='MESH' and o.name.startswith('行路 · 衣')]
wave=b.data.objects['回字水池 · 随风']
probes=[]
for f in (1,61,132,133,195,240,241,352,464,594,743,838,870,978,1009,1040,1081,1119,1194,1248,1249,1340,1440):
 S.frame_set(f)
 probes.append(dict(frame=f,shot=S.camera.name,lens=round(S.camera.data.lens,4),people=sum(not o.hide_render for o in active),water=round(wave.data.shape_keys.key_blocks[1].value,5)))
r=dict(blender=b.app.version_string,file=root.joinpath(b.data.filepath).name,range=[S.frame_start,S.frame_end],fps=S.render.fps,objects=len(S.objects),faces=sum(len(m.polygons) for m in D.meshes if m.users),materials=len(D.materials),embedded=sorted(x.name for x in D.texts),libraries=[x.name for x in D.libraries if x.users],fonts=[x.name for x in D.fonts if x.users],sequence=seq,missing=missing,loose=loose,absentWater=problems,images=images,probes=probes)
print('inventory',len(images),'sequence',seq,'missing',missing,'loose',loose,'water errors',len(problems),'fonts',r['fonts'],'libraries',r['libraries'])
print('anims',[(q['frame'],q['people'],q['water']) for q in probes])
if '--' in sys.argv and 'log' in sys.argv:(root/('records/assets150.json' if '150' in D.filepath else 'records/assets.json')).write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8')
assert len(seq)==1+iswake and not problems and not missing and not loose
assert all(not i['packed'] for i in seq)
assert {i['path'].replace(chr(92),'/') for i in seq}==({'//water/R0001.png','//water/'+wavefolder+'/Q0001.png'} if iswake else {'//water/R0001.png'})
assert len(set(q['water'] for q in probes))>=18
assert len(set(q['shot'] for q in probes))==12
assert all(q['people']>100 for q in probes if q['frame'] in (133,195,240,1249,1340,1440))
assert all(q['people']==0 for q in probes if q['frame'] in (1,61,132,241,352,1248))
assert not r['libraries']
print('SAVED_SCENE_OK')
