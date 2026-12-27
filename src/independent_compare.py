from pathlib import Path
import subprocess as sp,json
root=Path(__file__).resolve().parents[1]
dst=root/'阶段交付/六代群像';w=root/'work/cast6'
def ff(*opts):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-y','-xerror',*map(str,opts)])
for p in (w/'reel',w/'ind/reel'):assert len(list(p.glob('*.jpg')))==192
def label(name,y):
 return f"drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{name}':x=116-tw/2:y={y}:fontsize=30:fontcolor=0xEBDAC2"
vf="[0:v]scale=960:540:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[old];[1:v]scale=960:540:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[new];[old][new]vstack,pad=1440:1080:240:0:color=0x0c1010,drawbox=x=240:y=539:w=960:h=2:color=0xcab993@0.52:t=fill,"+label('同源体型',251)+","+label('独立建模',791)+"[v]"
out=dst/'同源与独立六人·同步对照.mp4'
ff('-framerate',24,'-start_number',1,'-i',w/'reel/%04d.jpg','-framerate',24,'-start_number',1,'-i',w/'ind/reel/%04d.jpg','-ss',15,'-t',8,'-i',root/'work/performance/soundC.wav','-filter_complex',vf,'-map','[v]','-map','2:a','-af','afade=in:d=0.15,afade=out:st=7.8:d=0.2','-c:v','libx264','-preset','fast','-threads',5,'-crf',14,'-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','comment=Walk phase adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',out)
ff('-ss',5.9,'-i',out,'-frames:v',1,'-q:v',2,w/'ind/compare.jpg')
ff('-i',out,'-f','null','-')
print(sp.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=duration,nb_read_frames,width,height',str(out)]))
