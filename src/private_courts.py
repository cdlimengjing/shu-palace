"""The sheltered courts north of the great hall. All individual planting,
people, containers and furniture are interpretation. Geometry in metres.
Keep the ceremonial path and service routes clear. Re-use the real stone
and wood of the southern courtyards, without re-building the materials."""
import ast
from mathutils import Vector
run('rear_clearance')
def import_yard_functions():
 path=root/'src/inner_garden.py'
 t=ast.parse(path.read_text(encoding='utf8'))
 t.body=[x for x in t.body if isinstance(x,ast.FunctionDef) and x.name in
  ('sources','plant','mums','peak','rootplate','border','register','foundation','pot')]
 exec(compile(t,str(path),'exec'),globals())
import_yard_functions()
Mtl=D.materials;botanical={}
earth=Mtl['缝中潮土'];silt=Mtl['行道 · 黄泥'];moss=Mtl['苑囿 · 苔地'];bark=Mtl['香樟树皮']
def originals(prefix,n):return [Mtl[prefix+str(i)] for i in range(n)]
slates=originals('花基 · 砂石 ',4);bricks=originals('花砌 · 青灰砖 ',3);wares=originals('盆盎 · 窑变 ',4)
hewn=originals('山石 · 苔痕 ',3);rocks=[D.meshes['洞石 · '+str(k)] for k in range(5)]
sources('香樟','庭中樟',64000,130000);sources('侧柏','侧柏 · ')
sources('芙蓉','木芙蓉');sources('青竹','修竹 · 风动');sources('苔石','scan.rock_moss')
sources('矮丛','scan.shrub');sources('庭菊','花丛 · 庭菊');sources('草汀','草汀 · ')
sources('秋树','落木黄',2500,14000)
footprints=[]
group('46a｜重殿 · 竹石小庭')
def private_yards():
 R.seed(7302126)
 h0=survey_rear()
 read=lambda f:json.loads((root/('records/'+f+'.json')).read_bytes())
 old=read('rear')
 trunks=[(p[0],p[1]) for p in old['trees'] if abs(p[0])<55 and p[1]>0]+[(p[1],p[2]) for p in read('planting') if abs(p[1])<55 and p[2]>0]
 oldpaths=np.asarray([p[:4] for p in old['walks'] if abs(p[0])<57 and p[1]>18])
 oldpaths=oldpaths[:,None,:2]+oldpaths[:,None,2:]*np.linspace(-.016,1.027,201)[None,:,None]
 traces=[];notes=[]
 def flat(x,y,w,d,dist=.22):
  if abs(x)-.5*w<6.91:return False
  for v in footprints:
   dx,dy=np.abs(np.array([x,y])-v['center'])-.5*(np.array([w,d])+v['extent'])
   if max(dx,dy)<dist:return False
  for tx,ty in trunks:
   if abs(tx-x)<w*.5+1.518 and abs(ty-y)<.5*d+1.518:return False
  if np.linalg.norm(np.maximum(np.abs(oldpaths-[x,y])-[w/2,d/2],0),axis=2).min()<.899:return False
  zz=[]
  for q in np.linspace(x-w*.5-dist,x+w*.5+dist,3+ceil(w/.59)):
   for u in np.linspace(y-d*.5-dist,y+d*.5+dist,3+ceil(d/.59)):
    z,n=h0(q,u)
    if not -.093<z<.071:return False
    zz.append(z)
  if max(zz)-min(zz)>.069:return False
  return max(zz)
 def locate(X,Y,w,d,small=False):
  for i in range(44):
   if i==0:x,y=X,Y
   else:
    r=sqrt(i/44)*(.76 if small else 1.91)
    x=X+cos(i*2.4)*r;y=Y+sin(i*2.4)*r
   z=flat(x,y,w,d)
   if z is not False:return x,y,z
  notes.append(['未采用',X,Y,w,d]);return None
 stone=0
 def garden(X,Y,w,d,k,h,sc):
  nonlocal stone
  here=locate(X,Y,w,d)
  if not here:return
  x,y,z=here;top=foundation(x,y,w,d,h,z,int(U(0,2.99)))
  footprints[-1].update(surface=round(z,4),planting=k)
  xx=x+U(-.18,.15)*w;yy=y+U(-.14,.13)*d
  if k in ('樟','柏','秋','山樟'):
   kind={'樟':'香樟','柏':'侧柏','秋':'秋树','山樟':'香樟'}[k]
   if k=='山樟':xx=x+w*.194;yy=y+.118*d
   plant(kind,xx,yy,top-.027,sc,tilt=.049)
   mat=Mesh();rootplate(mat,0.,0.,0.,sc)
   mat.finish('花台 · 露根',pos=(xx,yy,top),uv=True)
   if k=='柏':
    plant(kind,x-.235*w,y-.246*d,top-.057,sc*.664,tilt=.081)
  if k in ('山','山樟','竹'):
   # The largest groups contain a main stone, a tucked-away secondary ridge and loose broken feet.
   az=U(0,tau)
   ht={'山':3.537,'山樟':2.81,'竹':1.781}[k]*U(.87,1.112)
   ht=min(ht,.731*min(w,d))
   for j,(u,v,a,b1) in enumerate([(-.167,-.044,1.,.948),(.062,-.221,.639,.87),(-.284,.218,.486,.791)]):
    peak(x+w*u,y+d*v,top-.026-j*.069,stone+j,ht*a,b1,az+j*.79)
   stone+=1
   for j in range(7):
    a=j*tau/7+U(-.34,.32)
    plant('苔石',x+.32*w*cos(a),y+.292*d*sin(a),top-.084,U(.183,.412))
   for j in range(1 if k=='山樟' else 2):
    plant('青竹',x+w*(.189-.291*j),y+d*(.19+.097*j),top-.084,U(.385,.693)*sc)
  # Big leaves at ground level form continuous drifted groups; chrysanthemums are concentrated in one corner.
  for i in range(6+round(w*d*.291)):
   a=U(-pi,pi);q=U(.199,.389)
   px=x+w*q*cos(a);py=y+d*q*sin(a)
   kind='芙蓉' if i%4==0 else '矮丛'
   plant(kind,px,py,top-.032,U(.379,.705) if kind=='芙蓉' else U(.217,.536))
  off=U(0,tau);shade=R.randrange(4)
  for i in range(9):
   a=off+i*.316
   mums(x+w*.394*cos(a),y+d*.391*sin(a),top-.006,U(.74,1.21),shade+(i%4==2))
  for i in range(round(w*d)):
   plant('草汀',x+w*U(-.398,.398),y+d*U(-.386,.396),top-.031,U(.741,1.57))
 # Raised areas are not laid out on a repeated grid. Keep the ceremonial walk and the transverse gates clear.
 plan=[
  (-19.7,32.16,5.32,4.15,'柏',.476,.848),(18.7,31.87,6.53,4.83,'樟',.449,.859),
  (-16.3,52.42,4.69,4.21,'山',.482,.822),(22.29,52.02,4.73,4.03,'竹',.381,.893),
  (-14.56,65.44,4.91,3.39,'樟',.423,.668),(15.18,65.07,4.24,4.06,'柏',.428,.71),
  (-17.8,118.58,7.34,5.63,'山樟',.428,1.056),(20.89,118.69,4.96,4.78,'秋',.548,.816),
  (12.09,120.38,3.22,3.08,'竹',.449,.733),(-34.87,124.01,6.13,6.11,'樟',.319,.82),
  (-22.36,138.43,5.81,4.41,'柏',.414,.774),(17.84,138.83,6.03,5.08,'山',.468,.979),
  (-12.54,194.61,3.73,3.23,'竹',.469,.871),(19.99,195.13,4.45,3.32,'樟',.48,.79),
  (-19.81,212.87,7.87,6.47,'山樟',.392,1.157),(-12.83,216.85,3.96,3.41,'竹',.397,.903),
  (21.017,211.36,5.54,5.09,'柏',.419,.848),(13.53,215.68,5.54,4.39,'秋',.457,.906),
  (-18.94,271.07,4.93,3.572,'樟',.396,.721),(19.871,270.66,5.92,3.821,'竹',.49,.716),
  (-23.83,288.26,6.93,5.913,'山',.383,1.082),(-14.84,291.43,4.713,4.67,'秋',.459,.822),
  (17.98,288.78,7.91,6.674,'山樟',.387,.941),(27.119,291.04,4.251,4.517,'竹',.461,.892),
  (-18.81,338.53,5.687,3.791,'柏',.459,.886),(21.57,338.857,4.876,4.24,'樟',.421,.947),
  (-27.7,355.44,4.331,5.473,'秋',.419,.777),(18.83,355.87,7.416,4.341,'山樟',.456,.81)]
 for row in plan:garden(*row)
 for i,(ax,ay,s) in enumerate([(10.37,69.41,1.396),(28.47,64.698,1.05),(9.61,141.92,1.38),(25.94,142.98,1.171),(9.08,220.88,1.423),(23.29,221.37,1.269),(8.7,295.031,1.384),(19.539,295.73,1.048)]):
  for sign in (-1,1):
   for j in range(1+(i+int(sign<0))%2):
    size=s*U(.932,1.009)*(.676 if j else 1.)
    here=locate(ax*sign+j*sign*1.431,ay+U(-.226,.207)-j*.491,size,size,True)
    if here:pot(*here,size,i%4,i+int(sign<0),not j)
 # Low stone seats in the shade, with a chamfered top and two stone piers. Never on the central walk.
 for X,Y,ang in [(-20.75,122.83,.048),(21.91,122.93,-.081),(-20.54,208.12,-.114),(20.33,215.647,.11),(23.294,292.391,.086),(-22.941,293.22,-.017)]:
  here=locate(X,Y,2.247,.924,True)
  if not here:continue
  x,y,z=here;mat=Mesh()
  for s in [-1,1]:
   mat.box(.671*s,0,.051,.401,.466,.154,pick(slates))
   mat.box(.671*s,0,.226,.263,.34,.261,pick(slates))
   mat.box(.671*s,0,.341,.381,.451,.094,pick(slates))
  mat.box(0,0,.428,2.118,.592,.137,pick(slates));mat.finish('花下 · 条石凳',pos=(x,y,z),angle=ang,uv=True,bev=.018)
  register('花下条石凳',x,y,2.247,.924,.498,'seat')
 # Walking service and gate duty. Separate spatial splines. Review entire curves against old routes and curbs.
 group('46b｜重殿 · 进退与听候')
 times=np.arange(1246,1447)
 def row(x,y,X,Y,label,dye,curve=.1,turn=0.):
  p=np.array([x,y]);q=np.array([X,Y]);delta=q-p;dist=np.linalg.norm(delta)
  side=np.array([-delta[1],delta[0]])/max(.001,dist)
  phase=U(0,2*pi)
  u=(times-1249)/191
  a=u+.081*u*(1-u)*(2*u-1)+.0041*np.sin(u*10.1+phase)
  path=p+delta*a[:,None]+side[:,None].T*(np.sin(a*pi)*curve+.016*np.sin(52*a+phase))[:,None]
  if min(np.abs(path[:,0]))<2.74:return False
  if np.linalg.norm(path[None,:,:]-oldpaths,axis=2).min()<1.178:return False
  for pp in traces:
   if np.linalg.norm(path-pp['p'],axis=1).min()<1.082:return False
  for obj0 in footprints:
   if np.linalg.norm(np.maximum(np.abs(path-obj0['center'])-np.array(obj0['extent'])*.5,0),axis=1).min()<.643:return False
  for tx,ty in trunks:
   if np.linalg.norm(path-[tx,ty],axis=1).min()<1.269:return False
  floor=[]
  for pt in path:
   z,_=h0(*pt)
   if not -.075<z<.071:return False
   floor.append(z)
  for pt in path[::8]:
   for dx,dy in [(-.364,0),(.364,0),(0.,-.364),(0.,.364)]:
    if h0(pt[0]+dx,pt[1]+dy)[0]>.109:return False
  traces.append(dict(p=path,levels=floor,dye=dye,role=label,angle=radians(turn) if dist<.04 else atan2(delta[0],-delta[1]),distance=dist,phase=phase))
  return True
 for j,(cy,ey,ay,sy) in enumerate([(58.,63.36,42.,27.11),(132.,135.37,114.453,116.77),(200.,205.24,185.74,208.22),(278.,282.8,260.776,286.23),(344.,348.331,334.768,348.749)]):
  for sign in [-1,1]:
   row(sign*3.071,ey,sign*3.071,ey,'守门',19,0,-sign*27.)
   xx=(8.444+U(-.27,.449))*sign
   if (j+int(sign>0))%2:row(xx,ay,xx+sign*.424,ay+6.114,'传话',7,.179*sign)
   else:row(xx,ay+5.773,xx+sign*.233,ay-.177,'提盒',14,.327*sign)
  side=-1 if j%2 else 1
  row(14.911*side,sy,7.981*side,sy+.667,'捧卷',8,-.378)
  row(16.481*side,sy-.554,9.481*side,sy+.146,'随从',18,-.213)
  for sign in [-1,1]:
   for m in range(7):
    x=U(27.12,48.07)*sign;y=cy+U(-10.62,13.141)
    ang=pick([.0,pi,.5*pi,-.5*pi])+U(-.147,.097)
    if row(x,y,x+cos(ang)*6.947,y+sin(ang)*6.947,pick(['捧卷','提盒','传话','随从']),pick([21,15,4,8,18]),U(-.5,.5)):break
 def material_by(i):
  return Mtl['布匹 · %02d'%({0:7,5:14,23:13}.get(i,i))]
 def make_walker(item):
  name=item['role'];dye=item['dye'];route=item['p'];s=U(.924,1.041);a=item['angle'];phase=item['phase']
  # Robe, gaiters, hands and the box are real geometry even when the subject is only a few pixels across.
  me=pick([m for m in D.meshes if m.name.startswith('行路 · 衣') and len(m.polygons)==260]).copy()
  me.name='后寝 · '+name
  me.materials[0]=material_by(dye)
  o=instance(me,(0.,0.,0.),a,s,name='重殿 · '+name)
  leg=pick([me for me in D.meshes if me.name.startswith('行路 · 足')])
  legs=[instance(leg,(0,0,.858),a,s,name='重殿 · 步履') for j in range(2)]
  if name in ('提盒','捧卷'):
   M=Mesh()
   if name=='提盒':
    M.lathe((0,-.276,1.168),[(.183,0),(.192,.027),(.182,.151),(.194,.161),(.19,.192),(.117,.212),(.041,.214),(.031,.237)],Mtl['漆木 · 烟褐'],16)
    M.lathe((0,-.276,1.277),[(.186,-.005),(.186,.005)],Mtl['包铜'],16)
   else:
    for k in range(3):
     M.rod((-.219,-.283+.041*k,1.19+.053*(k==1)),(.216,-.283+.041*k,1.19+.053*(k==1)),.041,Mtl['皮纸'],8)
   M.finish('重殿 · 手持',parent=o)
  speed=float(item['distance'])*24/191;travel=speed>.054
  points=[]
  for j in range(0,len(times),2):
   f=int(times[j]);x,y=route[j];z=item['levels'][j];t=(f-1249)/24
   ph=phase+(5.7+.812*speed)*t;u=sin(ph) if travel else 0.
   facing=a
   if travel:
    dx,dy=route[min(j+7,200)]-route[max(0,j-7)]
    da=atan2(dx,-dy)-a
    facing+=atan2(sin(da),cos(da))
   else:facing+=.091*sin(t*1.071+phase)
   put(o,f,(x,y,z+.013-.0125*cos(2*ph)*int(travel)),(.031+.009*sin(2*ph),.013*cos(ph),facing+.056*u))
   for sign,legob in zip([-1,1],legs):
    put(legob,f,(x+sign*.085*cos(facing),y+sign*.085*sin(facing),z+.853*s),(.271*speed*u*sign,0.,facing))
   if j%6==0 or j==200:points.append([f,round(x,4),round(y,4),round(z,4)])
  return dict(name=o.name,action=name,dye=dye,first=int(times[0]),last=int(times[-1]),points=points)
 played=[make_walker(q) for q in traces]
 gaps=[np.linalg.norm(q['p'][None,:,:]-oldpaths,axis=2).min() for q in traces]
 for i,q in enumerate(traces):
  for q2 in traces[i+1:]:gaps.append(np.linalg.norm(q['p']-q2['p'],axis=1).min())
 table=dict(features=footprints,performers=played,nearestPerson_m=round(float(min(gaps)),4),clearMatters=['建筑与地面逐点采样','对照花台外沿、旧树根、此前设定的远景路线'],checkedFrames=len(times),unused=notes)
 (root/'records/private.json').write_text(json.dumps(table,ensure_ascii=False,indent=1),encoding='utf8')
 note('YARDS',len(footprints),'beds',sum(x['category']=='bed' for x in footprints),'walkers',len(played),'missed',notes,'nearest',table['nearestPerson_m'])
private_yards()
