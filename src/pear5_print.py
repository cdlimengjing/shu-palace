"""Print a verified four-second shot from an uninterrupted sequence."""
from pathlib import Path
import subprocess as sp,json,hashlib
base=Path(__file__).resolve().parents[1]
folder=base/'阶段交付/锦城雨歇·第五版群像'
import shutil
def call(*args):
 return sp.check_output([str(x) for x in args],cwd=base)
def ff(*args):
 return call('ffmpeg','-hide_banner','-v','error','-y',*args)
movie=folder/'南街交错·第五版.mp4'
frames=base/'work/cast5/crossing'
assert all((frames/f'{i:04d}.png').is_file() for i in range(45,141))
ff('-framerate','24','-start_number','45','-i',frames/'%04d.png','-ss',str(15+44/24),'-i','work/performance/soundC.wav','-t','4','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1','-af','afade=t=in:st=0:d=0.07,afade=t=out:st=3.88:d=0.12','-c:v','libx264','-preset','fast','-crf','15','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',movie)
md=json.loads(call('ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size','-of','json',movie))
a,v=md['streams'][1],md['streams'][0]
assert v['width']==1920 and v['height']==1080 and int(v['nb_read_frames'])==96 and v['r_frame_rate']=='24/1' and float(v['duration'])==4 and a['channels']==2 and float(a['duration'])==4
dec=ff('-i',movie,'-map','0:v:0','-f','framemd5','-').decode()
md['distinct_frames']=len(set(l.split(',')[-1] for l in dec.splitlines() if not l.startswith('#')))
assert md['distinct_frames']==96
md['sha256']=hashlib.sha256(movie.read_bytes()).hexdigest()
(folder/'检查/视频检查.json').write_text(json.dumps(md,indent=2),encoding='utf8')
ff('-i',movie,'-vf',r'select=not(mod(n\,8)),scale=384:216,tile=3x4','-frames:v','1','-q:v','2',folder/'检查/连续动作.jpg')
shutil.copy2(frames/'0096.png',folder/'南街交错·原帧.png')
print(md)
