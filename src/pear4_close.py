from pathlib import Path
import subprocess as sp,json,hashlib
root=Path(__file__).resolve().parents[1]
src=root/'work/triposr/v4Final'
out=root/'阶段交付/人物试镜·梨摊/第四版·南街迎客'
dest=out/'表情近景·第四版.mp4'
file=src/'face.mp4'
source=src/'faceclip'
images=[source/f'{i:04d}.png'for i in range(73,145)]
assert all(f.is_file()and f.stat().st_size>10000 for f in images)
def ff(*args):
 return sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-y',*map(str,args)])
ff('-framerate','24','-start_number','73','-i',source/'%04d.png','-ss','3','-i',root/'work/triposr/streetFinal/lane.wav','-t','3','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-af','volume=4.5dB','-c:v','libx264','-preset','fast','-crf','14','-g','48','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=明代成都蜀王府 · 梨摊主人','-metadata','comment=Walk adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',file)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(file)]))
v,a=data['streams']
print(data)
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(864,864,'72','24/1')
assert abs(float(a['duration'])-3)<.04 and a['channels']==2 and float(data['format']['duration'])==3
hashes=[l.split(',')[-1].strip()for l in ff('-i',file,'-an','-f','framemd5','-').decode().splitlines() if not l.startswith('#')]
assert len(set(hashes))==72
ff('-i',file,'-vf',"select='eq(n,0)+eq(n,9)+eq(n,24)+eq(n,31)+eq(n,40)+eq(n,51)+eq(n,65)+eq(n,71)',scale=324:324,tile=4x2",'-frames:v','1','-q:v','1',src/'faceseq.jpg')
import shutil
shutil.copyfile(file,dest)
data.update(distinct_frames=len(set(hashes)),sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
(out/'检查/近景检查.json').write_text(json.dumps(data,indent=2))
print(dest,data['sha256'])
