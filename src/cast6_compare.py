from pathlib import Path
import subprocess as sp,json
root=Path(__file__).resolve().parents[1]
dst=root/'阶段交付/六代群像'
new=root/'work/repair5/stride6/column';old=root/'work/repair5/pass6/column'
audio=root/'work/performance/soundC.wav'
def ff(*opts):return sp.check_output(['ffmpeg','-nostdin','-v','error','-y','-xerror',*map(str,opts)])
allrows=[json.loads(line)for line in (new/'contacts.jsonl').read_text('utf8').splitlines()]
print(len(allrows),sum(x['crossings']for x in allrows),max(x['nearest_mm']for x in allrows))
assert len(set((x['frame'],x['hand'])for x in allrows))==192 and not any(x['crossings']for x in allrows)
def label(n,x):
 return f"drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{n}':x={x}:y=46:fontsize=31:fontcolor=0xEBDAC2:shadowx=0:shadowy=1:shadowcolor=black@0.6"
film=dst/'捧卷过廊·试走步态·4秒.mp4';compare=dst/'捧卷过廊·步态对照·慢放.mp4'
enc=['-c:v','libx264','-threads',6,'-crf',14,'-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata','comment=Walk phase adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.']
ff('-framerate',24,'-start_number',1,'-i',new/'%04d.png','-ss',81,'-t',4,'-i',audio,'-vf','scale=out_color_matrix=bt709,format=yuv420p','-af','afade=in:d=0.1,afade=out:st=3.85:d=0.15',*enc,film)
fc='[0:v]crop=960:1080:535:0[a];[1:v]crop=960:1080:535:0[b];[a][b]hstack,scale=out_color_matrix=bt709,format=yuv420p,drawbox=x=959:y=0:w=2:h=ih:c=white@0.4:t=fill,'+label('原动作',47)+','+label('试走步态',1007)+'[v]'
ff('-framerate',12,'-start_number',25,'-i',old/'%04d.png','-framerate',12,'-start_number',25,'-i',new/'%04d.png','-ss',81,'-t',4,'-i',audio,'-filter_complex',fc,'-map','[v]','-map','2:a','-r',24,'-t',4,'-af','afade=in:d=0.1,afade=out:st=3.85:d=0.15',*enc,compare)
for p in (film,compare):
 print(p.name,sp.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=duration,nb_read_frames,width,height',str(p)]));ff('-i',p,'-f','null','-')
ff('-i',compare,'-vf',"select='not(mod(n,12))',scale=490:-2,tile=2x4",'-frames:v','1','-q:v',2,root/'work/cast6/diff-final.jpg')
