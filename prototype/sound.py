"""Shu Palace | After rain. A procedural stereo soundscape.
Run in Python 3 with NumPy. All layers are generated from noise and analytic
resonances. No external recordings, musical samples or proprietary libraries.
"""
from pathlib import Path
import numpy as np
import wave
R=np.random.default_rng(16100317)
U=R.uniform
S=48000
N=60*S
T=np.arange(N)/S
pi=np.pi
env=lambda *pairs: np.interp(T,*zip(*pairs))
def curve(t,*pairs):
    return np.interp(t,*zip(*pairs))
def field(n,lo,hi,slope=.5):
    """Diffuse noise with 24 dB rolloff, normalized RMS."""
    f=np.fft.rfftfreq(n,1/S)+.00001
    w=f**(-slope)/np.sqrt((1+(lo/f)**8)*(1+(f/hi)**8))
    a=np.fft.irfft((R.normal(size=len(f))+1j*R.normal(size=len(f)))*w,n)
    return a/a.std()
def roam(n,dt):
    x=np.arange(0,n+S*dt,S*dt)
    v=R.normal(size=len(x))
    return np.interp(np.arange(n),x,v)
def wavetime(d): return np.arange(int(d*S))/S
bus=np.zeros((2,N))
fx=np.zeros_like(bus)
def place(at,sig,vol,pan,wet=.33):
    # opposing interaural shifts + a small opposite ear level loss
    for ch in range(2):
        q=(ch*2-1)*pan
        n=int(S*at+15*(1-q))
        if n<0 or n>=N: continue
        m=min(N-n,len(sig))
        s=sig[:m]*(vol*np.sqrt(1+q*.85))
        bus[ch,n:n+m]+=s
        fx[ch,n:n+m]+=s*wet
outside=env((0,1),(9,.9),(10.7,.62),(18,.6),(20,.25),(22,.34),(26,.66),(31,.52),(33,.38),(36,.35),(37.8,.089),(41,.08),(42.5,.65),(47,.76),(51.8,.63),(55,1),(60,.72))
river=env((0,0),(8.8,0),(10.6,.75),(13,1),(15.7,.77),(19.3,0),(40.8,0),(42.7,.55),(45,.61),(48,.9),(51.6,.64),(54.3,0),(60,0))
leaves=env((0,.08),(8,.14),(10,.37),(17,.52),(20,.07),(25,.24),(31,.17),(34,.38),(37.8,.025),(41,.02),(43,1),(48,.7),(51,.9),(54,.20),(60,.08))
indoor=env((0,0),(18,0),(20,.45),(24,.05),(31,.06),(33,.45),(36,.46),(38,.9),(40,1),(42,0),(60,0))
gusts=np.exp(.22*roam(N,1.55)+.12*roam(N,.31)+.04*roam(N,.12))
base=.7*field(N,54,260,.68)
for ch in range(2):
    g=gusts*np.exp(.15*roam(N,.59))
    # sky, vegetation, creek and muffled room tone
    bus[ch]+=(base+.65*field(N,49,288,.53))*(.52+.83*outside)*g**.65
    bus[ch]+=field(N,170,860,.61)*(.14+.44*outside)*g
    bus[ch]+=field(N,640,2610,.35)*(.022+.156*outside)*g**1.23
    bus[ch]+=field(N,1650,9000,.24)*(.008+.105*leaves)*g**1.48*np.exp(.29*roam(N,.058))
    bus[ch]+=river*(field(N,390,1480,.38)*.26+field(N,1080,6950,.49)*.134)*(1+.14*roam(N,.105))
    bus[ch]+=field(N,88,440,.8)*.29*indoor
