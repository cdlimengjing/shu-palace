"""Field-recording edit and spatial Foley. All times in seconds on the continuous, 24fps cut.
Usage: python src/sound.py --ffmpeg path/to/ffmpeg [--stems]
This is a 48 kHz stereo mix with no speech track, score or encoded loop in the print.
Only selected ranges of CC0 source recordings (credits in assets/sound) are read.
"""
from timeline import ROOT,CUT,INDEX,FPS
from pathlib import Path
import os,sys,argparse,subprocess,hashlib,wave,json,math,functools
import numpy as np
os.chdir(ROOT)
ap=argparse.ArgumentParser()
ap.add_argument('--ffmpeg',default='ffmpeg')
ap.add_argument('--stems',action='store_true')
ap.add_argument('--out',default='work/mix.wav')
ap.add_argument('--gain',type=float,default=7.3)
ap.add_argument('--lock-arch',action='store_true',help='Listen from the fixed proof camera for shot main3')
opts=ap.parse_args()
F=48000
secs=CUT[-1].end/FPS
N=round(F*secs)
R=np.random.default_rng(545310)
rng=R.uniform
STEMS={k:np.zeros((N,2),'f') for k in ['rain','air','street','steps','water','foley']}
events=[];credits={};input_audio={}
def read(name):return json.loads((ROOT/'records'/(name+'.json')).read_bytes())
def level(db):return 10**(db/20)
def db(r):return 20*math.log10(max(r,1.e-10))
def rms(x):return float(np.sqrt(np.mean(x*x,dtype=np.float64)))
def scale(x,db0):return x*(level(db0)/max(rms(x),1.e-7))
def n(s):return int(round(s*F))
def timevals(length):return np.arange(length,dtype='f')/F
def fade(a,fi=.015,fo=.025):
 a=a.copy()
 for size,xx in [(max(0,n(fi)),a),(max(0,n(fo)),a[::-1])]:
  size=min(size,len(xx))
  if size:
   y=np.sin(np.linspace(0,np.pi*.5,size,dtype='f'))**2
   if a.ndim==2:y=y[:,None]
   xx[:size]*=y
 return a
def eq(a,lo=23,hi=17600,order=2):
 # Pad both sides to avoid a wrap-around of a transient.
 m=1<<(len(a)+n(.033)-1).bit_length()
 h=np.fft.rfftfreq(m,1/F).astype('f')
 H=(1+(h/hi)**(2*order))**-.5
 if lo>0:H*=np.minimum(1,h/lo)**order/np.sqrt(1+np.where(h<lo,h/lo,lo/np.maximum(h,1))**(2*order))
 if a.ndim==1:return np.fft.irfft(np.fft.rfft(a,m)*H,m)[:len(a)].astype('f')
 return np.stack([np.fft.irfft(np.fft.rfft(c,m)*H,m)[:len(a)] for c in a.T],axis=1).astype('f')
def rate(a,factor):
 if factor==1:return a.copy()
 r=np.arange(0,len(a)-1,factor);base=r.astype('i');d=(r-base).astype('f')
 if a.ndim==2:d=d[:,None]
 return (a[base]*(1.-d)+a[base+1]*d).astype('f')
def read_clip(k):
 if k in input_audio:return input_audio[k]
 meta=json.loads((ROOT/('assets/sound/'+k+'.json')).read_bytes());p=ROOT/('assets/sound/'+k+'.mp3')
 assert 'publicdomain/zero/1.0' in meta['license'] and hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256'],k
 credits[k]={name:meta[name] for name in ['title','author','url','license','sha256']}
 b=subprocess.check_output([opts.ffmpeg,'-v','error','-nostdin','-i',str(p),'-ar',str(F),'-ac','2','-f','f32le','-'])
 a=np.frombuffer(b,dtype='<f4').reshape(-1,2);input_audio[k]=a
 return a
