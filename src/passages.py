"""Check advancing postures at every production frame, using evaluated motion curves.
The dimensions are conservative horizontal envelopes for people and their belongings."""
from pathlib import Path
from math import hypot,sin,cos,radians
import json,bpy as b
from itertools import combinations
root=Path(__file__).resolve().parents[1]
cast=json.loads((root/'records/cast.json').read_bytes())
tracks={}
for i,a in enumerate(cast,1):
 o=b.data.objects['%02d · %s'%(i,a['name'])]
 curves={c.array_index:c for layer in o.animation_data.action.layers for strip in layer.strips for cb in strip.channelbags for c in cb.fcurves if c.data_path=='location'}
 ang=radians(a['direction'])
 def shapes(f):
  x,y,z=[curves[j].evaluate(f) for j in range(3)]
  out=[]
  def add(dx,dy,zlo,zhi,r,name):
   s=a['scale']
   out.append((x+s*(dx*cos(ang)-dy*sin(ang)),y+s*(dx*sin(ang)+dy*cos(ang)),z+zlo*s,z+zhi*s,r*s,name))
  add(.0,.0,.05,1.44,.268,'身')
  add(.0,-.036,1.44,1.767,.154,'头')
  pr=a['prop']
  if pr=='pole':
   for u in (-1,1):add(-.175,u*.843,.43,1.2,.285,'筐')
  if pr=='umbrella':add(.193,-.306,1.62,2.04,.643,'伞')
  if pr=='satchel':add(0,.207,.89,1.42,.176,'包')
  if pr in ('tray','parcel'):add(0,-.288,.842,1.29,.215,'盘')
  return out
 tracks[i]={f:shapes(f) for f in range(a['first'],a['last']+1)}
log=[];num=0
for i,j in combinations(tracks,2):
 keys=tracks[i].keys()&tracks[j].keys()
 mini=999
 for f in keys:
  num+=1
  for x,y,z0,z1,r,na in tracks[i][f]:
   for a,c,d0,d1,r1,nb in tracks[j][f]:
    if min(z1,d1)<max(z0,d0):continue
    free=hypot(x-a,y-c)-r-r1
    if free<mini:
     mini=free;trial=dict(f=f,A=i,B=j,part=na+nb,clearanceM=round(free,4))
 if mini<.25:
  log.append(trial)
  print(trial)
print('checks',num,'below zero',sum(t['clearanceM']<0 for t in log))
(root/'records/passages.json').write_text(json.dumps(dict(pairFrames=num,within25cm=log),indent=2,ensure_ascii=False),encoding='utf8')
