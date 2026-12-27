"""Fixed-camera test of the flow. Verify the shared take boundary and make
an uninterrupted 120-frame pressure test with the locked perspective mix."""
from pathlib import Path
import argparse, hashlib, json, subprocess, os
import cv2, numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
os.chdir(root)
ap=argparse.ArgumentParser()
ap.add_argument('--ffmpeg',default='ffmpeg')
opt=ap.parse_args()
cv2.setNumThreads(1)
A=Path('work/lockA/riverLock')
B=Path('work/lockC/riverLock')
for expected in ['lockA','lockC']:
 log=(root/'work'/(expected+'.log')).read_text(encoding='utf8')
 if expected=='lockC': assert 'ALL_DONE' in log and 'Failed to load' not in log
assert np.mean(cv2.absdiff(cv2.imread(str(A/'0064.png')),cv2.imread(str(B/'0064.png'))))<.007
files=[];measures=[];last=None
for i in range(1,121):
 p=(A if i<64 else B)/('%04d.png'%i)
 with Image.open(p) as check:
  assert check.mode=='RGBA' and check.size==(800,450),p
  check.verify()
 a=cv2.imread(str(p),0)
 diff=float(cv2.absdiff(a,last).mean()) if last is not None else 0.
 black=int((a[1:17,302:368]<6).sum())
 measures.append(dict(frame=i,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),change=round(diff,4),pierBlack=black,exposure=round(float(a.mean()),4)))
 assert black<48 and (i==1 or .29<diff<3.6) and 45<a.mean()<55,measures[-1]
 files.append(p);last=a
path=Path('test/金水河-桥墩定机位5秒.mp4')
dest=Path('work/lockC/approved-current.mp4')
params=[opt.ffmpeg,'-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-ss','44','-t','5','-i','work/mixLock/mix.wav','-t','5','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-af','afade=t=in:d=0.12,afade=t=out:st=4.83:d=0.17','-c:v','libx264','-threads','5','-crf','14','-preset','medium','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart','-c:a','aac','-b:a','256k',str(dest)]
cmd=subprocess.Popen(params,stdin=subprocess.PIPE)
for p in files:cmd.stdin.write(p.read_bytes())
cmd.stdin.close()
if cmd.wait()!=0:raise RuntimeError('encode failed')
cap=cv2.VideoCapture(str(dest))
assert cap.get(cv2.CAP_PROP_FRAME_COUNT)==120 and cap.get(cv2.CAP_PROP_FPS)==24
for i in range(120):
 ok,im=cap.read()
 assert ok and im.shape==(450,800,3)
 assert abs(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).mean()-measures[i]['exposure'])<2.
cap.release()
dest.replace(path)
Path('records/river-proof.json').write_text(json.dumps(dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),frames=measures),indent=1),encoding='utf8')
print('FIXED CAMERA VALID',path,path.stat().st_size,'largest adjacent change',max(x['change'] for x in measures))
