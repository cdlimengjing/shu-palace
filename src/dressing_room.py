"""Reusable look-development stage. Append the camera, existing physical props,
sources of illumination and materials from the master. No world backplate. Use
to check moving contacts and lighting before the full set exposure. CPU only."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=['skip']
options=sys.argv[sys.argv.index('--')+1:]
key,subdir,unit,ids,w,ss=options[:6];w=int(w);ss=int(ss)
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
pool=key=='pool'
bay=key in ('library','main9')
tea=key in ('terrace','servants','park')
indoor=key in ('main8','throne','painting')
target='镜 · '+key
normal={'main3':'03｜金水三桥','main7':'07｜雨落檐前','market':'01｜汲市晨炊','main4':'04｜棂星门','main9':'09｜展卷','main8':'08｜殿内浮香','pool':'10｜回池芙蓉','servants':'11｜行过石桥'}
camname=normal.get(key,target)
tags=['云隙东光','窗纸柔光','廊下漫射','格扇返照']
colls=[]
if bay or indoor:
 tags+=['承运殿 · 十一间','承运殿 · 瓦垄','承运殿 · 飞檐','前殿 · 屏座书案','厅侧 · 悬轴','绢本 · 侧屏书画','绢面散光','屏座 · ','雕屏','门窗','落地','偏窗映纸','案上 · 明代','青花折枝','笔山','茶汤 · ','案侧 · ','宝座 · ','窗牖返光','烛台回光','厅内柔光','绢面','08｜殿内浮香','镜 · painting','镜 · throne']
 if bay:colls+=['33｜'];tags+=['09｜展卷','镜 · library']
 colls+=['19c｜','23｜','25｜','55','56','57']
lane=key in ('bridge','stove','fruit','craft','market','lion','side','street','main4','tradeProof','animalProof')
if lane:
 tags+=['窑口 · 器座','炊具 · 扎篾与炉痕','市肆 · 笼中蒸饼','沿河木铺 · ','檐下布幌','市招木匾','市集 · 筐','陶肆 ·','摊头 ·','小菘菜','食摊 · ','南街 · 补凿','市面铺石','南街 · 落叶','南街 · 浅洼','南街 · 填缝','树池','贮水壶','路沟与道牙','街沿 · 风扫叶','菜市 · ','食摊','菜叶 ·','菜市 · 篾筐','东街 · 摊案','铺内浅照','雨光入棚','沿河 · 街光','01｜汲市晨炊','镜 · bridge','镜 · lion','镜 · fruit','镜 · craft','镜 · stove','镜 · side','04｜棂星门','03｜金水三桥','镜 · street','蒸气 ·','food_pomegranate_01','food_pears_asian_01','炉前','饭甑','沿街','石表 · 桥南','石狮 · 桥南','层土 · 分区挖池','金水河外 · 驰道','木铺']
 if key in ('street','side'):tags+=['过街檐下','萧墙南门','忠孝贤良坊','南屏 · ','临铺 · ','城南 · ','金水河外 · ','石表 · 桥南','石狮 · ']
 if key in ('main4','side','lion','street'):tags+=['宮垣 · 内外城及三桥','三桥细部','三桥 · 错缝桥面','金水河 · 随风','桥腹 · 分券','棂星门','端礼门','萧墙 ·','金水河外 · ']
 if key in ('tradeProof','animalProof'):camname='镜 · bridge'
if key in ('main3','riverLock'):
 tags+=['金水河 · 随风','桥腹 · 分券与水下基底','宮垣 · 内外城及三桥','萧墙 · 宫墙与御河驳岸','水上残叶','河 · ','沿岸','秋荷与莲蓬','临水 · 蒲','蒲苇','三桥细部','棂星门','端礼门','三桥 · 错缝桥面','石表 · 桥南','细雨 · 桥东','03｜金水三桥','石狮 · 桥南','层土 · 分区挖池']
 if key=='riverLock':camname='03｜金水三桥'
if key in ('main7','bracket'):
 tags+=['承运殿 · ','望板 · 木钉与椽头','缠枝勾头 · 窑口','檐下 · ','雨 · 滴水','檐.','檐水','檐雨','檐滴','云光','承运殿','瓦口','随椽','额枋','丹墀','07｜','镜 · bracket']
 colls+=['22','49']
if key=='column':
 colls+=['19c','23'];tags+=['承运殿 · ','额枋','石栏','埋','丹墀','悬灯','镜 · column']
if key=='courtyard':
 colls+=['43','42'];tags+=['西庑','花台','丹墀','阶石','宫墙','承运殿 · ','叠山 · ','镜 · courtyard']
 tags+=['庭植 · 香樟.002','庭植 · 青竹','庭植 · 近樟','叠山 · 玲珑','庭植 · 芙蓉']
if pool or tea:
 tags+=['回字水池 · 随风','回池 · 分券与水底','水畔 · ','苑 · 含苞','苑 · 风翻','苑 · 余荷','浅水 ·','荷面 ·','水上残叶','落水枝','回池 · 浮萍','回池 · 水道与桥','池心榭','榭下 · ','水榭 · ','旧石 · ','水上 · ','曲水 · 蒲','苑 · 莲蓬','风荷 · ']
 colls+=['51','53','54','47','19d']
if len(options)>6:colls+=options[6].split(',')
source_blend=next((w[4:] for w in options[6:] if w.startswith('src=')),'schools')
assert source_blend.isalnum()
with D.libraries.load(str(root/('JinCheng-R'+source_blend+'.blend')),link=False,relative=False) as (a,d):
 d.objects=[n for n in a.objects if n==camname or n.startswith(tuple(tags))]
 d.collections=[n for n in a.collections if n.startswith(tuple(colls))]
 d.worlds=[n for n in a.worlds if '天青' in n]
 if lane and ('herd_staff' in unit or 'herd' in unit or '_only' in unit):
  d.materials=[n for n in a.materials if n.startswith(('包铜','乌纱','里衣','纳底','千层布','鞣革','织边','楠木','青瓷','褐釉','望板','瞳','白睛','眉睫','篾条','青篾','棕绳','皮纸','青枝细梗','花药','菜梗','面色','鬓发','唇色','布匹','芙蓉','叶脉','菜叶','油纸伞','雨痕老木','杉木','漆木','黛砚','乌羽','篷布','青白','油松烟','阶石','缝中','泥炉','落叶','石栏','桥道','石刻','砖砌','岸石','行道','大地','苔地','层土','水底','青花','卵白','炉','生铁','陶'))]
 elif lane:
  d.materials=[n for n in a.materials if n.startswith(('远巾','远人','油伞 · 远','纳底','里衣','油纸伞','远衣','府前 · 吸水砂岩','桥隙 · 渍泥砂','檐泉 · 折光','青花','青白','朱漆','拴','油松烟','黛砚','楠木','杉木','雨痕老木','篷布','青篾','篾条','层土','水底','泥炉','小菘菜','缝中','石刻','棕绳','陶','石栏','叶脉','布匹','阶石','青枝细梗','玉','望板','乌羽','皮纸','瓦垄','漆木','青瓷','香梨','岸石','砖砌','油灯','菜梗','褐釉','桥道','落叶','生铁','檐内','卷边'))]
 if key in ('main3','riverLock'):
  d.materials=[n for n in a.materials if n.startswith(('青枝细梗','渍','叶脉','萍 ·','藕梗','漂枝','水下碎石','落叶 ·','朱漆','楠木','芙蓉','油松烟','雨痕老木','青白石','岸石','卵白','莲衣','画 ·','明铜','陶','瓦垄','砖砌','石栏','缝中'))]
 if bay or indoor:
  d.materials=[n for n in a.materials if n.startswith(('青花','青白','斑竹','熟绢','胎','宣纸','榭顶','宫墙','锁','叶脉','册页','老漆木','漆木','雨痕','楠木','CY | ','印泥','青石','青瓷','柿','黛砚','油松烟','墨池','牛角','青枝','隔纸','纸张','卵白','青苔','花基','花砌','包角铜','书衣','棕绳','竹笔','花药','香樟','望板','陶','铜','花瓣','苑囿 · ','壶','缝中','砖砌','山石','盆盎','窗','石栏','阶石','朱漆','鎏金','彩作 · ','瓦垄 · ','题额','枋画','皮纸','织边','髹额','竹节','行道','蒲','藓','芙蓉 · ','竹竿 · ','垂柳 · ','雕屏 · ','暗金 · ','镂铜 · ','嵌碧','心板'))]
  d.meshes=[n for n in a.meshes if n.startswith(('樟朴 · 0级0','洞石 · ','修竹 · 风动','scan.rock_moss','野蕨','草汀 · ','庭菊 · '))][:125]
for c in d.collections:S.collection.children.link(c)
for o in d.objects:
 if o.name not in S.objects:S.collection.objects.link(o)
S.world=d.worlds[0] if d.worlds else D.worlds[0]
S.camera=D.objects[camname];group('08｜营造');C.view_layer.update()
note('SMALL SET',len(S.objects),len(D.meshes),len(D.materials),S.world.name)
for module in unit.split(','):
 if module!='base':run(module)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.denoising_use_gpu=False;S.render.threads_mode='FIXED';S.render.threads=4
S.cycles.use_denoising=True;S.cycles.samples=ss;S.cycles.max_bounces=5
S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=8
S.render.resolution_x=w;S.render.resolution_y=round(w*9/16);S.render.resolution_percentage=100
S.render.use_persistent_data=True;S.render.image_settings.file_format='PNG'
S.render.use_simplify=True;S.cycles.texture_limit_render='1024'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
takes={v[0]:v for v in json.loads((root/'records/takes.json').read_bytes())};start=takes['main3' if key=='riverLock' else 'bridge' if key in ('tradeProof','animalProof') else key][3]
if key=='riverLock':
 S.camera.animation_data_clear();S.camera.data.animation_data_clear()
for fr in ([] if ids=='dry' else map(int,ids.split(','))):
 frame=fr+start-1;S.frame_set(frame);S.camera=D.objects[camname]
 if key=='riverLock':
  xx,yy,zz,dx,dy,dz,lens,focus=fj.camera(0)
  S.camera.location=xx,yy,zz;S.camera.rotation_euler=V((dx,dy,dz)).to_track_quat('-Z','Y').to_euler()
  S.camera.data.lens=lens;S.camera.data.dof.focus_distance=focus
 if 'brimcam' in options:
  ob=D.objects['面 · 青衫伞客'];mid=ob.matrix_world.translation+V((0,0,.172))
  cam=D.objects[camname];eye=cam.matrix_world.translation;cam.animation_data_clear();cam.data.animation_data_clear()
  cam.location=mid+(eye-mid).normalized()*1.96+V((0,0,-.225))
  cam.data.lens=41;cam.data.dof.use_dof=False
  cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
 if 'raincam' in options:
  ob=D.objects['面 · 青衫伞客'];mid=ob.matrix_world.translation+V((0,0,.181))
  cam=D.objects[camname];eye=cam.matrix_world.translation;cam.animation_data_clear();cam.data.animation_data_clear()
  cam.location=mid+(eye-mid).normalized()*1.79+V((0,0,.265));cam.data.lens=44;cam.data.dof.use_dof=False
  cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
 if 'headcam' in options:
  head=D.objects['面 · 青衫伞客']
  gaze=head.matrix_world@V((.024,-.039,-.061))
  cam=D.objects[camname]
  world=cam.matrix_world.translation
  cam.animation_data_clear();cam.data.animation_data_clear()
  cam.location=gaze+(world-gaze).normalized()*.997
  cam.rotation_euler=(gaze-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=48.;cam.data.dof.use_dof=False
 if 'hemcam' in options or 'handcam' in options:
  ob=D.objects['面 · 青衫伞客']
  if 'handcam' in options:ob=next(o for o in D.objects['02 · 青衫伞客'].children_recursive if o.name.startswith('油伞'))
  gaze=ob.matrix_world.translation+V((0,0,-.212 if 'hemcam' in options else 0))
  cam=D.objects[camname];world=cam.matrix_world.translation
  cam.animation_data_clear();cam.data.animation_data_clear();cam.data.dof.use_dof=False
  cam.location=gaze+(world-gaze).normalized()*.893
  cam.rotation_euler=(gaze-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.data.lens=31. if 'hemcam' in options else 72.
 S.render.filepath=str(root/'work'/subdir/key/('%04d.png'%fr))
 b.ops.render.render(write_still=True);note('SOURCE',frame)
note('ALL_DONE')
