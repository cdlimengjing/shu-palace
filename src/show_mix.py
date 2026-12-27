"""Match the highlight reel to the original 24fps foley, then lay in
the on-device Chinese narration. All edits use integer sample ranges."""
from pathlib import Path
import json,math,sys,subprocess,wave,os,hashlib
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root)
stage=root/'work/modelshow';voice=stage/'speech';mix=root/'work/mixK'
SR=48000;N=SR*90
ff=sys.argv[1]
def r24(f):
 with wave.open(str(f),'rb') as src:
  assert src.getnchannels()==2 and src.getframerate()==SR and src.getsampwidth()==3
  v=np.frombuffer(src.readframes(src.getnframes()),np.uint8).reshape(-1,3)
  a=(v[:,2].astype('i4')<<24)|(v[:,1].astype('i4')<<16)|(v[:,0].astype('i4')<<8)
  return (a.astype('f')/np.float32(2147483648)).reshape(-1,2)
def write(f,x):
 with wave.open(str(f),'wb') as out:
  out.setparams((2,3,SR,0,'NONE','NONE'))
  out.writeframes(np.round(np.clip(x,-.9999,.9999)*8388607).astype('<i4').view('u1').reshape(-1,4)[:,:3].copy().tobytes())
def curve(n):return np.sin(np.linspace(0,np.pi*.5,n,dtype='f'))**2
def env(a,b):
 w=np.ones(a,'f');b=min(a//2,b)
 w[:b]=curve(b);w[-b:]=w[:b][::-1];return w
def stat(x):return [round(float(20*np.log10(max(1e-8,y))),2) for y in (np.sqrt(np.mean(x*x)),np.abs(x).max())]
def mult(s):return 10**(s/20)
def mono_to_dual(x,pan):
 return x[:,None]*np.array([math.sqrt(1.-pan),math.sqrt(1.+pan)],dtype='f')
# Carry wind and light rain across modeling views. Switch to the original full
# mix on animated shots. Preserve exact contact time while using short handles.
atmos=(r24(mix/'stems/rain.wav')[SR*31:SR*121]*.64+r24(mix/'stems/air.wav')[SR*31:SR*121]*.77)
field=r24(mix/'mix.wav')
sync=[(0,4,811),(14,4,1825),(23,4,2041),(32,4,2150),(41,4,948),(50,4,589),(54,4,1945),(63,4,2929),(72,4,3061),(81,5,1057),(86,4,3505)]
for start,d,origin in sync:
 a=start*SR;z=a+d*SR;src=(origin-1)*2000
 left=min(a,src,int(.215*SR));right=min(N-z,len(field)-src-SR*d,int(.2*SR))
 t=slice(a-left,z+right);v=field[src-left:src+d*SR+right]
 alpha=env(len(v),int(.37*SR))[:,None]
 atmos[t]=atmos[t]*(1-alpha)+v*alpha*.72
del field
rng=np.random.default_rng(257)
# A sparse plucked-string cue. A longer vibrating string produces slight
# inharmonicity, double-decay and a small contribution from the soundboard.
cue=np.zeros_like(atmos)
def tone(at,hz,level,pan):
 t=np.arange(min(N-round(at*SR),int(SR*4.8)),dtype='f')/SR
 j=round(at*SR)
 xx=np.zeros_like(t)
 pos=rng.uniform(.117,.226)
 for k in range(1,15):
  fk=hz*k*math.sqrt(1+k*k*.000055)
  phase=2*np.pi*fk*(t+.00019*(1-np.exp(-t*22))+.000065*np.sin(t*29)*np.minimum(1,t*.85))
  a=(np.abs(np.sin(np.pi*pos*k))**.75)/k**1.06
  decay=.65*np.exp(-t*(2.49+.61*k))+.35*np.exp(-t*(.82+.149*k))
  xx+=a*decay*(np.sin(phase)+.23*np.sin(phase*1.0021))
 xx=xx*(1-np.exp(-t*179))*env(len(xx),int(.005*SR))
 xx*=mult(level)/max(.0001,np.max(np.abs(xx)))
 cue[j:j+len(t)]+=mono_to_dual(xx,pan)
for at,hz,vl in [(0.03,146.83,-25),(.38,220,-29),(3.52,293.66,-27),(4.29,329.63,-32),(8.78,220,-27),(9.06,293.66,-30),(13.92,196,-32),(17.95,164.81,-28),(18.4,220,-32),(22.34,293.66,-32),(26.81,220,-28),(27.08,329.63,-33),(31.5,293.66,-32),(35.86,146.83,-26),(40.2,196,-32),(44.89,220,-29),(45.12,329.63,-33),(49.1,293.66,-31),(53.92,196,-32),(57.82,146.83,-28),(58.13,220,-30),(62.69,293.66,-33),(66.76,329.63,-32),(67.12,440,-34),(71.55,293.66,-30),(75.94,220,-30),(80.76,196,-33),(85.72,146.83,-26),(86.01,220,-31),(86.38,293.66,-31)]:
 tone(at,hz,vl,rng.uniform(-.29,.29))
for secs,g in [(.047,.14),(.101,.108),(.223,.081),(.357,.048)]:
 n=round(secs*SR);cue[n:]+=cue[:-n,::-1]*g
print('ENV, PLUCKS',stat(atmos),stat(cue))
bed=atmos+cue
del cue,atmos
narration=np.zeros((N,2),'f')
stereoKeys=np.zeros(N,'f')
script=json.loads((voice/'speech.json').read_bytes())
timeline=[]
for q in script:
 a=q['a'];b=q['b'];span=b-a
 if q['id']==11:a+=.51;span-=.44
 pace=max(.944,min(1.12,q['dur']/(span-.035)))
 assert q['dur']/pace<span+.085
 cmd=[ff,'-v','error','-i',str(voice/q['file']),'-af','highpass=f=84,atempo=%.6f,acompressor=threshold=.12:ratio=1.95:attack=6:release=127:makeup=1.12'%pace,'-ar',str(SR),'-f','f32le','-']
 x=np.frombuffer(subprocess.check_output(cmd),dtype='<f4').copy()
 rm=np.sqrt(np.mean(x*x));x*=mult(-18.85)/rm
 x=.81*np.tanh(x/.81);x*=env(len(x),480)
 k=round((a+max(0.,span-len(x)/SR)*.27)*SR)
 t=k+len(x);assert t<=N
 narration[k:t,:]+=x[:,None]
 l=max(0,k-9000);h=min(N,t+14500)
 stereoKeys[l:h]=np.maximum(stereoKeys[l:h],env(h-l,8900))
 timeline.append(dict(t0=round(k/SR,4),t1=round(t/SR,4),txt=q['txt'],speed=round(pace,4)))
for u,v in zip(timeline,timeline[1:]):assert v['t0']>u['t1']+.075
for ms,amount in [(28,.032),(46,.024),(88,.018),(140,.014)]:
 n=48*ms
 narration[n:]+=narration[:-n]*amount
bed*=(1.-stereoKeys*.33)[:,None]
s=bed+narration;s[:5800]*=curve(5800)[:,None];s[-34400:]*=curve(34400)[::-1,None]
out=s*min(1.,.83/np.max(np.abs(s)))
print('speech',stat(narration),'background',stat(bed),'output',stat(out))
write(stage/'brief_mix.wav',out)
meta={'name':'锦城雨歇 · 明代成都蜀王府建模与渲染精选','fps':24,'frames':2160,'sampleRate':SR,'samplesPerChannel':N,'sourceMix':'work/mixK/mix.wav','sourceFrames':sync,'voice':'Kokoro v1.0 local Mandarin, id 49','lines':timeline,'mixStats_dBFS':stat(out)}
(stage/'brief_edit.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
def stamp(t):
 m,s=divmod(round(1000*t),60000)
 return '00:%02d:%02d,%03d'%(m,s//1000,s%1000)
with (stage/'show.srt').open('w',encoding='utf8') as f:
 for i,row in enumerate(timeline,1):
  text=row['txt'].replace('四川总志','《四川总志》')
  f.write(f"{i}\n{stamp(row['t0'])} --> {stamp(row['t1'])}\n{text}\n\n")
