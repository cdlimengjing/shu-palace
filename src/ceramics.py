"""A real set-down. One common clock drives two arms, a stoneware bowl and its sound cue.
The ceramicist's hands are cropped from the MPFB CC0 body including all five digits.
Wrist axes are recovered from the joints. Grip fitted in bowl space; each elbow has a pole vector."""
def potter_hand():
 import numpy as np, gzip, math
 from pathlib import Path
 from collections import defaultdict
 m=root/'assets/mpfb'
 v=[];groups=defaultdict(set);fs=[];group=''
 for line in (m/'base.obj').read_text().splitlines():
  w=line.split()
  if not w:continue
  if w[0]=='v':v.append([float(x) for x in w[1:]])
  elif w[0]=='g':group=w[1]
  elif w[0]=='f':
   f=tuple(int(x.split('/')[0])-1 for x in w[1:])
   groups[group].update(f)
   if group=='body':fs.append(f)
 p=np.array(v)
 with gzip.open(m/'asian-male-young.target.gz','rt') as fp:
  for line in fp:
   q=line.partition('#')[0].strip().split()
   if q:p[int(q[0])]+=np.array(q[1:4],float)
 positions={k:p[list(its)].mean(0) for k,its in groups.items()}
 def unit(a):return a/np.linalg.norm(a)
 cw=positions['joint-l-hand'];middle=np.array([[positions['joint-l-finger-%d-%d'%(k,j)] for j in (1,2,3,4)] for k in (1,2,3,4,5)])
 ex=unit(middle[1:,0].mean(0)-cw);ez=unit(middle[1,0]-middle[-1,0]);ey=unit(np.cross(ez,ex));ez=unit(np.cross(ex,ey))
 T=np.array([ey,-ex,ez]).T*.094
 q=(p-cw)@T
 joints=((middle-cw)@T)
 ids={i for i in groups['body'] if q[i,1]<.0295 and abs(q[i,0])<.133 and abs(q[i,2])<.158}
 faces=[f for f in fs if set(f)<=ids]
 ids=sorted({u for f in faces for u in f})
 key={t:j for j,t in enumerate(ids)}
 faces=[tuple(key[i] for i in f) for f in faces]
 return q[ids].copy(),faces
