"""Hand mix the six production stems on the exact 24 Hz edit clock.
No speech generation or music. Work at 48k stereo in float before the delivery encode."""
from pathlib import Path
import numpy as np, wave, json, os, sys
root=Path(__file__).resolve().parents[1]
src=root/'work/mixK';out=root/'work/performance'
sr=48000;N=sr*150
def read(f):
 with wave.open(str(f),'rb') as wavein:
  assert (wavein.getnchannels(),wavein.getsampwidth(),wavein.getframerate(),wavein.getnframes())==(2,3,sr,N)
  p=np.frombuffer(wavein.readframes(N),dtype='u1').reshape(-1,3)
  a=np.zeros((len(p),4),'u1');a[:,1:]=p
  return a.view('<i4').reshape(-1,2).astype('f')*(1/2147483648.)
def save(f,x):
 rng=np.random.default_rng(5155)
 with wave.open(str(f),'wb') as outwave:
  outwave.setparams((2,3,sr,N,'NONE','not compressed'))
  for j in range(0,N,sr):
   y=x[j:j+sr]
   z=np.round(y*8388607+rng.random(y.shape)-rng.random(y.shape)).astype('<i4')
   assert np.max(np.abs(z))<8388607
   outwave.writeframes(z.view('u1').reshape(-1,4)[:,:3].copy().tobytes())
def db(v):return round(float(20*np.log10(np.maximum(1e-10,v))),3)
def peak(x):return db(np.abs(x).max())
def rms(x):return db(np.sqrt(np.mean(np.square(x))))
def ride(k,dots):
 b=np.empty(N,'f')
 for (t0,v0),(t1,v1) in zip(dots,dots[1:]):
  lo=round(t0*sr);hi=round(t1*sr)
  b[lo:hi]=v0+(v1-v0)*(.5-.5*np.cos(np.linspace(0,np.pi,hi-lo,endpoint=False,dtype='f')))
 b[:round(dots[0][0]*sr)]=dots[0][1]
 b[round(dots[-1][0]*sr):]=dots[-1][1]
 return b
