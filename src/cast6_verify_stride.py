from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'cast6_check.py').read_text('utf8'),'cast6_check.py','exec'),globals())
crowd=[o for o in instances.values() if o.get('试走迁移')]
assert len(crowd)==s['近景试走数']==22
missing=[i.name for i in d.images if i.source=='FILE' and i.users and not i.packed_file and i.filepath and not Path(b.path.abspath(i.filepath,library=i.library)).is_file()]
if '独立原型' in d.filepath:
 types={}
 for name,kind,level,collection in rows:
  ob=instances[name];body=next(t for t in ob.instance_collection.objects if t.get('六代部件','').startswith('六代·'))
  if kind!='梨摊主':assert body['独立原型']==kind
  types.setdefault((kind,level),set()).add(body.data.name)
 assert len(types)==18 and all(len(q)==1 or (k==('文吏','近') and len(q)==3) for k,q in types.items())
 print('VARIANTS',len(types))
print('Missing images',len(missing),missing[:5])
assert not missing
for ob in crowd:
 rig=next(r for r in ob.instance_collection.objects if r.type=='ARMATURE')
 ad=rig.animation_data
 fc=[f for l in ad.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for f in bag.fcurves if 'Foot.' in f.data_path and 'rotation_quaternion' in f.data_path]
 assert len(fc)==8 and all(f.is_valid and len(f.keyframe_points)>24 for f in fc)
print('Verified',len(crowd),'individual walks, no missing textures.', flush=True)
