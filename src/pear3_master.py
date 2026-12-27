"""Finish the Cycles regional re-render in RGB. Inputs share camera and shutter."""
from pathlib import Path
import subprocess as sp,sys
root=Path(__file__).resolve().parents[1]/'work/triposr'
dest=root/'v3Master';dest.mkdir(exist_ok=True)
count=int(sys.argv[1])if len(sys.argv)>1 else 144
for n in range(1,count+1):
 for folder in ('v3Final','v3Cuff'):assert (root/folder/f'{n:04d}.png').is_file(),n
# Stay in RGB all the way to final sequence. 32-pixel overlap at crop edges.
graph=("nullsrc=s=832x416:r=24,format=gray,geq=lum='255*clip((min(min(X,W-1-X),min(Y,H-1-Y))-5)/32,0,1)'[mask];"
       "[1:v]format=rgb24[patch];[patch][mask]alphamerge[reg];"
       "[0:v][reg]overlay=x=512:y=352:format=rgb:shortest=1,format=rgb24[v]")
sp.run(['ffmpeg','-hide_banner','-v','error','-xerror','-y','-framerate','24','-i',str(root/'v3Final/%04d.png'),'-framerate','24','-i',str(root/'v3Cuff/%04d.png'),'-filter_complex',graph,'-map','[v]','-frames:v',str(count),'-threads','4','-compression_level','3',str(dest/'%04d.png')],check=True)
print('Verified inputs and assembled',count)
