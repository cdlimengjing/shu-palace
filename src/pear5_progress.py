"""Publish the newly written shot to the local viewer. Never interrupt a render."""
from pathlib import Path
import json,time,os
def publish():
 root=Path(__file__).resolve().parents[1]
 work=root/'work/cast5';q=work/'queue'
 data=json.loads((root/'records/cut.json').read_bytes())
 rows=[];latest=0;current=None
 for shot in data:
  k=shot['key'];n=shot['end']-shot['start']+1
  folder=work/('wide' if k in ('street','main2','east','main12','rear') else 'film')/k
  paths=[]
  if folder.exists():
   with os.scandir(folder) as entries:
    for entry in entries:
     name=entry.name
     if len(name)!=8 or not name.endswith('.png') or not name[:4].isdigit() or not 1<=int(name[:4])<=n:continue
     st=entry.stat()
     if st.st_size<20000:continue
     paths.append((st.st_mtime,int(name[:4])))
  paths.sort()
  img=None
  if paths:
   stamp,num=paths[-1]
   img=(folder/f'{num:04d}.png').relative_to(root).as_posix()
   if stamp>latest:latest=stamp;current=k
  rows.append([k,shot['label'],n,len(paths),img])
 state=dict(time=time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(latest)),current=current,rows=rows)
 path=q/'progress.js';tmp=path.with_suffix('.tmpjs')
 tmp.write_text('window.shu='+json.dumps(state,ensure_ascii=False)+';',encoding='utf8')
 tmp.replace(path)
try:publish()
except Exception as error:print('VIEWER',error,flush=True)

