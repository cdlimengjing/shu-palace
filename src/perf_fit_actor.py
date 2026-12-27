from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'
for ob in list(S.objects):kill(ob)
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 names=[n for n in a.objects if n.startswith((actor,'换重 · '+actor,'交领','束袖','通袖 · ','面 · '+actor[5:],'面 · 问价','掌','衣裾','梳发','近景 ·','鬓','腕与里袖','卷底','所捧','书函 · ','市衣 · ','梨三枚','五指','束口','衣纹 · fore','梨 · ','雨光入棚','沿河 · 街光','卷边','叶 ·','云隙东光','镜 · '+key,'高髻','发际','指','叠袖','鬚','油纸','鼻梁','眉','髭','发髻','上唇','眉梢','须','发式','灯下','前额','胡须','缠绳','络腮','牙齿','手纹'))]
 note('COATS',[n for n in a.objects if any(q in n for q in ['领','襟','折','梨','袍','鬓','头发','发丝','侧发','额角','眉','裳','带','臂','商','问价','儒','摊主'])][:85])
 d.objects=names;d.worlds=list(a.worlds)
for o in d.objects:S.collection.objects.link(o)
S.world=d.worlds[0]
target=D.objects[actor]
relevant=set(target.children_recursive)
for ob in S.objects:
 if ob.type=='MESH' and ob not in relevant and not ob.name.startswith('面 · 问价'):ob.hide_render=True
note('ACTIVE',key,[ob.name for ob in target.children_recursive][:35])
S.camera=D.objects['镜 · '+key];cam=S.camera
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
out=root/'work/performance/bench'/key
out.mkdir(parents=True,exist_ok=True)
run('perf_surface')
run('perf_direct')
run('perf_cloth')
if 'tailored' in args:run('perf_shoulders')
if 'countenance' in args:run('perf_look')
if 'wrinkles' in args:run('perf_age')
if 'parcel' in args:run('perf_wrap')
S.render.engine='CYCLES';S.cycles.device='CPU';S.render.threads_mode='FIXED';S.render.threads=3;S.cycles.denoising_use_gpu=False
S.render.resolution_x=832;S.render.resolution_y=468;S.render.resolution_percentage=100
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.samples=6;S.cycles.use_denoising=True
if 'detail' in args:
 S.render.resolution_x=1728;S.render.resolution_y=972
 S.cycles.samples=10;S.render.use_persistent_data=True
 S.render.use_border=True;S.render.use_crop_to_border=True
 S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=(.275,.781,.045,.984) if key=='fruit' else (.204,.624,.214,.97)
for token in args[1].split(','):
 frame=int(token)
 S.frame_set(take[3]+frame-1)
 S.camera=cam
 note('CHECK',frame,[ob.name for ob in target.children_recursive if ob.name.startswith('通袖') and not ob.hide_render])
 S.render.filepath=str(out/(args[2]+'%04d.png'%frame))
 b.ops.render.render(write_still=True)