def clip(k,start,duration,speed=1,mono=False):
 a=read_clip(k)[n(start):n(start+duration*speed)+2]
 assert len(a)>n(duration*speed)-4,(k,start,duration,len(a))
 if mono:a=a.mean(axis=1)
 return rate(a,speed)[:n(duration)]
def add(dest,at,a):
 shift=n(at);left=max(0,-shift);last=min(len(a),len(dest)-shift)
 if last<=left:return
 dest[shift+left:shift+last]+=a[left:last]
def store_event(kind,clock,**kwargs):events.append(dict(type=kind,time=round(float(clock),6),**kwargs))
def stereo(a,pan,w=1):
 m=(a[:,0]+a[:,1])*.5;s=(a[:,0]-a[:,1])*(.5*w)
 return np.stack([(m+s)*math.sqrt(1-pan),(m-s)*math.sqrt(1+pan)],axis=1)
def bed(group,k,start,end,offset,volume,lo,hi,fi=.58,fo=.61,speed=1,pan=0,width=1,wiggle=.0):
 a=clip(k,offset,end-start,speed)
 a=eq(a,lo,hi)
 a=stereo(a,pan,width)
 a=fade(scale(a,volume),fi,fo)
 if wiggle:
  t=timevals(len(a))
  a*=(1+wiggle*(.53*np.sin(t*1.427+rng(0,6))+.42*np.sin(t*.857+rng(0,6))+.31*np.sin(3.561*t)))[:,None]
 add(STEMS[group],start,a)
 store_event('bed',start,source=k,offset=offset,end=end,speed=speed,rms=volume,group=group)
def room_mono(group,at,a,pan=0,mode='open',send=1.0):
 # Ear delay is small on purpose. Reflections are delayed copies with a low-pass and changing polarity.
 dest=STEMS[group];p=max(-.91,min(.91,float(pan)))
 dt=p*.000557
 for ch,side in enumerate([-1,1]):
  add(dest[:,ch],at+max(0,-side*dt),a*math.sqrt(1+side*p))
 if send<.000001:return
 if mode=='hall':times=[.0169,.0263,.0451,.0663,.0814,.107,.139,.189,.232,.261,.29,.354];level0=.237
 elif mode=='arch':times=[.0132,.0237,.0373,.0532,.0694,.098,.134,.162,.212,.238];level0=.222
 elif mode=='screen':times=[.0069,.0193,.0324,.0573,.1012];level0=.147
 elif mode=='court':times=[.0597,.0932,.137,.192,.248,.291];level0=.112
 else:times=[.0123,.0467,.0919];level0=.085
 early=eq(a,112,3710,1)
 for k,t in enumerate(times):
  value=level0*math.exp(-k*3.018/len(times))*send
  q=.57*math.sin(4.171*k+1.362)-p*.25
  for ch,side in enumerate([-1,1]):
   add(dest[:,ch],at+t+.0007*side*q,early*(value*(1+side*q)*(-1 if k%4==2 else 1)))
def effect(group,kind,a,time,peak,pan,mode='open',onset=0,send=1,**kw):
 mx=float(np.max(np.abs(a)))
 if mx<1.e-7:return
 a=a*(level(peak)/mx)
 room_mono(group,time-onset,a,pan,mode,send)
 store_event(kind,time,peak=round(float(peak),2),pan=round(float(pan),3),group=group,**kw)
def noise(seconds,lo,hi):
 return eq(R.standard_normal(n(seconds),dtype='f'),lo,hi)
