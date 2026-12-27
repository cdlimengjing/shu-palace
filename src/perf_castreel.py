"""Fifteen seconds at projected speed from four hero takes, for review.
Derive each graded source and bit of location sound from the release clock."""
from pathlib import Path
import cv2,numpy as np,sys,json,subprocess
from perf_finish import conform
from grade import grading
from timeline import ROOT
cv2.setNumThreads(1)
ff=sys.argv[1]
folder=ROOT/'work/performance'
cuts=conform(json.loads((folder/'editPrint.json').read_bytes()))
ranges=[(493,588),(1681,1800),(1945,2040),(3292,3339)]
n=sum(b-a+1 for a,b in ranges);assert n==360
grad=grading('rain',1920,1080)
w=folder/'人物审看·四个镜头.mp4'
af=[]
for j,(a,b) in enumerate(ranges):
 end=(b-a+1)/24-.096
 af.append(f'[1:a]atrim=start_sample={(a-1)*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS,afade=in:st=0:d=0.052,afade=out:st={end}:d=.096[s{j}]'.replace('d=.096','d=0.096'))
af.append('[s0][s1][s2][s3]concat=n=4:v=0:a=1[a]')
cmd=[ff,'-v','error','-nostdin','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0','-i',str(folder/'soundC.wav'),'-filter_complex',';'.join(af),'-map','0:v:0','-map','[a]','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-c:v','libx264','-preset','fast','-threads','3','-crf','15','-g','48','-force_key_frames','1.75,4,5.5,9,13','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(w)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for a,b in ranges:
  for i in range(a,b+1):
   s=next(r for r in cuts if r.start<=i<=r.end)
   im=cv2.imdecode(np.fromfile(s.path(i-s.start+1),np.uint8),1)
   im=grad(cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA),s,i)
   p.stdin.write(memoryview(im))
  print('CUT',a,b,flush=True)
finally:
 p.stdin.close()
 assert p.wait()==0
print(w,w.stat().st_size)
