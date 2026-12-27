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
titles=label(43,'第三版')+','+label(1003,'第四版')+',drawbox=x=959:y=0:w=2:h=ih:c=0xcdbb99@0.84:t=fill'
crop="crop=960:1080:'368+112*clip((n-48)/38,0,1)':0"
flt='[0:v]'+crop+'[a];[1:v]'+crop+'[b];[a][b]hstack=inputs=2,'+titles+',scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1[v]'
if 'test' in sys.argv:
 ff('-i',prev/'0014.png','-i',src/'0014.png','-filter_complex',flt,'-map','[v]','-frames:v','1','-q:v','1',src/'test.jpg')
 for key,name in [('neutral','正面'),('quarter','斜侧'),('greet','迎客'),('profile','侧面')]:
  ff('-i',prev/(key+'.png'),'-i',src/(key+'.png'),'-filter_complex','[0:v][1:v]hstack=inputs=2,'+titles,'-frames:v','1',out/(name+'对照.png'))
 sys.exit(0)
video=out/'步态对照·左第三版右第四版.mp4'
ff('-framerate','24','-start_number','1','-i',root/'work/triposr/v3Master/%04d.png','-framerate','24','-start_number','1','-i',root/'work/triposr/v4Final/%04d.png','-i',root/'work/triposr/streetFinal/lane.wav','-filter_complex',flt,'-map','[v]','-map','2:a','-t','6','-af','volume=4.5dB','-c:v','libx264','-preset','fast','-crf','14','-g','48','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=梨摊主人 · 步态对照','-metadata','comment=Walk adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',video)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(video)]))
v,a=data['streams']
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(1920,1080,'144','24/1') and abs(float(a['duration'])-6)<.04
print(data)
ff('-i',video,'-vf',"select='eq(n,7)+eq(n,21)+eq(n,45)+eq(n,71)+eq(n,89)+eq(n,124)',scale=640:360,tile=2x3",'-frames:v','1','-q:v','1',src/'paired.jpg')
(out/'检查/对照视频.json').write_text(json.dumps(data,indent=2))
