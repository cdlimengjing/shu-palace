"""Print a revised sound negative. Only alter the repeated offscreen calls
and the distance of footsteps / rain. Do not duck the brush, tray or thunder."""
import numpy as np
from pathlib import Path
import wave, json, hashlib
from perf_mix import src,out,sr,N,peak,rms,read
from perf_earshot import curve,pack,unpack,db,on_disk
p=on_disk(out/'perspective.json')['riders_db']
trim=on_disk(src/'sound.json')['trim_db']+1.46
# Relative to the two excerpts of the field recording. Between phrases, keep
# a very faint return to avoid an abrupt gate in the village's own sound bed.
phrases={
 '36.1':[(0,0),(.5,-1.3),(1.32,-1.55),(1.645,-3.62),(1.87,-21.6),(2.81,-18.54),(3.018,-3.28),(3.386,-2.14),(3.61,-18.),(4.087,-21.66),(4.417,-18.),(4.675,-6.23),(5.09,-2.87),(5.70,0)],
 '70.66':[(0,0),(.27,-13.),(.61,-21.),(1.04,-18.),(1.231,-5.43),(1.55,-2.14),(1.744,-18.86),(2.78,-22.29),(3.039,-2.46),(3.363,-4.04),(3.557,-18.75),(4.35,-20.),(4.641,-15.77),(4.938,-6.3),(5.177,-3.65),(5.518,0)]
}
stage_air=[(70,0),(70.3,-1.4),(71.42,-.75),(72.29,-1.69),(73.36,-.86),(74.96,0)]
stage_rain=[(70,0),(70.4,-1.61),(71.27,-1.32),(71.94,.39),(74.8,0)]
moves=[
 ('steps',[(69.672,0),(70.379,-.67),(71.632,-2.71),(73.812,-2.12),(74.57,-1.43),(75.63,-1.04),(78.54,-1.39),(80.768,0)]),
 ('rain',[(70.99,0),(71.992,-1.59),(73.703,-1.16),(74.847,-.72),(75.571,-.5),(76.694,0)]),
 ('steps',[(80.819,0),(81.887,-1.96),(83.11,-1.47),(84.42,-2.035),(85.14,0)]),
 ('steps',[(93.92,0),(94.51,-1.48),(96.157,-1.97),(97.33,0)]),
 ('street',[(5.079,0),(6.592,-.323),(11.225,-1.45),(14.879,-.87),(16.31,-.34),(19.54,-.84),(21.527,-.418),(22.068,0.)])
]
def original_gain(t,k):
 level=trim+curve(t,p[k])
 if k=='air':level+=curve(t,stage_air)
 if k=='rain':level+=curve(t,stage_rain)
 return db(level)[:,None]
def run():
 stats=[]
 source=out/'soundB.wav'
 a=read(source)
 before=a.copy()
 changed=np.zeros(len(a),bool)
 calls=np.load(out/'calls.npz')
 def apply(d,offset,k,signal):
  first=round(offset*sr)
  b=a[first:first+len(signal)]
  t=np.arange(len(b))/sr+offset
  g=original_gain(t,k)
  diff=curve(t-offset,d)
  v=signal*g
  newer=v*db(diff)[:,None]
  delta=newer-v
  assert abs(delta[[0,-1]]).max()<2e-6
  b+=delta
  changed[first:first+len(signal)]=True
  stats.append(dict(start=offset,stem=k,before=rms(v),after=rms(newer),peak_change=peak(delta),gain_knots=d))
 for i,d in phrases.items():
  apply(d,float(i),'air',calls[i])
 for k,d in moves:
  begin=d[0][0]
  with wave.open(str(src/'stems'/(k+'.wav')),'rb') as w:
   w.setpos(round(begin*sr))
   y=unpack(w.readframes(round((d[-1][0]-begin)*sr)))
  apply([(t-begin,v) for t,v in d],begin,k,y)
 assert peak(a)<-1.6
 dest=out/'soundC.wav'
 regions=np.flatnonzero(np.diff(np.r_[False,changed,False])).reshape(-1,2)
 with wave.open(str(source),'rb') as x,wave.open(str(dest),'wb') as y:
  y.setparams(x.getparams())
  for i0,i1 in regions:
   y.writeframesraw(x.readframes(int(i0)-x.tell()))
   x.setpos(int(i1))
   y.writeframesraw(pack(a[i0:i1]))
  y.writeframesraw(x.readframes(N-x.tell()))
  assert y.tell()==x.tell()==N
 final=read(dest)
 assert np.array_equal(before[~changed],final[~changed])
 assert abs(final-a).max()<2.4e-7
 det=dict(sampleRate=sr,frames=N,channels=2,bits=24,unchanged=int(np.count_nonzero(~changed)),delta=rms(final-before),peak=peak(final),rms=rms(final),changes=stats,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
 print({k:v for k,v in det.items() if k!='changes'})
 for change in stats:print(change['stem'],change['start'],change['before'],change['after'])
 dest.with_suffix('.json').write_text(json.dumps(det,indent=2),encoding='utf8')
if __name__=='__main__':run()
