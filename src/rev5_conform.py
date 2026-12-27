"""Only the opening gets encoded. The remaining 29 shots and audio must match the contact print byte for byte."""
import subprocess as sp,sys,os,json,hashlib
from pathlib import Path
from timeline import ROOT,CUT
from types import SimpleNamespace
import cut_print as cp
from print_film import checksum
os.chdir(ROOT)
w=ROOT/'work/rev5'
dest=ROOT/'阶段交付/锦城雨歇·完整版'
prefix='锦城雨歇·明代成都蜀王府·第五版·'
base=dest/(prefix+'动作修订·1080P.mp4')
film=dest/(prefix+'开场与动作修订·1080P.mp4')
master=w/'checked.mp4'
def run(*a):
 sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y',*a],check=True)
def probe(file,*a):
 return json.loads(sp.check_output(['ffprobe','-v','error',*a,'-of','json',file]))
def stream(file):
 return probe(file,'-select_streams','v','-show_streams','-show_data_hash','sha256')['streams'][0]
def packets(file,s):
 result=probe(file,'-select_streams',s,'-show_packets','-show_entries','packet=pts,dts,duration,data_hash,flags','-show_data_hash','sha256')['packets']
 return [(r['pts'],r['dts'],r['duration'],r['data_hash'],r['flags']) for r in result]
def assemble():
 assert checksum(base)=='17b5879379717d8adb294f859df6068373631d3aea0509be505dd90e94d4f6f6'
 s=CUT[0];assert s.end==132 and s.key=='street'
 first=w/'opening.mp4'
 if not first.exists():
  cp.CUT=[SimpleNamespace(key=s.key,start=1,end=132,width=1920,path=lambda i:w/'street'/f'{i:04d}.png'),*CUT[1:]]
  sys.argv=['cut_print.py','--out',str(first),'--width','1920','--speed','medium','--crf','15','--sound','work/performance/soundC.wav','--end','132','--grade','rain','--threads','7']
  cp.main()
 manifest=json.loads((ROOT/'records/opening-print.json').read_bytes())
 assert manifest['hash']==checksum(first)
 assert all(checksum(w/'street'/f'{i:04d}.png')==sha for i,sha in enumerate(manifest['sources'],1))
 for f in [first,base]:
  v=stream(f);print(v['extradata_hash'],v['time_base'],v['nb_frames'],flush=True)
 assert stream(first)['extradata_hash']==stream(base)['extradata_hash']
 run('-i',first,'-map','0:v','-c','copy',w/'head.mp4')
 run('-ss','5.5','-i',base,'-map','0:v','-c','copy',w/'tail.mp4')
 (w/'cuts.txt').write_text('ffconcat version 1.0\nfile head.mp4\nduration 5.500000\nfile tail.mp4\n',encoding='ascii')
 run('-f','concat','-safe','0','-auto_convert','0','-i',w/'cuts.txt','-i',base,'-map','0:v','-map','1:a','-map_metadata','1','-c','copy','-movflags','+faststart',master)
 return master
def validate(f):
 v=packets(f,'v');av=packets(base,'v')
 assert len(v)==len(av)==3600
 assert sorted(p[0] for p in v)==list(range(0,3600*512,512))
 assert v[132:]==av[132:],(v[132],av[132])
 assert v[:132]==packets(w/'opening.mp4','v')
 audio=packets(f,'a');assert audio==packets(base,'a')
 print('unchanged',len(v)-132,'audio',len(audio),flush=True)
 run('-i',f,'-f','null','-')
 m=probe(f,'-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size')
 a,b=m['streams']
 assert (a['width'],a['height'],a['r_frame_rate'],int(a['nb_frames']))==(1920,1080,'24/1',3600)
 assert float(a['duration'])==float(b['duration'])==float(m['format']['duration'])==150 and int(b['sample_rate'])==48000 and b['channels']==2
 m.update(sha256=checksum(f),opening=132,unchanged_video_packets=3468,unchanged_audio_packets=len(audio))
 print(m,flush=True)
 (w/'verified.json').write_text(json.dumps(m,indent=2),encoding='utf8')
 return m
if __name__=='__main__':
 path=film if film.exists() else assemble()
 validate(path)
 if path!=film:path.rename(film)
