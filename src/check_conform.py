"""Compare Blender VSE output to the rendered PNGs. Source 4K uses Blender's own reconstruction filter."""
from timeline import ROOT
import sys,json,cv2,numpy as np
from pathlib import Path
def img(p):
 x=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
 assert x is not None,p
 return x
draft='draft' in sys.argv
base=ROOT/'work'/('vse-draft' if draft else 'vse-verify')
data=json.loads((base/'conform.json').read_bytes())
total=[]
for f,p in data['printed'].items():
 a=img(base/f'{int(f):04d}.png')
 b=img(ROOT/p);width=b.shape[1]
 assert a.shape==(1440,2560,3) and width in (2560,3840)
 if width==3840:b=cv2.resize(b,(2560,1440),interpolation=cv2.INTER_LINEAR)
 d=cv2.absdiff(a,b)
 m=d.mean();hi=np.percentile(d,99)
 assert m<(.65 if width==2560 else 3.4) and hi<(3 if width==2560 else 29),(f,p,m,hi)
 total.append(dict(frame=int(f),mean_abs_difference=round(m,4),p99=float(hi),source_width=width))
print('MATCHED',len(total),'prints',max(t['mean_abs_difference'] for t in total),'max mean channel difference')
data['comparison']=total
path=base/'match.json' if draft else ROOT/'records/vse.json'
path.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
