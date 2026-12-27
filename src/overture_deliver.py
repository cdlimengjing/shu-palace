from pathlib import Path
import subprocess as sp,hashlib,shutil,sys,json
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path('D:/ShuPalace/JinCheng/六代正片')
src=next(root.glob('*六代群像·1080P.mp4'))
folder=root/'三分钟配乐版'
w=Path('work/overture')
dst=folder/'锦城雨歇·明代成都蜀王府·制作快闪与正片·1080P.mp4'
short=folder/'锦城雨歇·人物与建模快闪·30秒.mp4'
imgs=folder/'建模过程'
actor=Path('阶段交付/人物试镜·梨摊')
def ff(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-n',*map(str,args)])
def encode():
 imgs.mkdir(parents=True,exist_ok=True)
 assert not dst.exists() and not short.exists()
 seq=w/'cut.txt'
 seq.write_text("ffconcat version 1.0\nfile 'intro.mp4'\nduration 30\nfile '"+src.as_posix()+"'\nduration 150\n",encoding='utf8')
 author=(root/'步态来源.txt').read_text('utf8')
 args=['-i',w/'palace_mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-metadata','comment='+author.strip()]
 ff('-f','concat','-safe','0','-i',seq,*args,'-t',180,'-metadata','title=锦城雨歇 · 明代成都蜀王府 | 制作快闪与正片',dst)
 ff('-i',w/'intro.mp4',*args,'-af','afade=t=out:st=29.25:d=0.75','-t',30,'-metadata','title=锦城雨歇 · 人物与建模快闪',short)
 for name,file in [('01·本机原始网格.jpg','wraw.jpg'),('02·本机落脚轨迹.jpg','wtop.jpg'),('03·本机试走.jpg','wplay.jpg')]:
  shutil.copyfile(Path('work/triposr')/file,imgs/name)
 for name in ['白模','彩模']:
  shutil.copyfile(actor/f'Tripo-H3.5/梨摊主·Tripo{name}.webp',imgs/f'原始预览·Tripo{name}.webp')
 shutil.copyfile('阶段交付/六代群像/Tripo六人·原始预览.png',imgs/'Tripo六人·原始预览.png')
 for k,n in [('04·白模',296),('05·彩模',314),('06·素描',332),('07·全息近景',354),('08·全息转身',429),('09·六个原型',465),('10·两版同步',502),('11·分组试走',550),('12·廊前捧卷',582)]:
  ff('-ss',f'{n/24:.7f}','-i',dst,'-frames:v',1,imgs/(k+'.png'))
 sheet=Image.new('RGB',(1920,1080))
 for j,n in enumerate(['04','05','06','07']):
  im=Image.open(next(imgs.glob(n+'*.png')))
  sheet.paste(im.resize((960,540),Image.Resampling.LANCZOS),(960*(j%2),540*(j//2)))
 sheet.save(folder/'梨摊主·四种视图.jpg',quality=97,subsampling=0)
 credit=(actor/'模型来源与检查/复原说明与素材致谢.txt').read_text('utf-8-sig')
 (folder/'制作与素材说明.txt').write_text('锦城雨歇 · 明代成都蜀王府\n00:00—00:30  制作快闪　｜　00:30—03:00  正片\n\n本机开源 TripoSR 单图试模与 Blender 五版试走。定稿使用 Tripo Studio 付费生成的六个独立原型，重新绑定和编排行走。全息与素描是根据梨摊主 H3.5 原始模型在本地计算的展示效果。01 至 03 为本机工程截图，04 至 12 为本版影片截帧。另附 Tripo 白模、彩模和六人原始预览。\n\n本版配乐《起势》《重阙》为项目编写，采用 Versilian Studios Chamber Orchestra 2 Community Edition 录音采样（CC0） https://github.com/sgossner/VSCO-2-CE 。\n'+author+'\n以下为前期项目的历史素材说明，版本与片长以本次交付为准。\n'+credit,encoding='utf-8-sig')
 print('exported',dst,dst.stat().st_size,flush=True)
def hashes(file):
 z=ff('-i',file,'-map','0:v:0','-fps_mode','passthrough','-f','framemd5','-')
 return [s.rsplit(b',',1)[-1].strip() for s in z.splitlines() if not s.startswith(b'#')]
def meta(p):
 d=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,r_frame_rate,start_time,duration,sample_rate,channels,color_space:format=size,duration','-of','json',str(p)]))
 with p.open('rb') as f:d['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
 return d
def validate():
 report={}
 for p,sec in [(dst,180),(short,30)]:
  d=meta(p);v,a=d['streams']
  assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'])==(1920,1080,str(sec*24),'24/1')
  assert float(a['duration'])==float(v['duration'])==sec and float(a['start_time'])==float(v['start_time'])==0
  aud=np.frombuffer(ff('-i',p,'-vn','-f','f32le','-'),'<f4').reshape(-1,2)[:sec*48000]
  assert np.isfinite(aud).all() and len(aud)==sec*48000
  d['peak_dbfs']=round(20*np.log10(abs(aud).max().item()),2)
  d['quietest_second_dbfs']=round(20*np.log10(aud.reshape(sec,-1).std(1).min().item()),2)
  assert d['peak_dbfs']<-.5 and d['quietest_second_dbfs']>-55
  report[p.name]=d;print(p.name,d,flush=True)
 with ThreadPoolExecutor(3) as ex:full,old,first=list(ex.map(hashes,[dst,src,short]))
 assert len(full)==4320 and len(old)==3600 and len(first)==720
 assert full[:720]==first and full[720:]==old
 report['逐帧对比']={'与30秒快闪一致':len(first),'与六代正片一致':len(old),'接片秒数':30}
 (folder/'交付核验.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
 print('PASS',report['逐帧对比'])
if __name__=='__main__':
 if 'verify' not in sys.argv:encode()
 validate()