# The camera travels between open streets, the stone arcade, closed hall and wet garden.
# Overlap between edits is deliberate. Natural tails cross the image cut.
def field():
 # Individual ambiences for the open avenue, sheltered arcades, hall and ponds.
 # A low-passed street bed recedes as the camera gains height, then moves off-axis.
 for k,a,b,start,v,hp,lp,front,tail,speed,p in [
 ('leafair',0,10.96,31.05,-37,205,6220,1.31,1.5,.954,-.05),
 ('rural',5.01,11.85,28.26,-37,163,9070,.98,1.41,.99,.19),
 ('leafair',9.22,16.65,16.71,-39,106,5493,1.37,1.63,.978,.16),
 ('leafair',14.67,22.34,55.03,-34.5,133,10100,1.02,1.42,1.023,.07),
 ('rural',20.31,29.57,49.82,-38,175,6420,1.39,1.72,.932,.24),
 ('leafair',27.97,40.51,29.9,-41,116,3295,1.41,1.71,.853,-.193),
 ('rural',38.38,49.52,36.41,-35.4,150,8030,1.06,1.9,.989,.21),
 ('leafair',47.6,60.84,48.63,-34,172,10860,2,1.83,.967,-.168),
 ('leafair',59.18,71.03,18.01,-37,142,5080,1.5,1.38,.933,.17),
 ('rural',68.56,81.66,8.97,-35,126,8891,2.53,1.43,1.112,-.24),
 ('leafair',79.87,89.44,24.07,-38.6,238,7430,1.53,1.49,.965,.12),
 ('inside',86.37,94.91,49.68,-38.42,207,4270,2.19,1.54,.91,.07),
 ('inside',93.68,103.28,27.37,-39.1,107,2126,1.12,2.24,.938,-.26),
 ('leafair',100.6,110.38,44.02,-43.65,105,1275,2.44,1.73,.834,-.12),
 ('inside',108.78,116.21,28.11,-39.7,144,3185,1.08,1.27,1.05,.37),
 ('leafair',114.21,123.58,11.2,-39.8,109,4637,1.89,2.53,.897,-.08),
 ('garden',120.23,131.34,16.01,-38.8,204,6720,2.71,2.11,.92,.125),
 ('leafair',126.54,138.6,36.84,-40.3,187,6803,1.66,1.86,.913,-.32),
 ('garden',131.7,142.56,95.32,-43.2,182,4814,2.38,1.38,.969,.32),
 ('leafair',140.83,150,58.16,-49.1,132,2017,1.51,3.05,.794,-.09)]:
  bed('rain',k,a,b,start,v-.86,hp,lp,front,tail,speed,p,1.09,.084)
 # Separate broad diffuse recordings of moving leaves. Keep distant low frequencies stable between cuts.
 for a,b,start,speed,gain,lp in [
 (0,14.25,8.91,.94,-35.4,3827),(11.97,29.97,24.07,.97,-39,3127),(27.36,40.85,48.18,.82,-33.4,2840),
 (38.27,59.83,29.12,.933,-38.3,4418),(57.42,71.71,11.67,.878,-37.7,1970),(68.81,83.69,54.73,1.039,-38.4,3893),
 (80.16,95.12,39.08,.907,-39.3,3495),(93.79,107.85,11.09,.844,-43.4,1197),(105.97,117.67,48.76,.92,-43.6,1619),
 (114.95,128.84,29.26,.86,-34.1,4490),(126.97,143.38,13.71,1.017,-37.4,6241),(140.92,150,56.53,.886,-32.9,3331)]:
  bed('air','trees',a,b,start,gain,94,lp,min(1.28 if a==0 else 2.12,(b-a)*.3),2.31,speed,0,.967,.157)
 # Sound of foliage. Near sound is offset a little from the cut to lead the next angle.
 for a,b,at,g,s,p in [(3.54,11.71,5.62,-38,.96,.51),(13.99,21.33,.41,-37,1.04,.34),(39.33,45.54,8.47,-38,.935,-.52),(51.92,59.62,3.86,-38,1.01,.25),(71.34,81.93,.32,-39,.921,-.36),(84.92,90.11,10.58,-41.69,1.019,-.15),(120.26,134.06,.33,-36,.958,.22),(132.2,143.25,4.28,-44.21,.897,-.38)]:
  bed('rain','rainleaf',a,b,at,g-4.31,456,11890,.92,.99,s,p,1.22,.22)
 # Cloth above the stalls, followed by the audible passage of two umbrellas.
 for a,b,at,g,v,p in [(10.59,15.48,.173,-38,.858,-.42),(16.65,20.87,6.46,-34.6,1.031,.21),(20.38,28.72,1.62,-39.1,.961,-.18),(48.81,52.54,4.78,-39.5,.831,.4),(132.64,136.92,2.66,-41.86,.964,-.17)]:
  bed('rain','umbrella',a,b,at,g-2.1,273,7730,.76,1.13,v,p,.8,.318)
 # A low listening position at the bridge and the garden edge. Keep large waves out of the pond.
 for a,b,at,g,v,p in [(5.06,11.6,1.7,-42,.893,-.42),(43.25,49.82,4.053,-34,.87,.213),(48.85,54.46,8.45,-40.1,.946,-.57),(126.82,131.63,32.67,-39.31,.837,.44),(131.74,137.54,32.296,-49.7,.81,-.33)]:
  bed('water','shore',a,b,at,g,159,3690,.93,1.07,v,p,.76,.16)
 # Small birds in the interval between voices. Omit the nearby village conversations.
 for a,b,at,g,v,p in [(28.78,33.95,12.23,-40,.911,-.46),(36.1,41.84,90.73,-44,.92,.52),(60.14,64.48,75.61,-44.03,.96,-.41),(70.66,76.24,90.27,-41.4,1.073,.54),(90.18,93.74,87.28,-50,.92,.33),(108.52,114.78,67.43,-50,.874,-.47),(119.38,124.47,15.86,-46,1.086,.29),(136.07,139.89,94.627,-42.7,.865,-.37)]:
  bed('air','village',a,b,at,g,708,8921,1.17,1.4,v,p,.81,.18)
