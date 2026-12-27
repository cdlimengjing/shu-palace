"""Offline visitor geometry. Export real local coordinates and shared instances.
Usage: blender -b JinCheng.blend -P src/survey_web.py
The .json + gzip binary pair is embedded by pack_web.cjs. No CDNs."""
from pathlib import Path
import json,bpy as b,numpy as np,struct,gzip,sys,os,collections,math,hashlib
from mathutils import Matrix,Vector
D=b.data;S=b.context.scene
root=Path(__file__).resolve().parents[1]
os.chdir(root)
S.frame_set(73)
dst=Path('work/web');dst.mkdir(parents=True,exist_ok=True)
cats={o:c.name for c in D.collections for o in c.objects}
meshes=collections.defaultdict(list)
sites=[]
fars=sorted([a for a in D.meshes if a.name.startswith(('落木黄','庭中樟')) and len(a.polygons)<55000],key=lambda m:m.name)
drops=0;outinfo=[]
def matrix3(m):return [round(float(v),7) for row in list(m)[:3] for v in row]
def gather():
 global drops
 for o in S.objects:
  if o.type!='MESH':continue
  name=o.name;code=cats.get(o,'')[:2]
  p=o.matrix_world.translation
  x,y,z=p;me=o.data;kind='built'
  if o.hide_render and code!='19':continue
  if code in ['20','21','29','09','13','17','26']:continue
  if code=='19' and name.startswith('水榭 · 置茶小案'):
   meshes[(me,'furniture')].append(matrix3(o.matrix_world))
   continue
  if code=='19':
   if cats.get(o,'')[:3] not in ('19a','19b','19c','19d') or len(me.vertices)>7200:continue
   if not o.parent or name.startswith(('掌','面 ·','眼','通袖','交领','衣裾','油伞','鞋','皂','小腿','覆','帕','躯','帽')) is False:continue
   # Animated people are inspected using the paths below, not frozen in their shot poses.
   continue
  if code=='14':
   if not name.startswith('川西合院') or abs(x)>667 or not -614<y<816:continue
   kind='street'
   other=[a for a in D.meshes if a.name.startswith('川西合院') and len(a.polygons)<=470]
   if other and len(me.polygons)>1200:me=other[sum(map(ord,me.name))%len(other)]
  elif code=='16':
   if not (-482<y<697 and abs(x)<501):continue
   if name.startswith('小乔木'):continue
   if len(me.polygons)>52000 and fars:me=fars[sum(map(ord,name))%len(fars)]
   kind='trees'
  elif code=='24':
   if not name.startswith(('金水河外 · ','三桥 ·','丹墀 · 土床','路沟','丹墀 · 青石错缝','南街 · 补凿条石')):continue
   if name.startswith(('丹墀 · 青石错缝','南街 · 补凿条石')):kind='stone'
  elif code=='11':
   if name.startswith('水上残叶') or '随风' in name:continue
   kind='water' if '水系' in name else 'built'
  elif code=='18':
   if not name.startswith(('沿河木铺','过街檐下','檐下布幌','摊头','市招','树池','临街')):continue
  elif code=='33':
   if not name.startswith(('西次间 · 雕案','书阁 · 绢屏','书阁 · 杜诗')):continue
   kind='furniture'
  elif code=='34':
   if not name.startswith(('市集','窑口','陶肆 · 釉色','炊具','市肆')):continue
   kind='wares'
  elif code=='35':
   if not name.startswith(('端礼门 · 穿枋','丹道 · ')):continue
   kind='stone'
  elif code=='36':
   if not name.startswith(('城南 · 雨棚','街市 · 双层','城南 · 辙痕')):continue
   kind='wares'
  elif code=='37':
   if name.startswith('庭阴 · '):kind='trees'
   elif name.startswith(('坊园 · 附厦','坊园 · 花池','后殿 · 栽植')):kind='yards'
   else:continue
  elif code in ('41','44','46','47'):
   if code=='46' and cats.get(o,'').startswith('46b'):continue
   if code=='46' and cats.get(o,'').startswith('46c'):
    if '瓦垄' in name:kind='tiles'
    elif '滴水' in name:kind='endtiles'
    elif '铺作' in name:kind='bracket'
    else:kind='built'
   elif code=='47':
    if name.startswith(('水畔 · 立叶','水畔 · 漂叶','水畔 · 秋褐','水畔 · 莲房')):kind='yards'
    elif name.startswith(('汀上 · 灌丛','水畔 · 菖蒲')):kind='trees'
    else:continue
   elif name.startswith(('庭植 · 香樟','庭植 · 近樟','庭植 · 秋树','庭植 · 侧柏','庭植 · 青竹')):
    if len(me.polygons)>55000 and not name.startswith('庭植 · 青竹'):me=fars[sum(map(ord,name))%len(fars)]
    kind='trees'
   elif name.startswith('庭植 · 芙蓉'):
    # Keep the trunks, buds and broad leaves, shed the tiny flowers' filaments at survey scale.
    if me.name.startswith('庑下 · '):me=D.meshes.get(me.name.split(' · ',1)[1]) or me
    kind='trees'
   elif name.startswith(('花台 · 压顶','花台 · 浅土','叠山 ·','花盎 ·','阶前 ·','花下 · 条石凳')):kind='yards'
   else:continue
  elif code=='25' and '木柱' in name:kind='posts'
  elif code=='22' and name.startswith('缠枝'):kind='detail'
  elif code=='23':
   if not name.startswith(('雕屏','案上','笔山','茶汤','工字','素绢','挂轴','砚','青花','钩','绢')):continue
  elif code=='10':
   if '瓦垄' in name:kind='tiles'
   if '滴水' in name:kind='endtiles'
   if '三出跳' in name:kind='bracket'
  if code=='27':kind='yards'
  if code=='23':kind='furniture'
  if name.startswith('前殿 · 屏座书案'):kind='furniture'
  if name.startswith(('萧墙','宮垣','忠孝','南屏','石表','石狮','层土','甬道','回池 · 水道与桥','金水河','三桥','曲渠','礼仪庭','里巷')):kind='site'
  if code not in ['01','02','03','04','07','08','10','11','14','15','16','18','22','23','24','25','27','28','30','33','34','35','36','37','41','44','46','47']:continue
  if len(me.polygons)==0 or not me.materials:continue
  meshes[(me,kind)].append(matrix3(o.matrix_world))
  if code in ['02','04'] and len(me.polygons)>48:
   corners=np.array([tuple(o.matrix_world@Vector(q)) for q in o.bound_box])
   sites.append([o.name,*(round(float(f),2) for f in [*corners.min(0),*corners.max(0)])])
