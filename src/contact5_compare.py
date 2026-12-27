"""Same-frame excerpts from the two actual delivery files. A 36-frame inspection hold at the umbrella crossing."""
from pathlib import Path
import json,subprocess as sp,sys,hashlib,os
from timeline import ROOT,INDEX
os.chdir(ROOT)
dest=ROOT/'阶段交付/锦城雨歇·完整版'
w=ROOT/'work/repair5'; tmp=w/'comparison';tmp.mkdir(exist_ok=True)
stem='锦城雨歇·明代成都蜀王府·第五版·'
old=dest/(stem+'1080P.mp4')
new=dest/(stem+'动作修订·1080P.mp4')
preset='preview' in sys.argv
if preset:new=w/'interim9'/new.name
else:
 audit=json.loads((w/'validation.json').read_bytes())
 assert audit['total']==2448 and not audit['exceptions']
 assert json.loads((w/'queue/status.json').read_bytes())['status']=='complete'
 assert json.loads((dest/'第五版·动作修订·检查.json').read_bytes())['sha256']!=json.loads((w/'interim9/第五版·动作修订·检查.json').read_bytes())['sha256']
spec=[
 ('fruit',25,72,920,800,110,'雨中问价','双手捧梨'),
 ('craft',1,96,916,396,24,'沿街陶肆','放碗收手'),
 ('lion',61,60,650,'860+2.65*n',430,'石狮桥头','伞下行人'),
 ('side',65,54,660,'374-1.6*n',420,'侧桥行旅','落脚'),
 ('courtyard',4,72,720,'823-0.8*n',80,'西庑扫花','握帚'),
 ('column',19,60,670,'785-3.6*n',286,'廊前候见','托卷'),
 ('main8',1,60,660,'280-1.6*n',420,'殿内侍立','阶前站位'),
 ('library',2,54,708,'472+6.65*n',142,'书房清供','捧书过案'),
 ('servants',57,60,700,'314-2.85*n',98,'行过石桥','撑伞'),
 ('terrace',23,96,888,482,150,'榭上奉茶','落盘撤手')]
def ff(*opts):
 sp.run(['ffmpeg','-hide_banner','-v','error','-nostdin','-y',*map(str,opts)],check=True)
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,r_frame_rate,duration,sample_rate,channels:format=duration,size','-of','json',str(p)]))
def caption(t,x,y,size,color,bold=False):
 font='msyhbd' if bold else 'msyh'
 return f"drawtext=fontfile='C\\:/Windows/Fonts/{font}.ttc':text='{t}':expansion=none:x={x}:y={y}:fontsize={size}:fontcolor={color}"
total=0;listing=[];aud=[];labels=[]
for j,(key,start,n,size,x,y,place,event) in enumerate(spec):
 shot=INDEX[key];assert start+n-1<=shot.size
 at=shot.start+start-2
 linger=36 if key=='lion' else 0
 dur=n+linger
 t=f'{at/24:.9f}'
 f=tmp/f'{j:02d}.mp4'
 layout=f"trim=end_frame={n},setpts=PTS-STARTPTS,crop=w={size}:h={size}:x='{x}':y={y},scale=960:960:flags=lanczos,setsar=1"
 style=[f'[0:v]{layout}[a];[1:v]{layout}[b];[a][b]hstack=inputs=2:shortest=1','pad=1920:1080:0:120:0x111613',
     'drawbox=x=958:y=120:w=4:h=960:c=0x141813:t=fill',
     'drawbox=x=0:y=117:w=960:h=3:c=0x787970:t=fill','drawbox=x=960:y=117:w=960:h=3:c=0xCCAA70:t=fill',
     caption('原版','64',38,40,'0xC6C8BE'),caption('修订版','w-tw-64',38,40,'0xE2C58B',True),
     caption(f'{shot.seq:02d}    {place}   ·   {event}','(w-tw)/2',37,42,'0xF5EFE1')]
 if linger:style.append(f'tpad=stop_mode=clone:stop={linger}')
 style.append('format=yuv420p')
 vf=','.join(style)+'[v]'
 if preset and key=='lion':continue
 ff('-filter_complex_threads',2,'-threads',2,'-ss',t,'-i',old,'-threads',2,'-ss',t,'-i',new,'-filter_complex',vf,
    '-map','[v]','-an','-frames:v',dur,'-c:v','libx264','-preset','fast','-threads',3,'-crf',15,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f)
 assert int(probe(f)['streams'][0]['nb_read_frames'])==dur
 print(key,'frames',dur,'ticks',total,flush=True)
 listing.append(f"file '{f.name}'")
 # Keep the location sound. Let the sound at the stone lion decay during the hold.
 fadeout=.14
 aud.append(f'[1:a]atrim=start_sample={at*2000}:end_sample={(at+n)*2000},asetpts=PTS-STARTPTS,afade=in:d=0.07,afade=out:st={n/24-fadeout:.6f}:d={fadeout},apad=pad_len={linger*2000}[a{j}]')
 labels.append(f'[a{j}]');total+=dur
assert total==(624 if preset else 720)
(tmp/'files.ffconcat').write_text('\n'.join(listing)+'\n',encoding='utf8')
aud.append(''.join(labels)+f'concat=n={len(labels)}:v=0:a=1[a]')
file=tmp/('review.mp4' if preset else 'final.mp4')
ff('-f','concat','-safe','1','-i',tmp/'files.ffconcat','-i','work/performance/soundC.wav','-filter_complex',';'.join(aud),'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-ar',48000,'-b:a','256k','-movflags','+faststart',file)
info=probe(file);v,a=info['streams']
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'24/1',total)
assert abs(float(a['duration'])-total/24)<.025 and a['channels']==2 and float(v['duration'])==total/24
ff('-xerror','-i',file,'-f','null','-')
with file.open('rb') as fp:info['sha256']=hashlib.file_digest(fp,'sha256').hexdigest()
print(info)
if not preset:
 file.replace(dest/'第五版·十镜修订对比·30秒.mp4')
 (w/'comparison-check.json').write_text(json.dumps(info,indent=2),encoding='utf8')

