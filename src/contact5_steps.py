"""Mount V5 casts onto local shot sets, preserving the existing camera, light and physical props."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key,frames,w,spp=args[:4];w=int(w)
work=root/'work/cast5';out=root/'work/repair5'/args[4]/key;out.mkdir(parents=True,exist_ok=True)
# Small cast-only set for CPU mesh checks during GPU printing.
num=59
name0='59 · 殿内侍立'
with D.libraries.load(str(root/'work/performance/main8.blend'),link=False,relative=False) as (a,d):
 d.objects=[name for name in a.objects if name.startswith(('前殿 · 屏座书案','丹陛 · ','榻下 · ','前殿 · 门内','屏座 · 级','宝座 · 座基',name0))]
for o in d.objects:S.collection.objects.link(o)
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
from mathutils.bvhtree import BVHTree
def model(obj,T=None):
 mat=np.array(T if T is not None else obj.matrix_world)
 xyz=np.empty((len(obj.data.vertices),3),'f');obj.data.vertices.foreach_get('co',xyz.ravel())
 v=xyz@mat[:3,:3].T+mat[:3,3]
 return BVHTree.FromPolygons(v.tolist(),[q.vertices[:] for q in obj.data.polygons]),v
run('contact5_block');S.frame_set(886);G0=C.evaluated_depsgraph_get()
x=D.objects['前殿 · 屏座书案'];tree,v=model(x.evaluated_get(G0))
near=v[(v[:,1]>-.7)&(v[:,1]<2.5)&(v[:,2]<4.25)&(v[:,2]>3.365)&(v[:,0]>-3.)&(v[:,0]<-1.)]
note('STEPS',len(near),np.round(near[:14],4))
print('X',np.unique(np.round(near[:,0],3))[:40])
actor=next(o for o in S.objects if o.get('源位')==name0)
collisions=[]
for i in range(1,73):
 S.frame_set(origin+i-1)
 g=C.evaluated_depsgraph_get();space=actor.evaluated_get(g).matrix_world
 for obj in actor.instance_collection.objects:
  if obj.type!='MESH' or obj.hide_render or not obj.get('v5part','').startswith(('布鞋','绑腿','Tripo')):continue
  z=obj.evaluated_get(g)
  piece,pos=model(z,space@z.matrix_world)
  bottom=pos[pos[:,2]<3.65]
  if not len(bottom): continue
  hit=tree.overlap(piece)
  if i in (1,72):note('BASE',i,obj.name,len(hit),np.round(bottom.min(0),3),np.round(bottom.max(0),3))
  if len(hit):
   collisions.append((i,obj.name,len(hit)))
   at0=pos[list({a for j,n in hit for a in z.data.polygons[n].vertices})]
   note('HIT',at0.min(0),at0.max(0))
note('DONE',len(collisions));(out/'steps.json').write_text(json.dumps(collisions,ensure_ascii=False),encoding='utf8')
assert not collisions
