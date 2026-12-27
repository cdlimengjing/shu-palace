"""Audit the persisted scene. Report real collections and evaluate camera sight-lines before the render sweep."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:];work=root/'work/cast5'
from collections import Counter
import re
index=json.loads(D.texts['五代·roles.json'].as_string());removed=json.loads(D.texts['五代·removed.json'].as_string())
assert len(index)==1059 and len(set(row[1] for row in index))==1059
def firstframe(o):
 return o.animation_data.action if o.animation_data else None
links={};bad=[]
for n,inst,coll,lo,hi,speed,rate,lod in index:
 o=D.objects[inst];c=o.instance_collection
 if not c or c.name!=coll or o.instance_type!='COLLECTION':bad.append([n,'asset']);continue
 arms=[x for x in c.objects if x.type=='ARMATURE']
 if len(arms)!=1 or not firstframe(arms[0]) or len(arms[0].pose.bones)!=20:bad.append([n,'rig']);continue
 arm=arms[0]
 if not any(x.get('v5part') in ('V5·同源远景','TripoSR · 交领衫裤与布鞋') for x in c.objects):bad.append([n,'garment'])
 for x in c.objects:
  if any(m.type=='ARMATURE' and m.object!=arm for m in x.modifiers):bad.append([n,x.name,'modifier'])
 if lod!='远' and o.parent!=D.objects[n]:bad.append([n,'path'])
 links[n]=(o,arm,lod)
hidden=[n for n in removed if not D.objects[n].hide_render or not D.objects[n].hide_viewport]
print('REOPEN',len(links),len(hidden),bad[:8],flush=True)
assert not bad and not hidden
cuts=json.loads((root/'records/cut.json').read_bytes());normal={int(o.name[:2]):o for o in S.objects if o.type=='CAMERA' and o.name[:2].isdigit() and '｜' in o.name}
views={};S.timeline_markers.clear()
assert len(normal)==12
for row in cuts:
 cam=D.objects.get('镜 · '+row['key']) or normal[row['source']]
 views[row['key']]=cam
assert len(set(views.values()))==30
def countframes():
 res={}
 matcheck={}
 for row in cuts:
  key=row['key'];cam=views[key];frame=row['clock']+(row['end']-row['start'])//2
  S.frame_set(frame);S.camera=cam
  mat=cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()
  found=[]
  for n,(ob,arm,lod) in links.items():
   if ob.hide_render:continue
   p=ob.matrix_world@V((0,0,.91));px=mat@p.to_4d()
   if px.w<.04:continue
   if abs(px.x)<px.w+2 and abs(px.y)<px.w+6:
    found.append(n)
    if n not in matcheck:
     matcheck[n]=[round(arm.pose.bones[k].head.z,4)for k in ('Hips','Head','Foot.L','Foot.R')]
  res[key]=dict(frame=frame,camera=cam.name,count=len(found),candidates=found)
  note('VIEW',key,len(found),found[:4])
 return res,matcheck
report={'number':len(index),'lod':dict(Counter(r[-1] for r in index)),'retired':len(removed),'walking':sum(r[5]>.05 for r in index),'stationary':sum(r[5]<=.05 for r in index),'max_ms':max(r[5]for r in index),'retimed':sum(r[-1]!='远' and bool(r[6]) for r in index),'groups':len(set(r[2]for r in index if r[-1]=='远')),'broken':bad,'unhidden':hidden,'cameras':len(views)}
(work/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if 'final' in args:
 run('pear5_routecheck')
 checks=routecheck()
 used={ob.instance_collection for ob,arm,lod in links.values()}
 outfits={slot.material.name for c in used for x in c.objects if x.type=='MESH' for slot in x.material_slots if slot.material and '商衣 · 麻布旧染' in slot.material.name}
 sleeves=[x for c in used for x in c.objects if x.name.startswith('袖中 · 腕骨')]
 report.update(routes=checks,filename=Path(D.filepath).name,clothes=sorted(outfits),cuffs=len(sleeves),collection_count=len(used))
 (work/'release.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 assert len(sleeves)==114 and not any(checks[k] for k in ('backward','step_mismatch','life_mismatch'))
note('GROUPS',report)
if 'survey' in args:
 res,check=countframes()
 (work/'projection.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
 (work/'bones.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
note('FINISHED')
