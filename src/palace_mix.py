from pathlib import Path
import numpy as np,wave
w=Path('work/overture');fs=48000
def write(name,a):
 with wave.open(str(w/(name+'.wav')),'wb') as f:
  f.setparams((2,2,fs,0,'NONE',''))
  f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def db(a):return np.round(20*np.log10(1.e-9+a),2)
def read(n):
 with wave.open(str(w/(n+'.wav'))) as f:
  return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f').reshape(-1,2)/32768
score=np.vstack((read('pulse')*.93,read('ceremony')*.855))
def env(points):
 t,v=zip(*points)
 return (10**(np.interp(np.arange(fs*180)/fs,t,v)/20)).astype('f')[:,None]
amb=np.zeros_like(score)
with wave.open('work/performance/soundC.wav') as f:
 a=np.frombuffer(f.readframes(f.getnframes()),'u1').reshape(-1,3)
 am=((a[:,2].astype('i')<<24)+(a[:,1].astype('i')<<16)+(a[:,0].astype('i')<<8)).astype('f')/(2**31)
 amb[fs*30:]=am.reshape(-1,2)
amb[fs*30:fs*30+14400]*=np.linspace(0,1,14400)[:,None]
amb*=env([(30,0),(41,0),(45,-1.7),(57,-1.8),(60,0),(92,0),(102,-2),(110,-1),(113,0),(180,0)])
amb[-fs:]*=np.linspace(1,0,fs)[:,None]
amb*=env([(30,-3.2),(36,-4.6),(42,-2.5),(50,-2),(56,-1.7),(58,-3.8),(69,-2.8),(74,-2.5),(81,-2.5),(88,-3),(100,-1),(112,0),(117,-.5),(125,0),(146,-2),(156,-.4),(162,0),(170,-1),(173,-2.5)])
mix=score+amb*.97
print('music',db(score.reshape(36,-1).std(1)),'\namb',db(amb.reshape(36,-1).std(1)),'\nmaster',db(mix.reshape(36,-1).std(1)),'peak',db(abs(mix).max()))
def limit(x):
 a=abs(x);return np.sign(x)*(np.minimum(a,.64)+.208*np.tanh(np.maximum(a-.64,0)/.208))
write('palace_mix',limit(mix))