def market():
 # The production slate and directions near 20 and 32 s are outside all
 # source windows. Keep a single vendor in focus only as the camera passes.
 for a,b,at,g,sp,p,h in [
 (0,6.9,23.72,-38.71,.931,-.26,1010),(4.27,12.16,9.98,-33.98,.983,.42,1850),
 (10.19,15.58,24.85,-36.82,.954,.51,1660),(14.58,20.56,5.603,-33.41,1.019,-.396,2070),
 (19.34,26.73,23.46,-35.03,.974,.22,1728),(23.96,29.41,13.26,-37.42,.942,-.34,1570),
 (28.03,37.41,8.86,-46.7,.863,-.23,920),(36.07,44.13,23.456,-42.67,.897,.36,1002),
 (39.1,45.41,8.461,-40.74,.953,.097,1192),(43.56,50.83,23.61,-45.11,.945,-.54,930),
 (48.55,54.71,11.17,-39.46,.948,.54,1230),(52.63,60.46,23.33,-46.37,.911,-.32,839),
 (57.81,64.34,9.74,-50.56,.92,.13,629),(141.44,150,23.39,-50.64,.877,.236,701)]:
  assert 5.56<at and (at+(b-a)*sp<19.12 or 23.3<at and at+(b-a)*sp<30.91)
  bed('street','market',a,b,at,g,175,h,1.52 if a==0 else .868,1.51 if b<149 else 3.43,sp,p,.727,.136)
 # Distant chatter behind the doors. The walla is quieter at the river,
 # where the listener hears the horse in front and water below.
 for start,end,gain in [(0,6.3,-42.36),(4.8,29.56,-38.13),(38.39,55.9,-46.89)]:
  for k in range(round((end-start)*1.73)):
   x=start+rng(.19,end-start-1.648);d=rng(.72,1.64)
   at=rng(23.87,28.73) if k%3==1 else rng(7.93,16.21)
   a=clip('market',at,d,rng(.879,1.063),True)
   a=fade(scale(eq(a,224,1261,2),gain+rng(-3,.4)),.359,.391)
   room_mono('street',x,a,rng(-.87,.87),'screen',1.04)
exec(compile((ROOT/'src/foley.py').read_text(encoding='utf8'),str(ROOT/'src/foley.py'),'exec'),globals())
