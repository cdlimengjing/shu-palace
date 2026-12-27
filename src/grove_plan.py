"""Measure banks, roofs, rocks and routes in the rebuilt scene before seeding.
Pure planning. The colour plots are diagnostics and never used in the render.
Coordinates are metres, north is up in the saved graphic."""
import cv2 as cv,numpy as np,json,sys,math,random,collections,os
from pathlib import Path
from math import sin,cos,sqrt,hypot,exp,pi,floor
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
cv.setNumThreads(4)
G=json.loads(Path('work/terrain.json').read_bytes())
read=lambda stem:json.loads(Path('records/'+stem+'.json').read_bytes())
survey=read('survey')
# Quarter-metre map. Positive Y in the array is north, reversed only for viewing.
q=4;X=475;Y=432;W=950*q;H=1104*q
def ij(x,y):
 return round((x+X)*q),round((y+Y)*q)
def domain():
 solids=np.zeros((H,W),'uint8')
 water=np.zeros_like(solids); path=np.zeros_like(solids)
 # Ground levels stored in mm, including the 60 mm recess of the palace orchard soil.
 grade=np.full((H,W),-66,'i2')
 def box(im,x0,x1,y0,y1,value=1):
  cv.rectangle(im,ij(x0,y0),ij(x1,y1),int(value),cv.FILLED)
 box(grade,-263,263,-203,458,-60)
 for row in survey['basins']+[[-287,287,-241,-203],[-287,287,458,484],[-287,-263,-203,458],[263,287,-203,458]]:
  box(water,*row)
 for row in [(-87.96,87.96,-174,355),(-32,32,-430,-174),(-10,10,354,660),(-460,460,-63,-53),(-262,262,-193.4,-184.56),(-243,242,-250,-243)]:
  box(path,*row)
 for s in [-1,1]:
  for x0,x1,y0,y1 in [(154,166,-106,122),(144.32,149.68,120,264),(144.3,149.7,294,333),(151,167,345,370)]:
   box(path,*sorted([s*x0,s*x1]),y0,y1)
  for y0 in (-120,29,124,220,323):
   box(path,*sorted([s*87,s*104]),y0-4.1,y0+4.1)
  for y0 in (-91,59,115,358):
   box(path,*sorted([s*88,s*240]),y0-1.1,y0+1.1)
 # The bridge carries real people, including those keeping to one edge.
 for name in ['rear']:
  for x,y,dx,dy,*_ in read(name)['walks']:cv.line(path,ij(x,y),ij(x+dx,y+dy),1,round(q*2.55))
 for p in read('cast'):
  x,y=p['xy'];ang=math.radians(p['direction']);l=p['speed']*(p['last']-p['first'])*.04167
  cv.line(path,ij(x,y),ij(x+sin(ang)*l,y-cos(ang)*l),1,round(q*2.3))
 # Occupied footprints with the overhang. Ignore the boundary object of the whole garden.
 for nm,x,y,z,u,v,w in read('footprints'):
  if nm!='回池 · 水道与桥':box(solids,x,u,y,v)
 # Project individual triangles of walls and compound buildings. A single bounding
 # rectangle across an L-shaped stream or an entire courtyard would be over-conservative.
 geom=np.load('work/terrain.npz')
 tri=geom['tri'];ids=geom['ids'];ob=geom['ob']
 spots=np.rint((tri[:,:,:2]+np.array((X,Y),'f'))*q).astype('i')
 z=tri[:,:,2];bottom=z.min(1);top=z.max(1)
 def draw(ar,chosen,colour):
  for t in spots[chosen]:cv.fillConvexPoly(ar,t,int(colour))
 outside=(np.abs(spots[:,:,0]-X*q).max(1)>86*q)
 draw(solids,(top>.255)&outside,1)
 roofObjects=np.array([not v[1].startswith(('东街 · 岸树','庭阴','飞过')) for v in G['objects']])
 actual=np.zeros_like(solids)
 draw(actual,(top>2.55)&outside&roofObjects[ob],1)
 for k,(g,name,count,x,y,b,u,v,h,mats) in enumerate(G['objects']):
  if not name.startswith(('回池 · 水道与桥','萧墙','里巷','层土','曲渠','礼仪庭','前庭','宮垣','路沟','过街檐下','沿河木铺','城南 · ','三桥 · ')):continue
  sel=np.arange(*np.searchsorted(ob,[k,k+1]))
  for mi,m in enumerate(mats):
   chosen=sel[(ids[sel]==mi)&(top[sel]<=.256)&(top[sel]>=-.09)]
   if not len(chosen):continue
   if m.startswith(('苑囿 · 苔地','缝中潮土','大地','苔地')):
    for a in chosen:
     if bottom[a]>top[a]-.056 and (name.startswith('回池') or top[a]>-.058):cv.fillConvexPoly(grade,spots[a],int(round(1000*top[a])))
    continue
   if m.startswith(('巷石','雨庭','石板','青白','旧道','岸石','石栏','苑囿','砖砌','阶石','青石','砖灰')) or name.startswith(('曲渠','回池 · 水道','里巷')):draw(path,chosen,1)
 for y in (-175,435):box(solids,-240,240,y-1.2,y+1.2)
 for x in (-240,240):box(solids,x-1.2,x+1.2,-175,435)
 # Distance to water, distance to structures in metres.
 wall=cv.distanceTransform(1-solids,cv.DIST_L2,5)/q
 open0=cv.distanceTransform(1-np.maximum(path,solids),cv.DIST_L2,5)/q
 moisture=cv.distanceTransform(1-water,cv.DIST_L2,5)/q
 return solids,water,path,grade,wall,open0,moisture,actual
