"""Two frames of physical travel beyond each visible position.
Reset both the previous wide track and any old lens keys at the handles."""
def realign():
 cam=D.objects['镜 · park'];data=cam.data
 for i in (-3,-2,-1,144,145,146):
  fr=1034+i
  u=i/143;u=.72*u+.28*u*u*(3-2*u);s=sin(u*pi)
  pos=V((194.21-14.11*u+.71*s,237.16+7.9*u-.88*s,34.58-15.71*u-.163*s))
  look=V((153.766+1.174*u,273.612+1.03*u,2.171+1.349*u))
  rot=(look-pos).normalized().to_track_quat('-Z','Y')
  put(cam,fr,tuple(pos),rot if cam.rotation_mode=='QUATERNION' else rot.to_euler())
  data.lens=48.19+4.421*u;data.keyframe_insert(data_path='lens',frame=fr)
  data.dof.focus_distance=(pos-look).length-.741;data.dof.keyframe_insert(data_path='focus_distance',frame=fr)
 # Use fully lobed leaves in the narrow sector crossed by the descending camera.
 trees=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('庭中樟','杂林 · 樟朴')) and 168<o.location.x<192 and 237<o.location.y<258 and o.data.name.startswith(('樟朴 · 1级','樟朴 · 2级'))]
 models=[m for m in D.meshes if m.name.startswith('樟朴 · 0级')]
 for j,o in enumerate(trees):
  hi=models[j%len(models)];old=np.ptp(np.array(o.bound_box),axis=0)
  ref=next(p for p in D.objects if p.type=='MESH' and p.data==hi and p.name.startswith('冠层 · 样本'))
  hi_extent=np.maximum(np.ptp(np.array(ref.bound_box),axis=0),.001)
  o.data=hi;o.scale=tuple(np.array(o.scale)*(old/hi_extent).clip(.82,1.18))
 note('SHUTTER',len(trees),'full leaves')
realign()
