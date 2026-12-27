from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:];key=args[0];cam=S.camera;out=root/'work/performance'
if key=='column':run('perf_motion')
S.frame_set(777)
g=C.evaluated_depsgraph_get()
if key=='column':
 for y in [-16.95,-15.88,-14.5,-13.5,-12.5,-11.8,-11.1]:
  row=[]
  for x in np.linspace(-17.,-10.,10):
   hit,h,_,i,ob,_=S.ray_cast(g,V((x,y,4.03)),V((0,0,-1)),distance=1.5)
   if not hit:continue
   slot=ob.data.polygons[i].material_index if i in range(len(ob.data.polygons)) else 0
   row.append((round(h.z,4),ob.name,ob.data.materials[slot].name))
  note(y,sorted(set(row)))
 for n in range(769,865,4):
  S.frame_set(n);g=C.evaluated_depsgraph_get()
  legs=sorted([o for o in D.objects['58 · 捧卷过廊'].children if o.name.startswith('履')],key=lambda o:o.name)
  ps=[]
  for l in legs:
   ob=l.evaluated_get(g);v=ob.to_mesh()
   a=np.array([tuple(ob.matrix_world@x.co) for x in v.vertices])
   ps.append(a[a[:,2].argmin()].round(4).tolist());ob.to_mesh_clear()
  note('CONTACT',n,ps)
for o in S.objects:
 if o.type=='CAMERA' and o==S.camera:note('CAM',o.name,o.matrix_world.translation[:])
 if o.name.startswith('面 · '):note(o.name,o.parent.name,o.users_collection[0].name)