def create(debug=False):
 solids,water,path,grade,wall,open0,lake,actual=domain()
 r=random.Random(136313);U=r.uniform;pick=r.choice
 def at(buffer,x,y):
  i,j=ij(x,y);return float(buffer[j,i])
 # Uneven-aged broadleaf colonies interleaved with smaller clonal groves.
 # Patch density is evaluated in world space and follows the wet margins.
 seeds=[];stems=collections.defaultdict(list);spent=collections.Counter()
 def nearby(x,y):
  a=floor(x/7);b=floor(y/7)
  for c in range(a-1,a+2):
   for d in range(b-1,b+2):yield from stems[c,d]
 for n,x,y,h,m in G['old']:
  stems[floor(x/7),floor(y/7)].append((x,y,max(.3,min(h*.112,1.72)),'old'))
 def room(x,y,kind,s):
  if not(-455<x<455 and -416<y<655):return False
  if at(open0,x,y)<max(1.37,1.83*s):return False
  if at(wall,x,y)<max(1.85,2.17*s):return False
  if at(lake,x,y)<max(1.15,1.01*s):return False
  if s>1.62 and abs(x)<230 and y<110:return False
  # Established paths and the axial galleries need clearance above the ground too.
  if abs(x)<93 and -182<y<364:return False
  if 199.<x<208 and 216.<y<240:return False
  if 177.<x<197 and 234.<y<253:return False
  if 130<x<145 and 257<y<267:return False
  if 149<x<167 and 246.4<y<257.5:return False
  if abs(x)<86 and -260<y<-233:return False
  if abs(x)<37 and -205<y<-168:return False
  for a,b,h,c in nearby(x,y):
   if (a-x)**2+(b-y)**2<max(1.71,(s+h)*(1.32 if kind in ('willow','tree') and c!='sapling' else .96))**2:return False
  return True
 def closest(x,y):
  best=99999;direction=0.
  for L,R,B,T in survey['basins']+[[-287,287,-241,-203],[-287,287,458,484],[-287,-263,-203,458],[263,287,-203,458]]:
   a=max(L,min(x,R))-x;b=max(B,min(y,T))-y;d=a*a+b*b
   if d<best:best=d;direction=math.atan2(b,a)
  return direction
 def seed(x,y,h,kind,site,hero=False):
  if not room(x,y,kind,h):return False
  water=at(lake,x,y)
  if kind=='tree' and water<5.25 and r.random()<.563:kind='willow'
  if kind=='willow' and water>11.5:kind='tree'
  a=closest(x,y)+U(-.94,.94) if kind=='willow' else U(-pi,pi)
  if kind=='willow' and not hero and r.random()<.32:a+=U(-.72,.72)
  if kind=='tree' and r.random()<.093:kind='amber'
  sx=U(.779,1.169);sy=U(.88,1.176);sz=U(.887,1.196)
  # Independent crown profile, aspect and tilt around the germination point.
  out=dict(id=len(seeds),site=site,kind=kind,x=round(x,3),y=round(y,3),z=round(at(grade,x,y)*.001,4),s=round(h,4),rot=round(a,5),scale=[round(h*k,4) for k in (sx,sy,sz)],tilt=[round(U(-.058,.067),5),round(U(-.047,.05),5)],bank=round(water,2),roof=round(at(wall,x,y),2),clear=round(at(open0,x,y),2),hero=hero)
  seeds.append(out);spent[site]+=1;stems[floor(x/7),floor(y/7)].append((x,y,h,kind))
  return True
 # Older sites were chosen before the secondary roofs were rebuilt. Move a
 # stem when it now starts in an occupied roof projection or inside open water.
 moved=[]
 for nm,x,y,h,proto in G['old']:
  if not (at(actual,x,y) or at(water,x,y)):continue
  radius=max(.84,min(1.5,h*.09))
  accepted=False
  for j in range(1,2800):
   a=j*2.39996323;d=.447*sqrt(j)
   xx=round(x+d*cos(a),3);yy=round(y+d*sin(a),3)
   if room(xx,yy,'tree',radius):
    moved.append(dict(name=nm,original=[x,y],target=[xx,yy,at(grade,xx,yy)*.001],reason='pond' if at(water,x,y) else 'roof'))
    stems[floor(xx/7),floor(yy/7)].append((xx,yy,radius,'old'))
    accepted=True;break
  assert accepted,(nm,x,y)
 # Banks where the close cameras see the trunk, the crown, and the edge reflected in the pool.
 hero_failures=[]
 def hero(x,y,sz,kind='willow',area='东池'):
  for j in range(66):
   a=U(-pi,pi);t=0 if j==0 else sqrt(j)*.463
   if seed(x+t*cos(a),y+t*sin(a),sz,kind,area,True):return
  hero_failures.append((x,y))
 for x,y,sz in [(126.83,298.21,1.219),(140.11,298.313,1.018),(151.23,298.86,1.281),(160.94,300.61,1.01),(164.33,299.681,.92),(174.54,298.431,1.176),(178.24,299.438,.852),(184.84,298.1,.847),(190.745,284.555,.79),(190.39,275.337,.856),(188.84,273.61,1.097),(189.722,264.393,1.01),(120.563,288.15,.914),(120.68,268.11,1.137),(130.475,251.672,.949),(142.297,251.54,.897),(174.771,251.642,.86)]:
  hero(x,y,sz)
 for x,y,h in [(39.8,-201.34,1.093),(52.,-200.31,1.353),(-47.7,-200.53,1.2),(86.5,-242.089,1.211),(-81.4,-242.1,1.267),(243.2,-201.49,1.206)]:hero(x,y,h,'willow','南岸')
 # The south front and flank gardens have longer breaks than the more wooded back of the compound.
 def centre(x,y,rx,ry,n,s,site,theme=None,alpha=None):
  if theme is None:theme=pick(['tree','tree','tree','tree','cypress','bamboo','amber'])
  if alpha is None:alpha=U(-pi,pi)
  for i in range(n):
   a=U(-pi,pi);r0=r.random()**.559
   dx=rx*cos(a)*r0;dy=ry*sin(a)*r0
   X=x+cos(alpha)*dx-sin(alpha)*dy;Y=y+sin(alpha)*dx+cos(alpha)*dy
   if not(-455<X<455 and -416<Y<655):continue
   if site in ('东池','东西苑','夹道') and abs(X)>237:continue
   if site=='东池' and (X<96 or Y>353.1 or Y<222):continue
   density=.854+.106*sin(X*.154+Y*.19)+.128*sin(Y*.274-X*.095)+.196*cos(Y*.097-X*.029)
   if r.random()>density-.18*r0:continue
   kind=theme if r.random()<.654 else pick(['tree','tree','cypress','tree','amber'])
   h=s*U(.614,1.248)*(1.19-.354*r0)
   if kind=='bamboo':h*=.844
   seed(X,Y,h,kind,site)
 # A canopy with gaps created by footing, distance to existing roots and shared resources.
 for x,y,rx,ry,n,size,typ in [
   (127,307,18,7,75,1.29,'tree'),(140,326,23,11,76,1.079,'tree'),
   (164,310,24,13,103,1.24,'tree'),(178,320,22,14,134,1.41,'tree'),
   (191,303,21,9,66,1.3,'bamboo'),(143,314,19,7,64,.965,'bamboo'),
   (114,251,15,13,51,1.22,'tree'),(115,290,17,11,73,1.24,'tree'),
   (169,240,12,11,34,1.,'tree'),(135,245,18,11,49,1.1,'tree'),
   (204,267,14,24,61,1.164,'tree'),(214,291,23,17,81,1.31,'cypress'),
   (104,314,17,24,67,1.05,'tree')]:centre(x,y,rx,ry,n,size,'东池',typ,U(-.34,.34))
 for s in (-1,1):
  for x,y,rx,ry,n,h in [(112,151,10,16,47,1.09),(179,157,17,15,49,1.25),(156,193,24,17,62,1.4),(220,180,13,51,93,1.197),(112,204,16,37,61,1.21),(171,222,23,12,47,1.18)]:
   centre(s*x,y,rx,ry,n,h,'东西苑',None,U(-.82,.68))
  for j in range(37 if s<0 else 17):
   centre(s*U(97,222),U(217,351) if s<0 else U(131,221),U(9,26),U(6,19),r.randint(14,43),U(.85,1.519),'东西苑')
  for i in range(41):
   centre(s*U(98,231),U(-163,110),U(7,19),U(3,9),r.randint(9,23),U(.714,1.27),'夹道')
  for i in range(13):
   centre(s*U(26,235),U(365,428),U(9,27),U(5,12),r.randint(15,33),U(.85,1.35),'后圃')
  for x in (254.,296.):
   for j in range(28):
    centre(s*(x+U(-4.7,3.3)),U(-193,452),U(9,37),U(3,8),r.randint(11,21),U(.91,1.45),'御河',pick(['tree','tree','willow','willow','tree','cypress']),pi/2+U(-.26,.26))
  for y,w in [(-199.,5.3),(-252.,7.9),(451.,8.42),(495.,10.4)]:
   for j in range(10):
    centre(s*U(38 if y!=-252 else 78,252),y,U(7,24),w,r.randint(11,28),U(.881,1.4),'南岸' if y<0 else '北岸',pick(['willow','tree','willow','tree']),U(-.243,.09))
  for j in range(45):
   centre(s*U(303,445),U(-379,621),U(9.2,27),U(5.41,18),r.randint(9,31),U(.93,1.64),'坊巷')
  for j in range(9):centre(s*U(89,427),U(516,637),U(14,44),U(6,18),r.randint(21,66),U(1.,1.63),'坊巷')
  for j in range(21):centre(s*U(53,316),U(-403,-255),U(6,18),U(3,14),r.randint(8,16),U(.78,1.129),'坊巷')
 # Small trees germinate in groups, not at regular intervals.
 for tree in seeds.copy():
  if r.random()>(.326 if tree['site'] in ('东池','东西苑') else .059):continue
  x,y=tree['x'],tree['y'];theta=U(0,pi*2)
  for k in range(r.randint(2,6)):
   a=theta+U(-.85,.85);rho=U(1.717,5.841)
   seed(x+rho*cos(a),y+rho*sin(a),U(.219,.578),'sapling',tree['site'])

 stats=dict(relocated=len(moved),sites=dict(spent),kinds=dict(collections.Counter(s['kind'] for s in seeds)),count=len(seeds),intimate=sum(s['hero'] for s in seeds),bank_min_m=min(s['bank'] for s in seeds),clear_min_m=min(s['clear'] for s in seeds),passes_m=min(s['roof'] for s in seeds))
 print(stats,'omitted anchors',hero_failures,flush=True)
 assert all(s['roof']>1.7 and s['bank']>1.12 and s['clear']>1.26 for s in seeds)
 def mappreview(xmin,ymin,xmax,ymax,px,dst):
  a,b=ij(xmin,ymin);c,d=ij(xmax,ymax)
  size=(int((xmax-xmin)*px),int((ymax-ymin)*px))
  mask=np.zeros((d-b,c-a,3),'uint8')
  mask[:]=[188,212,222]
  mask[path[b:d,a:c]!=0]=[151,180,203]
  mask[water[b:d,a:c]!=0]=[165,149,68]
  mask[solids[b:d,a:c]!=0]=[69,73,92]
  work=cv.resize(mask,size,interpolation=cv.INTER_NEAREST)
  for x,y,h in [(x,y,h) for n,x,y,h,m in G['old'] if xmin<x<xmax and ymin<y<ymax]:
   cv.circle(work,(round((x-xmin)*px),round((y-ymin)*px)),max(1,round(h*.215*px)),(108,136,116),-1,cv.LINE_AA)
  tint=work.copy()
  for s in seeds:
   x=s['x'];y=s['y'];h=s['s']
   if not (xmin<x<xmax and ymin<y<ymax):continue
   p=(round((x-xmin)*px),round((y-ymin)*px))
   color=dict(willow=(77,150,37),sapling=(59,118,108),cypress=(62,69,35),amber=(48,134,161),tree=(33,89,53),bamboo=(40,122,80))[s['kind']]
   cv.circle(tint,p,max(1,round(h*(1.64 if s['kind']=='cypress' else 3.534)*px)),color,-1,cv.LINE_AA)
  view=cv.addWeighted(work,.366,tint,.634,0)
  for s in seeds:
   if xmin<s['x']<xmax and ymin<s['y']<ymax:
    p=(round((s['x']-xmin)*px),round((s['y']-ymin)*px))
    cv.circle(view,p,max(1,round(.274*px)),(165,255,244) if s['hero'] else (43,66,54),-1,cv.LINE_AA)
  cv.imwrite('work/'+dst+'.png',view[::-1])
 mappreview(-465,-425,465,663,1.5,'draft-woods')
 mappreview(86,221,239,359,8,'draft-garden')
 np.savez_compressed('work/wood-base.npz',s=solids,w=water,p=path,g=grade)
 Path('work/new-trees.json').write_text(json.dumps(dict(summary=stats,trees=seeds,relocations=moved),ensure_ascii=False),encoding='utf8')
if __name__=='__main__':create()
