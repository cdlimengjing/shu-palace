"""Joinery and finish schedules. Replace smooth cylinders with hewn, tapered timber.
The title of the principal hall and the blue-green ceramic roofs are retained."""
group('25｜柱网与装修')
R.seed(98623)
def hewn(name,colour,wear,clear=False):
 t=Shader(name,colour,.68)
 v=t.tex();p=t.pos();x,y,z=t.split(p)
 island=t.add('NewGeometry').outputs['Random Per Island']
 slow=t.noise(t.vec('MULTIPLY',v,(1.86,2.46,.71)),1.073,4,.693,.296)
 v0=t.vec('MULTIPLY',p,(11.07,10.29,.94))
 n=t.noise(v0,4.35,6,.592,.57)
 fine=t.noise(t.vec('MULTIPLY',p,(8.37,7.47,.64)),21.4,3.6,.587,.17)
 inv=t.remap(n,.163,.81,.424,1.476)
 woodcolor=t.mix(1,t.mix(t.remap(slow,.278,.676),'976947','604332'),t.op('MULTIPLY',inv,t.remap(fine,.317,.764,.654,1.12)),'MULTIPLY')
 age=t.remap(t.noise(p,.331,3.7,.569),.233,.763,.076,.91)
 footer=t.op('MINIMUM',t.op('ABSOLUTE',t.op('SUBTRACT',z,4.019)),t.op('ABSOLUTE',t.op('SUBTRACT',z,.58)))
 dusty=t.remap(footer,.017,.881,.79,.071,True)
 fray=t.op('MULTIPLY_ADD',slow,.579,t.op('MULTIPLY_ADD',fine,.172,t.op('MULTIPLY',n,.249)))
 mottled=t.op('ADD',fray,t.op('MULTIPLY',t.op('ADD',dusty,age),.063))
 bare=t.remap(mottled,.762-wear,.794-wear,0,.93,True)
 # A paint ridge ends at each flake. The exposed fibres are deeper and more absorbent.
 pigment=t.mix(t.remap(island,.08,.941, .193,.631),colour,'4a251a')
 pigment=t.mix(t.op('MULTIPLY',age,.247),pigment,'945844')
 d=t.mix(1,pigment,t.op('MULTIPLY',t.remap(n,.251,.713,.676,1.187),t.remap(slow,.133,.796,.534,1.341)),'MULTIPLY')
 pigment=t.mix(bare,d,woodcolor) if not clear else t.mix(.206,woodcolor,colour)
 chalk=t.op('MULTIPLY',dusty,t.remap(n,.21,.69,.13,.73))
 pigment=t.mix(chalk,pigment,'433529' if not clear else '413527')
 t.set('Base Color',pigment)
 t.set('Roughness',t.op('MINIMUM',.889,t.op('ADD',t.remap(slow,.17,.766,.531,.736),t.op('MULTIPLY',bare,.214))))
 t.set('Specular IOR Level',.173)
 norm=t.bump(n,.384 if clear else .21,.0029)
 norm=t.bump(t.op('SUBTRACT',1,bare),.417,.0034,norm)
 t.bump(fine,.29,.0021,norm)
 return t.m
timbers=[hewn('营柱 · 新髹','943126',.046),hewn('营柱 · 朱砂','802b20',.087),hewn('营柱 · 旧绛','6a291e',.113),
         hewn('营柱 · 退色','814332',.136),hewn('营柱 · 老木','724a33',.188,True),hewn('营柱 · 深褐','421f19',.102),hewn('营柱 · 露底','70412d',.175)]
