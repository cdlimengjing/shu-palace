"""Assemble original RGB images on the editorial frame clock. No moving-still or frame interpolation.
Run with a Python environment with NumPy and OpenCV. Supply a path to FFmpeg 7 if not on PATH.
"""
import sys,os,subprocess,time,json,hashlib,argparse,concurrent.futures
from pathlib import Path
import cv2, numpy as np
from timeline import ROOT,CUT,FPS,STEM
from print_film import valid,checksum
os.chdir(ROOT)
cv2.setNumThreads(2)
def console(*a):print(time.strftime('%Y-%m-%d %H:%M:%S'),*a,flush=True)
def source(i):
 for s in CUT:
  if i<=s.end:return s,s.path(i-s.start+1)
 raise ValueError(i)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--ffmpeg',default='ffmpeg')
 ap.add_argument('--out',default=STEM+'.mp4')
 ap.add_argument('--sound',default=STEM+'·现场声.wav')
 ap.add_argument('--width',type=int,default=2560)
 ap.add_argument('--crf',type=float,default=15.5)
 ap.add_argument('--start',type=int,default=1)
 ap.add_argument('--end',type=int,default=CUT[-1].end)
 ap.add_argument('--threads',type=int,default=7)
 ap.add_argument('--speed',default='medium')
 ap.add_argument('--grade',default='none')
 ap.add_argument('--quick',action='store_true')
 ap.add_argument('--alt',default=None)
 a=ap.parse_args()
 width=a.width;height=width*9//16
 assert width%32==0 and 1<=a.start<=a.end<=3600
 assert not (a.out==STEM+'.mp4' and (a.quick or a.start!=1 or a.end!=3600 or width!=2560))
 dst=Path(a.out);dst.parent.mkdir(exist_ok=True,parents=True)
 tmp=dst.with_name(dst.stem+'.partial.mp4')
 count=a.end-a.start+1
 paths=[source(i) for i in range(a.start,a.end+1)]
 if a.alt:
  overrides=json.loads(Path(a.alt).read_bytes())
  paths=[(s,ROOT/overrides[s.key]/f'{i-s.start+1:04d}.png' if s.key in overrides else p) for i,(s,p) in enumerate(paths,a.start)]
 def ready(entry):
  s,p=entry
  target=2560 if a.alt and s.key in overrides else s.width
  if not valid(p,target,not a.quick):raise RuntimeError(str(p))
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(ready,paths))
 console('checked',count,'frames',width,height)
 if a.grade!='none':
  from grade import grading
  grade=grading(a.grade,width,height)
 def get(args):
  i,(s,p)=args
  b=np.fromfile(p,dtype=np.uint8);x=cv2.imdecode(b,cv2.IMREAD_COLOR)
  if x is None:raise ValueError(p)
  if x.shape[1]>width:
   if width==2560:
    x=cv2.GaussianBlur(x,(3,3),.521)
    x=cv2.resize(x,(width,height),interpolation=cv2.INTER_LANCZOS4)
   else:x=cv2.resize(x,(width,height),interpolation=cv2.INTER_AREA)
  if x.shape!=(height,width,3):raise ValueError(str(p)+str(x.shape))
  if a.grade!='none':x=grade(x,s,i)
  return s.key,x,hashlib.sha256(b).hexdigest()
 # Encode the audio from an exact integer sample range. 48 kHz is 2000 samples/frame.
 af=f'atrim=start_sample={(a.start-1)*2000}:end_sample={a.end*2000},asetpts=PTS-STARTPTS'
 if a.start>1:af+=',afade=in:st=0:d=0.23'
 if a.end<CUT[-1].end:af+=f',afade=out:st={count/FPS-.774}:d=0.77'
 cuts=','.join(str((s.start-a.start)/FPS) for s in CUT if a.start<s.start<=a.end)
 cmd=[a.ffmpeg,'-nostdin','-hide_banner','-v','warning','-y','-f','rawvideo','-pix_fmt','bgr24','-video_size',f'{width}x{height}','-framerate',str(FPS),'-i','pipe:0','-i',a.sound,
      '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1',
      '-c:v','libx264','-preset',a.speed,'-threads',str(a.threads),'-crf',str(a.crf),'-g','72','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-fps_mode','cfr',
      '-x264-params','aq-mode=3:aq-strength=0.79:deblock=-1,-1','-af',af,'-c:a','aac','-b:a','288k','-ar','48000','-movflags','+faststart',
      '-metadata','title=锦城雨歇 · 明代成都蜀王府','-metadata','comment=约1600年历史情境复原　24 fps']
 if cuts:cmd.extend(['-force_key_frames',cuts])
 if not a.quick:assert len(paths)==len(set(p for s,p in paths))
 cmd.append(str(tmp))
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=1024*1024*8)
 tick=time.monotonic()
 hashes=[]
 try:
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
   futures={}
   for j in range(min(5,count)):futures[j]=pool.submit(get,(a.start+j,paths[j]))
   last=''
   for j in range(count):
    key,img,sha=futures.pop(j).result()
    if j+5<count:futures[j+5]=pool.submit(get,(a.start+j+5,paths[j+5]))
    if key!=last or j%120==0:console(j+1,count,key,'seconds',round(time.monotonic()-tick,2));last=key
    proc.stdin.write(memoryview(np.ascontiguousarray(img)))
    hashes.append(sha)
 finally:
  proc.stdin.close()
  ret=proc.wait()
 if ret or len(hashes)!=count:raise ValueError((ret,len(hashes)))
 tmp.replace(dst)
 stat=dict(frames=count,size=dst.stat().st_size,hash=checksum(dst),fps=FPS,width=width,height=height,sound=checksum(a.sound),args=vars(a),sources=hashes)
 if not a.quick:(ROOT/'records'/(dst.stem+'-print.json')).write_text(json.dumps(stat,indent=1,ensure_ascii=False),encoding='utf8')
 console('DONE',dst,stat['size'],stat['hash'])
if __name__=='__main__':main()
