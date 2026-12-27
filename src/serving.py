"""Last action: at the sound of the arriving party the attendant looks up,
settles the tray on the stand and releases the load. Geometry attached to the same 
carrier in all camera positions. Timeline is in the scene's 24 fps clock."""
import ast
from mathutils import Euler
def take_defs(module,names):
 f=root/('src/'+module+'.py')
 a=ast.parse(f.read_text(encoding='utf-8'))
 a.body=[x for x in a.body if isinstance(x,ast.FunctionDef) and x.name in names]
 exec(compile(a,str(f),'exec'),globals())
take_defs('actors',['smooth01','alignbone','twojoint'])
take_defs('sleeve',['make_sleeve','sew'])
group('19d｜东苑水榭')
R.seed(556103)
liner=D.materials['里衣']
def high_table(owner,tray,center,height,pedestal):
 wood=D.materials['楠木'];edge=D.materials['老漆木'];side=D.materials['雨痕老木'];carve=D.materials['望板 · 赭'];lid=D.materials['漆木 · 烟褐']
 M=Mesh();w=.893;d=.413;h=height
 # Tapered legs, aprons with an ogee corner, inset panel and twin lower stretchers.
 for sx in (-1,1):
  for sy in (-1,1):
   x=sx*(w*.5-.067);y=sy*(d*.5-.049)
   corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
   for k,(r,z) in enumerate([(.024,-.006),(.025,.038),(.022,.074),(.026,h*.556),(.029,h-.126),(.031,h-.039)]):
    j=len(M.v)
    for dx,dy in corners:
     M.v.append((x+r*dx+sx*.019*(1-z/h),y+r*dy+sy*.008*(1-z/h),z))
    if k:M.bridge(j-4,j,4,edge if k in (1,5) else wood,False)
   M.poly(tuple(range(j,j+4)),wood)
   M.box(x,y,h-.146,.068,.063,.021,carve)
   for i in range(12):
    u=i/12.;v=(i+1)/12.
    def p(t):return x-sx*(.019+t*.127),y,h-.092-.136*(1-t)**3
    M.beam(p(u),p(v),.018,.024,edge)
   M.box(x,y,h-.078,.072,.067,.04,edge)
  M.box(sx*(w*.5-.064),0,h-.087,.038,d-.094,.064,wood)
  M.box(sx*(w*.5-.049),0,.147,.031,d-.09,.037,side)
  M.box(0,sx*(d*.5-.046),h-.081,w-.092,.036,.049,edge)
  M.box(0,sx*(d*.5-.055),.196,w-.089,.034,.038,wood)
 for t in (-1,1):
  M.box(0,t*(d*.5-.021),h-.023,w,.042,.046,wood)
  M.box(0,t*(d*.5-.017),h-.041,w+.006,.042,.009,carve)
  M.box(t*(w*.5-.023),0,h-.023,.046,d-.082,.046,wood)
  M.box(t*(w*.5-.021),0,h-.041,.051,d-.066,.009,carve)
  M.box(0,t*(d*.5-.038),h-.051,w-.019,.031,.017,lid)
 M.box(0,0,h-.018,w-.091,d-.081,.036,wood)
 M.finish('水榭 · 置茶小案',pos=(center.x,center.y-.087,0.),parent=owner,uv=True,bev=.002)
 # Short feet below the serving tray bridge the fingers at the instant they come out.
 M=Mesh()
 for i in (-1,1):
  M.box(i*.078,0,-.021,.027,.173,.023,carve)
  for j in (-1,1):
   M.box(i*.078,j*.064,-(pedestal+.022)*.5,.027,.029,pedestal-.022,wood)
   M.box(i*.078,j*.064,-pedestal+.005,.033,.033,.01,edge)
   M.beam((i*.078,j*.013,-.018),(i*.078,j*.061,-pedestal+.014),.012,.014,carve)
 M.finish('茶盘 · 矮足',uv=True,bev=.0019,parent=tray)
