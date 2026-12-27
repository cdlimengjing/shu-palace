from pathlib import Path
import subprocess as sp,json,sys
root=Path(__file__).resolve().parents[1]
src=root/'work/triposr/v4Final'
prev=root/'work/triposr/v3Final'
out=root/'阶段交付/人物试镜·梨摊/第四版·南街迎客'
def ff(*args):
 return sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-y',*map(str,args)])
def label(x,t):
 return "drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':fontsize=30:fontcolor=0xffedd2:box=1:boxcolor=0x171916@0.72:boxborderw=12:text='"+t+"':x="+str(x)+":y=45"
titles=label(43,'第三版')+','+label(907,'第四版')+',drawbox=x=863:y=0:w=2:h=ih:c=0xcdbb99@0.84:t=fill'
flt='[0:v][1:v]hstack=inputs=2,'+titles+',scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1[v]'
video=out/'表情对照·左第三版右第四版.mp4'
ff('-framerate','24','-start_number','73','-i',root/'work/triposr/v4Final/prevface/%04d.png','-framerate','24','-start_number','73','-i',root/'work/triposr/v4Final/faceclip/%04d.png','-ss','3','-i',root/'work/triposr/streetFinal/lane.wav','-filter_complex',flt,'-map','[v]','-map','2:a','-t','3','-af','volume=4.5dB','-c:v','libx264','-preset','fast','-crf','14','-g','48','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=梨摊主人 · 表情对照','-metadata','comment=Walk adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',video)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(video)]))
v,a=data['streams']
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(1728,864,'72','24/1') and abs(float(a['duration'])-3)<.04
print(data)
ff('-i',video,'-vf',"select='eq(n,7)+eq(n,31)+eq(n,51)+eq(n,69)',scale=672:336,tile=2x2",'-frames:v','1','-q:v','1',src/'pairface.jpg')
(out/'检查/两版表情.json').write_text(json.dumps(data,indent=2))
