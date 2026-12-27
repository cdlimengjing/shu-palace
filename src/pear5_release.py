from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
work=root/'work/cast5'
assert S['群演数']==1059
run('pear5_variants')
run('pear5_routecheck')
check=routecheck(True)
(work/'alignment.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
seen=set();count=0
for ob in list(D.objects):
 if not ob.get('源位') or not ob.instance_collection or ob.instance_collection in seen:continue
 seen.add(ob.instance_collection)
 for part in list(ob.instance_collection.objects):
  if part.type=='CURVES':
   ob.instance_collection.objects.unlink(part);count+=1
  if part.type=='MESH':
   for mod in part.modifiers:
    if mod.type=='SUBSURF':mod.render_levels=0
note('VARIANTS',len(seen),count)
S.render.use_simplify=True;S.render.simplify_subdivision_render=1
S.cycles.texture_limit_render='1024'
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
S['人物说明']='第五版共用人体和表情基础，服色按角色分配。群像保留发髻与底发，独立发丝详见梨摊单人版。'
S.render.filepath='//work/cast5/出片/'
S.name='锦城雨歇 · 第五版群像 · 分色'
C.preferences.filepaths.save_version=0
note('SAVE RELEASE')
b.ops.wm.save_as_mainfile(filepath=str(root/'锦城雨歇·第五版群像·分色.blend'),compress=True,copy=True,relative_remap=True)
note('FINISHED')

