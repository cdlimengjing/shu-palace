"""A loose procession, not a flock pasted behind the principal pair.
Elapsed time, position and pressure phase for a single film exposure."""
from math import *
from waterfowl_clock import state as original, eased
profiles=[
 (1.026,False),(1.099,True),(.962,False),(.875,False),(.944,True),(.801,False),(1.054,True)]
# lagging and leading neighbours, x/y, velocity, steering, stroke rate, bill contact
course=[
 (163.534,258.777,.429,.386,.381,1.468,3.469),
 (162.625,260.762,.397,.373,-.251,1.783,1.335),
 (160.293,261.302,.368,.267,.145,1.441,.518),
 (159.783,259.905,.422,.304,.146,1.826,5.138),
 (162.746,262.216,.464,.254,-.156,1.258,7.183)]
def position(k,t):
 x,y,u,v,sk,freq,at=course[k-2]
 t0=t-.397*eased((t-at+.284)/1.039)
 x+=u*t0+.084*sin(t*1.41+k*1.975)+.063*cos(t*.611+k*1.44)+sk*eased((t-3.7)/3.82)
 y+=v*t0+.103*sin(t*1.07+k*.926)+.098*sin(t*.687+k*.427)-.314*eased((t-5.1)/3.51)
 if k==2:y+=.64*eased((t-4.47)/2.8)
 return x,y
def state(k,t):
 if k<2:return original(k,t)
 _,_,_,_,sk,hz,at=course[k-2];x,y=position(k,t)
 x1,y1=position(k,t-.03125);x2,y2=position(k,t+.03125)
 vx=16*(x2-x1);vy=16*(y2-y1);a=atan2(vy,vx)
 phase=tau*(hz*t+.117*sin(t*2.49+.437*k)+k*.451)
 dip=eased((t-at)/.36)*(1-eased((t-at-.63)/.34))
 if k==4:dip*=.51
 turn=.231*sin(2.61*t+1.993*k)+.087*sin(3.12*t+1.286*k)
 return x,y,a,hypot(vx,vy),phase,dip,turn
if __name__=='__main__':
 import struct,json,pathlib,hashlib
 root=pathlib.Path(__file__).resolve().parents[1]
 minSep=100;leaf=100;maxV=0
 plants=json.loads((root/'work/terrain.json').read_bytes())['water']
 plants=[q for q in plants if q[6]>-.234 and 158.7<q[1]<169.9 and 254.35<q[2]<265.8]
 changes={n:(u-x,v-y) for n,(x,y,z),(u,v,w) in json.loads((root/'records/reedbank.json').read_bytes())['relocations']}
 path=root/'work/flock.dat'
 with path.open('wb') as handle:
  handle.write(struct.pack('<4i',120,-240,1531,len(profiles)))
  for tick in range(-240,1291):
   t=tick/120
   data=[state(k,t) for k in range(len(profiles))]
   for k,line in enumerate(data):
    x,y,a,speed,phase,dip,turn=line
    handle.write(struct.pack('<8f',*line,profiles[k][0]))
    if tick< -40 or tick>1235:continue
    maxV=max(maxV,speed)
    for j,q in enumerate(data[:k]):
     d=dist((x,y),q[:2])
     if d<minSep:minSep=d;where=(k,j,t,x,y)
    for n,x1,y1,z1,x2,y2,z2 in plants:
     dx,dy=changes.get(n,(0,0));d=hypot(max(x1+dx-x,x-x2-dx,0),max(y1+dy-y,y-y2-dy,0))
     if d<leaf:leaf=d;shore=(k,t,x,y,n)
 print('centre separation',minSep,where,'max speed',maxV,'plant',leaf,shore)
 assert minSep>.558 and leaf>.346
 (root/'work/flock-bound.json').write_text(json.dumps(dict(count=len(profiles),separation=minSep,at=where,speed=maxV,minPlant=leaf,nearest=shore,clock=hashlib.sha256(path.read_bytes()).hexdigest()),ensure_ascii=False,indent=1),encoding='utf8')
