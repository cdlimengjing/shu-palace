from pathlib import Path
from timeline import ROOT
import os,sys,shutil,subprocess
from types import SimpleNamespace
import cut_print as cp
os.chdir(ROOT)
work=ROOT/'work/cast5';data=[('market','film',64),('main2','wide',54),('courtyard','film',59)]
cp.CUT=[SimpleNamespace(key=k,start=1+3*j,end=3*j+3,width=1920,path=lambda i,k=k,d=d,s=s:work/d/k/f'{i+s-1:04d}.png')for j,(k,d,s) in enumerate(data)]
out=work/'queue/verify.mp4'
sys.argv=['cut_print.py','--out',str(out),'--width','1920','--ffmpeg',shutil.which('ffmpeg'),'--speed','fast','--crf','15','--sound','work/performance/soundC.wav','--grade','rain','--threads','3','--end','9','--quick']
cp.main()
subprocess.run([shutil.which('ffprobe'),'-v','error','-count_frames','-show_entries','stream=codec_name,nb_read_frames,duration,width,height','-of','json',str(out)],check=True)
