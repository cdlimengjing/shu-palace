"""Waterline rehearsal set. Link only authored garden geometry from the master.
No regenerating agents, waves, materials or tracks in the base scene."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
path=root/'JinCheng-Rcounter.blend'
with D.libraries.load(str(path),link=False,relative=False) as (a,d):
 names=a.objects
 note('SETS',[n for n in a.collections if n.startswith(('51','26','19d','13','25','09'))])
 note('SKY',[n for n in names if n.startswith(('天光','斜阳','日照','太阳','天日','天色','园光','返光','雾光','天空','东苑 · 日','斜光'))][:27])
 note('SHOW',[n for n in names if n.startswith(('池心榭','回池 · ','苑 · 沉砂','10｜','外廊栏','石桥 · ','苑 · 芙蓉','苑 · 含苞')) and not '.' in n][:70])
 if 'run' in args:
  d.worlds=a.worlds
  d.collections=[n for n in a.collections if n.startswith(('51｜','51b｜'))]
  d.objects=[n for n in names if n in ('回字水池 · 随风','10｜回池芙蓉','回池 · 分券与水底','回池 · 水道与桥','池心榭 · 木柱','池心榭 · 手凿铺地') or n.startswith(('水畔 · 漂叶','苑 · 细萍','苑 · 漂枝','苑 · 含苞','苑 · 风翻','苑 · 余荷','浅水 ·','荷面 ·','水上残叶','落水枝','回池 · 浮萍','苑 · 沉砂','池心榭 · ','回池 · 勾栏','天光 · 主','日照 · ','薄日 · '))]
if 'run' in args:
 S.world=d.worlds[0]
 for g in d.collections:
  S.collection.children.link(g);g.hide_render=False;note('ATTACH',g.name,len(g.all_objects))
 for ob in d.objects:
  if ob.name not in S.objects:S.collection.objects.link(ob)
  ob.hide_render=False
 for o in S.objects:
  if o.type=='LIGHT':note('LAMP',o.name,o.data.energy)
 S.camera=D.objects['10｜回池芙蓉']
 C.view_layer.update()
 surface=D.objects['回字水池 · 随风']
 mat=D.materials['双水 · 浅影']
 surface.data.materials[0]=mat
 for image in D.images:
  if image.source=='SEQUENCE':
   note('SEQUENCE',image.name,image.filepath)
   assert Path(b.path.abspath(image.filepath)).is_file()
 for k in ('苑 · 沉砂卵石与藻','苑 · 风翻荷叶','苑 · 风翻荷叶.012','苑 · 余荷','苑 · 含苞','麻羽 · 觅食','回池 · 水道与桥'):
  v=D.objects.get(k)
  if not v:continue
  note('LOCATE',v.name,v.location[:],[m.name for m in v.data.materials] if v.type=='MESH' else None)
 for n in mat.node_tree.nodes:
  animated=[(sl.name,sl.path_from_id('default_value')) for sl in list(n.inputs)+list(n.outputs) if sl.type=='VALUE']
  if n.type in ('COMBXYZ','VALUE'):note('SHEET',n.type,n.name,animated)
 ad=mat.node_tree.animation_data
 if ad and ad.action:
  for c in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
   note('CHANNEL',c.data_path,len(c.keyframe_points),c.range()[:],round(c.evaluate(1012.),3))
 note('BIRDS',[(o.name,len(o.children_recursive)) for o in S.objects if o.name.startswith(('青首','麻羽','游凫'))],len([o for o in S.objects if o.name.startswith('池鱼 · ')]))
 assert len([o for o in S.objects if o.name.startswith('池鱼 · ')])==26
 S.frame_set(1009)
 C.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/'work/performance/rehearsal_pool.blend'),compress=False,check_existing=False)
 note('READY WATER',S.camera.name,S.camera.data.lens,len(S.objects))
note('DONE')
