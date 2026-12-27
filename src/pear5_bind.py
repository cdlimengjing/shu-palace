"""Motion adapter for the 30-camera city. World units in metres; local facing -Y."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
import re,collections,functools
args=sys.argv[sys.argv.index('--')+1:]
work=root/'work/cast5'
def library(path,tag):
 with D.libraries.load(str(work/path),link=False) as (a,d):d.objects=list(a.objects)
 return {o[tag]:o for o in d.objects if o and tag in o}
v=library('母版.blend','v5part');db={o.name:o for o in S.objects} if 'world' in args else library('source.blend','savedname')
children=collections.defaultdict(list)
for ob in db.values():children[ob.parent].append(ob)
def descend(o):
 for child in children[o]:
  yield child
  yield from descend(child)
def simple(n):return re.sub(r'^(西次间|门里) · ','',n)
near={n:o for n,o in db.items() if o.type=='EMPTY' and re.match(r'^\d{2,3} · ',simple(n))}
far={n:o for n,o in db.items() if n.startswith(('行路 · 衣','内廷 · 远行','东街 · 过客','临铺 · 交易','重殿 · 守门','重殿 · 提盒','重殿 · 传话','重殿 · 捧卷','重殿 · 随从','后殿廊下 · 候值','后殿廊下 · 递送','后殿廊下 · 随侍'))}
assert (len(near),len(far))==(126,933),(len(near),len(far))
@functools.lru_cache(None)
def curves(o):
 ad=o.animation_data
 if not ad or not ad.action:return {}
 return {(fc.data_path,fc.array_index):fc for layer in ad.action.layers for st in layer.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves}
def vec(o,k,f):
 fc=curves(o)
 return [fc[k,i].evaluate(f) if (k,i) in fc else a for i,a in enumerate(getattr(o,k))]
def mat(o,f):
 if o.rotation_mode=='QUATERNION':r=Quaternion(vec(o,'rotation_quaternion',f))
 else:r=Euler(vec(o,'rotation_euler',f)).to_quaternion()
 return Matrix.LocRotScale(V(vec(o,'location',f)),r,V(vec(o,'scale',f)))
def rel(o,base,f):
 return mat(o,f) if o.parent==base else rel(o.parent,base,f)@o.matrix_parent_inverse@mat(o,f)
def duration(o):
 f=curves(o).get(('location',0))
 return (int(f.range()[0]),int(f.range()[1])) if f else (1,1440)
def measure(o):
 a,z=duration(o)
 speed=(V(vec(o,'location',a))-V(vec(o,'location',z))).length*24/max(1,z-a)
 return a,z,speed
if 'survey' in args:
 for n,o in near.items():
  kids=[simple(i.name) for i in descend(o)]
  if sum(k.startswith(('掌','五指','卷底'))for k in kids)!=2 or sum(k.startswith('履')for k in kids)!=2 or not any(k.startswith(('面 · ','发式 · ')) for k in kids):print(n,kids)
  if int(simple(n).split()[0]) in [1,5,58,63,76,100,115,119]:
   print(n,measure(o),[(p.name,duration(p))for p in descend(o) if simple(p.name).startswith(('履','掌','面 · ','卷底','五指'))])
 print('Speeds',collections.Counter(round(measure(o)[2],1) for o in far.values()))
 print('Far',[(n,measure(o)) for n,o in far.items()if '.00' not in n and '.' not in n][:21])
 print('DATA',len(v),len(db),len(near),len(far));sys.exit(0)
I=Matrix.Identity(4)
T=Matrix.Translation
def rx(a):return Matrix.Rotation(a,4,'X')
def ry(a):return Matrix.Rotation(a,4,'Y')
def rz(a):return Matrix.Rotation(a,4,'Z')
def pivot(p,q,m):return T(q)@m@T(-p)
def orient(M):return M.to_quaternion().to_matrix().to_4x4()
template=v['卖梨人 · 全身骨架'];lite=v['V5·远景骨架']
rest={bone.name:bone.matrix_local.copy() for bone in template.data.bones}
j={bone.name:bone.head_local.copy() for bone in template.data.bones}
parents={bone.name:bone.parent.name if bone.parent else None for bone in template.data.bones}
def aim(name,a,c,R):
 d=template.data.bones[name]
 return pivot(j[name],a,(R.to_3x3()@(d.tail_local-d.head_local)).rotation_difference(c-a).to_matrix().to_4x4()@R)
def ik(a,c,d,u,v):
 axis=c-a;L=axis.length;axis.normalize()
 D0=(d-axis*d.dot(axis)).normalized()
 t=(u*u-v*v+L*L)/(2*max(.0001,L))
 return a+axis*t+D0*sqrt(max(.000025,u*u-t*t))
def bone_pose(hip,hips,shoulders,look,feet,hands):
 mats={'Hips':pivot(j['Hips'],hip,hips)}
 mats['Spine']=pivot(j['Spine'],mats['Hips']@j['Spine'],hips.lerp(shoulders,.53))
 mats['Chest']=pivot(j['Chest'],mats['Spine']@j['Chest'],shoulders)
 mats['Head']=pivot(j['Head'],mats['Chest']@j['Head'],look)
 for k in ('Purse','Belt'):mats[k]=mats['Hips']
 for s,d in [(-1,'.R'),(1,'.L')]:
  a=mats['Hips']@j['Thigh'+d];ank,foot=feet[s]
  knee=ik(a,ank,V((.076*s,-1,0)),.4174,.4156)
  mats['Thigh'+d]=aim('Thigh'+d,a,knee,hips)
  mats['Shin'+d]=aim('Shin'+d,knee,ank,rz(s*.05))
  mats['Foot'+d]=pivot(j['Foot'+d],ank,foot)
  mats['Clavicle'+d]=mats['Chest']
  shoulder=mats['Chest']@j['UpperArm'+d];wrist,hand=hands[s]
  diff=wrist-shoulder
  if diff.length>.565:wrist=shoulder+diff.normalized()*.565
  elbow=ik(shoulder,wrist,shoulders.to_3x3()@V((s*.48,.6,-1.16)),.277,.256)
  mats['UpperArm'+d]=aim('UpperArm'+d,shoulder,elbow,shoulders)
  mats['Forearm'+d]=aim('Forearm'+d,elbow,wrist,shoulders)
  mats['Hand'+d]=pivot(j['Hand'+d],wrist,hand)
 return mats
def bake(arm,name,frames,calc,loop=False):
 # Bulk insert continuous quaternion curves with a common clock, one action per performance.
 channels=collections.defaultdict(list);prev={}
 for f in frames:
  m=calc(f)
  for n,bm in m.items():
   r=rest[n];par=parents[n]
   x,q,_=(r.inverted()@(m[par].inverted() if par else I)@bm@r).decompose()
   if n in prev and q.dot(prev[n])<0:q.negate()
   prev[n]=q
   channels[n,'location'].append(tuple(x));channels[n,'rotation_quaternion'].append(tuple(q))
 a=D.actions.new(name);slot=a.slots.new('OBJECT',arm.name)
 bag=a.layers.new('姿态').strips.new(type='KEYFRAME').channelbags.new(slot)
 for (n,k),data in channels.items():
  values=np.array(data,'f')
  if k=='location' and np.max(np.abs(values))<.000005:continue
  for i,samples in enumerate(values.T):
   fc=bag.fcurves.new(data_path='pose.bones["'+n+'"].'+k,index=i)
   fc.keyframe_points.add(len(frames));fc.keyframe_points.foreach_set('co',np.c_[frames,samples].astype('f').ravel())
   fc.update()
   if loop:fc.modifiers.new('CYCLES')
 ad=arm.animation_data_create();ad.action=a;ad.action_slot=slot
 return a
# Actors with moving hands retain the prop, wrist and elbow paths authored in the cast file.
def proplabel(n):
 if simple(n).startswith('陶肆 · 正在放下的青碗'):return True
 return simple(n).startswith(('手中蒸饼','所择青梨','布包','背绳','梨三枚','所捧','书函','小卷','茶盘','水榭','置茶案','榭下 · 沏茶','竹帚','枯叶','收叶','庭下','箩筐','扁担','伞面','油伞','凭伞 · 竹节'))
def pair(items,base,first):
 return dict(zip([-1,1],sorted(items,key=lambda o:rel(o,base,first).translation.x)))
def actor(base,ident,offset):
 kids=list(descend(base))
 def parts(*patterns):return [o for o in kids if simple(o.name).startswith(patterns)]
 chest=parts('交领衣','交领短袍')[0];face=parts('面 · ','发式 · ')[0];hips=parts('衣裾')[0]
 first,end,speed=measure(base);feet=pair(parts('履'),base,first);palms=pair(parts('掌','五指','卷底'),base,first)
 assert len(palms)==len(feet)==2
 # Warp the clock for unladen walkers only. Contacts, path and arm swing use the same time map.
 factor=0 if speed<.06 or any(proplabel(o.name) for o in kids) else .079*sin(ident*7.314+.42)
 def phase(f):return f+factor*(end-first)/tau*sin(tau*(f-first)/(end-first))
 def solve(f):
  u=phase(f)
  coat=rel(chest,base,u);neck=rel(face,base,u)
  hip=rel(hips,base,u);pos=hip.translation;pos.z+=.023
  shoes={};hands={}
  for s in (-1,1):
   shoe=rel(feet[s],base,u);ank=shoe.translation
   ank.x+=s*.007
   shoes[s]=(ank,orient(shoe))
   hand=rel(palms[s],base,u);wr=hand.translation;rot=orient(hand)
   if ident==58:
    bag=rel(parts('所捧')[0],base,u)
    wr=bag@V((s*.173,.09,-.053));rot=orient(bag)@rx(-1.41)@ry(s*.9)@rz(-s*.5)
   elif ident in (1,5,6,2,63,100,115):pass
   elif abs(wr.x)>.17 and wr.z<1.01:
    wr.x=s*max(.258,abs(wr.x)+.022)
   hands[s]=(wr,rot)
  return bone_pose(pos,orient(hip),orient(coat),orient(neck),shoes,hands)
 if factor:
  original=[(f,vec(base,'location',phase(f))) for f in range(first,end+1)]
  base.animation_data.action=base.animation_data.action.copy()
  curves.cache_clear()
  for f,loc in original:put(base,f,loc)
 return solve,first,end,speed,factor
def walkcycle(speed,n,phase):
 def solve(f):
  u=f/n+phase
  hip=V((.022*sin(u*tau+.12),.0,.889-.014*cos(2*tau*u))) if speed else V((.007*sin(u*tau),0.,.892+.002*cos(tau*u)))
  feet={};hands={};stride=n*speed/24
  for s in (-1,1):
   p=(u+(.5 if s<0 else 0))%1
   t=min(1.,max(0.,(p-.59)/.41))
   y=stride*(p-.295-t*t*(3-2*t)) if speed else s*.048
   pitch=(-.154*max(0,1-p/.12)+.26*min(1.,max(0,(p-.42)/.17))+.254*sin(pi*t)-.414*t*t*(3-2*t)) if speed else 0.
   z=.077*cos(pitch)+(.145 if pitch>0 else -.046)*sin(pitch)+(.046*sin(pi*t) if speed else 0)
   feet[s]=(V((s*.089,y-.077*sin(pitch),z)),rz(s*.056)@rx(pitch))
   swing=(.165*min(speed,1.05)*cos(p*tau-.034)) if speed else .008*sin(tau*u)
   hands[s]=(hip+V((s*.259,swing-.102,.018+swing**2)),rx(1.47*swing-.16)@ry(s*.107))
  return bone_pose(hip,rz(-.071*speed*cos(tau*u)),rz(.073*speed*cos(tau*u))@rx(.063),rx(.028)@rz(.04*sin(tau*u)),feet,hands)
 return solve
def replica(name,detail,vendor=False):
 c=D.collections.new('五代 / '+name)
 assets=[o for o in v.values() if o!=lite and o!=v['V5·同源远景']] if detail else [lite,v['V5·同源远景']]
 if not vendor:assets=[o for o in assets if o!=v['果行 · 围腰']]
 dup={o:o.copy() for o in assets}
 for o,p in dup.items():
  c.objects.link(p);p.name='伍·'+name+' '+o['v5part']
  if o.parent:p.parent=dup[o.parent]
  for m in p.modifiers:
   if m.type=='ARMATURE':m.object=dup[o.parent]
   if m.type=='SUBSURF':m.levels=0
 if detail:
  eyeball=dup[v['眸 · 左']].data.materials[0].copy()
  for node in eyeball.node_tree.nodes:
   if node.type=='TEX_COORD' and node.object:node.object=dup[v['面部 · 新骨相']]
  for side in ('左','右'):
   eye=dup[v['眸 · '+side]];eye.material_slots[0].link='OBJECT';eye.material_slots[0].material=eyeball
 return c,dup[template if detail else lite],dup
def performance(dup,num,lo,hi):
 if v['眸 · 右'] not in dup:return
 # Different attention and lid timings; all faces inherit the V5 deformation fields.
 for side in ('右','左'):
  eye=dup[v['眸 · '+side]]
  for f in range(lo,hi+4,3):
   focus=.045*sin(.081*f+num)+.058*tanh(4*sin(.119*f+num*1.35))
   down=(.141 if num in [3,5,6,100,63,58,4] else .016)+.06*cos(.113*f+num)
   put(eye,f,None,(down,0.,focus+(.009 if side=='右' else -.009)))
 for o,p in dup.items():
  if o.type!='MESH' or not o.data.shape_keys or o.parent!=v['面部 · 新骨相']:continue
  p.data=o.data.copy()
  for k in p.data.shape_keys.key_blocks[1:]:
   if k.name.startswith('01'):
    for f in range(lo+12+int(num*13%42),hi+1,73+num%36):
     for t,val in [(-3,0.),(-1,.54),(0,1.),(1,.79),(4,0.)]:
      k.value=val;k.keyframe_insert(data_path='value',frame=f+t)
   elif k.name.startswith(('03','04','06','07','颧肌','提唇','挑眉','松颌')):
    for f in range(lo,hi+5,5):
     smile=(.46 if num in (3,5,6,11,63) else .11)*(.53+.45*sin(.091*f+num))
     w=.3+.27*cos(.085*f+num)
     k.value=smile if k.name.startswith(('03','颧肌','提唇')) else .16+.22*smile if k.name.startswith('07') else w if k.name.startswith('06') else .52*w
     k.keyframe_insert(data_path='value',frame=f)

# A separate scene file keeps the previous cast and every source print intact.
owners={o:c for c in D.collections for o in c.objects}
index=[];hidden=set()
def place(name,coll,source,speed,mode):
 x=D.objects.new('V5 · '+name,None);x.instance_type='COLLECTION';x.instance_collection=coll;x.empty_display_size=.035
 owners[source].objects.link(x)
 x['源位']=name;x['原速']=speed;x['细节']=mode
 return x
def retire(o):
 o.hide_render=True;o.hide_viewport=True;o['五代退场']=True;hidden.add(o.name)
 if ('hide_render',0) in curves(o):o.animation_data_clear()
def active(n):return simple(n).split(' · ')[0]
nearlog=[]
for i,(name,base) in enumerate(sorted(near.items())):
 num=int(active(name));solve,a,z,speed,factor=actor(base,num,i)
 hero=num in (1,2,3,4,5,6,7,8,9,10,11,12,34,35,36,37,38,39,40,41,42,43,44,47,50,53,56,57,58,59,60,61,62,63,64,65,66,71,79,80,89,90,100,101,104,115,116,117,118,119,120,121,122,123,124)
 coll,rig,dups=replica(name,hero,num in (3,5,11,15))
 frames=list(range(a,z+1,1 if num in [1,2,3,4,5,6,58,63,100] else 2))
 if frames[-1]!=z:frames.append(z)
 bake(rig,'五代 · '+name,frames,solve)
 if hero:performance(dups,num,a,z)
 o=place(name,coll,base,speed,'近' if hero else '中')
 o.parent=base;o['变速幅度']=factor
 for ob in descend(base):
  if ob.type in ('MESH','CURVES','CURVE') and not proplabel(ob.name):retire(ob)
 index.append([name,o.name,coll.name,a,z,speed,factor,'近' if hero else '中'])
 if i%10==0:note('NEAR',i,name,speed)
walks={}
for i,(name,source) in enumerate(sorted(far.items())):
 a,z,speed=measure(source);rate=round(speed/max(.5,source.scale.x)*20)/20 if speed>.05 else 0
 phase=i%4;key=(rate,phase)
 if key not in walks:
  tag='远行 %03d·%d'%(round(rate*100),phase)
  c,rig,dup=replica(tag,False)
  period=round(24*1.04/max(.7,rate**.65)) if rate else 82
  bake(rig,tag,list(range(0,period+1,1 if rate else 3))+([] if rate or period%3==0 else [period]),walkcycle(rate,period,phase*.25),True)
  walks[key]=c
 c=walks[key]
 new=place(name,c,source,speed,'远')
 new.rotation_mode=source.rotation_mode;new.matrix_basis=source.matrix_basis
 if source.animation_data and source.animation_data.action:
  ad=new.animation_data_create();ad.action=source.animation_data.action;ad.action_slot_handle=source.animation_data.action_slot_handle
 new['步频组']=rate;new['相位']=phase
 index.append([name,new.name,c.name,a,z,speed,rate,'远'])
 retire(source)
for ob in db.values():
 if ob.name.startswith(('行路 · 足','内廷 · 步履','临铺 · 脚步','重殿 · 步履','后殿廊下 · 靴履','东街 · 足')):retire(ob)
note('BOUND',len(index),len(hidden),len(walks))
assert len(index)==1059
(work/'roles.json').write_text(json.dumps(index,ensure_ascii=False,indent=1),encoding='utf8')
(work/'removed.json').write_text(json.dumps(sorted(hidden),ensure_ascii=False),encoding='utf8')
C.preferences.filepaths.save_version=0
S.name='锦城雨歇 · 五代群像'
S['共用模型']='人物第五版，近景原网格与远景减面共用同一骨架比例。原始角色隐藏，保留其行走路线与道具。'
S['群演数']=len(index)
for n in ('roles.json','removed.json'):
 t=D.texts.new('五代·'+n);t.from_string((work/n).read_text('utf8'))
S.render.filepath='//work/cast5/画面/'
S.frame_set(53);S.camera=D.objects['01｜汲市晨炊']
note('SAVING',len(S.objects))
b.ops.wm.save_as_mainfile(filepath=str(root/'锦城雨歇·第五版群像.blend'),compress=True,copy=True,relative_remap=True)
note('SAVED')
