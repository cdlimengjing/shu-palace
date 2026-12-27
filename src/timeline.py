"""Edit decisions. All frame ranges here are one-based, both endpoints included.
One source clock stores the rain, bodies and cloth. The cut has its own continuous 24 Hz clock."""
import json,re
from pathlib import Path
from dataclasses import dataclass
ROOT=Path(__file__).resolve().parents[1]
FPS=24
STEM='锦城雨歇'
TITLE='锦城雨歇 · 明代成都蜀王府'
PRIMARY={'pool','servants'} | {'main'+str(n) for n in (2,3,4,5,6,7,8,9,12)}
RECORD=ROOT/'records/replacements.json'
REPLACED=json.loads(RECORD.read_bytes()) if RECORD.exists() else {}
if not isinstance(REPLACED,dict) or any(not isinstance(folder,str) or not re.fullmatch(r'[a-zA-Z0-9]+',k) or not re.fullmatch(r'retakes/(?:v[2-9][0-9]?/)?'+k,folder) for k,folder in REPLACED.items()):
 raise ValueError('Invalid replacement path')
@dataclass(frozen=True)
class Shot:
 seq:int
 key:str
 label:str
 size:int
 start:int
 clock:int
 src:int
 setup:str
 @property
 def base(self):return self.key in PRIMARY
 @property
 def replaced(self):return self.key in REPLACED
 @property
 def folder(self):return REPLACED.get(self.key,'frames' if self.base else 'extra/'+self.key)
 @property
 def width(self):return 3840 if self.base and not self.replaced else 2560
 @property
 def offset(self):return self.clock-1 if self.base and not self.replaced else 0
 def path(self,i):
  assert 1<=i<=self.size
  return ROOT/self.folder/f'{i+self.offset:04d}.png'
 @property
 def end(self):return self.start+self.size-1
 @property
 def seconds(self):return self.size/FPS
 def record(self):
  return dict(sequence=self.seq,key=self.key,label=self.label,start=self.start,end=self.end,duration=self.seconds,clock=self.clock,
      source=self.src,setup=self.setup,folder=self.folder,offset=self.offset,width=self.width,category='重拍' if self.replaced else '主体' if self.base else '补拍')
def read_cut():
 data=json.loads((ROOT/'records/takes.json').read_bytes())
 cut=[];f=1
 for k,(key,name,n,first,src,*camera) in enumerate(data,1):
  cut.append(Shot(k,key,name,n,f,first,src,camera[-1] if camera else 'principal'))
  f+=n
 assert len(cut)==len({s.key for s in cut})==30 and f==3601
 assert len({s.path(i) for s in cut for i in range(1,s.size+1)})==3600
 return cut
CUT=read_cut()
INDEX={s.key:s for s in CUT}
EXTRA=[s for s in CUT if not s.base]
assert set(REPLACED)<=set(INDEX)
def tc(f):
 a,b=divmod(f-1,FPS);m,s=divmod(a,60)
 return f'{m:02d}:{s:02d}:{b:02d}'
def publish():
 rows=[dict(s.record(),timecode=tc(s.start),out_exclusive=tc(s.end+1)) for s in CUT]
 (ROOT/'records/cut.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
 page=ROOT/'进度看图.html'
 if (ROOT/'src/plates.html').exists():
  src=(ROOT/'src/plates.html').read_text(encoding='utf8')
  audience=[]
  for s,r in zip(CUT,rows):
   prev=dict(folder='frames' if s.base else 'extra/'+s.key,offset=(s.clock-1 if s.base else 0)) if s.replaced else None
   audience.append(dict(r,previous=prev))
  if '// START CUT' in src:
   page.write_text(src.split('// START CUT')[0]+'// START CUT\nconst cut='+json.dumps(audience,ensure_ascii=False,separators=(',',':'))+'\n// END CUT'+src.split('// END CUT')[-1],encoding='utf8')
 print(len(rows),'shots;',sum(s.size for s in CUT if s.width==3840),'4K,',sum(s.size for s in CUT if s.width==2560),'QHD,',len(REPLACED),'replaced. Duration',tc(CUT[-1].end+1))
if __name__=='__main__':publish()
