"""Resumable second unit. Run after print_film.py has released the GPU.
All primary files and all takes are verified against the cut before editing.
python src/second_unit.py --keys street bridge --width 2560 --samples 26
python src/second_unit.py --verify
python src/second_unit.py --test-design   # confirm cut mapping and printer recovery
"""
import os, sys, json, time, datetime, subprocess, shutil, struct, zlib
from pathlib import Path
from argparse import ArgumentParser
from print_film import valid,checksum,stamp
from timeline import ROOT,CUT,INDEX,EXTRA
os.chdir(ROOT)
def details(path,crc=True):
 if not path.exists():return 0
 try:
  with path.open('rb') as b:
   b.seek(16);w=struct.unpack('>I',b.read(4))[0]
  if w not in [2560,3840] or not valid(path,w,crc):return 0
  return w
 except (OSError,struct.error):return 0
def summary(crc=False,shots=CUT):
 done=0;res={};missing={}
 for s in shots:
  validn=[details(s.path(i),crc) for i in range(1,s.size+1)]
  if crc and any(v and v!=s.width for v in validn):raise ValueError(('width',s.key,s.width,set(validn)))
  for w in sorted(set(validn)):
   if not w:continue
   count=validn.count(w);done+=count;res[w]=res.get(w,0)+count
  todo=[i+1 for i,k in enumerate(validn) if not k]
  if todo:missing[s.key]=todo
  stamp(f'{s.key} {s.size-len(todo)}/{s.size} {set(validn)}')
 stamp(f'{done} / {sum(s.size for s in shots)} {res}')
 if crc:
  (ROOT/'work/verified.json').write_text(json.dumps(dict(done=done,resolution=res,errors=missing),indent=1))
 return missing
def run():
 ap=ArgumentParser()
 ap.add_argument('--keys',nargs='+',choices=[s.key for s in EXTRA])
 ap.add_argument('--scene',default='JinCheng-150.blend')
 ap.add_argument('--width',type=int,default=2560,choices=[2560,3840])
 ap.add_argument('--samples',type=int)
 ap.add_argument('--limit',type=int)
 ap.add_argument('--still',action='store_true',help='Use only the first, middle and last for qualification')
 ap.add_argument('--verify',action='store_true')
 ap.add_argument('--status',action='store_true')
 ap.add_argument('--test-design',action='store_true')
 ap.add_argument('--directory',default='extra')
 ap.add_argument('--economy',action='store_true')
 ap.add_argument('--no-blur',action='store_true')
 ap.add_argument('--texlim',action='store_true')
 ap.add_argument('--blender',default=os.getenv('BLENDER_EXE') or shutil.which('blender') or r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
 args=ap.parse_args()
 shots=[INDEX[k] for k in args.keys] if args.keys else EXTRA
 if args.verify or args.status:
  missing=summary(args.verify,shots if args.keys else CUT)
  return int(bool(args.verify and missing))
 if args.test_design:
  for key,i,prior in (('main3',120,'frames/0360.png'),('servants',60,'frames/1188.png'),('library',144,'extra/library/0144.png')):
   shot=INDEX[key];expected=f'{shot.folder}/{i:04d}.png' if shot.replaced else prior
   assert shot.path(i).relative_to(ROOT).as_posix()==expected
  assert sum(s.size for s in EXTRA)==2292
  import tempfile
  with tempfile.TemporaryDirectory(dir='work') as td:
   p=Path(td)/'test.png';src=ROOT/'frames/0133.png';a=bytearray(src.read_bytes())
   p.write_bytes(a);assert details(p,True)==3840
   a[-15000]^=1;p.write_bytes(a);assert details(p,True)==0
   p.write_bytes(a[:-4096]);assert details(p,False)==0
  print('test cut and CRC passed');return 0
 # Retain source frames of different resolution and never overwrite them.
 dst=Path(args.directory).resolve()
 if ROOT not in dst.parents or dst==ROOT/'frames':raise ValueError('choose extra or a proof folder')
 dst.mkdir(exist_ok=True,parents=True)
 logdir=ROOT/'work/print'/dst.name;logdir.mkdir(parents=True,exist_ok=True)
 tag=time.strftime('run-%Y%m%d-%H%M%S')
 hashes={str(f):checksum(f) for f in [args.scene,'src/expose.py','src/puddles.py','src/streetlife.py','src/budget.py','src/second_unit.py','records/takes.json','records/cut.json']}
 logjson=logdir/(tag+'.json')
 runs=[]
 record=dict(time=datetime.datetime.now().isoformat(),sha256=hashes,options=vars(args),takes=[s.key for s in shots],runs=runs)
 logjson.write_text(json.dumps(record,indent=1))
 stamp('printing '+str(record['takes']))
 for s in shots:
  k=s.key;folder=dst/k;folder.mkdir(exist_ok=True,parents=True)
  goal=list(range(1,min(args.limit or s.size,s.size)+1)) if not args.still else [1,s.size//2,s.size]
  paths={i:folder/('%04d.png'%i) for i in goal}
  check={i:details(f) for i,f in paths.items()}
  remain=[i for i in goal if not check[i]]
  if not remain:stamp(f'SKIP {k} complete');continue
  if any(w and w!=args.width for w in check.values()):raise RuntimeError(f'{k}: mixed width, use --width matching existing frames or a new folder')
  samples=args.samples or {'food':32,'bank':26,'interior':34,'col':28,'park':28,'sky':24,'street':24}.get(s.setup,26)
  for attempt in range(3):
   if shutil.disk_usage(folder).free<4*1024**3:raise RuntimeError('Low disk space')
   for i in remain:
    if paths[i].exists():paths[i].replace(logdir/f'damaged-{k}-{i}-{time.time_ns()}.png')
   opts=[]
   if args.texlim or attempt>=1:opts.append('texlim')
   if args.economy or attempt>=2:opts.append('economy')
   if args.no_blur:opts.append('static')
   params=[args.blender,'-b','-noaudio','--factory-startup','--disable-autoexec',args.scene,'--python-exit-code','1','-P','src/expose.py','--',args.directory,str(args.width),str(samples),k,'slice',','.join(map(str,remain)),*opts]
   log=logdir/f'{k}_{time.strftime("%Y%m%d-%H%M%S")}_{attempt}.log'
   stamp(f'START {k} frames={len(remain)} spp={samples} options={opts} log={log.name}')
   start=time.perf_counter()
   with log.open('wb') as stream:proc=subprocess.run(params,stdout=stream,stderr=subprocess.STDOUT,env=dict(os.environ,PYTHONIOENCODING='utf-8'))
   end=time.perf_counter();pending=[i for i in remain if not valid(paths[i],args.width,True)]
   info=dict(key=k,code=proc.returncode,seconds=round(end-start,2),number=len(remain)-len(pending),width=args.width,spp=samples,options=opts,log=log.name,missing=pending)
   runs.append(info);logjson.write_text(json.dumps(record,indent=1));stamp(info);remain=pending
   if not remain:break
  if remain:raise RuntimeError(f'{k} incomplete {remain}')
  stamp(f'END {k}')
 stamp('SECOND_UNIT_DONE')
 return 0
if __name__=='__main__':sys.exit(run())