bus*=.56
# Transient leafy rustle and bamboo gusts
for at,p in [(8.6,.44),(14.1,-.72),(16.7,.8),(25,.68),(32.5,-.6),(42.3,-.75),(44.8,.54),(48.4,-.55),(50.7,.9)]:
    for j in range(82):
        d=U(.02,.42)
        t=wavetime(d)
        a=at+U(0,1.78)
        w=field(len(t),U(760,2310),U(3970,9440),U(.1,.72))
        place(a,w*(1-np.exp(-t/.012))*np.exp(-5*t/d),U(.023,.11)*leaves[int(a*S)],np.clip(p+U(-.22,.22),-1,1),.15)
# drops and small runnels; a short impact, one or several rising
# bubble oscillations and sometimes a secondary splash
def drop(at,p,a,water,basefreq=None):
    f=basefreq or np.exp(U(np.log(680),np.log(3750)))
    t=wavetime(.18)
    body=field(len(t),U(300,1350),U(4200,10700),.35)
    click=body*np.exp(-t/U(.0011,.0046))
    click+=.47*field(len(t),170,680,.35)*np.exp(-t/.008)
    click*=1-np.exp(-t/.00025)
    if water:
        d=U(.0018,.012)
        u=np.maximum(0,t-d)
        click+=U(.6,1.72)*(1-np.exp(-u/.00045))*np.exp(-u/U(.003,.012))*np.sin(2*pi*f*(u+U(1.8,9.6)*u*u))
        for j in range(R.integers(1,5)):
            u=np.maximum(0,t-d-U(.002,.039))
            click+=.31*np.exp(-u/.005)*np.sin(2*pi*f*U(.72,2.1)*(u+5*u*u))
    else:
        click+=.33*body*(1-np.exp(-t/.0009))*np.exp(-t/.009)
    place(at,click,a,p,.75)
for at in U(9.1,54,2900):
    i=int(at*S)
    a=river[i]
    if U(0,1)<a:
        drop(at,U(-1,1),U(.018,.32)*a,True)
for start,end,rate,gain,ispond in [(9.5,18,3,.93,1),(18,22,3,.71,0),(24,29,.65,.48,0),(31,37,3.4,1.21,0),(37,41.7,1.45,.48,0),(42.1,52.3,5,1.05,1)]:
    for at in U(start,end,int((end-start)*rate)):
        drop(at,U(-1,1),gain*U(.19,.93),bool(ispond))
for start,p,pond in [(10.82,-.46,1),(15.27,.72,1),(19.93,-.63,0),(32.46,.28,0),(34.25,-.48,0),(35.89,-.35,0),(39.48,.54,0),(42.8,.23,1),(45.28,-.53,1),(49.11,.61,1),(50.59,-.67,1)]:
    a=.85 if start==39.48 else 1.92
    drop(start,p,a,pond,U(750,1450))
    drop(start+U(.076,.24),p,.51*a,pond,U(1300,2280))
    drop(start+U(.32,.74),p,.3*a,pond)
# Songbirds: asymmetric envelopes, connected syllable contours, breath and jitter
def bird(at,p,gain,scale,phrase):
    for offset,d,notes,level in phrase:
        d*=U(.94,1.09)
        t=wavetime(d)
        x=t/d
        f=np.interp(x,np.linspace(0,1,len(notes)),notes)*scale*U(.978,1.022)
        f*=1+.003*roam(len(t),.003)+U(.004,.023)*np.sin(2*pi*U(12,38)*t)
        phase=2*pi*np.cumsum(f)/S
        s=np.sin(phase)+U(.05,.16)*np.sin(2*phase+.4)+U(.01,.04)*np.sin(3*phase)
        s+=field(len(t),1700,6400,.18)*U(.03,.082)
        s*=np.sin(pi*x)**U(.57,1.5)*np.exp(-x*U(.1,.68))*(1+.08*roam(len(t),.009))
        place(at+offset,s,gain*level,p,.6)
