from pathlib import Path
import subprocess as sp,os,time,sys,json,hashlib
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
P=Path('frames')
def healthy(f):
 try:
  with Image.open(f) as im:
   assert im.size==(3840,2160)
   im.verify()
  return True
 except Exception:
  return False
def run(args):sp.run(args,check=True)
if '--wait' in sys.argv:
 while not (P/'1440.png').exists():
  if time.time()-Path('master.txt').stat().st_mtime>240:sys.exit('render paused')
  time.sleep(5)
 time.sleep(4)
bad=[]
with open('frames.sha256','w',encoding='ascii') as out:
 for i in range(1,1441):
  f=P/f'{i:04}.png'
  if not healthy(f):
   bad.append(str(f));continue
  out.write(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.as_posix()+'\n')
if bad:sys.exit(str(bad))
print('Verified 1440 frames',flush=True)
args=['ffmpeg','-v','error','-y','-framerate','24','-start_number','1','-i','frames/%04d.png','-i','sound.wav','-map','0:v','-map','1:a','-vf',"eq=contrast=1.12:brightness=-0.013:saturation=1.04:enable='lt(n,240)+gte(n,1248)',scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709']
end=['-c:a','aac','-b:a','256k','-ar','48000','-metadata','title=成都蜀王府 · 雨霁','-movflags','+faststart','Shu-4K.mp4']
try:run(args+['-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','17','-b:v','23M','-maxrate','40M','-bufsize','72M','-g','48','-spatial-aq','1','-aq-strength','7']+end)
except sp.CalledProcessError:run(args+['-c:v','libx264','-preset','fast','-crf','17','-g','48']+end)
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration,nb_frames,channels','-of','json','Shu-4K.mp4']))
print(data,flush=True)
vid,aud=data['streams']
assert vid['width']==3840 and vid['height']==2160 and vid['nb_frames']=='1440' and vid['r_frame_rate']=='24/1' and float(vid['duration'])==60 and abs(float(aud['duration'])-60)<.03
run(['ffmpeg','-v','error','-xerror','-i','Shu-4K.mp4','-map','0:v','-map','0:a','-f','null','-'])
print('Full decode successful',flush=True)

