"""Recover only the original offscreen birds. Their gain can then be moved
without muting the rain, broom, hall steps, or nearby rustling leaves.
No additional sound library. Only the licensed files already in this project."""
from pathlib import Path
import numpy as np, wave, json, os, sys
from timeline import ROOT,CUT
from perf_mix import src,out,read,save,peak,rms,sr,N,ride
from perf_earshot import curve,pack,unpack
os.chdir(ROOT)
def isolate(ff='ffmpeg'):
 s={'__file__':str(ROOT/'src/sound.py')}
 text=(ROOT/'src/sound.py').read_text('utf8').split("exec(compile((ROOT/'src/foley.py')")[0]
 text=text.replace("['rain','air','street','steps','water','foley']","['air']")
 saved=sys.argv
 try:
  sys.argv=['sound.py','--ffmpeg',ff]
  exec(compile(text,'field_inputs','exec'),s)
 finally:sys.argv=saved
 bed=s['bed']
 parts={}
 def select(group,k,start,end,offset,volume,lo,hi,fi=.58,fo=.61,speed=1,pan=0,width=1,wiggle=.0):
  if k not in ('village','trees'):
   if wiggle:s['rng'](0,6);s['rng'](0,6)
   return
  i,j=round(start*sr),round(end*sr)
  layer=s['STEMS']['air'][i:j]
  before=layer.copy()
  bed(group,k,start,end,offset,volume,lo,hi,fi,fo,speed,pan,width,wiggle)
  if k=='village':parts[start]=layer-before
 s['bed']=select;s['field']()
 data=s['STEMS']['air'];air=read(src/'stems/air.wav')
 # Check for source, field-seed or timing drift before any subtraction.
 hit={}
 for k,p in parts.items():
  i=round(k*sr);j=i+len(p)
  raw=data[i:j];master=air[i:j]
  gain=np.sum(raw*master,axis=1)/np.maximum(.00000000001,np.sum(raw**2,axis=1))
  diff=np.abs(master-raw).mean()
  hit[k]=[float(diff),float(np.mean(np.abs(gain-1)<.0017)),float(np.max(np.abs(raw)))]
  if k in (36.1,70.66):assert hit[k][1]>.995,hit
  # The linked stereo limiter is common to all moving components.
  parts[k]=p*np.clip(gain,.0,1.0)[:,None]
 print('field match',hit,flush=True)
 return parts
def strongest(data):
 n=1200
 arr=data[:len(data)//n*n].reshape(-1,n,2).mean(axis=-1)
 m=abs(np.fft.rfft(arr*np.hanning(n)[None,:],axis=1))
 level=20*np.log10(1.e-6+m[:,47:126].max(axis=1))
 return [[round(i*.025,3),round(float(v),1)] for i,v in enumerate(level) if level[max(i-6,0):i+7].max()==v and v>max(level)-17.]
if __name__=='__main__':
 parts=isolate(sys.argv[1] if len(sys.argv)>1 else 'ffmpeg')
 for start,v in parts.items():
  print(start,strongest(v))
 np.savez(out/'calls.npz',**{str(k):v for k,v in parts.items()})
