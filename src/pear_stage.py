"""Create a separate, editable merchant. All filtering happens in a fresh
in-memory copy of the shot, never in the input file. No runtime scripts."""
def stages():
 actor=D.objects['05 · 果摊主人']
 S.frame_set(101)
 actor_world=actor.matrix_world.copy()
 note('ACTOR',actor_world)
 def highlight():
  for o in C.view_layer.objects:
   if o.select_get():o.select_set(False)
  face.hide_set(False);face.select_set(True)
  C.view_layer.objects.active=face
  for s in D.screens:
   for a in s.areas:
    if a.type=='VIEW_3D':
     sp=a.spaces.active;sp.clip_start=.005;sp.clip_end=1600
     sp.overlay.show_overlays=False
     sp.show_region_ui=False;sp.show_gizmo=False
     sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
     sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
     sp.region_3d.view_distance=.785
     sp.region_3d.view_location=sceneunit.matrix_world@V((0.,-.05,-.076))
     sp.region_3d.view_rotation=S.camera.matrix_world.to_quaternion()
     sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8.
    elif a.type=='PROPERTIES':
     try:a.spaces.active.context='DATA'
     except:pass
  S.render.filepath='//输出/梨摊_'
  S.render.use_file_extension=True
  S.use_preview_range=False;S.render.fps=24;S.render.fps_base=1.
  for nt in D.texts:nt.use_module=False
 def keep(path):
  C.view_layer.update()
  highlight()
  note('STATS',len(D.objects),len(D.materials),len(D.images),'camera',S.camera.name,S.frame_current)
  deps=[(im.name,im.source,im.users,im.filepath) for im in D.images if im.source not in ('VIEWER','GENERATED') and im.users>0 and not im.packed_file]
  note('NONPACK',deps)
  assert len(deps)==0,deps
  assert len(D.libraries)==0
  b.ops.wm.save_as_mainfile(filepath=str(path),copy=True,compress=True,relative_remap=False)
  note('PROJECT',path,path.stat().st_size)
 # Optional shot master retains booth and shopper. Water animation is
 # outside the field of view of both lenses and is replaced by one packed
 # reference ripple for independent access when moving the camera.
 if 'setfile' in args:
  for im in D.images:
   if im.source=='SEQUENCE' and im.name=='R0001.png':
    im.source='FILE';im.reload()
   if not im.packed_file and im.source=='FILE' and im.users and im.filepath:
    im.pack()
  S.name='成都 · 梨摊问价'
  S['内容']='市肆人物试镜，24 帧每秒，镜头内 96 帧。镜头范围以外的水面使用静态帧。'
  keep(out/'铺前·托梨.blend')
 if 'solo' not in args:return
 # Assign all retained meshes to a new collection tree. In the clean
 # standalone asset, unused proxy geometry is removed, with its animated
 # parent transform retained so existing actions remain exact.
 S.timeline_markers.clear()
 live=[actor]+[o for o in actor.children_recursive if not o.hide_render or o==head]
 note('BEFORE',len(live),len(D.objects),len(D.collections))
 head.data=D.meshes.new('抬首 · 变换节点')
 head.name='转颈 · 局部枢轴'
 head.hide_render=True
 head.hide_set(True)
 trash=set(D.objects)-set(live)
 D.batch_remove(ids=list(trash))
 character=group('01   梨摊主人')
 anatomy=group('头脸与发髻',character);body=group('衣履与动作',character)
 hands=group('手与梨包',character)
 for ob in live:
  which=anatomy if ob in {head,sceneunit,*sceneunit.children_recursive} else hands if ob.name.startswith(('五指','梨三枚','包纸','梨叶')) else body
  for curr in list(ob.users_collection):curr.objects.unlink(ob)
  which.objects.link(ob)
 for col0 in list(D.collections):
  if col0 not in (character,anatomy,body,hands):D.collections.remove(col0)
 # Put the current performance in a local frame, facing -Y. Feet are
 # placed on a common floor by measuring the worn sole of each shoe.
 base=obj('梨摊主人 · 总控',col=character)
 base.matrix_world=actor_world.inverted()
 actor.parent=base
 C.view_layer.update()
 feet=min(min((o.matrix_world@v.co).z for v in o.data.vertices) for o in live if o.name.startswith('履.'))
 base.location.z-=feet-.001
 C.view_layer.update()
 center=sceneunit.matrix_world.translation
 note('LOCAL',actor.matrix_world,'eye',center,'foot',feet,'hair',sceneunit.matrix_world@V((0.,.056,.14)))
 note('POSE',[(i.name,i.animation_data.action.name if i.animation_data and i.animation_data.action else '-') for i in live])
 S.world=D.worlds.new('天光 · 暮青');S.world.color=(.069,.074,.082)
 for im in D.images:
  if im.use_fake_user:im.use_fake_user=False
 for m in D.materials:
  if m.use_fake_user:m.use_fake_user=False
 for tx in list(D.texts):D.texts.remove(tx)
 D.orphans_purge(do_recursive=True)
 group('02   试镜棚')
 cy=Shader('棚 · 旧青灰','4a504e',.824)
 cy.set('Specular IOR Level',.17)
 M=Mesh();sweep=[(-5.,0.),(.42,0.)]
 sweep.extend([(.42+1.43*sin(a),1.43*(1.-cos(a))) for a in np.linspace(.0,pi/2,36)[1:]])
 sweep.append((1.85,4.4))
 M.grid([[(-6.,y,z),(6.,y,z)] for y,z in sweep],cy.m,True,False)
 M.finish('地台 · 连续曲面')
 side=light('南窗 · 散射',(-1.12,-1.64,2.52),(0.,-.25,1.42),114.1,1.18,(1.,.839,.687))
 side.data.shape='RECTANGLE';side.data.size_y=1.45
 fill=light('东墙 · 反光',(1.43,-1.28,1.71),(0.,-.14,1.33),46.3,1.67,(.792,.878,1.))
 back=light('后檐 · 暖边',(.654,.82,2.43),(0.,-.07,1.48),62.78,.96,(1.,.852,.692))
 back.data.shape='RECTANGLE';back.data.size_y=.496
 card=light('眉眼 · 小窗',(-.34,-1.68,1.581),(0.,-.045,1.461),5.41,.551,(.827,.93,1.))
 card.data.shape='RECTANGLE';card.data.size_y=.137
 light('衬景 · 棚顶',(-.8,.82,1.62),(-.49,1.85,1.22),35.57,1.06,(.73,.802,.843))
 group('03   试镜机位')
 def lens(n,location,target,f,stop,focus):
  c=obj(n,D.cameras.new(n))
  locate(c,V(location),V(target))
  c.data.lens=f;c.data.clip_start=.015;c.data.clip_end=12.
  c.data.display_size=.16
  c.data.dof.use_dof=True;c.data.dof.aperture_blades=9;c.data.dof.aperture_fstop=stop
  c.data.dof.focus_distance=(V(focus)-V(location)).dot((V(target)-V(location)).normalized())
  return c
 m=sceneunit.matrix_world
 gl=m@V((.018,-.087,0.))
 close=lens('壹 · 肖像',m@V((.402,-1.121,.019)),m@V((.009,-.023,-.082)),69.2,8.35,gl)
 medium=lens('贰 · 递梨',(.647,-2.14,1.461),(.017,-.176,1.311),60.27,8.91,gl)
 whole=lens('叁 · 全身',(.848,-4.55,1.24),(0.,-.142,.855),73.1,11.27,(0.,-.13,1.321))
 S.camera=medium;S.render.resolution_x=1440;S.render.resolution_y=1800;S.render.resolution_percentage=100
 S.name='人物试镜 · 卖梨人'
 S['说明']='按空格查看第 18 至 113 帧的动作。101 帧看微笑，90 帧看眨眼。摄影机可在肖像、递梨及全身之间选择。'
 S['来源']='原创正侧参考与原创动作。MPFB / MakeHuman CC0 基础网格。人物及服饰属历史场景艺术推演。'
 guide=D.texts.new('阅读 · 梨摊主人.txt')
 guide.write('明代成都蜀王府  /  街市人物 01\n\n'+S['说明']+'\n\n双眼、眼睑、眉睫、面颊和唇髭随动作变化。领内形态键用来衔接头部与衣衫。\n按 F12 可查看 Cycles 材质与发丝。实体视图主要用于检查造型。\n\n'+S['来源']+'\n')
 for label,t0 in [('看客',18),('垂首',42),('托稳',56),('对视',72),('颔首',90),('笑意',101)]:
  S.timeline_markers.new(label,frame=t0)
 S.frame_set(101)
 S.render.use_motion_blur=False
 S.cycles.samples=68
 base['提示']='移动或旋转这个空物体可整体摆放角色。'
 for im in D.images:
  if im.packed_file:im.filepath='//内置/'+Path(im.filepath).name
 keep(out/'梨摊主人.blend')
stages()

