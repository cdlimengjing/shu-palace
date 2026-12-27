from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
out=root/'work/performance'
cam=S.camera
for num in [1,2,4,7,8,9,34,35,36,37,44,58,60,61,62,63,100]:
 a=next((o for o in S.objects if o.name.startswith('%02d · '%num) and o.type=='EMPTY'),None)
 if not a:continue
 note('WHO',a.name,a.parent,a.scale[:],tuple(round(k,4) for k in a.rotation_euler),a.users_collection[0].name)
 if num in [1,2,7,61,63,100]:
  note('NODES',[(o.name,o.parent.name) for o in a.children_recursive if o.type=='EMPTY' or o.name.startswith(('履','衣纹 · thigh','衣裾','交领','油伞','面 · ','五指','扁担','菜筐','挑','篾','负重'))])
 if num==1:note('ALL',[(o.name,o.parent.name) for o in a.children_recursive])
 if num in [1,2,7,8,9,61,62]:
  f0=0 if num<15 else 1128
  for f in [1,31,61,91,121,132]:
   S.frame_set(f+f0)
   note('PATH',num,f,np.round(a.matrix_world.translation[:],3),round(a.matrix_world.to_euler().z,4),tuple(np.round([o.matrix_world.translation.z for o in a.children if o.name.startswith('履')],4)))
