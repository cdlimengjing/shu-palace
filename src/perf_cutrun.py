"""One foreground production job. Keep all four sets, prints and technical
checks together, so a client reconnect cannot leave the remaining sets idle."""
from pathlib import Path
import sys,subprocess,json,time,os
from PIL import Image
root=Path(__file__).resolve().parents[1]
os.chdir(root)
folder=Path('work/performance')
exports=Path('阶段交付/锦城雨歇·完整版')
blender,ff=sys.argv[1:3]
def log(*a):print(time.strftime('%Y-%m-%d %H:%M:%S'),*a,flush=True)
def run(cmd,path):
 log('BEGIN',path)
 with open(path,'wb') as dst:
  rc=subprocess.run(cmd,stdout=dst,stderr=subprocess.STDOUT).returncode
 if rc:
  log('ERROR',path,rc,Path(path).read_text('utf8',errors='replace')[-1000:])
  raise SystemExit(rc)
 log('FINISH',path)
def good(p):
 if not p.is_file():return False
 with Image.open(p) as im:
  assert im.size==(2560,1440),(p,im.size)
  im.verify()
 return True
jobs=json.loads((folder/'finishGarden.json').read_bytes())
assert [r[1] for r in jobs]==['lotus-park','depth-pool','drake-pool','narrow-terrace']
for file,tag,scene,settings in jobs:
 assert file=='perf_render' and scene in ('work/performance/park.blend','work/performance/pool.blend','work/performance/terrace.blend')
 args=settings.split()
 key,edition,frames=args[:3]
 paths=[folder/edition/key/f'{int(n):04d}.png' for n in frames.split(',')]
 already=sum(1 for p in paths if good(p))
 log(tag,already,'of',len(paths))
 if already<len(paths):
  run([blender,'-b','-noaudio','--factory-startup','--disable-autoexec',scene,'--python-exit-code','1','-P','src/perf_render.py','--',*args],folder/(tag+'.log'))
 assert all(good(p) for p in paths)
spec=folder/'editRelease.json'
if not spec.exists():spec=folder/('editGarden.json' if 'park skyviewA ' in jobs[0][3] else 'editPrint.json')
log('EDL',spec)
exports.mkdir(exist_ok=True,parents=True)
for w,fmt,quality,report in [(1920,'1080P','16','master1080'),(2560,'2K','14.5','master2k')]:
 base=folder/('锦城雨歇·正片'+fmt)
 dst=exports/('锦城雨歇·明代成都蜀王府·'+fmt+'.mp4')
 tmp=base.with_suffix('.mp4')
 run([sys.executable,'src/perf_finish.py',str(spec),'--ffmpeg',ff,'--width',str(w),'--grade','rain','--speed','medium','--threads','7','--crf',quality,'--start','1','--end','3600','--sound',str(folder/'soundC.wav'),'--out',str(tmp)],base.with_suffix('.log'))
 run([sys.executable,'src/perf_review.py',ff,str(tmp),str(dst),str(spec),report],folder/(report+'-qa.log'))
 log('REVIEWED',fmt,dst,dst.stat().st_size)
log('DONE')
