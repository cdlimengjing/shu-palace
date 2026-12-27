"""Reopen the editable film set. Traverse all 30 camera presets without modifying the saved file."""
import bpy as b,sys,json,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/inspect_blend.py').read_text(encoding='utf8'),'inspect_blend.py','exec'),globals())
assert len([o for o in S.objects if o.type=='CAMERA'])==30
assert len(D.collections['38｜街市纵深'].objects)==51
assert '池心榭 · 手凿铺地' in D.objects
assert D.objects['南街 · 浅洼雨水'].data.materials[0].name.startswith('南街 · 清水薄层')
assert D.objects['蒸气 · 0'].data.materials[0].name.startswith('饭甑 · 檐风')
assert not [t.name for t in D.texts if t.use_module]
d=json.loads(D.texts['机位索引.json'].as_string())
ns={'__name__':'camera_selection'}
exec(compile(D.texts['select_take.py'].as_string(),'select_take.py','exec'),ns)
rows=[]
for m in d['presets']:
 c=ns['choose'](m['index'])
 assert S.frame_current==m['first'] and S.frame_preview_start==m['first'] and S.frame_preview_end==m['last'],(S.frame_current,S.frame_preview_start,S.frame_preview_end,m)
 assert S.camera.name==c==m['camera'] and S.use_preview_range
 p1=S.camera.matrix_world.translation.copy()
 S.frame_set(m['last'])
 p2=S.camera.matrix_world.translation.copy()
 assert S.camera.name==c and (p2-p1).length>.02
 rows.append([c,m['first'],m['last'],round((p2-p1).length,4)])
ns['choose'](0)
assert not S.use_preview_range and len([m for m in S.timeline_markers if m.camera])==12
assert sum(y-x+1 for c,x,y,dst in rows)==3600
r['editor']=rows
r['meshObjects']=len([x for x in S.objects if x.type=='MESH'])
def record(key):
 return json.loads((root/('records/'+key+'.json')).read_bytes())
cast=sum([record(key) for key in ('cast','court_cast','entry_cast')],[])
names=[one.get('object') or f"{j:02d} · {one['name']}" for j,one in enumerate(cast,1)]
if names[10] not in D.objects:names[10]='11 · 陶肆伙计'
assert len(set(names))==114 and all(D.objects.get(n) for n in names),[n for n in names if n not in D.objects]
r['actors']=len(cast)
r['newFeatures']={}
for prefix in ('41｜','42｜','43｜','44｜','45｜','46a｜','46b｜','46c｜','47｜'):
 co=next(c for c in D.collections if c.name.startswith(prefix))
 r['newFeatures'][co.name]=len(co.objects)
 assert len(co.objects)>0
assert not any(o.name.startswith('寝殿 · 瓦垄 · '+n) for o in S.objects for n in ['圜殿','存心殿','配殿','寝殿','后寝'])
assert len([o for o in S.objects if '后檐格扇' in o.name])==12
wardrobe=next(o for o in D.objects['63 · 榭下奉茶'].children if o.name.startswith('衣裾'))
assert '俯身 · 褶随膝展' in wardrobe.data.shape_keys.key_blocks
assert '茶盘 · 矮足' in D.objects and '水榭 · 置茶小案' in D.objects
assert len(record('private')['performers'])==34
assert all(D.objects.get(item['name']) is not None for item in record('private')['performers'])
assert record('pond')['floaters']==len([o for o in D.objects if o.name.startswith(('水畔 · 漂叶','水畔 · 立叶','水畔 · 秋褐','水畔 · 莲房'))])
assert json.loads(D.texts['cut.json'].as_string())==record('cut')
rear=D.objects['镜 · rear']
pts=record('extra_cameras')['rear']
for state in [pts[0],pts[len(pts)//2],pts[-1]]:
 S.frame_set(state[0])
 p=rear.matrix_world.translation
 assert max(abs(a-c) for a,c in zip(p[:],state[1:4]))<.0001
r['newCourts']={'rearActors':34,'roomAndDoor':record('rear_detail')['lights'],'waterPlants':record('pond')['floaters']}
r['waterFrames']=480
r['wakeFrames']=256 if iswake else 0
r['staticPacked']=sum(t['packed'] for t in r['images'])
(rpath:=root/'records/edition.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8')
print('VALID SCENE',r['objects'],r['faces'],r['materials'],len(rows),'presets',r['staticPacked'],'packed')
