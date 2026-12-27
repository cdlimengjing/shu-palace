for i in [1,2,5,6,58,100]:
 a=next((ob for ob in S.objects if ob.name.startswith('%02d · '%i) and not ob.parent),None)
 if not a:continue
 S.frame_set(811 if i==58 else 688 if i==100 else 44)
 print('PLAYER',i,a.name,a.users_collection[0].name)
 for ob in a.children_recursive:
  print('NODE',i,ob.name,ob.parent.name,'at',np.round(list(ob.location),3),np.round(list(ob.rotation_euler),3),ob.hide_render)
  if ob.name.startswith('面 · '):
   print('HEAD',len(ob.data.vertices),[m.name for m in ob.data.materials], [k.name for k in ob.data.shape_keys.key_blocks] if ob.data.shape_keys else '-')
print('LIGHTS',[(o.name,o.hide_render) for o in S.objects if o.type=='LIGHT'])
print('SET',len(S.objects),S.world.name)
