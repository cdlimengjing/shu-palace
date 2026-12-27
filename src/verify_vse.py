"""Reopen the stored edit. Check every file reference, handle and cut, then actually print a
frame on each side of representative format and sequence boundaries with Blender VSE."""
from pathlib import Path
import bpy as b, json,sys,os,hashlib,wave
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'src'))
from timeline import FPS,CUT
draft='draft' in sys.argv
S=b.context.scene;D=b.data
assert S.sequence_editor and S.render.use_sequencer
assert S.frame_start==1 and S.frame_end==3600 and S.render.fps==FPS and S.render.fps_base==1
assert S.view_settings.view_transform=='Standard' and S.sequencer_colorspace_settings.name=='sRGB'
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(2560,1440,100)
assert [(a.frame,a.name[:2]) for a in sorted(S.timeline_markers,key=lambda m:m.frame)]==[(x.start,'%02d'%x.seq) for x in CUT]
assert json.loads(D.texts['cut.json'].as_string())==json.loads((ROOT/'records/cut.json').read_bytes())
ed=S.sequence_editor
obs=sorted([o for o in ed.strips if o.type=='IMAGE'],key=lambda u:u.left_handle)
aud=sorted([o for o in ed.strips if o.type=='SOUND'],key=lambda o:o.channel)
assert len(obs)==30 and len(aud)==7
sources=set()
for o,s in zip(obs,CUT):
 assert o.name.startswith('%02d'%s.seq) and not o.mute and o.channel==2
 assert (o.left_handle,o.right_handle,len(o.elements))==(s.start,s.end+1,s.size)
 assert o.directory.startswith('//') and o.colorspace_settings.name=='sRGB'
 for v in [o.transform.scale_x,o.transform.scale_y]:assert abs(v*s.width-2560)<.0005
 for i,el in enumerate(o.elements,1):
  p=Path(b.path.abspath(o.directory)).resolve()/el.filename
  assert p==s.path(i) and p.exists(),(p,s.path(i))
  sources.add(p)
assert len(sources)==3600
audio=[]
for i,o in enumerate(aud):
 assert o.left_handle==1 and o.right_handle==3601 and bool(o.mute)==(i>0)
 assert o.sound.filepath.startswith('//')
 p=Path(b.path.abspath(o.sound.filepath)).resolve()
 assert p.is_file() and ROOT in p.parents
 with wave.open(str(p),'rb') as w:assert (w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes())==(48000,2,3,7200000)
 audio.append([o.channel,o.name,p.relative_to(ROOT).as_posix(),bool(o.mute),round(o.volume,7),hashlib.sha256(p.read_bytes()).hexdigest()])
assert audio[0][2]=='锦城雨歇·现场声.wav' and len({a[-1] for a in audio})==7
assert len([a for a in D.screens['Layout'].areas if a.type=='SEQUENCE_EDITOR' and a.spaces.active.view_type=='SEQUENCER_PREVIEW'])==1
prints=[1,132,133,1417,1681,1799,3600] if draft else sorted({v for s in CUT for v in [s.start,s.end]}|{1756,3368})
base=ROOT/'work'/('vse-draft' if draft else 'vse-verify');base.mkdir(exist_ok=True)
matches={}
for i in prints:
 s=next(s for s in CUT if s.start<=i<=s.end)
 S.frame_set(i)
 S.render.filepath=str(base/('%04d.png'%i))
 b.ops.render.render(write_still=True)
 matches[str(i)]=s.path(i-s.start+1).relative_to(ROOT).as_posix()
data=dict(file=Path(D.filepath).name,edition='draft' if draft else 'master',resolution=[2560,1440],fps=FPS,images=len(sources),duration=150,strips=len(ed.strips_all),cuts=len(obs),stems=audio,printed=matches)
(base/'conform.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
print('CONFORM OK',len(sources),'local frames',len(obs),'shots',len(aud),'tracks',len(matches),'decoded',flush=True)
