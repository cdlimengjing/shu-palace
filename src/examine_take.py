"""Measure per-frame exposure, temporal discontinuity and chroma failures."""
import cv2,numpy as np,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cv2.setNumThreads(2)
def scan(folder):
 files=sorted((root/folder).glob('*.png'))
 results=[];prev=None;frame0=None
 for p in files:
  q=cv2.imread(str(p),cv2.IMREAD_REDUCED_COLOR_2)
  if q is None or min(q.shape[:2])<170:raise ValueError(p.name)
  im=cv2.resize(q,(384,216),interpolation=cv2.INTER_AREA)
  y=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
  b,g,r=cv2.split(im)
  if frame0 is None:frame0=y
  if prev is None:prev=y
  d=cv2.absdiff(y,prev)
  result=dict(frame=int(p.stem),mean=round(float(y.mean()),4),change=round(float(d.mean()),5),fromFirst=round(float(cv2.absdiff(y,frame0).mean()),4),black=int((y<4).sum()),hot=int((y>252).sum()),pink=int(((r>135)&(g<74)&(b>171)).sum()),shape=list(q.shape[:2]))
  results.append(result);prev=y
 out=root/'work'/('check-'+folder.replace('/','_')+'.json')
 out.write_text(json.dumps(results),encoding='utf8')
 num=[i['change'] for i in results[1:]]
 black=np.diff([r['black'] for r in results])
 k=max(range(len(num)),key=lambda i:num[i])
 print(folder,len(files),'mean range',*[round(fn(t['mean'] for t in results),2) for fn in (min,max)],'pink',max(r['pink'] for r in results),'new black',np.abs(black).max(),'at',results[np.abs(black).argmax()+1]['frame'],'max delta',num[k],'at',results[k+1]['frame'],'median delta',round(np.median(num),3),'duplicates',[t['frame'] for t in results[1:] if t['change']==0],flush=True)
 return results
if __name__=='__main__':
 for folder in sys.argv[1:]:scan(folder)
