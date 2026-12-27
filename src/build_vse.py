"""Assemble the editable pre-grade picture cut and six synced stems in Blender 5.3.
  blender -b --factory-startup --python-exit-code 1 -P src/build_vse.py -- [draft]
Do not apply AgX twice to the VSE strips. Source plates are display-referred sRGB.
"""
import bpy as b
from pathlib import Path
import os,sys,json
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'src'))
from timeline import FPS,CUT,tc
draft='draft' in sys.argv
out=ROOT/('JinCheng-VSE-draft.blend' if draft else '蜀王府·150秒剪辑.blend')
if out.exists() and not draft:raise FileExistsError(str(out))
b.context.preferences.filepaths.save_version=0
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.name='锦城雨歇 · 150秒'+(' · 工程校样' if draft else '')
S.frame_start=1;S.frame_end=3600
S.render.fps=FPS;S.render.fps_base=1
S.render.resolution_x=2560;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.render.pixel_aspect_x=1;S.render.pixel_aspect_y=1
S.render.use_sequencer=True;S.render.use_compositing=False
S.render.dither_intensity=0
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.color_depth='8'
S.render.filepath='//work/reedit/'
S.sync_mode='AUDIO_SYNC'
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.view_settings.exposure=0;S.view_settings.gamma=1.
S.sequencer_colorspace_settings.name='sRGB'
S.render.ffmpeg.audio_mixrate=48000
S.render.ffmpeg.audio_channels='STEREO'
editor=S.sequence_editor_create()
editor.use_prefetch=True
ed=editor.strips
def make_audio(title,file,channel,play=True,gain=1.):
 path=ROOT/file
 assert path.exists()
 strip=ed.new_sound(title,str(path),channel,1)
 strip.sound.filepath='//'+file
 strip.volume=gain;strip.mute=not play
 strip.color_tag='COLOR_04' if play else 'COLOR_07'
 if hasattr(strip,'show_waveform'):strip.show_waveform=play
 assert strip.left_handle==1 and strip.right_handle==3601
 strip.select=False
 return strip
master=make_audio('同期环境 · 立体声总混','锦城雨歇·现场声.wav',1)
info=json.loads((ROOT/'records/stems.json').read_bytes())
for i,row in enumerate(info['tracks'].values()):
 name=Path(row['path']).stem
 make_audio(name,row['path'],3+i,False,info['linearGain'])
legend=['总混','画面']+[Path(r['path']).stem for r in info['tracks'].values()]
for i,title in enumerate(legend,1):
 editor.channels[i].name=title
first=None
for s in CUT:
 path=s.path(1)
 st=ed.new_image(f'{s.seq:02d}  {s.label}',str(path),2,s.start,fit_method='ORIGINAL')
 if not first:first=st
 for j in range(2,s.size+1):
  p=s.path(j);assert p.is_file(),p
  st.elements.append(p.name)
 assert len(st.elements)==s.size and st.left_handle==s.start and st.right_handle==s.end+1
 assert (st.elements[0].orig_width,st.elements[0].orig_height)==(s.width,s.width*9//16)
 st.directory='//'+s.folder+'/'
 st.colorspace_settings.name='sRGB'
 st.transform.scale_x=st.transform.scale_y=2560/s.width
 if hasattr(st.transform,'filter'):st.transform.filter='BILINEAR'
 st.color_tag='COLOR_%02d'%(3 if s.seq<=6 else 5 if s.seq<=12 else 2 if s.seq<=19 else 1 if s.seq<=24 else 4 if s.seq<=29 else 5)
 st.select=False
 S.timeline_markers.new(f'{s.seq:02d}  {s.label}',frame=s.start)
editor.active_strip=first
S.frame_set(1)
S['素材']='片中原始图序，颜色空间 sRGB。另附经 C++ 逐帧调色的正式成片。'
S['音轨']='第 1 轨为总混。分轨替换总混时，请先静音第 1 轨，再解除第 3 至 8 轨的静音。'
S['帧率']='24 帧每秒，起始帧 1，结束帧 3600。每帧 2000 个立体声采样。'
summary='''锦城雨歇    成都蜀王府    约万历二十八年

这里是剪辑时间线，按 Home 适配全部片段。空格播放，方向键逐帧。
图序为渲染原片，含 4K 缩至 2K 的镜头。保留 sRGB / Standard。
正式片的色彩、锐度与颗粒另由 src/grade.cpp 输出。
第 1 轨总混开启，第 2 轨画面，3 至 8 轨为静音分轨，均已同步。
分轨增益已匹配总混。要分开调整声音，请先静音总混，避免叠加。
画面与声音均为相对路径。移动时请保留同级素材目录。

镜号    起始时码     帧区间（含首尾）     镜名
'''
summary+='\n'.join(f'{s.seq:02}      {tc(s.start)}      {s.start:4} – {s.end:4}       {s.label}' for s in CUT)
text=b.data.texts.new('00 · 剪辑与分轨');text.from_string(summary);text.current_line_index=0
for file in ('cut.json','stems.json'):
 t=b.data.texts.new(file);t.from_string((ROOT/'records'/file).read_text(encoding='utf8'));t.current_line_index=0
for area in b.data.screens['Layout'].areas:
 if area.type=='VIEW_3D':
  area.type='SEQUENCE_EDITOR'
  sp=area.spaces.active
  sp.view_type='SEQUENCER_PREVIEW'
  sp.show_region_ui=False
  if hasattr(sp,'render_size'):sp.render_size='PROXY_50'
  if hasattr(sp,'show_seconds'):sp.show_seconds=True
 elif area.type=='PROPERTIES':
  area.type='TEXT_EDITOR';sp=area.spaces.active
  sp.text=text;sp.show_word_wrap=True;sp.show_line_numbers=False;sp.font_size=13
for scr in b.data.screens:
 for area in scr.areas:
  if area.type=='TEXT_EDITOR':area.spaces.active.text=text
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('VSE SAVED',out,len(editor.strips_all),S.frame_end,flush=True)
