"""One clock for steering, head-dips, foot impulses, wake simulation and sound.
Time zero is the start of the low-angle camera. Units metres and seconds.
The earlier part of the simulation is a hydrodynamic warm-up only."""
from math import *
def eased(t):
 t=min(1.,max(0.,t));return t*t*(3-2*t)
def swim_xy(k,t):
 if k==0:
  # A short dabble between bursts of propulsion, past the gap in the lotus beds.
  x=162.629+.572*t-.253*eased((t-1.881)/1.278)+.026*sin(2.216*t+.35)
  y=257.726+.379*t-.136*eased((t-1.793)/1.172)+.061*sin(1.301*t-.4)+.511*eased((t-5.47)/3.692)
 else:
  x=161.396+.547*t+.018*sin(2.566*t+.17)-.49*eased((t-4.46)/2.13)
  y=259.691+.169*t+.061*cos(1.721*t+.32)+.962*eased((t-3.229)/2.97)
 return x,y
def state(k,t):
 x,y=swim_xy(k,t);q=.04
 a,b=swim_xy(k,t-q);u,v=swim_xy(k,t+q)
 vx=(u-a)/(.08);vy=(v-b)/(.08)
 direction=atan2(vy,vx)
 phase=2*pi*(t*(1.634 if not k else 1.367)+.079*sin(t*3.08+k*.367)+k*.29)
 # Peak of the scoop corresponds to the mandible contacting the water surface.
 def dabble(t,at,duration):return eased((t-at)/.281)*(1-eased((t-at-duration)/.334))
 dip=dabble(t,2.084,.466)+dabble(t,6.893,.658) if k==0 else dabble(t,4.883,.625)
 turn=.14*sin(2.131*t+k*.662)+.042*cos(4.52*t+1.77*k)
 turn+=(-.263 if k else .327)*(eased((t-(.66 if k else 1.0))/.39)-eased((t-1.761)/.32))
 return x,y,direction,hypot(vx,vy),phase,dip,turn
def camera(t):
 # Ease from the surface into the parallel movement of the birds, then upward
 # to the pavilion. Set focus in dioptres to let the distant roof resolve smoothly.
 a=eased((t-.496)/1.313);b=eased((t-2.85)/1.624)
 f=t/(119./24.)
 x=164.938+.912*f+.052*sin(f*3.927)
 y=254.346+.892*f+.046*sin(f*3.258)
 z=.793-.174*a+.459*b+.006*cos(t*3.221)
 pos=(x,y,z)
 l=(163.824+.648*f,255.674+.533*f,-.208-.046*eased(f*6))
 A=swim_xy(0,t);B=swim_xy(1,t)
 m=(A[0]*.612+B[0]*.388,A[1]*.612+B[1]*.388,-.16+.05*sin(t*1.91))
 h=(154.875,271.244,3.072)
 def diff(d):return tuple(c-p for c,p in zip(d,pos))
 def length(d):return sqrt(sum(i*i for i in d))
 def unit(d):return tuple(i/length(d) for i in d)
 def mix(A,B,t):return tuple(x+(y-x)*t for x,y in zip(A,B))
 d=unit(mix(unit(mix(unit(diff(l)),unit(diff(m)),a)),unit(diff(h)),b))
 lens=37.7+7.555*a-17.65*b
 focus=1./((1.-a)/length(diff(l))+a*((1-b)/(.843*length(diff(A+(-.15,)))+.157*length(diff(B+(-.15,))))+b/length(diff(h))))
 return (*pos,*d,lens,focus)
if __name__=='__main__':
 import json,struct
 from pathlib import Path
 root=Path(__file__).resolve().parents[1]
 # 120 Hz. The height integrator runs five steps for each 24 Hz image.
 rows=[];minleaf=100;minspan=100;maxspeed=0;low=100
 leaves=[v for v in json.loads((root/'work/terrain.json').read_bytes())['water'] if v[0].startswith(('苑 · 风翻','水畔','苑 · 余荷','苑 · 含苞','秋荷','蒲苇')) and v[1]<174 and v[4]>159 and v[2]<269 and v[5]>256 and v[6]>-.24]
 for tick in range(-240,1291):
  t=tick/120
  states=[state(k,t) for k in (0,1)]
  if tick>=-4:
   minspan=min(minspan,dist(states[0][:2],states[1][:2]))
   for x,y,a,s,ph,dip,turn in states:
    maxspeed=max(maxspeed,s);low=min(low,s)
    for n,x1,y1,z1,x2,y2,z2 in leaves:
     d=hypot(max(x-x2,x1-x,0),max(y-y2,y1-y,0))
     if d<minleaf:minleaf=d;at=(t,n,x,y)
  rows.append([v for state0 in states for v in state0])
 print('stem clearance',minleaf,at,'separation',minspan,'speeds',low,maxspeed)
 assert minleaf>.342 and minspan>.573
 with (root/'work/swim.dat').open('wb') as f:
  f.write(struct.pack('<iii',120,-240,len(rows)))
  for r in rows:f.write(struct.pack('<14f',*r))
 (root/'work/waterfowl-design.json').write_text(json.dumps(dict(minPlant=minleaf,nearest=at,separation=minspan,speeds=[low,maxspeed]),ensure_ascii=False,indent=1),encoding='utf-8')
