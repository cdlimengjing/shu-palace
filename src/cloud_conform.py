raise RuntimeError("Historical cloud code for review only. No billing or execution from archive.")
"""Transfer only verified, named, whole takes BEFORE the local printer reaches them.
A single same-volume directory rename avoids partially visible takes. Never overwrite.
"""
from pathlib import Path
import json,sys,os,hashlib,argparse,time
from timeline import ROOT,INDEX,EXTRA
from print_film import valid,checksum
os.chdir(ROOT)
work=ROOT/'work/cloud'
def hashes():
 results={}
 for file in (work/'bounds').glob('*.ndjson'):
  for row in file.read_text(encoding='utf8').splitlines():
   d=json.loads(row)
   index=(d['key'],d['frame'])
   if index in results and results[index]['sha256']!=d['sha256']:raise ValueError(index)
   results[index]=d
 return results
def present(k):
 seq=INDEX[k]
 return [i for i in range(1,seq.size+1) if valid(work/k/f'{i:04d}.png',2560)]
def check(k,save=False):
 assert k in {s.key for s in EXTRA}
 table=hashes()
 seq=INDEX[k]
 cur=work/k
 seen=present(k)
 missing=[i for i in range(1,seq.size+1) if i not in seen]
 if seen:print(k,len(seen),'/',seq.size,'first missing',missing[:3])
 if not save:return
 if missing:raise ValueError(k+' incomplete')
 for i in seen:
  f=cur/('%04d.png'%i)
  if not valid(f,2560,True) or checksum(f)!=table[(k,i)]['sha256']:raise ValueError(f)
 if set(x.name for x in cur.iterdir())!={f'{i:04d}.png' for i in seen}:raise RuntimeError('extra files')
 dest=ROOT/'extra'/k
 if dest.exists() or (' START '+k+' frames=') in (ROOT/'work/second.log').read_text(encoding='utf8'):raise RuntimeError('Local already started '+k)
 assert cur.resolve().parent==work.resolve() and dest.resolve().parent==(ROOT/'extra').resolve()
 if cur.stat().st_dev!=dest.parent.stat().st_dev:raise RuntimeError('same filesystem only')
 cur.rename(dest)
 print(time.strftime('%Y-%m-%d %H:%M:%S'),k,'verified and adopted',len(seen),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--adopt',nargs='+',choices=[s.key for s in EXTRA])
 a=ap.parse_args()
 for k in a.adopt or [s.key for s in EXTRA]:check(k,bool(a.adopt))