def potter():
 R.seed(13117)
 global liner
 group('19a｜南岸早市')
 base=next(o for o in S.objects if o.name.startswith('11 · 布店伙计'))
 base.name='11 · 陶肆伙计'
 # The stall is built at full scale. Keep the original boards and remove only the old display vases.
 shop=next(o for o in S.objects if o.name.startswith('摊头 · 陶器'))
 bm=bmesh.new();bm.from_mesh(shop.data)
 left=set(bm.verts);discard=[]
 while left:
  pt=left.pop();curr=[pt]
  for v in curr:
   for edge in v.link_edges:
    w=edge.other_vert(v)
    if w in left:curr.append(w);left.remove(w)
  if min((shop.matrix_world@v.co).z for v in curr)>.6688:discard.extend(curr)
 bmesh.ops.delete(bm,geom=discard,context='VERTS')
 bm.to_mesh(shop.data);bm.free()
 chest=next(o for o in base.children if o.name.startswith('交领'))
 head=next(o for o in base.children if o.name.startswith(('面 ·','发式 · ')))
 for ch in list(base.children):
  if ch.name.startswith(('掌','衣纹 · upper','衣纹 · fore','腕与里袖','通袖 · ')):kill(ch)
  elif ch.name.startswith('衣纹 · thigh'):
   for v in ch.data.vertices:
    r=.585+.415*min(1,max(0,(v.co.z-.204)/.15))
    v.co.x*=r;v.co.y*=r
  elif ch.name.startswith('衣裾'):
   # The hip folds fall over the forward knee instead of terminating inside the trousers.
   for k in ch.data.shape_keys.key_blocks:
    pts=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',pts)
    rows=pts.reshape(-1,3)
    z=rows[:,2];fall=np.clip((.065-z)/.19,0,1)**1.13
    rows[:,1]-=fall*.064
    rows[:,0]*=1.+fall*.092;rows[:,1]*=1.+fall*.162
    k.data.foreach_set('co',pts)
 chest.animation_data_clear();head.animation_data_clear()
 group('34｜百货与市棚')
 # Rural kilns produced variation in the glaze: lip pooling, pinholes, iron speck and exposed foot.
 def glaze(n,c1,c2):
  t=Shader(n,c1,.27)
  u=t.tex()
  x,y,z=t.split(u)
  p=t.vec('MULTIPLY',u,(1.17,1.17,.623))
  n=t.noise(p,42,5,.691,.47);m=t.noise(u,684,4,.609,.136)
  basecol=t.mix(t.remap(n,.22,.83,.011,.846),c1,c2)
  t.set('Base Color',t.mix(t.remap(m,.733,.814,0,.841),basecol,'4a2e22'))
  t.set('Roughness',t.remap(n,.231,.856,.206,.437))
  t.set('Coat Weight',.167);t.set('Coat Roughness',.279)
  t.bump(t.op('ADD',n,t.op('MULTIPLY',m,.686)),.192,.00054)
  return t.m
 glaze1=glaze('青白 · 流釉','809a89','c0bca3')
 glaze2=glaze('黄褐 · 窑变','37180d','985634')
 glaze3=glaze('宝蓝 · 钴彩','12304b','324a59')
 glaze4=glaze('乌褐 · 罐','1a150d','3f2a21')
 baseclay=mat('泥炉')
 timber=mat('杉木横板');wood=mat('雨痕老木')
 linen=mat('篷布4')
 # Stand, in world space. Its exact datum is also used by the animation.
 scale=base.scale.x
 py=-.646;px=-.021;level=.849
 wp=base.matrix_world@V((px,py,0));sx=wp.x;sy=wp.y
 ztop=(level-base.location.z)/scale
 M=Mesh()
 for a in [-1,1]:
  for d in [-1,1]:
   M.box(sx+.128*a,sy+.087*d,.748,.041,.041,.158,wood)
  M.box(sx,sy+.086*a,level-.042,.274,.016,.034,timber)
  M.box(sx+.133*a,sy,level-.042,.016,.187,.034,timber)
 M.box(sx,sy,level-.015,.359,.265,.03,timber,-.025)
 M.box(sx,sy,level-.0008,.278,.207,.00141,linen,.04)
 M.finish('窑口 · 器座',uv=True,bev=.00049)
 # Measured cross section from the foot ring to the return and inner well.
 profile=[(.032,.0),(.042,.0),(.042,.005),(.038,.009),(.041,.014),(.047,.019),(.054,.024),(.061,.03),(.067,.037),(.073,.045),(.078,.053),(.083,.064),(.086,.075),(.088,.085),(.089,.091),(.09,.095),(.089,.097),(.087,.0974),(.085,.0966),(.084,.092),(.082,.079),(.079,.068),(.076,.061),(.071,.053),(.064,.044),(.056,.037),(.049,.032),(.041,.028),(.032,.026),(.017,.024),(.001,.024)]
 def bowl(p,fg,s,seed):
  # Fixed radial warp follows the body, even in the point of contact.
  C=V(p)
  def pos(rr,t,z):
   r=rr*s*(1+.00472*cos(t*2+seed)+.00205*cos(t*3.013+z*37.6))
   return C+V((r*cos(t),r*sin(t),s*(z+.00067*sin(t*4+seed)*min(1,z/.055))))
  for i,(r,z) in enumerate(profile):
   start=len(M.v)
   for j in range(72):M.v.append(tuple(pos(r,tau*j/72,z)))
   if i:M.bridge(start-72,start,72,baseclay if i<4 else fg,True)
  M.poly(tuple(range(start,start+72)),fg,True)
  def rim(t,z,r):return pos(r,t,z)
  for r,h,radius in [(.08866,.082,.00056),(.08924,.0873,.00084),(.08382,.0862,.00071),(.04168,.0132,.00051),(.07952,.055,.00063)]:
   M.tube([rim(t,h,r) for t in np.linspace(.0,tau,109)],s*radius,glaze3,6)
  for i in range(16):
   a=tau*i/16
   for side in (-1,1):
    pts=[]
    for t in np.linspace(0,1,16):
     z=.0586+.0198*sin(t*pi)
     rr=np.interp(z,[.053,.064,.075,.085],[.078,.083,.086,.088])+.00024
     pts.append(pos(rr,a+side*(.184*t+.013*sin(t*5.42)),z))
    M.tube(pts,.000842*s,glaze3,5)
   M.ball(pos(.08675,a,.0749),.00148*s,glaze3,7)
 M=Mesh()
 bowl((0,0,0),glaze1,1.,.483)
 dish=M.finish('陶肆 · 正在放下的青碗',uv=True);dish.parent=base
 M=Mesh()
 for x,y,r,h,c0,b0 in [(33.951,-247.851,.149,.328,glaze2,1),(34.28,-247.535,.105,.133,glaze4,0),(35.494,-247.834,.156,.341,glaze4,1),(35.253,-247.52,.099,.157,glaze2,1),(35.808,-247.814,.133,.248,glaze2,0),(34.943,-247.619,.092,.189,glaze1,1)]:
  kind=[[(.39,.0),(.46,.022),(.454,.043),(.389,.048),(.529,.156),(.683,.306),(.834,.542),(.961,.79),(1,.968),(.989,1),(.92,.988),(.881,.773),(.674,.412),(.446,.249),(.172,.161)],[(.5,.0),(.534,.026),(.506,.056),(.66,.208),(.866,.38),(.983,.564),(1,.637),(.94,.728),(.766,.821),(.431,.88),(.397,.922),(.43,.958),(.472,.976),(.469,.993),(.421,1),(.352,.991),(.337,.943),(.406,.873),(.721,.797),(.88,.678),(.822,.483),(.47,.194)]][b0]
  M.lathe((x,y,.669),[(r*u,h*w,baseclay if j<2 else c0) for j,(u,w) in enumerate(kind)],c0,45)
  for u,w in kind[3:7]:
   M.tube([(x+r*u*cos(a),y+r*u*sin(a),.669+h*w+.0008*cos(5*a)) for a in np.linspace(0,tau,64)],.00187,c0,5)
 for i in range(4):bowl((34.031,-247.542,.669+i*.037),glaze1,.94,.731*i)
 M.finish('陶肆 · 釉色与圈足',uv=True)
 # The sleeve is sewn over a fixed-length two-segment arm. Both hands share the bowl's transform
 # until it comes to rest. Maximum reach, finger spacing and the seating datum are recorded.
 sleeve_src=(root/'src/sleeve.py').read_text(encoding='utf8')
 src=(root/'src/actors.py').read_text(encoding='utf8')
 robes=(root/'src/robes.py').read_text(encoding='utf8')
 exec(robes[robes.index('def drape'):robes.index('def band')],globals())
 exec(sleeve_src,globals())
 exec(src[src.index('def twojoint'):src.index('def action(')],globals())
 liner=mat('里衣');cloth=mat('布匹 · 17');trim=mat('布匹 · 03')
 skin=next(m for m in chest.data.materials if m.name.startswith('面色'))
 vert,faces=potter_hand()
 rest=vert.copy();fitted=rest.copy();wx=.096;wy=.093;wz=.051
 x,y,z=fitted.T
 # Low flex of the distal phalanges, shortened radial projection at the distal joint.
 curl=np.clip((-y-.099)/.075,0,1)
 x-=curl*curl*.0212
 y+=curl*curl*.0054
 thumb=np.clip((z-.041)/.022,0,1)*np.clip((-x-.006)/.021,0,1)*np.clip((-y-.012)/.036,0,1)*np.clip((y+.108)/.008,0,1)
 z-=thumb*.0072
 x+=thumb*.015
 z-=np.clip((z-.019)/.01,0,1)*np.clip((-y-.095)/.035,0,1)*.0134
 z-=.0046*curl
 # Thumb crosses over the flared lip. Keep the middle of its pad above the return.
 z[:]=np.where((thumb>.319)&(np.hypot(x+wx,y+wy)<.091),np.maximum(z,.0496+np.maximum(0,z-.0496)*.839),z)
 r=np.hypot(x+wx,y+wy)
 rad=np.interp(z+wz,[.0,.014,.02,.03,.037,.045,.053,.064,.075,.085,.093,.0974],[.042,.041,.048,.061,.067,.073,.078,.083,.086,.088,.0897,.0895])
 # Smooth, continuous tangent over the upper lip. Reserve two millimetres for the ceramic glaze.
 cutoff=np.clip((z+wz-.0976)/.008,0,1)*np.clip((thumb-.159)/.36,0,1)
 target=np.maximum(rad+.00145+.00168*np.clip((z+.013)/.036,0,1),r)
 target=target*(1-cutoff)+r*cutoff
 x[:]=(x+wx)*target/np.maximum(r,.001)-wx;y[:]=(y+wy)*target/np.maximum(r,.001)-wy
 vertices_close=int(np.count_nonzero((r<rad+.001)&(z+wz<.0974)))
 items={}
 for side in (-1,1):
  M=Mesh()
  M.v=[(side*a,b,c) for a,b,c in fitted]
  for face in faces:M.poly(face if side==1 else face[::-1],skin,True)
  palm=M.finish('五指 · 承碗');palm.parent=base
  palm.shape_key_add(name='托住');openhand=palm.shape_key_add(name='撤手')
  openhand.data.foreach_set('co',np.asarray(rest*[side,1,1],np.float32).ravel())
  m=palm.modifiers.new('指节与甲床','SUBSURF');m.levels=1;m.render_levels=1;m.subdivision_type='CATMULL_CLARK'
  sle=params=fore=None
  sle,params=make_sleeve(cloth,trim,'service',side);sle.parent=base
  params=(*params[:3],params[3]*(1.-.293*np.clip((params[0]-1.29)/.671,0,1)),params[4],False,*params[6:])
  sle.data.materials.append(mat('布匹 · 25'));sle.data.polygons[-1].material_index=len(sle.data.materials)-1
  fore=reveal_arm(skin,'service');fore.parent=base
  items[side]=(palm,openhand,sle,params,fore)
 prior={};report=[];peak=0
 for f in range(-3,146):
  u=(f-14)/24
  def cubic(a,b0):return smooth01((f-a)/(b0-a))
  lift=cubic(9,35)-cubic(41,81);lower=cubic(40,81)
  orient=cubic(14,45)-cubic(48,79);leave=cubic(100,139)
  # The trunk anticipates the load and remains down while the hands release.
  bend=.259+.339*cubic(33,76)-.369*cubic(91,129)+.0067*cos(3*u)
  pelvic=V((-.007+.012*sin(u*1.58),0,.855-.032*cubic(53,79)+.032*cubic(95,127)))
  bodyrot=Euler((bend,-.013*sin(u*2),-.124*(1-lower)+.024*cos(u*1.54)))
  H=bodyrot.to_matrix()
  put(chest,f,tuple(pelvic),bodyrot)
  headtilt=.437+.214*lower-.452*cubic(91,125)
  put(head,f,tuple(pelvic+H@V((0,-.026,.709))),(headtilt,.026*cos(u*2.087),-.15*(1-lower)+.31*leave+.014*sin(u*1.69)))
  center=V((px+.062*(1-lower)+.033*orient,py+.212*(1-lower)-.041*orient,ztop+.126*(1-lower)+.061*lift))
  spin=Euler((-.16*orient+.055*(1-lower),-.083*orient,-.156*(1-lower)+.26*orient))
  rot=spin.to_matrix();put(dish,f,tuple(center),spin)
  dists=[]
  for side in (-1,1):
   palm,op,sle,par,fore=items[side]
   slip=cubic(82+side,99+side);back=cubic(89+side,120+side)
   wrist=center+rot@V((side*(wx+.064*slip+.069*back),wy+.17*back,wz+.038*slip+.087*back))
   handrot=rot@Euler((.442*back,-side*(.177*slip+.216*back),-side*.263*back)).to_matrix()
   shoulder=pelvic+H@V((side*.191,-.003,.497))
   d=(shoulder-wrist).length;dists.append(d);peak=max(peak,d)
   elbow=twojoint(shoulder,wrist,V((side*.629,.327,-1.12)),.304,.276)
   sew((sle,par),f,shoulder,elbow,wrist,u)
   k=sle.data.shape_keys.key_blocks[-1];pts=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',pts)
   v=pts.reshape(-1,3);low=np.maximum(abs(v[:,0]-px)-.171,abs(v[:,1]-py)-.137)
   v[:,2]+=np.maximum(ztop+.006-v[:,2],0)*np.clip((.037-low)/.029,0,1)
   k.data.foreach_set('co',pts)
   alignbone(fore,f,elbow,wrist,.274,prior)
   put(palm,f,tuple(wrist),handrot.to_euler())
   op.value=.71*cubic(87+side,104+side);op.keyframe_insert(data_path='value',frame=f)
  report.append([f,round((center.z-ztop)*scale,5),*[round(a,5) for a in dists]])
 info=dict(description='Last lift, settle on the stand, release both hands',contact=81,xy=[round(sx,5),round(sy,5),level],armLength=.58,max_distance=peak,contact_vertices=vertices_close,hand_topology=len(rest),sample=report)
 (root/'records/potter.json').write_text(json.dumps(info,indent=1))
 note('POTTER',sx,sy,level,'arm reach',peak,'contacts',vertices_close)
 if peak>.581:raise RuntimeError('elbow reach')
 if not (34.1<sx<34.78 and -247.949<sy< -247.596):raise RuntimeError('tray must be on the counter')
potter()
