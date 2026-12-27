"""Local resumable printer, Python 3.11+. Keep only complete 4K RGB PNGs.
Each shot has a new Blender process. Set BLENDER_EXE to override the executable.
No installation or network operations. Do not start two printers for the same output."""
import os, sys, subprocess, time, struct, json, hashlib, zlib, shutil, datetime
from pathlib import Path
from argparse import ArgumentParser
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def stamp(msg):
 print(time.strftime('%Y-%m-%dT%H:%M:%S'),msg,flush=True)
def checksum(filepath):
 with open(filepath,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def valid(path,w=3840,full=False):
 if not path.is_file() or path.stat().st_size<20000:return False
 try:
  with path.open('rb') as f:
   head=f.read(29)
   if head[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',head[16:24])!=(w,w*9//16) or head[24:26]!=bytes((8,2)):return False
   f.seek(-12,2)
   if f.read()!=b'\x00\x00\x00\x00IEND\xaeB\x60\x82':return False
   if not full:return True
   f.seek(8)
   while True:
    n=struct.unpack('>I',f.read(4))[0]
    if n>1<<28:return False
    c=f.read(n+4)
    if zlib.crc32(c)!=struct.unpack('>I',f.read(4))[0]:return False
    if c[:4]==b'IEND':return True
 except (IOError,OSError,struct.error):return False
def ranges(todo):
 i=0
 while i<len(todo):
  j=i+1
  while j<len(todo) and todo[j]==todo[j-1]+1:j+=1
  yield str(todo[i])+(':'+str(todo[j-1]+1) if j-i>1 else '')
  i=j
def main():
 ap=ArgumentParser()
 ap.add_argument('--shots',default='1,2,3,4,5,6,7,8,9,10,11,12');ap.add_argument('--width',type=int,default=3840)
 ap.add_argument('--samples',type=int);ap.add_argument('--first',type=int,default=1);ap.add_argument('--last',type=int,default=1440)
 ap.add_argument('--scene',default='JinCheng.blend');ap.add_argument('--output',default='frames')
 ap.add_argument('--extended',action='store_true',help='Use the revised city and crowds for the final aerial shot, with the original camera and clock')
 ap.add_argument('--blender',default=os.getenv('BLENDER_EXE') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
 cfg=ap.parse_args()
 assert cfg.width%16==0 and 1<=cfg.first<=cfg.last<=1440
 shots=list(map(int,cfg.shots.split(',')));assert set(shots)<=set(range(1,13))
 points=[round(row[0]*24)+1 for row in json.loads(Path('records/shots.json').read_bytes())]+[1441]
 spp=[32,28,32,32,32,32,38,36,40,37,32,30]
 folder=Path(cfg.output);folder.mkdir(parents=True,exist_ok=True)
 logroot=Path('work/print')/folder.name;logroot.mkdir(exist_ok=True,parents=True)
 hashes={f:checksum(f) for f in [cfg.scene,'src/render.py','src/budget.py','src/print_film.py','src/expose.py']}
 if cfg.extended and (shots!=[12] or cfg.output!='frames'):raise ValueError('extended mode requires --shots 12 and original directory')
 meta=dict(start=datetime.datetime.now().isoformat(),width=cfg.width,engine='Cycles',spp=spp,hashes=hashes,frameRanges=points,shots=shots)
 stamp(meta)
 logn=logroot/(time.strftime('run-%Y-%m-%d-%H%M%S')+'.json')
 done=[];meta['runs']=done;logn.write_text(json.dumps(meta,indent=1))
 for shot in shots:
  t0=time.perf_counter()
  frames=list(range(max(points[shot-1],cfg.first),min(points[shot],cfg.last+1)))
  path=lambda f:folder/('%04d.png'%f)
  wait=[f for f in frames if not valid(path(f),cfg.width,True)]
  if not wait:stamp('skip %d (%d complete)'%(shot,len(frames)));continue
  if shutil.disk_usage(folder).free<4*1024**3:raise RuntimeError('Low disk space')
  for attempt in range(3):
   if not wait:break
   for f in wait:
    if path(f).exists():
     src=path(f);dst=logroot/('damaged-%d-%s'%(time.time_ns(),src.name));src.replace(dst)
   opts=['oidn','mb']
   if attempt>=2:opts+=['texlim']
   n=cfg.samples or spp[shot-1]
   args=[cfg.blender,'-b','-noaudio','--factory-startup','--disable-autoexec',cfg.scene,'--python-exit-code','1','-P','src/render.py','--',str(folder),str(cfg.width),str(n),*ranges(wait),*opts]
   if cfg.extended:
    args=[cfg.blender,'-b','-noaudio','--factory-startup','--disable-autoexec',cfg.scene,'--python-exit-code','1','-P','src/expose.py','--','frames',str(cfg.width),str(n),'main12','slice',','.join(str(i-1248) for i in wait),*opts]
   log=logroot/('S%02d_%s.log'%(shot,time.strftime('%Y%m%d-%H%M%S')))
   stamp(f'START #{shot} frames={len(wait)} first={wait[0]} last={wait[-1]} spp={n} log={log}')
   start=time.perf_counter()
   with log.open('wb') as out:
    p=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONIOENCODING='utf-8'))
   remain=[f for f in wait if not valid(path(f),cfg.width,True)]
   info=dict(shot=shot,code=p.returncode,seconds=round(time.perf_counter()-start,3),frames=len(wait)-len(remain),spp=n,options=opts,missing=remain,log=log.name)
   done.append(info);logn.write_text(json.dumps(meta,indent=1))
   stamp(info);wait=remain
   if wait:time.sleep(7)
  if wait:raise RuntimeError(f'unfinished shot {shot} frames {wait!r}')
  stamp(f'END #{shot} elapsed={int(time.perf_counter()-t0)}')
 stamp('PRINT_DONE')
if __name__=='__main__':main()
