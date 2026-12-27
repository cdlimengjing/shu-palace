"""Preserve original backgrounds and indistinguishable distant crowd. Never flatten video or grade twice."""
from independent_master import *
keys='main2 east rear main12 main3 main4 gate main7 bracket painting throne main9 park pool main5 main6'.split()
assert not set(contact)&set(keys)
manifest=json.loads((logs/'reuse.json').read_bytes()) if (logs/'reuse.json').exists() else {}
for k in keys:
 if k in manifest and len(scan(k))==INDEX[k].size:continue
 src=ROOT/'work/cast5'/('wide' if k in aerial else 'film')/k
 dst=frames/k
 dst.mkdir(exist_ok=True,parents=True)
 manifest[k]=dict(source=str(src),frames=INDEX[k].size,hashes=[])
 for i in range(1,INDEX[k].size+1):
  p=frame(k,i)
  donor=src/p.name
  assert valid(donor,1920,True),donor
  if not p.exists():
   temp=p.with_suffix('.copying')
   shutil.copyfile(donor,temp)
   assert valid(temp,1920,True)
   temp.rename(p)
  sha=checksum(donor)
  assert sha==checksum(p)
  manifest[k]['hashes'].append(sha)
 write(logs/'reuse.json',manifest)
 print(k,INDEX[k].size,flush=True)
print('Verified',len(keys),sum(INDEX[k].size for k in keys))

