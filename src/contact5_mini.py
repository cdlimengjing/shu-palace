"""Mount V5 casts onto local shot sets, preserving the existing camera, light and physical props."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key,frames,w,spp=args[:4];w=int(w)
work=root/'work/cast5';out=root/'work/repair5'/args[4]/key;out.mkdir(parents=True,exist_ok=True)
# Small cast-only set for CPU mesh checks during GPU printing.
num={'main8':60,'terrace':63,'servants':62,'courtyard':100,'side':36,'column':58,'library':58,'craft':11,'fruit':5}[key]
name0=next(row[0] for row in json.loads((work/'roles.json').read_bytes()) if row[0].startswith(('西次间 · ' if key=='library' else '')+('%02d · '%num)))
with D.libraries.load(str(work/'source.blend'),link=False) as (a,d):
 d.objects=[name for name in a.objects if name==name0 or (key=='servants' and name=='61 · 过桥归榭') or name.startswith(('茶盘','水榭 · 置茶小案','榭下 · 沏茶','竹帚','油伞','陶肆 · 正在','梨三枚','五指','所捧','卷底','西次间 · 卷底','西次间 · 所捧','掌','通袖','腕与里袖'))]
base0=D.objects[name0]
objs=set([base0,*base0.children_recursive])
if key=='servants':
 lead=D.objects['61 · 过桥归榭'];objs.update([lead,*lead.children_recursive])
for ob0 in objs:S.collection.objects.link(ob0)
rows=json.loads((work/'roles.json').read_bytes());hidden=set(json.loads((work/'removed.json').read_bytes()))
old={o.name:o for o in S.objects}
show=[]
for o in old.values():
 if o.name in hidden:
  o.hide_viewport=True;o.hide_render=True
  if o.animation_data and o.animation_data.action and any(fc.data_path=='hide_render' for la in o.animation_data.action.layers for st in la.strips for bag in st.channelbags for fc in bag.fcurves):o.animation_data_clear()
for name,inst,collection_name,a,z,speed,rate,lod in rows:
 if name not in old:continue
 if key=='craft' and not name.startswith('11 · '):continue
 if key=='main7' and name!='58 · 捧卷过廊':continue
 if key in ['park','pool'] and name[:2] not in ('63','64','65'):continue
 if key in ['market','fruit','bridge'] and (lod=='远' and not name.startswith('东街') or lod!='远' and not (name[0].isdigit() and 1<=int(name.split(' · ')[0])<=22 or name.startswith('115'))):continue
 if key=='side' and name[:2] not in [str(j) for j in range(23,43)] and not name.startswith(('115','116','117','118','119','120','121','122','123','124','东街')):continue
 if key=='terrace' and name[:2] not in ('61','62','63','64','65'):continue
 if key=='column' and name!='58 · 捧卷过廊':continue
 if key=='library' and name!='西次间 · 58 · 捧卷过廊':continue
 if key=='main8' and name[:2] not in ('59','60'):continue
 if key=='servants' and name[:2] not in ('61','62'):continue
 if key=='courtyard' and name not in json.loads((work/'projection.json').read_bytes())[key]['candidates']:continue
 show.append(inst)
note('MOUNT',key,len(show),show[:10])
assert show or key in ('pool','park','main7')
with D.libraries.load(str(root/'锦城雨歇·第五版群像·分色.blend'),link=False,relative=False) as (a,d):
 d.objects=show
for ob in d.objects:
 assert ob and ob.instance_collection
 S.collection.objects.link(ob)
 if ob.parent:
  srcob=old[ob['源位']]
  if ob.get('变速幅度') and ob.parent.animation_data:
   ad=srcob.animation_data_create();ad.action=ob.parent.animation_data.action;ad.action_slot_handle=ob.parent.animation_data.action_slot_handle
  ob.parent=srcob
cam=S.camera
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
origin=take[3]
S.timeline_markers.clear()
if 'grounded' in args:run('contact5_block')
run('contact5_body');run('contact5_probe');run('contact5_join');run('contact5_poses')
for i in (range(1,take[2]+1) if frames=='all' else [int(k) for k in frames.split(',')]):
 file=out/('%04d.png'%i)
 if file.is_file() and file.stat().st_size>20000 and file.read_bytes()[-8:]==b'IEND\xaeB\x60\x82':continue
 S.frame_set(origin+i-1);S.camera=cam;fit_wrists(i);measure_contact(i)
 if 'body' in args:body_contact(i)
note('DONE')
