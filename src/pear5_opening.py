from types import SimpleNamespace
import cut_print as cp
from timeline import ROOT,CUT
import sys
cp.CUT=[SimpleNamespace(key=s.key,start=s.start,end=s.end,width=1920,path=lambda i,k=s.key:ROOT/'work/cast5'/('wide' if k=='street' else 'film')/k/f'{i:04d}.png')for s in CUT[:4]]
assert cp.CUT[-1].end==492
out=ROOT/'阶段交付/锦城雨歇·完整版/第五版·片头四镜·20.5秒.mp4'
sys.argv=['cut_print.py','--out',str(out),'--width','1920','--speed','fast','--crf','16','--sound','work/performance/soundC.wav','--grade','rain','--threads','4','--end','492']
cp.main()
