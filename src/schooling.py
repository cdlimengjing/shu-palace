"""Three schools at different depths, sighted through the actual water material.
Fish body coordinates are fractions of total length. A travelling wave runs
toward the tail, lagging the backbone at the fork and the transparent fins."""
def school_fish():
 gr=group('51b｜回池 · 鱼群')
 arr=np.fromfile(root/'work/fish.f32',dtype='<f4').reshape(256,26,10)
 R.seed(6819291)
 def pigment(n,a,b,g=.339,metal=.16):
  t=Shader('池鱼 · '+n,a,g,metal)
  p=t.tex();x,y,z=t.split(p)
  shade=t.noise(t.vec('MULTIPLY',p,(1.,1.171,2.12)),44.,3.36,.65,.312)
  grain=t.noise(p,143.,2.94,.51)
  t.set('Base Color',t.mix(t.remap(shade,.321,.635),a,b))
  t.set('Coat Weight',.192);t.set('Coat Roughness',.247)
  t.bump(grain,.186,.000481)
  return t.m
 scales=[pigment(n,a,b) for n,a,b in [('青鲫','363b2e','78744c'),('铁青','27271d','4e4d2e'),('竹金','835323','d59d4a'),('丹鳞','a43912','df7c32'),('银灰','73735e','c3b690')]]
 chin=pigment('腹','92896b','dfcba4')
 fins=[pigment('翅灰','3a351b','635c3e',.473,.04),pigment('翅赤','742c0f','c4814a',.413,.07)]
 line=pigment('侧线','55482a','878269')
 eye=material('池鱼 · 目','100f0c',.162);gold=material('池鱼 · 眸','b9a05e',.326,.372)
 guide=np.array([[-.293,.014,.032,.0],[-.246,.024,.047,.004],[-.19,.039,.074,.008],[-.137,.053,.095,.003],[-.022,.069,.127,.002],[.113,.079,.133,.007],[.224,.071,.116,.004],[.31,.06,.093,.0],[.379,.046,.053,-.011],[.419,.015,.017,-.019],[.422,.006,.009,-.019]])
 ledger=[]
 for i in range(26):
  tr=arr[:,i];sz=float(tr[0,4]);g=int(tr[0,-1]);k=[2,0,4,3,1,2,4,1,0,3,4,0,1,2,0,0,2,0,1,4,2,1,0,0,1,0][i]
  base=scales[k];fin=fins[1 if k in (2,3) else 0];m=Mesh()
  # Vary compression, age, flank tone and spine height. Mouth and cupped gills.
  h=U(.772,.987);broad=U(.856,1.126)
  def surface(x,r,dist=.0):
   w,z,q=[float(np.interp(x,guide[:,0],guide[:,j])) for j in (1,2,3)]
   return (x,(broad*w+dist)*cos(r),q+(z*h+dist)*sin(r))
  xs=np.linspace(-.293,.421,33)
  for j,x in enumerate(xs):
   v=len(m.v);m.v.extend(surface(x,a) for a in arange(22))
   if j:
    for a in range(22):
     a1=(a+1)%22;c=chin if 13<=a<20 else base
     m.poly((v-22+a,v-22+a1,v+a1,v+a),c,True)
  m.poly(tuple(range(22))[::-1],fin);m.poly(tuple(range(v,v+22)),line)
  for side in (-1,1):
   xc=.339
   m.ball((xc,side*.047,.015),.021,gold,12)
   m.ball((xc+.002,side*.057,.018),.014,eye,11)
   m.tube([surface(.249+.04*r*r,(0 if side>0 else pi)+r,.002) for r in np.linspace(-1.014,1.113,12)],.00293,fin,5)
   m.tube([surface(x,(.08 if side>0 else pi-.08)+.063*cos(x*15),.0013) for x in xs[4:25]],.00221,line,4)
   for rootx,drop,w,l in [(.204,-.031,.136,.159),(-.071,-.066,.087,.097)]:
    def web(u,v):
     return rootx-u*(l*(1-.577*v*v)),side*(.051+w*(1-.226*v*v)*u),drop-u*(.016+v*.043)-.036*sin(u*pi)
    m.grid([[web(u,v) for v in np.linspace(-1.,1.,9)] for u in np.linspace(0.,1.,6)],fin,True)
    for v in (-.91,-.37,.157,.743):m.tube([web(u,v) for u in np.linspace(0,1,7)],.0022,base,3)
  def tail(u,s):
   return (-.267-u*(.196+.099*abs(s)**1.41-.031*abs(s)**7),.0063*sin(u*3.941+s*1.75),s*(.029+u*.109)-.003)
  m.grid([[tail(u,v) for v in np.linspace(-1,1,17)] for u in np.linspace(0,1,8)],fin,True)
  for a in np.linspace(-1,1,9):m.tube([tail(u,a) for u in np.linspace(0,1,7)],.00227,base,3)
  m.grid([[(-.174+u*.301,0.002*cos(u*5.313),surface(-.174+u*.301,pi*.5)[2]-.017+v*(.018+.073*sin(u*pi)**.696))for u in np.linspace(0,1,17)] for v in (0,.4,1)],fin,True)
  fish=m.finish('池鱼 · %d群%02d'%(g+1,i+1),scale=sz)
  fish['体长']=sz;fish['鱼群']=g+1
  fish.shape_key_add(name='静息')
  keys=[];verts=np.array(m.v,dtype='f');x=verts[:,0].copy()
  amp=(.0023+.111*np.clip((.273-x)/.844,0,1)**2.4)
  for j in (0,1,2):
   sk=fish.shape_key_add(name=['尾波 · 正交','尾波 · 延迟','转弯 · 回身'][j]);sk.slider_min=-1
   p=verts.copy()
   if j==2:p[:,1]-=.072*np.clip(.291-x,.0,.883)**2
   else:
    off=amp*np.sin(x*7.79+j*pi*.5)
    p[:,1]+=off;p[:,2]+=.106*off
   sk.data.foreach_set('co',p.ravel());keys.append(sk)
  for j,(x,y,yaw,v,length,depth,t,a,alarm,groupid) in enumerate(tr):
   fr=j+1001
   dx=0. if j==0 else 24.*float(depth-tr[j-1,5])
   slope=atan2(dx,float(v))*.613
   put(fish,fr,(float(x),float(y),-.25-float(depth)),(float(-a*.071+.051*sin(t)),slope,float(yaw+.039*sin(t+.27))))
   for key,raw in zip(keys,[(.766+.228*alarm)*sin(t),(.766+.228*alarm)*cos(t),a/3.49]):
    key.value=max(-1,min(1,float(raw)));key.keyframe_insert(data_path='value',frame=fr)
  ledger.append([fish.name,k,sz,float(tr[:,5].min()),float(tr[:,5].max()),float(tr[:,8].max())])
 report=dict(fields=['object','skin','length','minimumDepth','maximumDepth','avoidance'],clock=[1001,1256],groups=[10,7,9],individuals=ledger)
 if 'skip' not in args:(root/'records/fish.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
 note('SHOALS',len(ledger),report['groups'])
def regatta():
 import hashlib
 global whole_flock
 whole_flock=True;run('waterbirds')
 whole_flock=False
 M=D.materials
 for o in list(D.objects):
  if o.name.startswith('凫眼 · 瞬膜'):o.location.y+=copysign(.00163,o.location.y)
 for m in list(M):
  if not m.name.startswith('凫羽 · '):continue
  t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
  t.set('Coat Weight',.051 if not m.name.endswith(('墨绿','翼镜')) else .159)
  t.set('Sheen Weight',.053);slot=t.bs.inputs['Base Color']
  original=slot.links[0].from_socket if slot.is_linked else slot.default_value[:]
  p=t.tex();streak=t.noise(t.vec('MULTIPLY',p,(1.,4.138,8.02)),29.6,3.71,.633,.641)
  if m.name.endswith(('芦白','穗黄','白颈','狸黄','湿灰','栗墨')):
   original=t.mix(.223,original,'866d4a' if not m.name.endswith(('白颈','湿灰')) else 'b5b09c')
  t.set('Base Color',t.mix(1.,original,t.remap(streak,.279,.701,.723,1.147),'MULTIPLY'))
 p=json.loads((root/'records/shoal.json').read_bytes())
 for path,digest in p['swarm'].items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==digest,path
 water=D.objects['回字水池 · 随风'];mod=water.modifiers['双凫 · 尾波']
 im=mod.texture.image
 assert im.source=='SEQUENCE'
 im.filepath='//water/shoal/Q0001.png';im.reload()
 mod.strength=p['strength'];mod.name='游凫 · 群波'
 # Check the displaced vertices against the spectral result at more than
 # 170,000 points/frame, without re-meshing or displacing the pond twice.
 pos=np.empty((len(water.data.vertices),3),dtype='f');water.data.vertices.foreach_get('co',pos.ravel())
 raw=np.memmap(root/'work/shoal.f32',mode='r',dtype='<f4',shape=(256,512,512))
 modes=[(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]
 xx,yy=pos[:,0],pos[:,1]
 use=(xx>4.)&(xx<15.)&(yy>-20.6)&(yy< -10.)
 x=xx[use];y=yy[use];u=(x-3.5)*512./12.;v=(y+21.)*512./12.
 ix=u.astype('i');iy=v.astype('i')
 result=[]
 for fr in (1013,1065,1119,1188):
  S.frame_set(fr);ob=water.evaluated_get(C.evaluated_depsgraph_get())
  m=ob.to_mesh();aa=np.empty_like(pos);m.vertices.foreach_get('co',aa.ravel());ob.to_mesh_clear()
  wind=sum(amp*np.sin(x*kx+y*ky+.37*np.sin(x*2+y*.6+j*.42)+vel*fr/24) for j,(kx,ky,amp,vel) in enumerate(modes))
  d=aa[use,2]-wind;ref=raw[fr-1001]
  ideal=sum(ref[iy+j,ix+i]*(1-np.abs(u-ix-i))*(1-np.abs(v-iy-j)) for j in [0,1] for i in [0,1])*.83
  row=[fr,len(d),float(np.corrcoef(d,ideal)[0,1]),float(np.sqrt(np.mean((d-ideal)**2))*1000.)]
  note('FLOCK ELEVATION',row);result.append(row)
  assert row[2]>.977 and row[3]<.14,row
 if 'skip' not in args:(root/'records/finish-water.json').write_text(json.dumps(dict(fields=['frame','samples','r','rms_mm'],result=result),indent=1),encoding='utf8')
regatta()
school_fish()