m1=[(0,.147,[2060,2220,2430,2820,2610],.85),(.181,.065,[2690,2350,2150],.8),(.3,.127,[2010,2420,2810,1920],1),(.59,.197,[2090,2800,2690,2260,2200,2150],.74)]
m2=[(0,.09,[3100,3420,4030],.86),(.163,.096,[3120,3960,3560],1),(.28,.14,[3330,3940,3450,3000],.7)]
m3=[(0,.24,[1480,1580,1610,1590,1320],1),(.296,.19,[1460,1590,1840,1790],.77),(.69,.12,[1730,1640,1450],.6)]
for spec in [(2.1,-.57,.22,.87,m3),(4.59,.44,.20,.9,m1),(7.36,-.51,.19,.88,m3),(9.83,.46,.19,.98,m2),(12.16,-.61,.46,1.04,m1),(13.76,-.61,.33,1.02,m1[:2]),(16.33,.46,.32,.94,m3),(18.62,-.81,.14,1,m2),(23.47,.42,.155,.94,m3),(26.45,-.49,.31,.87,m1),(27.9,-.49,.25,.89,m1[2:]),(29.62,.68,.205,.95,m2),(33.82,-.43,.18,.85,m3),(38.52,.42,.07,.88,m3),(41.97,.75,.33,.97,m2),(43.69,-.47,.57,1,m1),(45.19,-.47,.51,1.02,m1[:3]),(46.79,.75,.28,.87,m3),(48.77,-.49,.24,1.12,m2),(51,.26,.44,.94,m1),(54.7,-.58,.19,.94,m3),(57.59,.51,.16,.85,m1)]:
    bird(*spec)
# wooden joinery in motion near the gateways
for at,p,a in [(20.78,-.52,.48),(32.83,.7,.40),(37.63,-.78,.62),(40.28,.64,.19)]:
    t=wavetime(.56)
    tr=field(len(t),170,1140,.6)
    f=U(147,210)+17*np.sin(13*t)+4*roam(len(t),.018)
    s=np.zeros_like(t)
    for h in [1,1.76,2.3,3.06,4.8]:
        s+=np.sin(2*pi*h*np.cumsum(f)/S)/h
    s=(s+.9*tr)*np.sin(pi*t/.56)**2*np.maximum(0,.45+.27*roam(len(t),.008))
    place(at,s,a,p,1)
    for k in [0,.042,.154]:
        z=tr*np.exp(-t/.009)+np.exp(-t/.021)*(np.sin(2*pi*263*t)+.36*np.sin(2*pi*649*t))
        place(at+.38+k,z,a*U(.41,1.4),p,.9)
# Reverb sends, coupled early reflections and decorrelated diffuse tails
for ch in range(2):
    x=.66*fx[ch]+.34*fx[1-ch]
    for i,(mask,rt,delay,level) in enumerate([(1-indoor,.86,.053,.21),(indoor,1.95,.021,.46)]):
        t=wavetime(rt)
        h=(field(len(t),120,4580,.38)+.44*field(len(t),530,6870,.2))*np.exp(-6.9*t/rt)*(1-np.exp(-t/.035))
        h/=np.linalg.norm(h)
        h[:int(delay*S)]=0
        for d in [.9,1.52,1.79,2.66]:
            h[int(d*delay*S*U(.92,1.09))]+=.58/d
        n=N+len(t)
        bus[ch]+=level*np.fft.irfft(np.fft.rfft(x*mask,n)*np.fft.rfft(h,n),n)[:N]
bus*=env((0,0),(1.6,1),(57.7,1),(60,0))
bus*=.64/np.max(abs(bus))
print('Peak, RMS',np.max(abs(bus)),np.std(bus))
print('5s segment RMS dBFS',20*np.log10(np.std(bus.reshape(2,12,-1),axis=(0,2))))
print('stereo correlation',np.corrcoef(bus)[0,1])
with wave.open(str(Path(__file__).with_name('sound.wav')),'wb') as out:
    out.setparams((2,2,S,0,'NONE','not compressed'))
    out.writeframes(np.rint(bus.T*32767).astype('<i2').tobytes())

