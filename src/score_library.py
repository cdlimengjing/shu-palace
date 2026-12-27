import json,urllib.request,urllib.parse,pathlib,hashlib,concurrent.futures,time
base=pathlib.Path('work/flipbook')
assert (base/'VSCO.LICENSE').read_text().startswith('CC0')
repo=json.load(open(base/'orch.json'))
files={}
for i,(pattern,keys) in enumerate([
('MOHorn_sus_{}_v3_1','D2 A2 C3 F2'),('tenortbn_sus_{}_v3_1','F1 A#1 D2 F2'),('Sum_SHTrumpet_sus_{}_v3_rr1','C3 G3 A#3 D4'),
('spic_{}_v2_RR1','C1 E1 G1 B1 D2 F2 A2 C3'),('susvib_{}_v3_1','C1 G1 D2 F2 A2'),
('VlnEns_Spic_{}_v2_rr1','A2 D3 A3 C4 E4 G4'),('VlnEns_susVib_{}_v2','G2 B2 D3 A3 C4 E4 G4 B4'),
('KSHarp_{}_mf','D2 A2 E3 G3 D4 A4 E5 G5'),('LDFlute_susvib_{}_v1_1','A3 C4 E4 A4 C5'),
('{}','bdrum_fff_1 bdrum3_fff_1 bdrum_muted_ff_1 EthnicLargeMallet_hit_ff_1 EthnicLargeMallet_hit_ff_2 snare3_f_1 snare3_f_2 snare3_fff_1 crash_hit_ff_loose gong_hit_ff')]):
 for key in keys.split():
  e=next(v for v in repo['tree'] if v['path'].endswith('/'+pattern.format(key)+'.wav'))
  files[str(i)+'-'+key]=e
(base/'samples').mkdir(exist_ok=True)
json.dump(files,open(base/'samples/index.json','w'),indent=2)
def fetch(pair):
 k,v=pair
 file=base/'samples'/(k+'.wav')
 if file.exists():return
 for j in range(4):
  try:
   d=urllib.request.urlopen('https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'+urllib.parse.quote(v['path']),timeout=22).read()
   assert hashlib.sha1(('blob %d\0'%len(d)).encode()+d).hexdigest()==v['sha']
   file.write_bytes(d);print(k,len(d),flush=True);return
  except Exception as exc:print(k,str(exc),flush=True);time.sleep(j+1)
with concurrent.futures.ThreadPoolExecutor(7) as ex:list(ex.map(fetch,files.items()))
print('done',len(list((base/'samples').glob('*.wav'))),len(files))
