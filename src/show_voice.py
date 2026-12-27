from pathlib import Path
import sys,wave,os,json,hashlib
import numpy as np
root=Path(__file__).resolve().parents[1]
stage=root/'work/modelshow'
home=stage/'speech'
sys.path.insert(0,str(home/'python'))
import sherpa_onnx as sh
os.chdir(home/'kokoro-int8-multi-lang-v1_0')
def init():
 model=sh.OfflineTtsKokoroModelConfig(model='model.int8.onnx',voices='voices.bin',tokens='tokens.txt',lexicon='lexicon-zh.txt')
 cfg=sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(kokoro=model,num_threads=4,debug=False,provider='cpu'),max_num_sentences=1)
 assert cfg.validate()
 return sh.OfflineTts(cfg)
def utter(tts,txt,sid=52,speed=1.):
 clip=tts.generate(txt,sid=sid,speed=speed)
 x=np.array(clip.samples,'f')
 p=np.flatnonzero(np.abs(x)>.008)
 assert len(p)>500,(txt,x.shape)
 x=x[max(0,p[0]-1650):p[-1]+2520].copy()
 x[:192]*=np.linspace(0,1,192)
 x[-640:]*=np.linspace(1,0,640)
 return x,clip.sample_rate
def save(name,x,sr):
 with wave.open(str(home/name),'wb') as f:
  f.setparams((1,2,sr,0,'NONE','NONE'))
  f.writeframes(np.clip(x*32767,-32767,32767).astype('<i2').tobytes())
if __name__=='__main__':
 tts=init()
 if 'probe' in sys.argv:
  a=[]
  for sid in [52,49,48,50]:
   x,sr=utter(tts,'走过金水河，沿着中轴线，就能看见承运殿。',sid)
   print(sid,len(x)/sr,sr,flush=True)
   a.extend([x*.8/max(np.abs(x)),np.zeros(int(.38*sr))])
  save('voices.wav',np.concatenate(a),sr)
 else:
  lines=[[0.21,3.94,"万历年间，成都的蜀王府是什么模样？"],[4.15,8.8,"按四川总志的记载，从金水河往北，依次排布殿宇。"],[9.18,13.87,"承运殿面阔十一间。先立柱，再架梁，最后铺瓦。"],[14.18,17.77,"殿前留出通道，两旁添上花台。"],[18.38,22.82,"屋檐下，圆的是瓦当，尖的叫滴水。"],[23.32,26.58,"雨水顺着瓦沟，汇到尖端。"],[27.25,31.83,"承运殿三个字，是我们从右往左重新拟写的。"],[32.32,35.7,"把笔画做成立体，金字就有了影子。"],[36.25,40.74,"地方志记载，桥的南边有两尊石狮。"],[41.18,44.55,"让驮马走过，就能看出石狮有多高。"],[45.24,49.7,"陶器铺里，我们逐帧检查指尖和碗壁的距离。"],[50.12,53.82,"碗底碰到桌面，手指才松开。"],[54.17,57.78,"柱脚常年受潮，掉漆也更明显。"],[58.29,62.83,"这棵样树有五百多条分枝，都由程序生成。"],[63.07,66.85,"树冠高低错落，柳枝垂向水面。"],[67.32,71.82,"鸭子划水时，脚掌张开，收脚时再合拢。"],[72.18,75.72,"鸭群游过，身后拖出一道道水纹。"],[76.15,80.8,"府外的金水河，我们模拟了水流绕过桥墩的过程。"],[81.11,85.51,"桥孔下的浮叶漂得快，桥墩后面，慢得多。"],[86.14,89.51,"这就是我们眼中的，明代蜀王府。"]]
  stats=[]
  for i,(a,b,txt) in enumerate(lines):
   sid=49
   pace=1.02 if i in [1,2,3,4,6,7,9,10,12,13,14,15,17] else .943
   name='narr'+hashlib.sha256((txt+str(sid)+str(pace)).encode()).hexdigest()[:12]+'.wav'
   if not (home/name).exists():
    x,sr=utter(tts,txt,sid,pace)
    save(name,x*.86/np.max(np.abs(x)),sr)
   with wave.open(str(home/name),'rb') as f:dur=f.getnframes()/f.getframerate()
   stats.append(dict(id=i,txt=txt,a=a,b=b,file=name,dur=dur,sid=sid))
   print(i,round(dur,2),round(dur/(b-a),2),txt,flush=True)
  (home/'speech.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),encoding='utf8')
