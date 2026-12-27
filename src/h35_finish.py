from pathlib import Path
import subprocess as sp,json,hashlib
root=Path(__file__).resolve().parents[1]
w=root/'work/walk6'
out=root/'阶段交付/人物试镜·梨摊/Tripo-H3.5'
dest=out/'梨摊主·行走与迎客对比·1080P.mp4'
def ff(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-y',*map(str,args)],cwd=w)
args=[]
for name,begin,count in [('test2',1,144),('step',0,72),('detail',72,144)]:
 for i in range(begin,begin+count):assert (w/name/f'{i:04d}.jpg').stat().st_size>50000
 args+=['-framerate',24,'-start_number',begin,'-i',name+'/%04d.jpg']
def text(label,x,y,sz,enable='1',color='F5EBDD'):
 return f"drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{label}':fontsize={sz}:fontcolor=0x{color}:x={x}:y={y}:enable='{enable}':shadowx=0:shadowy=1:shadowcolor=black@0.8"
filters=['drawbox=x=959:y=0:w=2:h=ih:c=white@0.18:t=fill']
for x,label,c in [(48,'第五版','7CBFB5'),(1008,'Tripo  H3.5','E7BC82')]:
 filters.extend([f'drawbox=x={x}:y=46:w=5:h=30:c=0x{c}:t=fill',text(label,x+19,46,29)])
for start,stop,label in [(0,144,'全身   1×'),(144,216,'步伐   0.5×'),(216,360,'迎客   0.5×')]:
 filters.append(text(label,'w-tw-48',47,26,f'between(n,{start},{stop-1})','E9D7B5'))
vf='[0:v][1:v][2:v]concat=n=3:v=1:a=0,scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p,setsar=1,'+','.join(filters)+'[v]'
af='[3:a]asplit=3[a][b][c];[a]atrim=duration=6,afade=t=out:st=5.86:d=0.14[full];[b]atrim=start=0.291667:duration=1.6,asetpts=PTS-STARTPTS,atempo=0.5,apad,atrim=duration=3,afade=t=in:d=0.1,afade=t=out:st=2.86:d=0.14[foot];[c]atrim=start=2.95833,asetpts=PTS-STARTPTS,atempo=0.5,apad,atrim=duration=6,afade=t=in:d=0.1,afade=t=out:st=5.64:d=0.36[hand];[full][foot][hand]concat=n=3:v=0:a=1,volume=3dB[audio]'
ff(*args,'-i',root/'work/triposr/streetFinal/lane.wav','-filter_complex',vf+';'+af,'-map','[v]','-map','[audio]','-t','15','-c:v','libx264','-threads','8','-preset','fast','-crf','14','-g','48','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=锦城雨歇 · 梨摊主人 | 全身与细节','-metadata','comment=Walk adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',dest)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(dest)]))
v,a=data['streams']
print(data)
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(1920,1080,'360','24/1')
assert abs(float(a['duration'])-15)<.04 and a['channels']==2
hashes=[l.split(',')[-1].strip()for l in ff('-i',dest,'-an','-f','framemd5','-').decode().splitlines() if not l.startswith('#')]
data['distinct']=len(set(hashes));print(data['distinct']);assert data['distinct']==360
ff('-i',dest,'-vf',"select='eq(n,8)+eq(n,51)+eq(n,87)+eq(n,125)+eq(n,145)+eq(n,185)+eq(n,216)+eq(n,253)+eq(n,271)+eq(n,304)+eq(n,330)+eq(n,359)',scale=600:-2,tile=2x6",'-frames:v','1','-q:v','2','final-check.jpg')
data['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
(w/'final.json').write_text(json.dumps(data,indent=2))
