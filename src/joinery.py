"""Binary interchange for the C++20 joinery modeller. Only used at construction time."""
import subprocess,struct,hashlib,io
def erect():
 group('25｜柱网与装修')
 pbin=root/'work'/'joinery.in';pout=root/'work'/'joinery.out'
 app=root/'work'/('joinery.exe' if os.name=='nt' else 'joinery')
 source=root/'src'/'joinery.cpp'
 if not app.exists():raise RuntimeError('Build src/joinery.cpp first. See build instructions.')
 payload=io.BytesIO();U32=struct.Struct('<I')
 npoles=sum(len(ar) for ref,ar in postjobs)
 payload.write(struct.pack('<II',0x4a433031,npoles))
 for ref,ar in postjobs:
  for pr in ar:payload.write(struct.pack('<5f4I',*pr))
 offset=payload.tell();payload.write(U32.pack(0))
 mods=[];seen=set();caps=[];drops=[]
 cats={o:co.name[:2] for co in D.collections for o in co.objects}
 def push(k,key,s,m,v):
  payload.write(struct.pack('<IIIf',k,len(v),key,s));payload.write(v.astype('<f4',copy=False).tobytes());mods.append((m,len(v),k))
 for o in list(S.objects):
  if o.type!='MESH':continue
  n=o.name;g=cats.get(o)
  if g=='22' and n.startswith('缠枝勾头'):caps.append(o)
  if g=='20' and (n=='檐' or n.startswith('檐.')):
   cb=o.animation_data.action.layers[0].strips[0].channelbag(o.animation_data.action_slot)
   fc=sorted([c for c in cb.fcurves if c.data_path=='location'],key=lambda c:c.array_index)
   if len(fc)==3:drops.append((o,tuple(c.keyframe_points[0].co.y for c in fc)))
   continue
  me=o.data
  if me in seen or me.shape_keys:continue
  seen.add(me)
  key=int.from_bytes(hashlib.sha256(me.name.encode()).digest()[:4],'little')
  if g=='10' and any(j in n for j in ('瓦垄','飞檐','滴水','吻脊')):
   key=31 if n.startswith('承运殿') else 53 if n.startswith('池心榭') else 91 if n.startswith('承运门') else 175
   mode=1;scale=.925 if key!=53 else .71
  elif g=='22' and n.startswith('望板'):mode=1;key=31;scale=.925
  elif g=='22' and n.startswith('缠枝勾头'):mode=5;scale=.89
  elif g in ('02','10') or g=='25' and '格扇' in n:
   mode=2;scale=.96 if g=='02' else .78 if g=='10' else .599;key=1234
  elif g in ('14','15','18','27') and n.startswith(('川西合院','过街檐下','沿河木铺','礼仪庭','联阁','里巷','门前','后苑','重院','棚户')):
   mode=3;scale=.48 if '木铺' in n or '礼仪庭' in n or '联阁' in n else 1.
  elif g in ('01','07','08','15','28') and n.startswith(('三桥细部','萧墙','彩画 · ','石狮','石表','忠孝','牌坊','南屏','曲渠')):
   mode=4;scale=.98
  else:continue
  out=np.empty((len(me.vertices),3),dtype=np.float32);me.vertices.foreach_get('co',out.ravel())
  push(mode,key,scale,me,out)
 if caps:push(1,31,.925,'caps',np.array([list(o.location) for o in caps]))
 if drops:push(1,31,.925,'drops',np.array([p for _,p in drops]))
 payload.seek(offset);payload.write(U32.pack(len(mods)));pbin.write_bytes(payload.getbuffer());payload.close()
 result=subprocess.run([str(app),str(pbin),str(pout)],capture_output=True,check=True)
 message=result.stdout.decode().strip();note(message)
 F=io.BytesIO(pout.read_bytes());stats=[];cols=[]
 mats=timbers+[scar,splinter]
 for ref,ar in postjobs:
  xyz=[];faces=[];idx=[];sm=[];ofs=0
  for col_i,pr in enumerate(ar):
   n,f,t,s1=struct.unpack('<4I',F.read(16));v=np.frombuffer(F.read(n*12),dtype='<f4').reshape(n,3)
   if not np.isfinite(v).all():raise ValueError('nonfinite post')
   tri=np.frombuffer(F.read(f*20),dtype='<u4').reshape(f,5)
   a=tri[:,:4]+ofs
   xyz.extend(v.tolist());faces.extend(a.tolist());sm.extend([True]*f);idx.extend(tri[:,4].tolist())
   faces.extend([list(range(ofs+t-1,ofs-1,-1)),list(range(ofs+t*(s1-1),ofs+t*s1))]);idx.extend([pr[7]]*2);sm.extend([False,False])
   ofs+=n
   mid=v[(s1//2)*t:(s1//2+1)*t,:2]
   diam=np.linalg.norm(mid[:t//2]-mid[t//2:],axis=1)
   cols.append(dict(ref=ref.name,post=col_i,datum=pr[:5],seed=pr[5],finish=pr[7],spread_mm=round(float(1000*(max(diam)-min(diam))),2)))
  o=meshobj(ref.name.split('.')[0]+' · 木柱',xyz,faces,mats,idx,sm,tuple(ref.location),ref.rotation_euler.copy(),ref.scale[:],uv=True)
  o['generation']='C++20 · joinery.cpp';o['post_count']=len(ar)
 for m,n,k in mods:
  arr=np.frombuffer(F.read(n*12),dtype='<f4').reshape(n,3)
  if not np.isfinite(arr).all():raise ValueError('nonfinite shape')
  if m=='caps':
   for o,p in zip(caps,arr):
    o.location=p;o.rotation_euler.y+=U(-.042,.049);o.scale=(U(.968,1.03),U(.979,1.02),U(.971,1.032))
  elif m=='drops':
   for (o,v),p in zip(drops,arr):o.delta_location=tuple(p-np.asarray(v))
  else:
   prev=np.empty_like(arr);m.vertices.foreach_get('co',prev.ravel())
   dis=np.linalg.norm(prev-arr,axis=1)
   stats.append([m.name,n,k,round(float(np.mean(dis))*1000,2),round(float(dis.max())*1000,2)])
   m.vertices.foreach_set('co',arr.ravel());m.update()
 if len(F.read(1)):raise ValueError('trailing geometry')
 (root/'records/joinery.json').write_text(json.dumps(dict(run=message,sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),batches=stats,columns=cols),ensure_ascii=False),encoding='utf8')
erect()
