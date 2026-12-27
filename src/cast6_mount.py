"""Mount after the prop & wrist pass so hand meshes, sockets and retimed skeletons survive."""
def mount_six():
 import zlib,re,math
 from collections import Counter
 independent='independent' in sys.argv
 folder=root/'work/cast6'
 if independent:folder=folder/'ind'
 names=['梨摊主','饼摊掌柜','脚夫','门卫','文吏','侍女']
 rowmap={r[0]:r for r in rows}
 fixed={0:[5,7,9,12,35,38,43,57,59,65,80,89,101,118,123],1:[3,6,15,37,116,122],2:[1,8,10,11,34,100,115,117,121],3:[39,41,44,47,50,53,66,68,71,73,102,105],4:[2,4,36,40,42,45,51,56,58,61,64,76,81,84,104,111,113,119,124],5:[13,60,62,63,79,88,94,97,120]}
 numcast={q:i for i,v in fixed.items() for q in v}
 def actor_type(name):
  v=zlib.crc32(name.encode())
  n=re.match(r'(?:西次间 · |门里 · )?(\d+) · ',name)
  num=int(n[1]) if n else 0
  # Full length work tunic over the original wrist seams during the potter's close-up.
  if independent and num==11:return 0,num
  if num in numcast:return numcast[num],num
  if num>=39 or name.startswith(('内廷','重殿','后殿')):group=[0,4,4,0,5,4,3,4,0]
  elif name.startswith('临铺'):group=[0,1,1,2,0]
  else:group=[0,1,2,4,5,0,2,4,0,1,2]
  return group[v%len(group)],num
 todo=[]
 for ob in S.objects:
  if ob.instance_type!='COLLECTION' or not ob.instance_collection:continue
  label=ob.get('源位') or ob.name
  if label not in rowmap and not label.startswith('片头 · '):continue
  rig=next((x for x in ob.instance_collection.objects if x.type=='ARMATURE'),None)
  if not rig:continue
  i,num=actor_type(label);level=rowmap[label][-1] if label in rowmap else '远'
  if rig.get('v5part')=='卖梨人 · 全身骨架':level='近'
  todo.append((ob,rig,i,num,level,label))
 assert todo
 need=set()
 for ob,rig,i,num,level,label in todo:
  need.add('六代·'+level+str(i))
  if i and not independent:need.add('巾裳·'+level+str(i))
  if level!='近':need.add('袖手·'+level)
 keys=sorted(need)
 with D.libraries.load(str(folder/'actors.blend'),relative=False) as (a,ld):ld.objects=keys.copy()
 lib=dict(zip(keys,ld.objects));assert all(lib.values())
 output=[];shared={};seen=set();palettes={}
 def garment(o,seed,kind):
  # Natural dye lots give a second level of variation to the six cuts.
  tint=[(1,1,1),(.67,.75,.81),(.77,.59,.42),(.48,.65,.68),(.46,.51,.51),(.77,.88,.68),(.64,.51,.44),(.28,.43,.54)][seed]
  if kind==3:tint=[(1,1,1),(.74,.67,.67)][seed%2]
  if (kind,seed) not in palettes:
   mat=o.data.materials[0].copy();nt=mat.node_tree;bs=nt.nodes['Principled BSDF']
   tex=nt.nodes.new('ShaderNodeAttribute');tex.attribute_name='cloth'
   ma=tex
   mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';nt.links.new(ma.outputs['Fac'],mix.inputs[0]);nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1]);mix.inputs[2].default_value=(*tint,1);nt.links.new(mix.outputs[0],bs.inputs[0])
   palettes[kind,seed]=mat
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=palettes[kind,seed]
 for ob,rig,i,num,level,label in sorted(todo,key=lambda row:row[3]):
  old=ob.instance_collection;far=level=='远'
  code=zlib.crc32(label.encode())
  dye=(code%3 if far else 0 if num in (1,3,5,11,58,60,61,62,63,100) else (num*11+3)%8)
  if independent and num==11 and i==0:dye=7
  if far:
   tag=(old,i)
   if tag in shared:
    ob.instance_collection=shared[tag];ob['六代体貌']=names[i];output.append([label,names[i],level,shared[tag].name]);continue
   c=D.collections.new('六·'+old.name+' '+names[i]);c.objects.link(rig);shared[tag]=c;ob.instance_collection=c
  else:
   if old in seen:continue
   seen.add(old);c=old
   for x in list(c.objects):
    if x==rig or (x.get('v5part','') or x.name).startswith(('手 · 五指','腕与衬袖','袖中 · 腕骨')):continue
    c.objects.unlink(x)
  def add(k):
   t=lib[k].copy();c.objects.link(t);t.parent=rig
   m=t.modifiers.new('六代 · 保持体积','ARMATURE');m.object=rig;m.use_deform_preserve_volume=True
   t.name='六·'+label+' '+k;t['六代部件']=k
   return t
  body=add('六代·'+level+str(i))
  if i and not independent:add('巾裳·'+level+str(i))
  if level!='近':add('袖手·'+level)
  if independent and level=='近' and (num==58 or num==60 and globals().get('key')=='main8'):
   # Tailor only the front pleat under the book. Keep the two hand sockets fixed.
   body.data=body.data.copy()
   m=body.data
   p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
   x,y,z=p.T
   def fade(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
   offset=.031*fade((.177-abs(x))/.066)*fade((-y-.044)/.066)*fade((z-.73)/.15)*fade((1.342-z)/.142)
   if num==60:offset=.024*fade((.162-abs(x))/.06)*fade((-y-.027)/.051)*fade((z-.64)/.16)*fade((1.37-z)/.14)
   for pts in [m.vertices]+[k.data for k in m.shape_keys.key_blocks]:
    q=np.empty_like(p);pts.foreach_get('co',q.ravel());q[:,1]+=offset;pts.foreach_set('co',q.ravel())
   m.update()
  if dye:garment(body,dye,i)
  if level=='近':
   # Offset small movements independently. Share only the base shape per archetype.
   ks=body.data.shape_keys
   if not ks.animation_data:
    for k in ks.key_blocks[1:]:
     if k.name in ('迎客 · 眨眼','呼吸','左摆','右摆'):
      f=k.driver_add('value');dr=f.driver;dr.type='SCRIPTED'
      a=i*13+3
      dr.expression=('max(0,1-63*(1-cos((frame+'+str(a)+')*'+str(6.283185/(83+3*i))+')))' if '眨眼' in k.name else '0.5+0.45*sin(frame*0.087+'+str(i)+')' if k.name=='呼吸' else ('-' if k.name=='左摆' else '')+'0.32*sin(frame*0.23+'+str(i)+')')
  ob['六代体貌']=names[i];output.append([label,names[i],level,c.name])
  assert sum(t.get('六代部件','').startswith('六代·') for t in c.objects)==1
 S['群像分配']=json.dumps(output,ensure_ascii=False)
 if independent:
  assert all(t.get('独立原型') for name,t in lib.items() if name.startswith('六代·') and not name.endswith('0'))
  S['体貌说明']='Tripo H3.5 六个独立网格，按原手部及持物动作绑定。'
 else:S['体貌说明']='H3.5 梨摊主同源六型。手腕、道具位、人物的步频和原路线保留。'
 note('RECAST',len(output),Counter(r[1] for r in output),Counter(r[2] for r in output),len(shared))
 C.view_layer.update()
 return output
cast_six_result=mount_six()
