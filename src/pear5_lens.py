group('04   光与机位')
S.frame_set(100)
light('阴天 · 窗',(-2.,-3.,3.92),(0,0,1.3),442.,2.83,(1.,.876,.753))
light('漫射 · 侧',(2.93,-2.14,2.44),(0,0,1.16),224.,2.98,(.763,.866,1.))
light('后檐 · 反边',(1.4,1.47,3.2),(0.,0.,1.41),207.,1.687,(1.,.891,.76))
paper=material('棚 · 铅灰','636363',.783)
M=Mesh()
sweep=[(-6.,0.),(.85,0.)]
sweep.extend([(.85+1.84*sin(a),1.84*(1.-cos(a))) for a in np.linspace(0.,pi/2,36)[1:]])
sweep.append((2.69,5.4))
M.grid([[(-7.,y,z),(7.,y,z)] for y,z in sweep],paper,True,False)
M.finish('地台')
if 'lane' in args:
 for n in ['地台','阴天 · 窗','漫射 · 侧','后檐 · 反边']:kill(D.objects[n])
 light('街口 · 天光',(40.9,-244.11,3.396),(39.94,-246.26,1.278),115.,2.7,(1.,.876,.761))
 light('檐隙 · 微光',(38.65,-248.2,2.52),(39.,-246.219,1.34),53.,1.61,(1.,.84,.646))
 # A cool patch of open sky reflected on the hair and a small shop-side bounce.
 for nm,loc,tgt,en,size,tint in [('天井 · 背侧',(-.88,.5,2.52),(.33,-.4,1.35),74.,1.12,(.78,.895,1.)),('铺前 · 柔光',(1.98,-2.61,2.15),(.47,-.28,1.52),23.,1.23,(1.,.876,.72))]:
  light(nm,place@V(loc),place@V(tgt),en,size,tint)
cam=obj('全身 · 跟随',D.cameras.new('行步'))
S.camera=cam
cam.data.lens=55.;cam.data.clip_start=.025
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=3.46;cam.data.dof.aperture_blades=9
cam.parent=None
for f in range(-1,147):
 pos0,head0,turn,q=trail[f]
 u=f/144.
 kernel=[(trail[min(146,max(-1,f+i))][0],exp(-(i/11.)**2))for i in range(-24,25)]
 guide=sum((v*wt for v,wt in kernel),V((0.,0.,0.)))/sum(wt for v,wt in kernel)
 center=V((guide.x,guide.y,.89))
 center.x+=.326*(1-sm(u,.37,.721))-.053
 loc=center+V((.847+.73*sm(u,.11,.816),-5.548, .398))
 center.z=.89+(.039 if 'lane' in args else 0.)
 loc.z=1.171+.126*sm(f,24.,132.)
 cam.data.dof.focus_distance=(loc-head0).dot((loc-center).normalized())-.027
 cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
 loc=place@loc;center=place@center
 put(cam,f,tuple(loc),(center-loc).to_track_quat('-Z','Y'))
if 'lane' in args:
 # Two motivated cuts. Keep the wide tracking camera in the file as an alternative.
 wide=cam
 portrait=obj('檐下 · 看客',D.cameras.new('近景 · 眼神'))
 offer=obj('檐下 · 伸手',D.cameras.new('中景 · 引梨'))
 for lensCam,mm,fs in [(portrait,78.,4.7),(offer,61.,4.3)]:
  lensCam.data.lens=mm;lensCam.data.clip_start=.025
  lensCam.data.dof.use_dof=True;lensCam.data.dof.aperture_fstop=fs;lensCam.data.dof.aperture_blades=9
 for f in range(63,147):
  S.frame_set(f);C.view_layer.update()
  pts=[(trail[min(146,max(-1,f+i))][1],exp(-(i/5.5)**2)) for i in range(-12,13)]
  mid=sum((v*w for v,w in pts),V((0.,0.,0.)))/sum(w for v,w in pts)
  t0=(f-73)/34.;t1=(f-107)/37.
  eye=sceneunit.matrix_world@V((0.,-.092,0.))
  for l,center,loc in [(portrait,mid+V((.042-.09*sm(t0,.31,.99),-.06,-.03)),mid+V((.442-.31*t0,-1.58-.095*t0,.029+.045*t0))),(offer,mid+V((-.144-.038*t1,-.078,-.235)),mid+V((.34-.223*t1,-2.681-.116*t1,-.084+.044*t1)))]:
   a=place@loc;aim=(place@center-a).normalized()
   put(l,f,tuple(a),aim.to_track_quat('-Z','Y'))
   l.data.dof.focus_distance=(eye-a).dot(aim);l.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
 for label,frame,camera0 in [('沿街跟拍',1,wide),('抬眼',73,portrait),('迎客',108,offer)]:
  S.timeline_markers.new(label,frame=frame).camera=camera0
 cam=offer

S.frame_set(126)
if 'save' in args:
 S['说明']='1 至 144 帧，空格播放，F12 查看片场光照。全身骨架可整体移动。'
 S['来源']='本地 TripoSR 单图重建衣裤与身体，Blender 重新绑定。脸与手由 MPFB / MakeHuman CC0 网格制作。步态采用 Fukuchi 等 WBDS 31C + 31S 相位，CC BY 4.0，改编。'
 for n,f in [('沿街',1),('看路',39),('转向',56),('望客',81),('收步',90),('示意',104),('落定',115),('致意',126)]:S.timeline_markers.new(n,frame=f)
 D.orphans_purge(do_recursive=True)
 for im in D.images:
  if im.source=='SEQUENCE' and im.name=='R0001.png':
   im.source='FILE';im.reload()
  if not im.packed_file and im.source=='FILE' and im.users and im.filepath:im.pack()
  if im.packed_file:im.filepath='//内置/'+Path(im.filepath).name
 note('LINKS',[(im.name,im.source) for im in D.images if im.source not in ('VIEWER','GENERATED') and im.users and not im.packed_file],len(D.libraries))
 S.render.filepath='//输出/行步_'
 for o in C.view_layer.objects:
  if o.select_get():o.select_set(False)
 C.view_layer.objects.active=arm;arm.select_set(True);arm.show_in_front=False
 S.camera=cam
 for s in D.screens:
  for a in s.areas:
   if a.type=='VIEW_3D':
    sp=a.spaces.active;sp.overlay.show_overlays=False;sp.show_gizmo=False
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=7
    sp.region_3d.view_distance=3.;sp.region_3d.view_location=place@trail[126][0]
    sp.region_3d.view_rotation=cam.matrix_world.to_quaternion()
    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
 S.render.resolution_x=1920;S.render.resolution_y=1080;S.cycles.samples=int(spp)
 b.ops.wm.save_as_mainfile(filepath=str(out/'行步.blend'),compress=True,copy=True,relative_remap=False)
 S.render.resolution_x=w;S.render.resolution_y=w*9//16;S.cycles.samples=int(spp)
if task!='none':
 for f in (range(1,145) if task=='all' else [int(v) for v in task.split(',')]):
  S.frame_set(f)
  if 'lane' in args:S.camera=wide if f<73 else portrait if f<108 else offer
  S.render.filepath=str(out/f'{f:04d}.png')
  b.ops.render.render(write_still=True)
note('FINISHED')
