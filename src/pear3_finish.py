from pathlib import Path
import subprocess as sp,json,hashlib
root=Path(__file__).resolve().parents[1]
src=root/'work/triposr/v3Final'
out=root/'阶段交付/人物试镜·梨摊/第三版·角色与步态'
dest=out/'梨摊主人·第三版.mp4'
file=src/'master.mp4'
source=root/'work/triposr/v3Master'
images=[source/f'{i:04d}.png'for i in range(1,145)]
assert all(f.is_file()and f.stat().st_size>10000 for f in images)
def ff(*args):
 return sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-y',*map(str,args)])
ff('-framerate','24','-start_number','1','-i',source/'%04d.png','-i',root/'work/triposr/streetFinal/lane.wav','-t','6','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-af','volume=4.5dB','-c:v','libx264','-preset','fast','-crf','14','-g','48','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=明代成都蜀王府 · 梨摊主人','-metadata','comment=Walk adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',file)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(file)]))
v,a=data['streams']
print(data)
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(1920,1080,'144','24/1')
assert abs(float(a['duration'])-6)<.04 and a['channels']==2 and float(data['format']['duration'])==6
hashes=[l.split(',')[-1].strip()for l in ff('-i',file,'-an','-f','framemd5','-').decode().splitlines() if not l.startswith('#')]
assert len(set(hashes))==144
ff('-i',file,'-vf',"select='eq(n,0)+eq(n,18)+eq(n,35)+eq(n,55)+eq(n,68)+eq(n,81)+eq(n,97)+eq(n,104)+eq(n,114)+eq(n,125)+eq(n,135)+eq(n,143)',scale=448:252,tile=3x4",'-frames:v','1','-q:v','1',src/'film.jpg')
import shutil
shutil.copyfile(file,dest)
data.update(distinct_frames=len(set(hashes)),sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
(out/'检查/视频检查.json').write_text(json.dumps(data,indent=2))
print(dest,data['sha256'])
