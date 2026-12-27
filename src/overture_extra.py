import json,urllib.parse,urllib.request,hashlib,concurrent.futures
from pathlib import Path
src=Path('work/flipbook');folder=Path('work/overture/ensemble');folder.mkdir(exist_ok=True)
assert (src/'VSCO.LICENSE').read_text().startswith('CC0')
lib=json.loads((src/'orch.json').read_bytes())['tree']
notes={}
for i,fmt,keys in [(10,'Tuba3_sus_{}_v3_rr1_Mid','A#0 D#1 F1 A#1 D2'),(11,'BKCtbss_SusNV_{}_v3_rr1','A#0 C1 D1 F#0 E0'),(12,'Violas_trem_{}_v2_rr1','C2 G2 D3 A3'),(13,'MOHorn_stac_{}_v3_rr1','A#1 D2 A2 C3'),(9,'{}','Timpani1_Hit_v3_rr1_Sum Timpani2_Hit_v4_rr1_Sum Timpani4_Hit_v4_rr1_Sum EthnicLargeSticks_hit_fff_1 EthnicLargeSticks_hit_f_2 crash_hit_ff_tight claves_mf_2 maraca2 tambourine_down_3 slapstick1 tenor_fff_1 tenor_fff_2')]:
 for k in keys.split():
  p=next((x for x in lib if x['path'].endswith('/'+fmt.format(k)+'.wav')),None)
  if p:notes[str(i)+'-'+k]=p
(folder/'index.json').write_text(json.dumps(notes,indent=2))
def load(v):
 name,info=v
 p=folder/(name+'.wav')
 if p.exists():return True
 try:
  url='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'+urllib.parse.quote(info['path'])
  data=urllib.request.urlopen(url,timeout=18).read()
  assert hashlib.sha1(('blob %d\0'%len(data)).encode()+data).hexdigest()==info['sha']
  p.write_bytes(data);return True
 except Exception as e:print(name,str(e));return False
with concurrent.futures.ThreadPoolExecutor(7) as ex:print(sum(ex.map(load,notes.items())),len(notes))