def tea_service():
 owner=D.objects['63 · 榭下奉茶']
 children=sorted(owner.children,key=lambda ch:ch.name)
 def one(prefix):return next(a for a in children if a.name.startswith(prefix))
 def pair(prefix):
  a,b=[o for o in children if o.name.startswith(prefix)]
  return {-1:a,1:b}
 chest,skirt,head,tray=[one(n) for n in ('交领衣','衣裾','面 ·','茶盘')]
 feet=pair('履');hands=pair('掌');legs=pair('衣纹 · thigh');shank=pair('衣纹 · shin');wristbone=pair('腕与里袖')
 sleeves={-1:one('通袖 · 左'),1:one('通袖 · 右')}
 assert hands[-1].location.x<hands[1].location.x
 centre=V((.014,-.568,.882));pedestal=.083;height=centre.z-pedestal
 high_table(owner,tray,centre,height,pedestal)
 guides={}
 for side,sleeve in sleeves.items():
  # The old fabric is completely replaced by new constrained sleeves; preserve the actual yarn material IDs.
  old=list(sleeve.data.materials)
  proto,guide=make_sleeve(old[0],old[1],'service',side)
  proto.data.materials.append(old[-1])
  for p in proto.data.polygons:
   if len(p.vertices)==32:p.material_index=3
  me=proto.data;sleeve.data=me;kill(proto)
  guides[side]=(sleeve,guide)
  e=me.attributes.new('crease_edge','FLOAT','EDGE')
  for p in me.edges:
   if min(p.vertices)>=len(me.vertices)-32:e.data[p.index].value=.89
  for ob in (hands[side],wristbone[side],sleeve,legs[side],shank[side]):
   ob.animation_data_clear()
 for o in [head,skirt,chest,tray]:o.animation_data_clear()
 metrics=[];prior={}
 for f in range(1002,1141):
  t=(f-1009)/24
  def g(a,b):return smooth01((f-a)/(b-a))
  attend=g(1019,1033);approach=g(1034,1074)
  bow=g(1046,1087)-g(1092,1124)
  sink=g(1058,1086)-g(1095,1122)
  down=g(1048,1088);release=g(1088,1103);retreat=g(1099,1126)
  inhale=sin(t*2.416+.491)
  yaw=.052-.069*approach-.028*retreat+.012*inhale
  pelvis=V((.009*cos(1.584*t)+.007*bow,.022*bow,.854-.035*sink+.0027*inhale))
  chestrot=Euler((.048+.467*bow+.009*inhale,.008*sin(t*3.1)+.018*bow,yaw))
  bm=chestrot.to_matrix()
  put(chest,f,tuple(pelvis),chestrot)
  put(skirt,f,tuple(pelvis),(.008+.024*bow,.0,.012*inhale))
  eyes=pelvis+bm@V((0,-.028,.705))
  put(head,f,tuple(eyes),(.22-.167*attend+.146*g(1039,1055)+.354*bow-.144*g(1099,1123)+.014*inhale,.019*sin(t*2.169+.2),.094-.357*attend+.318*approach-.142*retreat+.036*cos(2.613*t)))
  # A single rigid set. Approach leads the bow. A short lift and quiet deceleration precede contact.
  pt=V((centre.x+.013*cos(1.628*t)*(1-approach),-.303-.265*approach,-.0))
  pt.z=1.067+.038*(g(1033,1049)-g(1049,1084))-(1.067-centre.z)*down+.004*inhale*(1-down)
  lean=1-down
  rot=Euler((-.008*lean+.011*inhale*lean,.017*lean*sin(t*2.84),.046*lean*cos(t*1.71)))
  if f>=1088:pt=centre.copy();rot=Euler((0.,0.,0.))
  put(tray,f,tuple(pt),rot)
  frameinfo=[f,*pt]
  for side in (-1,1):
   # Small knee flexion vertically accompanies the hip movement. Neither foot translates.
   h=pelvis+V((side*.087,0.,.0));ank=feet[side].location.copy()
   knee=twojoint(h,ank,V((side*.047,-1,0)),.424,.414)
   alignbone(legs[side],f,h,knee,.424,prior);alignbone(shank[side],f,knee,ank,.414,prior)
   shoulder=pelvis+bm@V((side*.18,-.005,.501))
   grip=pt+rot.to_matrix()@V((side*(.181+.011*down),.083+.026*down,-.034))
   release_pt=grip+V((side*.119*release,.034*release,.005*release))
   rest=pelvis+bm@V((side*.081,-.226,.152+.021*side))
   wrist=release_pt.lerp(rest,retreat)
   wrist.z+=.087*sin(pi*retreat)
   wrist.y+=.027*sin(pi*retreat)
   handrot=Euler((-1.564+.231*retreat,side*(1.39-1.276*retreat),-side*(.367-.369*release+1.10*retreat)))
   elbow=twojoint(shoulder,wrist,V((side*(.431+.368*release),.571,-1.16)),.304,.276)
   alignbone(wristbone[side],f,elbow,wrist,.274,prior)
   put(hands[side],f,tuple(wrist),handrot)
   frameinfo+=[(wrist-shoulder).length,(elbow-wrist).length]
   if f%2==0:sew(guides[side],f,shoulder,elbow,wrist,t)
  metrics.append(frameinfo)
 for side,ob in sleeves.items():
  for key in ob.data.shape_keys.key_blocks:
   a=np.empty(len(key.data)*3,'f');key.data.foreach_get('co',a)
   p=a.reshape(-1,32,3)
   u=np.linspace(0,1,len(p))[:,None,None]
   w=1-.233*np.exp(-((u-.247)/.236)**2)-.124*np.exp(-((u-.86)/.228)**2)
   p[:]=p*w+(1-w)*p.mean(axis=1,keepdims=True)
   key.data.foreach_set('co',a)
 # Independent short glances precede changes in head direction.
 k=head.data.shape_keys.key_blocks.get('视线跟随')
 if k:
  for f in range(1004,1134):
   k.value=float(np.interp(f,[1004,1014,1018,1030,1037,1040,1060,1087,1095,1099,1110,1116,1134],[.21,.296,-.55,-.56,-.37,.071,.137,-.061,.137,-.516,-.391,-.12,-.19]))
   k.keyframe_insert(data_path='value',frame=f)
 # A restrained tilt brings the tray's feet and the solid top into view. Action is kept on the same lens.
 cam=D.objects['镜 · terrace']
 cp=root/'records/extra_cameras.json';table=json.loads(cp.read_bytes())
 base=table.get('terraceOriginal') or table['terrace']
 table['terraceOriginal']=base
 track=[]
 for i,row in enumerate(base):
  f=row[0];p=V(row[1:4]);direction=V(row[4:7])
  tilt=.147*(smooth01((f-1044)/37.)-smooth01((f-1097)/29.))
  q=p+direction*row[8];q.z-=tilt
  d=(q-p).normalized()
  put(cam,f,tuple(p),d.to_track_quat('-Z','Y').to_euler())
  dist=(q-p).length-.205*tilt/.147
  cam.data.dof.focus_distance=dist;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
  track.append([f,*[round(v,6) for v in (*p,*d,row[7],dist)]])
 table['terrace']=track
 cp.write_text(json.dumps(table,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 A=np.array(metrics)
 after=A[A[:,0]>=1088]
 info=dict(contact=1088,first=1009,owner=owner.name,sourceClock=1009,maximumReach_m=float(A[:,[4,6]].max()),maximumForearm_m=float(A[:,[5,7]].max()),
  maxSlideAfterContact_mm=float(np.max(np.linalg.norm(after[:,1:4]-after[0,1:4],axis=1))*1000),minGap_mm=float(1000*(A[:,3].min()-height-pedestal)),localCenter=list(centre),tableHeight=height,trayHeight=pedestal)
 (root/'records/tea.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf8')
 note('TEA',info)
tea_service()
