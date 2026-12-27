"""Verify the assembled MP4 and the contact-specific replacements. Frame numbers are 1-based."""
from timeline import ROOT,CUT
from pathlib import Path
import numpy as np,subprocess as sp,sys,json,hashlib,os
os.chdir(ROOT)
target=ROOT/'阶段交付/锦城雨歇·完整版'
w=ROOT/'work/repair5'
prefix='锦城雨歇·明代成都蜀王府·第五版·'
baseline=target/(prefix+'1080P.mp4')
new=target/(prefix+'动作修订·1080P.mp4')
def filehash(f):
 with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def load(path):return json.loads(Path(path).read_bytes())
def review(movie):
 archive=load(ROOT/'records'/(movie.stem+'-print.json'))
 digest=filehash(movie)
 assert archive['hash']==digest and len(archive['sources'])==3600
 audio=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),'-map','0:a:0','-c:a','pcm_s24le','-f','hash','-']).strip().decode()
 decoder=sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(movie),'-an','-vf','scale=384:216:flags=area,format=gray','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
 summary={}
 for s in CUT:
  prev=None;dif=[];bright=[]
  for n in range(1,s.size+1):
   gray=np.frombuffer(decoder.stdout.read(384*216),np.uint8).astype('i2')
   assert len(gray)==384*216
   bright.append(float(gray.mean()))
   if prev is not None:dif.append(float(np.abs(gray-prev).mean()))
   prev=gray
  vals=np.array(dif)
  jumps=np.abs(np.diff(bright))
  p=int(np.argmax(jumps));q=int(vals.argmax())
  summary[s.key]=dict(n=s.size,identical=int(sum(vals==0.)),brightest_step=round(float(jumps[p]),3),step_frame=p+2,
      mean_difference=round(float(vals.mean()),3),largest_difference=round(float(vals[q]),3),peak_frame=q+2)
 assert not decoder.stdout.read(1) and decoder.wait()==0
 print('MP4',movie.name,digest,audio)
 print('brightness',sorted([(v['brightest_step'],k,v['step_frame']) for k,v in summary.items()],reverse=True)[:6])
 print('identical',[(k,v['identical']) for k,v in summary.items() if v['identical']])
 print('largest vs median',sorted([(round(v['largest_difference']/max(.01,v['mean_difference']),2),k,v['peak_frame']) for k,v in summary.items()],reverse=True)[:6])
 return dict(sha256=digest,audio=audio,shots=summary)
if 'baseline' in sys.argv:
 data=review(baseline)
 assert data['sha256']=='ea7fb7ab9c455914ebe85a637dad62952adc9a032d62555d8338e1503d014688'
 (w/'original-scan.json').write_text(json.dumps(data,indent=2))
 sys.exit(0)
old=load(w/'original-scan.json')
assert filehash(baseline)==old['sha256']
data=review(new)
assert old['audio']==data['audio']
assert data['sha256']==load(target/'第五版·动作修订·检查.json')['sha256']
newhashes,oldhashes=(load(ROOT/'records'/(f.stem+'-print.json'))['sources'] for f in (new,baseline))
changed={}
assert len(newhashes)==len(oldhashes)==3600
for s in CUT:
 r=range(s.start-1,s.end)
 different=sum(newhashes[j]!=oldhashes[j] for j in r)
 if different:changed[s.key]=different
 if s.key in 'fruit craft lion side courtyard column main8 library servants terrace'.split():
  assert different==s.size,(s.key,different)
  for n,j in enumerate(r,1):
   assert newhashes[j]==filehash(w/'print'/s.key/('%04d.png'%n)),(s.key,n)
 else:assert different==0
print('confirmed replacements',changed,sum(changed.values()))
assert len(changed)==10 and sum(changed.values())==1104
audit=load(w/'validation.json')
assert not audit['exceptions'] and audit['total']==2448
for k in ('servants','side'):
 rows=load(w/'grounded'/k/'after.json')
 assert not rows['bad']
assert not any(dict(json.loads(line) for line in (w/'grip-lift/servants/body.jsonl').read_text('utf8').splitlines()).values())
assert not load(w/'lion-qa/crowd.json')['hits']
data.update(changed=changed,original=old['sha256'],contacts=audit,audio_matches=True)
(w/'release-scan.json').write_text(json.dumps(data,indent=2))
print('verified',data['shots']['fruit'],old['shots']['fruit'])
