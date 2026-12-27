"""Stand succession in the older streets, palace groves and far field boundaries.
Quarter-metre survey for inner precincts, one metre roof mask at city scale.
The wet zone, audience courts, avenues and roof projections are protected.
"""
from pathlib import Path
from math import *
import json,os,cv2 as cv,numpy as np,random,collections
root=Path(__file__).resolve().parents[1];os.chdir(root)
r=random.Random(1966025); U=r.uniform;pick=r.choice
cv.setNumThreads(3)
read=lambda f:json.loads(Path(f).read_bytes())
v=np.load('work/wood-base.npz')
clear=cv.distanceTransform(1-np.maximum.reduce([v['s'],v['w'],v['p']]),cv.DIST_L2,5)/4
bound=cv.distanceTransform(1-v['s'],cv.DIST_L2,5)/4
shore=cv.distanceTransform(1-v['w'],cv.DIST_L2,5)/4
elev=v['g']
tri=np.load('work/far-terrain.npz')['tri']
X,Y=3000,1800
far=np.zeros((4901,6001),'uint8')
for q in np.rint(tri+[X,Y]).astype('i'):
 cv.fillConvexPoly(far,q,1)
cv.rectangle(far,(X-466,Y-426),(X+466,Y+665),1,-1)
cv.rectangle(far,(X-12,Y-1179),(X+12,Y+1324),1,-1)
cv.rectangle(far,(X-1102,Y-66),(X+1111,Y-50),1,-1)
room=cv.distanceTransform(1-far,cv.DIST_L2,5)
old=read('work/all-stems.json')
plots=collections.defaultdict(list)
def keep(x,y,s):
 plots[floor(x/8),floor(y/8)].append((x,y,s))
for n,g,x,y,z,s,t,h,*_ in old:keep(x,y,max(.48,min(1.96,(s+t+h)*.3333)))
new=[];where=collections.Counter()
def grow(x,y,s,area):
 if not -2827<x<2764 or not -1517<y<2810:return False
 ax=abs(x)
 x=round(x,3);y=round(y,3)
 if ax<467 and -426<y<665:
  if ax<92.5 and -181<y<362 or ax<37 and y< -165 or ax<14 and y>359:return False
  if min(ax,abs(y+58))<6.67:return False
  if 120<x<195 and 239<y<306:return False
  if ax<92 and -258<y< -233:return False
  if ax>449 or y< -413 or y>651:return False
  i,j=round((y+432)*4),round((x+475)*4)
  if clear[i,j]<max(1.45,1.66*s) or shore[i,j]<max(1.69,1.76*s) or bound[i,j]<max(2.01,2.33*s):return False
  z=round(int(elev[i,j])*.001,3)
 else:
  if room[Y+round(y),X+round(x)]<max(2.,s*2.12):return False
  z=-.046
 a,b=floor(x/8),floor(y/8)
 for m in range(a-1,a+2):
  for k in range(b-1,b+2):
   for u,v,h in plots[m,k]:
    if (u-x)**2+(v-y)**2<max(2.46,(h+s)*(1.456 if area<3 else 1.79))**2:return False
 if not area and bound[i,j]<s*3.1:s*=.84
 keep(x,y,s)
 rot=U(-pi,pi);sx=U(.814,1.128)*s;sy=U(.84,1.191)*s
 scale=[sx,sy,U(.89,1.213)*s]
 where[area]+=1
 new.append([area,x,y,z,*[round(v,4) for v in (rot,*scale)],r.randrange(0,12)])
 return True
def colony(x,y,angle,rx,ry,size,n,area):
 for j in range(n):
  f=U(0,1)**.532;a=U(-pi,pi);u=rx*cos(a)*f;v=ry*sin(a)*f
  xx=x+u*cos(angle)-v*sin(angle);yy=y+u*sin(angle)+v*cos(angle)
  t=size*U(.682,1.27)*(1.141-.36*f)
  # Smaller recruits at the edge and a few canopy emergents.
  if r.random()<.107:t*=.51
  grow(xx,yy,t,area)
# Dense garden patches, interrupted by sightlines around the forecourts.
for sign in (-1,1):
 for y0,y1,n in [(-387,-269,33),(-165,105,54),(103,347,153),(368,419,49)]:
  for _ in range(n):colony(sign*U(97 if y0<320 else 26,231),U(y0,y1),U(-3,3),U(7,34),U(4,18),U(.919,1.647),r.randrange(16,50),0)
 for i in range(125):colony(sign*U(313,454),U(-365,641),U(-1.61,1.61),U(16,51),U(6,30),U(1.,1.811),r.randrange(12,68),1)
 for i in range(67):colony(sign*U(26,430),U(504,648),U(-.67,.68),U(13,62),U(9,37),U(1.128,1.864),r.randrange(12,78),1)
 # Bands along a watercourse vary in width, with local apertures.
 for q in range(167):
  y=U(-197,443)
  for x in [252.,300.]:
   f=.5+.24*sin(.036*y+sign)+.14*cos(.131*y+.41)+.16*sin(.057*y+x*.7)
   if r.random()<f:colony(sign*(x+U(-3,4)),y,pi/2+U(-.18,.18),U(8,42),U(4,11),U(.9,1.596),r.randint(9,28),2)
 for y in (-198.,450.7,496.7):
  for i in range(26):colony(sign*U(33,266),y+U(-3,4),U(-.25,.25),U(7,29),U(3,8),U(.879,1.52),24,2)
# Tufts between roofs, and orchard-sized wooded remnants among dense streets.
for i in range(1281):
 x=U(-1086,1085);y=U(-1123,1231)
 if abs(x)<477 and -453<y<683:continue
 n=r.randrange(12,88)
 size=U(.864,1.72)
 colony(x,y,pick([-.413,.13,1.553,1.67,.011])+U(-.241,.216),U(16,71),U(7,43),size,n,3)
for i in range(31117):
 x=U(-1091,1085);y=U(-1116,1238)
 if abs(x)<476 and -437<y<677:continue
 grow(x,y,U(.669,1.428),3)
# Field edges outside the centre. Do not infer additional canals from linework.
for i in range(1437):
 x=r.randrange(-28,29)*90+U(-15,14);y=r.randrange(-15,30)*92+U(-24,23)
 if abs(x)<1093 and -1180<y<1231:continue
 if abs(x)>1730 and y< -427:continue
 a=pick([0.,pi/2.,pi,.03,-.41])+U(-.199,.184)
 colony(x,y,a,U(18,92),U(5,31),U(1.14,1.921),r.randrange(7,43),4)
assert min(where.values())>84,where
print('stems',dict(where),len(new),flush=True)
# Diagnostic map. The model only reads the coordinates above.
out=np.zeros((2176,2150,3),'uint8');out[:]=[153,174,185]
out[far[Y-918:Y+1258,X-1075:X+1075]==1]=(126,121,111)
out[492:1583,609:1542]=(149,169,187)
for n,g,x,y,z,s,t,h,*_ in old:cv.circle(out,(round(x+1075),round(y+918)),max(1,round(s*3.2)),(72,99,75),-1,cv.LINE_AA)
for i,x,y,z,rot,s,t,h,v in new:cv.circle(out,(round(x+1075),round(y+918)),max(1,round(s*3.81)),(49,82+v*3,73) if i<3 else (62,91+v*3,78),-1,cv.LINE_AA)
cv.imwrite('work/dendro-map.png',cv.resize(out[::-1],(1075,1088),interpolation=cv.INTER_AREA))
Path('work/wood-locations.json').write_text(json.dumps({'count':dict(where),'stems':new},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