scar=grain('节瘤暗隙','351f16',.82,.78)
splinter=grain('纤维旧茬','8d603d',.79,.51,(12,12,.366))
postjobs=[]
def renew_colonnades():
 masters=set();report=[]
 cats={o:co.name[:2] for co in D.collections for o in co.objects}
 for o in list(S.objects):
  if o.type!='MESH' or cats.get(o) not in ('02','04'):continue
  me=o.data
  if me in masters or red not in list(me.materials):continue
  masters.add(me)
  f0=me.materials.find(red.name)
  if f0<0:continue
  important=o.name.startswith(('端礼门','棂星门','承运门','承运殿','池心榭','园廊','前庭东西庑'))
  st=0 if o.name.startswith(('端礼门','棂星门','承运门','承运殿','圜殿','存心殿','广智门','体仁门','遵义门')) else 1 if '榭' not in o.name and '园廊' not in o.name else 2
  bm=bmesh.new();bm.from_mesh(me);killv=[];positions=[]
  for v in bm.verts:v.tag=False
  for f in bm.faces:
   if f.material_index!=f0 or len(f.verts)<9 or f.verts[0].tag:continue
   p=f.calc_center_median()
   if abs(f.normal.z)<.997:continue
   verts=[f.verts[0]];verts[0].tag=True
   for v in verts:
    for e in v.link_edges:
     a=e.other_vert(v)
     if not a.tag:a.tag=True;verts.append(a)
   if len(verts)!=len(f.verts)*2:continue
   lo=min(v.co.z for v in verts);hi=max(v.co.z for v in verts);radius=sum(hypot(v.co.x-p.x,v.co.y-p.y) for v in verts)/len(verts)
   if hi-lo<2.73 or radius<.117 or radius>.7:continue
   positions.append((p.x,p.y,lo,hi,radius))
   killv.extend(verts)
  if not killv:bm.free();continue
  bmesh.ops.delete(bm,geom=killv,context='VERTS');bm.to_mesh(me);bm.free();me.update()
  linked=[a for a in S.objects if a.data==me]
  for ref in linked:
   batch=[]
   for x,y,z,hi,r in positions:
    if st==0:idx=pick([0,1,1,1,2,2,3,2,1,1])
    elif st==2:idx=pick([2,3,3,4,4,5,5,6])
    else:idx=pick([1,2,2,2,3,4,5,6])
    batch.append((x,y,z,hi,r,R.randrange(1,2147482000),st,idx,int(important)))
    report.append([ref.name,round(x,3),round(y,3),round(r,3),idx])
   postjobs.append((ref,batch))
 (root/'records/columns.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
 note('posts',len(report))
Uidx=R.randint
renew_colonnades()
def repair():
 # Hand-set joinery and a second layer of narrow lattice strips over the paper.
 paper0=Shader('隔纸 · 竹帘纹','bb9b6e',.74)
 pp=paper0.pos()
 s=paper0.noise(paper0.vec('MULTIPLY',pp,(1.9,1.8,16)),11.73,4,.676,.29)
 spots=paper0.noise(pp,2.31,4,.67,.172)
 tt=paper0.mix(paper0.remap(spots,.26,.84,.29,.91),'78523a','cba778')
 paper0.set('Base Color',paper0.mix(1,tt,paper0.remap(s,.22,.767,.68,1.16),'MULTIPLY'))
 paper0.bump(s,.496,.0009)
 candle=grain('褪赭 · 格扇','55291b',.597,.416,(4.3,3.16,.82))
 brasspull=grain('铜包件 · 陈','927248',.438,.455)
 for j in range(-4,5):
  if j==0:continue
  m=Mesh();x=j*6
  # Four leaves per bay, five horizontal rails. The muntins project beyond the paper.
  for l in range(4):
   a=x+(l-1.5)*1.382+U(-.008,.009)
   for b1 in [-1,1]:
    m.box(a+b1*.668,-10.223,7.843,.097,.193,8.172,candle)
    m.box(a+b1*.605,-10.284,9.109,.041,.136,5.321,edgered)
   for h,w in [(3.847,.227),(5.028,.139),(6.356,.149),(11.734,.181),(11.898,.125)]:
    m.box(a,-10.246,h,1.363,.158,w,candle)
   for h in [4.43,5.73]:
    m.box(a,-10.218,h,1.239,.117,1.068,redwood)
    for u in (-1,1):
     m.box(a+u*.562,-10.31,h,.041,.074,.946,edgered)
     m.box(a,-10.316,h+u*.479,1.164,.077,.033,edgered)
     m.beam((a,-10.332,h+.338*u),(a+.401,-10.332,h),.038,.041,candle)
     m.beam((a,-10.332,h+.338*u),(a-.401,-10.332,h),.038,.041,candle)
   m.box(a,-10.186,9.05,1.243,.058,5.308,paper0.m)
   for r in range(13):
    z=6.444+r*.402
    for s in [-1,1]:
     m.beam((a-.591,-10.269,z+(s<0)*.394),(a,-10.269,z+(s>0)*.394),.033,.043,candle)
     m.beam((a,-10.269,z+(s>0)*.394),(a+.591,-10.269,z+(s<0)*.394),.033,.043,candle)
    m.box(a,-10.281,z,1.162,.059,.033,candle)
    for b1 in [-1,1]:
     m.box(a+.297*b1,-10.289,z+.197,U(.067,.08),.051,U(.068,.078),candle,(0,.785,0))
   for b1 in [-1,1]:
    m.box(a+.295*b1,-10.286,9.05,.037,.057,5.23,redwood)
   if l in (1,2):
    u=a+(.516 if l==1 else -.516)
    m.ball((u,-10.318,5.033),(.087,.031,.096),brasspull,14)
    m.tube([(u+.062*cos(t),-10.368,4.973+.069*sin(t)) for t in np.linspace(0,tau,21)],.0089,brasspull,6)
  m.finish('五抹格扇 · 透光棂心',uv=True,bev=.0032)
 # Streaks below a few beam ends, accumulated rain and residual dirt on the terrace.
 m=Mesh()
 for j in range(207):
  s=pick([-1,1]);x=U(4.46,34.13)*s
  if 21.4<abs(x)<26.89:continue
  c=pick([slate,stone,oldstone,oldstone,oldstone])
  w=U(.085,.32);h=U(.05,.371)
  m.face([(x+w*cos(a)*U(.36,1.18),-17.547,.125+h*U(.23,1)*sin(a)) for a in arange(10)],c)
 m.finish('雨脚 · 须弥座下',uv=True)
repair()
