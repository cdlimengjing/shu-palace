"""Use material overrides on shared geometry. Distant variants are shared per gait."""
def dress_ensemble(group):
 import re,zlib
 colors=[('靛青',(.46,.51,.68)),('褐', (2.07,.95,.53)),('烟紫',(1.29,.62,.75)),('松绿',(.87,.86,.54)),('石灰',(2.54,1.58,1.26)),('蓝', (1.,1.,1.)),('深茶',(1.26,.56,.34)),('灰青',(.69,.66,.57))]
 cast={1:1,2:0,3:7,4:2,5:5,6:4,7:3,8:6,9:2,10:7,39:0,41:0,44:0,50:0,66:0,71:0}
 palettes={};used=set();saved={};patched=set()
 for ob in group:
  if not ob or not ob.get('源位') or not ob.instance_collection:continue
  block=ob.instance_collection
  if block in used:continue
  used.add(block)
  key=ob['源位']
  number=re.search(r'(\d{2,3}) · ',key)
  num=int(number.group(1)) if number else -1
  idx=cast.get(num,zlib.crc32(block.name.encode())%len(colors));label,factor=colors[idx]
  for part in block.objects:
   partname=part.get('v5part','')
   if partname in ('TripoSR · 交领衫裤与布鞋','V5·同源远景'):
    if partname.startswith('Tripo') and part.data not in patched:
     mesh=part.data;patched.add(mesh)
     def vecs(n):
      a=np.empty(3*len(mesh.vertices),dtype='f');mesh.attributes[n].data.foreach_get('vector',a);return a.reshape(-1,3)
     x,y,z=vecs('定型').T;dye=vecs('原色');mask=vecs('染布')
     weight=np.clip((y-.001)/.025,0,1)*np.clip((z-1.26)/.028,0,1)*np.clip((1.436-z)/.023,0,1)*np.clip((.118-abs(x))/.032,0,1)
     dye+=(np.array(col('40565a')[:3])-dye)*weight[:,None];mask[:,0]*=1-weight
     mesh.attributes['原色'].data.foreach_set('vector',dye.ravel());mesh.attributes['染布'].data.foreach_set('vector',mask.ravel())
    for slot in part.material_slots:
     source=slot.material
     if not source or '商衣 · 麻布旧染' not in source.name or idx==5:continue
     k=(source,idx)
     if k not in palettes:
      m=palettes[k]=source.copy();m.name=source.name+' · '+label
      t=Shader('',tree=m.node_tree)
      bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
      inp=bs.inputs['Base Color']
      col0=inp.links[0].from_socket if inp.is_linked else tuple(inp.default_value)
      if partname.startswith('Tripo'):
       at=t.add('Attribute');at.attribute_name='染布';mask=t.split(at.outputs['Vector'])[1]
      else:
       at=t.add('TexCoord');mask=t.remap(t.split(at.outputs['Generated'])[2],.37,.41,0.,1.,True)
      t.connect(inp,t.mix(mask,col0,(*factor,1.),'MULTIPLY'))
      m.diffuse_color=tuple(a*q for a,q in zip(source.diffuse_color,(*factor,1.)))
     slot.link='OBJECT';slot.material=palettes[k]
   elif partname.startswith('手 · 五指') and (num in [1,10,100,115] or (num==2 and partname.endswith('.L'))):
    if partname not in saved:
     mesh=saved[partname]=part.data.copy()
     if partname.endswith('.L'):
      keys=mesh.shape_keys.key_blocks
      raw=np.empty(3*len(mesh.vertices),dtype='f')
      keys[0].data.foreach_get('co',raw)
      x,y,z=raw.reshape(-1,3).T
      theta=np.clip((-z-.068)/.024,0,3.8)
      rad=np.clip(.025+x+.007*np.clip((-z-.075)/.061,0,1),.012,.041)
      amount=np.clip((y+.039)/.017,0,1)*np.clip((-z-.067)/.022,0,1)
      xp=x+(-.021+rad*np.cos(theta)-x)*amount
      zp=z+(-.073-rad*np.sin(theta)-z)*amount
      keys['指尖内收'].data.foreach_set('co',np.ascontiguousarray(np.stack([xp,y,zp],axis=1),'f').ravel())
     for shape in mesh.shape_keys.key_blocks:
      if shape.name=='指尖内收':shape.value=1.
      if shape.name.startswith('小指与无名指'):shape.value=.86
    part.data=saved[partname]
 note('COSTUME',len(used),len(palettes),len(saved))
def cuffs():
 # Recover the forearm in hand space from the baked relative transform.
 # The palm can roll independently. The wrist edge still ends inside the cuff.
 total=0;worst=0;sleeves={}
 for ob in list(D.objects):
  if ob.get('细节')!='近':continue
  parts={p.get('v5part'):p for p in ob.instance_collection.objects}
  arm=parts['卖梨人 · 全身骨架'];ad=arm.animation_data
  fc={(f.data_path,f.array_index):f for la in ad.action.layers for st in la.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for f in bag.fcurves}
  for sg,d in [(-1,'.R'),(1,'.L')]:
   hand=parts['手 · 五指'+d];hand.data=hand.data.copy()
   keys=[k for k in hand.data.shape_keys.key_blocks if k.name.startswith('腕部 · ')]
   for k in keys:k.slider_min=-2.8;k.slider_max=2.8
   bone=arm.data.bones['Hand'+d];r=bone.matrix_local
   w=bone.head_local
   target=w.lerp(arm.data.bones['Forearm'+d].head_local,.32)
   if sg not in sleeves:
    ax=(w-target).normalized();M=Mesh()
    skin=hand.data.materials[0]
    M.rod(w-.073*ax,w+.005*ax,.033,skin,24,.024)
    M.ball(w+.006*ax,.024,skin,24)
    sleeves[sg]=M.finish('袖中 · 腕骨'+d,col=ob.instance_collection)
    ext=sleeves[sg]
   else:
    ext=sleeves[sg].copy();ob.instance_collection.objects.link(ext)
   fore=parts['腕与衬袖'+d]
   ext.parent=arm;ext.parent_type='BONE';ext.parent_bone=fore.parent_bone;ext.matrix_basis=fore.matrix_basis
   H=Matrix.Rotation(-.09*sg,3,'Z')
   def getchannels(path):
    return [fc.get(('pose.bones["Hand'+d+'"].'+path,i)) for i in range(4 if path=='rotation_quaternion' else 3)]
   rot=getchannels('rotation_quaternion');loc=getchannels('location')
   a,z=map(int,ad.action.frame_range)
   for f in range(a,z+1,2):
    q=Quaternion([i.evaluate(f) if i else float(j==0) for j,i in enumerate(rot)]).normalized()
    x=Matrix.LocRotScale(V([i.evaluate(f) if i else 0 for i in loc]),q,V((1.,1.,1.)))
    diff=H@((r@x.inverted()@r.inverted())@target-w)
    drift=diff/.082-V((0,0,1))
    worst=max(worst,max(abs(y)for y in drift))
    for k,val in zip(keys,drift):
     k.value=val;k.keyframe_insert(data_path='value',frame=f)
   total+=1
 note('CUFFS',total,worst)
dress_ensemble(list(D.objects))
cuffs()
