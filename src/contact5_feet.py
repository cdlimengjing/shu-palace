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
run('contact5_body');run('contact5_probe');run('contact5_join');run('contact5_poses')
from mathutils.bvhtree import BVHTree

names={'library':['书椅 · 直棂与搭脑','书案 · 夹头榫','承运殿 · 十一间 · 木柱'],'column':['承运殿 · 十一间 · 木柱'],'main8':['承运殿 · 十一间 · 木柱','前殿 · 屏座书案'],'servants':['回池 · 水道与桥'],'side':['宮垣 · 内外城及三桥','三桥细部'],'terrace':['池心榭 · 木柱','水榭 · 置茶小案']}[key]
with D.libraries.load(str(root/'work/performance'/(key+'.blend')),link=False) as (a,d):
 d.objects=[name for name in a.objects if any(name.startswith(p) for p in names) and name not in D.objects]
for obj0 in d.objects:S.collection.objects.link(obj0)
S.frame_set(origin)
def geom(obj,M):
 m=obj.data
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 T=np.array(M)
 pos=v@T[:3,:3].T+T[:3,3]
 tri=np.empty((len(m.loop_triangles),3),np.int32)
 m.loop_triangles.foreach_get('vertices',tri.ravel())
 return BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True),pos,tri
env=[]
g=C.evaluated_depsgraph_get()
for obj0 in list(d.objects)+([D.objects['水榭 · 置茶小案']] if key=='terrace' else []):
 if obj0.type!='MESH':continue
 obj=obj0.evaluated_get(g)
 tr,ps,tri=geom(obj,obj.matrix_world)
 env.append((obj0.name,tr,ps.min(0),ps.max(0)))
 note('ENV',obj0.name,len(ps),ps.min(0),ps.max(0))
assert env
deck=env[0][1]
units=[o for o in S.objects if o.get('源位','').startswith(('61 · ','62 · '))]
assert len(units)==2
moves=[];results=[]
for i in range(1,121):
 f=origin+i-1;S.frame_set(f);fit_wrists(i);measure_contact(i)
 g=C.evaluated_depsgraph_get()
 for actor in units:
  parts={obj.get('v5part'):obj for obj in actor.instance_collection.objects}
  arm=parts['卖梨人 · 全身骨架'];rig=arm.evaluated_get(g)
  space=actor.evaluated_get(g).matrix_world
  coat=parts['TripoSR · 交领衫裤与布鞋'].evaluated_get(g)
  feet=[]
  for side in ['.L','.R']:
   shoe=parts['布鞋 · 层底'+side].evaluated_get(g)
   T=np.array(space@shoe.matrix_world)
   a=np.array([v.co[:] for v in shoe.data.vertices[-162:-108]])
   pos=a@T[:3,:3].T+T[:3,3]
   pos=np.vstack((pos,pos.mean(axis=0)))
   heights=[]
   for pt in pos:
    hit=deck.ray_cast(V(pt)+V((0,0,.24)),V((0,0,-1)),.60)[0]
    if hit is not None:heights.append(float(pt[2]-hit[2]))
   if len(heights)<35:note('MISSING',i,actor.name,side,len(heights))
   delta=min(heights) if heights else .05
   feet.append(delta)
   # Keep the swing path when clear and the supporting sole on the actual curved deck.
   step=max(0.,.0021-delta)
   if 'trace' in args:step=0.
   bone=rig.pose.bones['Foot'+side]
   rest=bone.bone
   ref=space@rig.matrix_world@bone.parent.matrix@rest.parent.matrix_local.inverted()@rest.matrix_local
   deltaL=ref.to_3x3().inverted()@V((0.,0.,step))
   moves.append([actor['源位'],f,'Foot'+side,list(bone.location+deltaL)])
  results.append([i,actor['源位'],*feet])
  if i%20==1:note('FOOT MM',i,actor.name,np.round(np.array(feet)*1000,3))
(out/'moves.json').write_text(json.dumps(moves,ensure_ascii=False),encoding='utf8')
(out/'feet.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf8')
note('DONE',len(moves),np.array([r[2:] for r in results]).min(),np.array([r[2:] for r in results]).max())
