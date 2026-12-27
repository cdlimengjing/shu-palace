"""Blender 5.3. Build the editable edition, keeping the two source .blend files untouched."""
import sys,os,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
source=Path(D.filepath)
prepared=source.name.startswith('JinCheng-R') and source.parent==root
if not prepared and source.name!='JinCheng-150.blend':raise RuntimeError('Use the approved working scene or the original JinCheng-150.blend')
if prepared:
 for prefix in ('38｜','39｜','40｜','41｜','42｜','43｜','44｜','45｜','46a｜','46b｜','46c｜','47｜'):
  assert any(c.name.startswith(prefix) and len(c.objects)>0 for c in D.collections),prefix
 assert '水榭 · 置茶小案' in D.objects
 assert not any(c.name.startswith('48｜') for c in D.collections)
 assert D.objects['镜 · rear'].get('重拍')
C.preferences.filepaths.save_version=0
args=['edition']
# Run the same physical detail modules as the second-unit prints. No setprofile or LOD.
if not prepared:
 run('handfinish')
 run('threshold')
 run('puddles')
 run('streetlife')
for im in D.images:
 if im.source=='SEQUENCE':
  name=im.filepath.replace(chr(92),'/').rsplit('/',1)[-1]
  if name=='Q0001.png':
   stream='shoal' if 'shoal' in im.filepath else 'wakes'
   im.filepath='//water/'+stream+'/Q0001.png'
   assert (root/'water'/stream/'Q0256.png').is_file()
  elif name=='R0001.png':
   im.filepath='//water/R0001.png'
   assert (root/'water/R0480.png').is_file()
  else:raise ValueError(('unexpected sequence',name))
 if im.users and im.source=='FILE' and not im.packed_file:raise ValueError(im.name)
S.name='锦城雨歇 · 明蜀王府'
S['锦城雨歇']='约万历二十八年 · 明代成都历史情境推演'
S['方向']='北为 +Y，东为 +X，单位米'
S['说明']='规划与地望以文献及部分发掘为据。具体园艺、建筑细节、人物、服饰和时间为创作推演。'
S['三维机位']='在文本编辑器中使用 select_take.py 切换 30 镜。零号恢复主时间线。'
S['时间']='场景的行动时间为 1440 帧。影片 3600 帧，见蜀王府·150秒剪辑.blend。'
S.unit_settings.system='METRIC'
S.unit_settings.length_unit='METERS'
S.render.fps=24;S.render.fps_base=1
S.render.resolution_x=2560;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.render.filepath='//work/artist/';S.render.use_file_extension=True
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.use_simplify=False;S.render.use_persistent_data=False
S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.preview_samples=12
S.frame_set(1288)
S.use_preview_range=False
marks=[dict(frame=m.frame,camera=m.camera.name,name=m.name) for m in S.timeline_markers if m.camera]
marks.sort(key=lambda m:m["frame"]);assert len(marks)==12
cameras={int(o.name[:2]):o for o in S.objects if o.type=='CAMERA' and o.name[:2].isdigit() and '｜' in o.name}
rows=json.loads((root/'records/cut.json').read_bytes())
presets=[]
for q in rows:
 key=q['key']
 cam=D.objects.get('镜 · '+key) or cameras[q['source']]
 a=q['clock'];z=a+int(q['end']-q['start'])
 presets.append(dict(index=q['sequence'],name=q['label'],key=key,camera=cam.name,first=a,last=z,timecode=q['timecode']))
 cam['镜号']=q['sequence'];cam['片中位置']=q['timecode'];cam['场景首帧']=a;cam['场景末帧']=z;cam['镜名']=q['label']
assert len({x['camera'] for x in presets})==30
def textblock(name,body):
 if name in D.texts:D.texts.remove(D.texts[name])
 tx=D.texts.new(name);tx.from_string(body);tx.use_module=False
 tx.current_line_index=0
 return tx
def in_scope(f):
 return not f.name.startswith(('cloud_','linux_','finish_queue','accept_take','verify_','audit_','build_vse'))
for f in sorted((root/'src').glob('*.py'))+sorted((root/'src').glob('*.cpp'))+[root/'records/takes.json',root/'records/cut.json']+([root/('records/'+n+'.json') for n in ['flowerbeds','tea','tea_pleats','path_audit','pond','rear_detail']] if prepared else []):
 if in_scope(f):textblock(f.name,f.read_text(encoding='utf-8-sig'))
for tx in list(D.texts):
 if not in_scope(Path(tx.name)):D.texts.remove(tx)
local=dict(original=marks,presets=presets)
textblock('机位索引.json',json.dumps(local,indent=2,ensure_ascii=False))
(root/'records/scene_cameras.json').write_text(json.dumps(local,indent=2,ensure_ascii=False),encoding='utf-8')
beg='''锦城雨歇   /   成都蜀王府    约 1600 年
场景中有 30 台摄影机，地理北朝 +Y，米制，24 格。
主时间线走过 12 台摄影机，同一时间可以由多个机位拍摄。
镜头的实际起止、剪辑时码见下表，成片顺序以剪辑工程为准。

查看全部镜头
  选 Scripting 工作区，文本编辑器中打开 select_take.py。
  修改第一行下方的 SHOT 数字，Alt P 运行。0 恢复十二机主线。
  只改相机、标记和预览时段。普通浏览不必运行代码。
  小键盘 0 切换摄影机视角，Z 菜单切换实体与材质视图。
  雨圈位于同级 water 目录，群鸭与鱼群引起的水面位移在 water/shoal 中。静态图像已打包。
  拍摄源时间轴会复用同一时段。切换摄影机即可查看对应动作。
  庭中陈设和花木、街市摊点、人物动作与天气均属场景推演。

渲染时注意
  当前文件保留整套高精度场景，含镜头外的高模与布景。
  显存有限时可先在实体视图工作。正式出片使用按镜头裁减、独立灯光与降噪。
  复核成片请打开同目录 MP4，重新剪辑使用独立的 150 秒剪辑工程。

镜号   成片时码    三维场景帧       镜头          摄影机
'''
beg+='\n'.join(f"{r['index']:02}     {r['timecode']}    {r['first']:4} – {r['last']:4}     {r['name']}       {r['camera']}" for r in presets)
notice=textblock('00 · 使用说明',beg)
for scr in D.screens:
 for area in scr.areas:
  if area.type=='TEXT_EDITOR':
   area.spaces.active.text=notice
   area.spaces.active.show_word_wrap=True
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.overlay.show_overlays=False;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
   sp.clip_start=.035;sp.clip_end=30000.;sp.region_3d.view_distance=400.
   sp.region_3d.view_location=(0,56,10)
   sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4.0
note('EDITOR',len(S.objects),'objects',sum(len(me.polygons) for me in D.meshes if me.users),'faces',len(D.materials),'materials',len(presets),'cameras')
outname='JinCheng-edited.blend' if prepared else '蜀王府·场景.blend'
path=root/outname
if path.exists():raise FileExistsError(path)
b.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True)
note('Saved',outname)