def tint(mat):
 if mat is None:return [93,78,60]
 name=mat.name
 if name.startswith('双水'):return [55,100,95]
 if name.startswith('大地'):return [144,128,100]
 if name.startswith('苔地'):return [105,118,69]
 if name.startswith('灰墙'):return [185,175,154]
 if name.startswith('CY | Dark'):return [75,47,30]
 if name.startswith('CY | Suanzhi'):return [99,62,36]
 return [max(9,min(238,round(255*max(0,x)**(1/2.2)))) for x in mat.diffuse_color[:3]]
def field(group,name,k,dtype):
 data=np.empty(len(group)*k,dtype);group.foreach_get(name,data);return data.reshape(-1,k)
def simplify_posts(v,me):
 # Drop millimetre checks at site scale but keep a screen-accurate sample of
 # the C++ shafts in the front hall. This is a resampling of the renderer's rings.
 cols=[]
 for job in allcols.get(me.name.split(' · 木柱')[0],[]):cols.append(job)
 # Post names can share a base. Match each ring by centre without assuming order.
 starts=field(me.polygons,'loop_total',1,np.int32).ravel()
 index=field(me.polygons,'loop_start',1,np.int32).ravel()
 ids=field(me.loops,'vertex_index',1,np.int32).ravel()
 materials=field(me.polygons,'material_index',1,np.int32).ravel()
 ends=np.where(starts>10)[0]
 if not len(ends) or len(ends)%2:return None
 newv=[];newfaces=[];mats=[];ofs=0
 for ix in ends[0::2]:
  ns=int(starts[ix]);nrows=23 if ns==60 else 6
  j=ids[index[ix]+ns-1]
  if ns not in (20,60):return None
  micro=me.name.startswith(('承运殿','棂星门','池心榭','承运门','端礼门'))
  nr=ns if micro else 10
  levels=list(range(nrows)) if micro else [0,2,nrows-1]
  idx=np.asarray(levels,dtype=np.int32)[:,None]*ns+np.arange(0,ns,ns//nr)[None,:]+int(j)
  if idx.max()>=len(v):return None
  newv.extend(v[idx.ravel()])
  for row in range(len(levels)-1):
   for k in range(nr):
    a=ofs+row*nr+k;bb=ofs+row*nr+(k+1)%nr
    newfaces.extend([(a,bb,bb+nr),(a,bb+nr,a+nr)]);mats.extend([materials[ix]]*2)
  ofs+=idx.size
 return np.array(newv,dtype='f'),np.array(newfaces,dtype='i'),np.array(mats,dtype='i')
def surfaces(me,kind):
 v=field(me.vertices,'co',3,np.float32)
 if kind=='posts':
  x=simplify_posts(v,me)
  if x:return x
 me.calc_loop_triangles()
 fi=field(me.loop_triangles,'vertices',3,np.int32)
 mi=field(me.loop_triangles,'material_index',1,np.int32).ravel()
 if kind=='trees':
  # Thin the most distant leaf sprays for graphics memory. Vertex distances
  # identify the structural branches, which must remain intact.
  names=np.asarray([m.name if m else '' for m in me.materials])
  p=v[fi]
  gi=(np.ptp(p,axis=1)**2).sum(1)
  cypress=me.name.startswith('侧柏');trunk=np.array([any(w in nm for w in ('皮','木枝','干','泥','树芯')) for nm in names])[mi]
  keep=trunk|(gi>.693)|((np.arange(len(fi))//2)% (9 if cypress else 4)==0)
  fi=fi[keep];mi=mi[keep];v=v.copy()
  centers=v[fi].mean(1)
  heads=np.repeat((~trunk[keep])[:,None],3,1)
  loose=fi[heads]
  if len(loose):
   vec=centers.repeat(3,axis=0)[heads.ravel()]
   v[loose]=vec+(v[loose]-vec)*1.19
 if kind=='tiles':
  # The deck remains at all scales. Suppress invisible sub-centimetre flanges.
  size=np.max(np.ptp(v[fi],axis=1),axis=1);keep=size>.135
  fi=fi[keep];mi=mi[keep]
 if kind=='site' and me.name.startswith('层土'):
  ok=np.max(np.abs(v[fi][:,:,:2]),axis=(1,2))<7400
  fi=fi[ok];mi=mi[ok]
 return v,fi,mi
allcols=collections.defaultdict(list)
for t in json.load(open('records/joinery.json',encoding='utf8'))['columns']:allcols[t['ref']].append(t)
gather()
matpalette=[tint(m) for m in D.materials]
total=0;draw=0;kinds=collections.Counter()
with gzip.open(dst/'world.bin.gz','wb',compresslevel=6) as f:
 for (me,kind),instances in meshes.items():
  v,faces,mat=surfaces(me,kind)
  if not len(faces):continue
  ids,inv=np.unique(faces.ravel().astype('i8')+np.repeat(mat.astype('i8'),3)*len(v),return_inverse=True)
  xyz=v[ids%len(v)]
  low=xyz.min(0);span=xyz.max(0)-low
  pos=np.rint((xyz-low)*65535/np.maximum(.000001,span)).clip(0,65535).astype('<u2')
  palette=np.asarray([tint(m) for m in me.materials],np.uint8)
  colours=palette[np.minimum(len(palette)-1,ids//len(v))]
  col=np.zeros((len(ids),4),np.uint8);col[:,:3]=colours
  col[:,3]=np.array([1 if m and m.name.startswith('双水') else 0 for m in me.materials])[np.minimum(len(palette)-1,ids//len(v))]
  offsets=[]
  def append(a):
   while f.tell()%4:f.write(b'\x00')
   offsets.append(f.tell());f.write(a.tobytes())
  append(pos);append(col);append(inv.astype('<u2' if len(pos)<65536 else '<u4'));append(np.asarray(instances,'<f4'))
  total+=len(faces);draw+=len(faces)*len(instances);kinds[kind]+=len(faces)*len(instances)
  outinfo.append([me.name,kind,len(pos),len(faces),len(instances),low.tolist(),span.tolist(),offsets])
 nbytes=f.tell()
cams=[]
if 'reuse' in sys.argv:cams=json.loads(Path('records/cameras.json').read_bytes())
for fr in ([] if cams else range(1,1441,3)):
 S.frame_set(fr);o=S.camera
 m=o.matrix_world
 forward=m.to_quaternion()@Vector((0,0,-1))
 cams.append([fr,*(round(float(k),6) for k in (*m.translation,*forward,o.data.lens,o.data.dof.focus_distance))])
tracks=[]
cast=sum([json.loads(Path('records/'+key+'.json').read_bytes()) for key in ('cast','court_cast','entry_cast')],[])
for idx,person in enumerate(cast):
 name=person.get('object') or '%02d · %s'%(idx+1,person['name']);o=D.objects.get(name)
 if not o and idx==10:
  o=D.objects.get('11 · 陶肆伙计')
  if o:person=dict(person,name='陶肆伙计')
 if not o:raise ValueError(name)
 a=o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot)
 c=sorted([s for s in a.fcurves if s.data_path=='location'],key=lambda s:s.array_index)
 frames=list(range(person['first'],person['last']+1,6))
 if frames[-1]!=person['last']:frames.append(person['last'])
 points=[[fr]+[round(float(j.evaluate(fr)),4) for j in c] for fr in frames]
 tracks.append([person['name'],person['role'],person['prop'],points])
 if idx==42:tracks.append(['门内递送','service','parcel',[[t,round(x+2.02,5),round(y+38.6,5),round(z+.0073,5)] for t,x,y,z in points]])
 if idx==57:tracks.append(['送册入室','service','parcel',[[t,round(x-7.158,5),round(y+13.371,5),z] for t,x,y,z in points]])
if len(cast)==114:
 for it in json.loads(Path('records/private.json').read_bytes())['performers']:
  tracks.append([it['name'],'rear','',it['points']])
 assert len(tracks)==150
Path('records/cameras.json').write_text(json.dumps(cams),encoding='utf8')
Path('records/footprints.json').write_text(json.dumps(sites,ensure_ascii=False),encoding='utf8')
info=dict(source=Path(D.filepath).name,draw=draw,faces=total,nbytes=nbytes,parts=outinfo,cameras=cams,tracks=tracks,sites=sites)
(dst/'world.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('Web survey',len(outinfo),'distinct groups;',total,draw,'triangles;',nbytes,'bytes',kinds)
