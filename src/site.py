"""Corrections to the geographical framework. +Y points north and +X points east.
Metric dimensions below are parameters of this reconstruction, not a cadastral survey.
Place relationships: Tang Yu and Yi Li, figs. 1 and 2. The excavated plan is fragmentary.
"""
group('08｜营造')
R.seed(4115)
def connected_edit(o,edit):
 """Modify whole pieces of the batched foundation mesh. Do not slice through common faces."""
 bm=bmesh.new();bm.from_mesh(o.data)
 toss=[];counter=0
 for v in bm.verts:v.tag=False
 for v in bm.verts:
  if v.tag:continue
  stack=[v];v.tag=True
  for u in stack:
   for e in u.link_edges:
    w=e.other_vert(u)
    if not w.tag:w.tag=True;stack.append(w)
  if len(stack)!=8:continue
  mi=[min(a.co[i] for a in stack) for i in range(3)]
  ma=[max(a.co[i] for a in stack) for i in range(3)]
  x,y,z=[(l+r)*.5 for l,r in zip(mi,ma)]
  dx,dy,dz=[r-l for l,r in zip(mi,ma)]
  if edit(x,y,z,dx,dy,dz,stack):toss.extend(stack);counter+=1
 if toss:bmesh.ops.delete(bm,geom=toss,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
 note('relayout',o.name,counter)
def foundation(x,y,z,dx,dy,dz,verts):
 if max(dx,dy)>620:return True  # obsolete continuous ground, river and abutments
 if abs(x)>300:return True
 if (abs(y+201)<.02 or abs(y-498)<.02) and dx>110:return True
 if abs(abs(x)-240)<.09 and dy>80:return True
 if abs(abs(x)-88)<.09 and dy>400:return True
 if dx>202 and abs(x)>80 and -92<y<400:return True
 if abs(y+335.5)<.05 and dx>65:return True
 if abs(y+147)<.05 and dx>55:return True
 return False
connected_edit(D.objects['宮垣 · 内外城及三桥'],foundation)
def terrace(x,y,z,w,d,h,v):return abs(x)>89 and -98<y<365
connected_edit(D.objects['甬道 · 宫苑铺装'],terrace)
for o in list(S.objects):
 x,y,z=o.location
 if o.name.startswith(('体仁门','遵义门')):
  connected_edit(o,lambda a,c,*p:abs(c)>42)
  o.location.y=-58
 if o.name.startswith('侧门'):
  o.location.x=copysign(460,x);o.location.y=-58
 if o.name=='后门':o.location.y=660
 if o.name=='社稷坛':kill(o);continue
 if o.name.startswith('宗庙'):o.location=(122+x-160,-307+y+135,z)
 if o.name.startswith('别院'):
  if -100<y<365:kill(o);continue
  if y<=-100:o.name='西南署舍'
  elif y>=365:o.name='后苑院舍'
 if o.name.startswith(('回池 · 水道与桥','池心榭','园廊')):o.location.y+=GN
# The source file emitted several brackets in local coordinates without their pavilion offset.
detail=D.objects['彩画 · 门钉 · 细石作'].data
for v in detail.vertices:
 if 160<v.co.y<168:v.co+=V((155,GN,0))
detail.update()
outer=[-460,460,-423,660]
inner=[-240,240,-175,435]
moat=[-287,287,-241,484]
pools=[(123,187,149+GN,191+GN),(111,210,126,138),(197,210,138,209),(-204,-125,128,139),(-204,-192,139,215),(-188,-144,261,292)]
# A rectilinear subdivision preserves the earth under every courtyard while leaving 
# true lowered beds at the four segments of the moat and at the garden channels.
def region(m,lo,hi,bottom,top,mat,h=-.06):
 if hi>lo and top>bottom:m.box((lo+hi)*.5,(top+bottom)*.5,h-.52,hi-lo,top-bottom,1.04,mat)
def cutearth():
 m=Mesh();region(m,-4600,4600,-4300,4300,soil,-4)
 for band in [(-2350,2350,-2180,-241),(-2350,-287,-241,484),(287,2350,-241,484),(-2350,2350,484,2400)]:
  region(m,*band,soil,-.066)
 xlist=sorted({-263,263,-88,88,*[x for h in pools for x in h[:2]]})
 ylist=sorted({-203,458,-175,435,*[y for h in pools for y in h[2:]]})
 for x0,x1 in zip(xlist,xlist[1:]):
  for y0,y1 in zip(ylist,ylist[1:]):
   x=(x0+x1)/2;y=(y0+y1)/2
   if any(a<x<b1 and c<y<d for a,b1,c,d in pools):continue
   region(m,x0,x1,y0,y1,moss if abs(x)>88 or y>365 else soil)
 # True exposure of earth on small banks; the middle route is deliberately narrow beyond the bridges.
 region(m,-29,29,-203,-92,brick,.005)
 region(m,-22.1,22.1,-289,-241,soil,.004)
 region(m,-22.05,22.05,-252,-241,soil,.0131)
 region(m,-8.14,8.14,-423,-288,road,.004)
 region(m,-79,79,-249,-243,soil,-.012)
 for s in [-1,1]:
  region(m,*sorted([s*21,s*223]),-249.15,-243,road,.005)
 m.finish('层土 · 分区挖池',uv=True)
cutearth()
# Re-lay walls with independent openings and through-routes. Stone-clad xiaoqiang.
def enclosure():
 m=Mesh()
 def wallseg(l,r,y,height,axis=False,facing=wall,top=tile,thick=1.65):
  x=(l+r)/2
  def B(h,d,t,c):m.box(y if axis else x,x if axis else y,h,d if axis else r-l,r-l if axis else d,t,c)
  B(height*.5-.15,thick,height+.3,facing)
  B(.37,thick+.27,.857,stone);B(.817,thick+.34,.093,oldstone)
  B(height-.07,thick+.29,.168,red if facing==wall else stone)
  for z,t,h,mm in [(.074,.55,.188,top),(.244,.25,.187,top),(.436,-.176,.237,top),(.595,-.73,.144,top)]:
   B(height+z,thick+t,h,mm)
 def portal(x,y,h=4.45,axis=False,w=9.5):
  def p(u,v,z):return (x+v,y+u,z) if axis else (x+u,y+v,z)
  def B(u,v,z,w,d,h,c):m.box(*p(u,v,z),d if axis else w,w if axis else d,h,c)
  for j in [-1,1]:
   for k in [-1,1]:
    a=j*(w*.5-.3);b1=k*1.11
    B(a,b1,.28,.74,.69,.64,stone)
    m.rod(p(a,b1,.36),p(a,b1,h+.08),.24,redwood if 'redwood' in globals() else wood,14)
    m.beam(p(a,b1,h-.83),p(a-j*.91,b1,h),.19,.19,wood)
   B(0,1.12*j,h,w+.78,.48,.61,teal)
   m.face([p(sign*(w*.5+1),v,z) for sign,v,z in [(-1,2.06*j,h+.27),(1,2.06*j,h+.27),(1,0,h+1.53),(-1,0,h+1.53)]],green)
   B(0,j*2.06,h+.2,w+2,.27,.3,tile)
  B(0,0,h+1.57,w+2.54,.48,.42,tile)
 for j in [-1,1]:
  for b1,c in [(-175,-75),(-41,435)]:wallseg(b1,c,240*j,9.4,True)
  for b1,c in [(-423,-75),(-41,660)]:wallseg(b1,c,460*j,5.66,True,slate,grays[3],1.88)
  for y in [-423,660]:
   wallseg(*sorted([j*19,j*460]),y,5.66,False,slate,grays[3],1.88)
  for y in [-91,58,132,200,279,344]:
   a=23 if y!=-91 else 21
   if y==-91:
    for lo,hi in [(a,36),(48,88)]:wallseg(*sorted([j*lo,j*hi]),y,4.3)
   else:wallseg(*sorted([a*j,88*j]),y,4.3)
   if j==1 and y!=-91:portal(0,y,4.6,False,8.1)
  for a,c in [(-166,-125),(-115,24),(34,119),(129,215),(225,318),(328,401)]:wallseg(a,c,88*j,4.55,True)
  for y in [-120,29,124,220,323]:portal(88*j,y,4.6,True,10)
  for y in [-91,59,115,358]:
   for lo,hi in [(88,154),(166,239)]:wallseg(*sorted([j*lo,j*hi]),y,3.82,False,lime,grays[2],1.17)
   portal(160*j,y,4.15,False,12)
  # Small gates terminating the line of sight along the water frontage.
  portal(j*52,-189,4.2,True,10)
  for a,c in [(-175,-184),(-194,-202.4)]:wallseg(*sorted([a,c]),j*52,4.06,True)
  region(m,*sorted([j*23,j*260]),-193.3,-184.7,road,-.041)
  for a,c in [(88,263),(287,460)]:region(m,*sorted([j*a,j*c]),-63,-53,road,-.031)
 # Move the old west and east crossings into the southern portion. Outside north passage.
 for x,y,sign in [(-275,-58,1),(275,-58,1),(0,471,0)]:
  def B(v,w,z,d,h,c):m.box(x if sign else x+v,y+v if sign else y,z,32 if sign else w,w if sign else 32,d,c)
  B(0,10,.132,.69,0,stone)
  for j in [-1,1]:
   for i in [-1,1]:m.box(x+i*10.5 if sign else x+j*4.2,y+j*4.2 if sign else y+i*10.5,-1.14,2.82 if sign else 2.94,2.94 if sign else 2.82,2.82,oldstone)
   for a in range(17):
    u=a*1.92-15.36;m.box(x+u if sign else x+j*4.75,y+j*4.75 if sign else y+u,.994,.41,.41,1.31,white)
   B(j*4.75,.21,1.35,.23,0,white);B(j*4.75,.44,.847,.658,0,stone)
  for s in [-1,1]:
   for n in range(3):
    a=s*(16+.4*(n+.5));m.box(x+a if sign else x,y if sign else y+a,.13-n*.14,.41 if sign else 9.68,9.68 if sign else .41,.39,stone)
 # Split the quay at corners. The south does not continue across the city.
 for y,len0 in [(-241,574),(-203,526),(458,526),(484,574)]:
  m.box(0,y,-1.64,len0,.86,3.35,slate)
  for j in range(round(len0/1.81)):
   x=(j+.5)*len0/round(len0/1.81)-len0*.5
   if abs(x)<182 and y<0:continue
   m.box(x,y,.077,1.8,.974,.18,stone)
 for j in [-1,1]:
  for x,a,c in [(j*263,-203,458),(j*287,-241,484)]:
   m.box(x,(a+c)/2,-1.64,.96,c-a,3.35,slate);m.box(x,(a+c)/2,.071,1.065,c-a,.18,stone)
 m.finish('萧墙 · 宫墙与御河驳岸',uv=True)
 # South outer entrance and its approach screen. The 1604 award arch is deliberately absent.
 o=instance(D.objects['后门'],(0,-423,0),0,(1,1,1.145),name='萧墙南门')
enclosure()
(root/'records/survey.json').write_text(json.dumps(dict(unit='m',north='+Y',inner=inner,outer=outer,moat=moat,basins=pools,riverSouth=[-241,-203],crossings=[-18,0,18],gatewayY=-58,terraceY=170+GN),indent=2),encoding='utf8')