def mix():
 # Perspective moves precede cuts where the sound of the new space is visible in the old one.
 envelope={
 'street':[(0,-.96),(4,-.8),(6.1,-.28),(10.2,-.54),(11.64,-2.61),(14.55,-1.7),(15.27,-1.43),(16.43,-2.42),(18.7,-1.41),(20.67,-1.89),(21.72,-2.1),(22.43,-5.24),(23.43,-5.72),(24.46,-4.21),(24.99,-3.12),(27.68,-2.),(28.79,-.56),(32.4,-1.68),(38.2,-.81),(45.71,-1.47),(51.4,-.9),(54.6,-1.65),(58.6,-1.03),(67,-.17),(139,-.62),(150,-1.46)],
 'steps':[(0,-.28),(5.5,.23),(10.33,.75),(11.72,-1.34),(14.55,-1.42),(15.37,.68),(18.1,1.54),(20.18,.44),(21.92,-.86),(22.47,-3.31),(24.5,-4.62),(25.41,-2.03),(29.2,.09),(37.8,.34),(41.53,1.51),(44.,.58),(49.74,.61),(53.,1.16),(55.2,.48),(62.,.52),(64.21,.85),(70.1,.3),(73.23,.54),(77.1,1.06),(80.76,.81),(81.29,1.83),(82.47,2.38),(84.6,1.46),(85.32,0.),(94.21,1.5),(97.27,.14),(107.,.64),(109.21,1.65),(114.55,1.27),(116.2,0.),(130.9,.34),(132.35,1.44),(136.44,1.18),(137.39,.69),(140.26,.46),(142.,0.)],
 'foley':[(0,.15),(5.3,.42),(10.,.79),(11.,1.45),(14.65,1.46),(15.4,.61),(19.83,.56),(20.73,1.96),(21.79,2.27),(22.43,3.54),(23.93,3.31),(24.72,.99),(27.5,1.17),(28.42,.25),(39.,.86),(44.,.26),(69.44,.38),(70.08,1.88),(74.61,1.62),(75.31,.24),(80.43,.74),(81.53,3.35),(84.73,2.7),(85.46,.65),(93.58,1.12),(96.41,2.4),(108.,2.74),(114.31,2.15),(115.31,.24),(126.13,.77),(129.8,1.69),(131.89,1.5),(137.,.45),(140.,.71),(141.,1.),(142.56,.23)],
 'water':[(0,.03),(4.9,.27),(6.,1.16),(11.,.43),(40.,.15),(43.48,.24),(44.93,1.33),(48.05,1.31),(49.63,.88),(53.8,.56),(63.,.45),(70.4,.83),(80.86,.13),(82.05,-1.13),(84.51,-.47),(85.87,1.62),(89.1,1.32),(93.96,.29),(123.9,.16),(126.79,.93),(128.91,2.22),(131.56,2.33),(132.59,.77),(137.35,.35),(142.61,.12),(149.5,-.83)],
 'air':[(0,.18),(4.9,.13),(6.46,-.56),(10.73,-.84),(13.36,-1.36),(16.3,-1.01),(20.86,-1.3),(22.6,-2.62),(25.82,-2.03),(28.11,-.36),(30.21,.52),(37.95,-.41),(46.1,-1.13),(51.2,-.53),(58.51,-.65),(61.51,.45),(64.71,-.32),(70.94,.76),(75.11,-.6),(81.05,-.74),(84.69,-1.14),(88.87,.37),(93.2,-.42),(97.03,-.83),(106.,-1.42),(110.7,-.14),(114.72,.47),(121.13,.15),(124.87,-1.24),(127.84,-1.46),(134.44,-.45),(140.31,-.85),(143.21,.12),(147.83,.41),(150.,-1.05)],
 'rain':[(0,-.88),(4.,-.3),(7.22,-.92),(11.36,-1.61),(14.83,-1.31),(17.12,-.32),(19.63,-.43),(20.82,-1.63),(22.85,-2.51),(26.53,-2.17),(28.41,-.5),(38.97,-.44),(44.24,-1.16),(48.2,-1.37),(52.17,-.62),(55.87,.24),(58.72,-.63),(60.7,-1.94),(63.71,-1.51),(64.73,-.35),(70.,-1.57),(74.68,-1.41),(76.,-.39),(80.71,-.62),(81.74,-2.83),(84.2,-2.47),(85.33,-.74),(89.09,-1.31),(92.9,-1.04),(94.71,-1.9),(100.,-1.31),(106.,-.75),(112.,-1.04),(115.4,.07),(120.11,-.07),(122.38,-1.18),(125.47,-2.12),(127.64,-2.57),(131.95,-1.91),(134.13,-1.12),(138.71,-2.17),(142.51,-.55),(149.48,-1.26)]
 }
 data=json.loads((src/'sound.json').read_bytes())
 a=np.zeros((N,2),'f');audit=np.zeros_like(a);metrics={}
 for k,events in envelope.items():
  p=read(src/'stems'/(k+'.wav'))
  audit+=p
  original=rms(p)
  p*=10**(ride(k,events)[:,None]/20.)
  a+=p;metrics[k]=[original,rms(p)]
 gain=10**(data['trim_db']/20);audit*=gain
 residual=rms(read(src/'mix.wav')-audit)
 assert residual < -97.,residual
 a*=gain*10**(1.46/20.)
 print('Reconstruction error (dB)',residual,'master peak, RMS',peak(a),rms(a))
 print('rides',metrics)
 save(out/'perspective.wav',a)
 (out/'perspective.json').write_text(json.dumps(dict(metrics=metrics,peak=peak(a),rms=rms(a),inputResidual=residual,riders_db=envelope),indent=1))
if __name__=='__main__':mix()
