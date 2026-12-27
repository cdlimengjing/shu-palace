from pathlib import Path
import subprocess as sp, json,shutil,hashlib,sys
root=Path(__file__).resolve().parents[1]
dst=root/'阶段交付/六代群像';w=root/'work/cast6'
col=root/'work/repair5/pass6/column'
def ff(*opts):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-y','-xerror',*map(str,opts)])
for shot,label in [('market/0063','汲市晨炊'),('fruit/0054','梨摊问价'),('column/0048','捧卷过廊')]:
 shutil.copyfile(root/'work/repair5/take6'/f'{shot}.png',dst/(label+'.png'))
shutil.copyfile(w/'test62.jpg',dst/'六人同台.jpg')
out=dst/'六种体貌·分组试走与捧卷·1080P.mp4'
def title(text,x,y,size,when):
 return f"drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{text}':x={x}:y={y}:fontsize={size}:fontcolor=0xEBDAC2:shadowx=0:shadowy=1:shadowcolor=black@0.6:enable='{when}'"
fx=[]
for k,labels in enumerate([('梨摊主','饼摊掌柜','脚夫'),('门卫','文吏','侍女')]):
 for j,name in enumerate(labels):
  fx.append(title(name,f'{(j+0.5)*640}-tw/2',35,30,f'between(n,{k*96},{k*96+95})'))
vf="[0:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,"+','.join(fx)+"[walk];[1:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[real];[walk][real]concat=n=2:v=1:a=0[v]"
af="[2:a]atrim=start=15:duration=8,asetpts=PTS-STARTPTS,afade=t=in:d=0.2,afade=t=out:st=7.85:d=0.15[a0];[3:a]atrim=start=82:duration=2,asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st=1.77:d=0.23[a1];[a0][a1]concat=n=2:v=0:a=1[a]"
if 'test' in sys.argv:
 ff('-framerate',24,'-start_number',1,'-i',w/'reel/%04d.jpg','-vf',','.join(fx)+',scale=960:-2','-frames:v',1,'-q:v',2,w/'title.jpg')
 sys.exit()
assert len(list((w/'reel').glob('*.jpg')))==192
assert len(list(col.glob('*.png')))==48
contacts=[json.loads(line) for line in (col/'contacts.jsonl').read_text('utf8').splitlines()]
assert len({(i['frame'],i['hand'])for i in contacts})==96
hits=[row for row in contacts if row['crossings'] or row['nearest_mm']>3 or row['sleeve_center_mm']>3]
print('contact errors',len(hits),hits[:3])
assert not hits
snd=root/'work/performance/soundC.wav'
ff('-framerate',24,'-start_number',1,'-i',w/'reel/%04d.jpg','-framerate',24,'-start_number',25,'-i',col/'%04d.png','-i',snd,'-i',snd,'-filter_complex',vf+';'+af,'-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-threads',6,'-crf',14,'-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','title=锦城雨歇 · 六种体貌','-metadata','comment=Walk phase adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',out)
data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,width,height,nb_read_frames,duration,r_frame_rate,sample_rate,channels:format=duration,size','-of','json',str(out)]))
v,a=data['streams']
assert (v['width'],v['height'],v['nb_read_frames'],v['r_frame_rate'])==(1920,1080,'240','24/1')
assert abs(float(a['duration'])-10)<.04 and a['channels']==2
hashes=[l.split(',')[-1].strip()for l in ff('-i',out,'-an','-f','framemd5','-').decode().splitlines() if not l.startswith('#')]
data['distinct']=len(set(hashes));assert data['distinct']==240
data['contacts']=len(contacts);data['crossings']=sum(i['crossings']for i in contacts);data['maxgap']=max(i['nearest_mm']for i in contacts)
data['sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
print(data)
(w/'final.json').write_text(json.dumps(data,indent=2))
ff('-i',out,'-vf',"select='eq(n,0)+eq(n,55)+eq(n,102)+eq(n,175)+eq(n,192)+eq(n,202)+eq(n,220)+eq(n,239)',scale=600:-2,tile=2x4",'-frames:v','1','-q:v',2,w/'final.jpg')
