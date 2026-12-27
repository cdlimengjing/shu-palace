"""Render-only representation of the two populated forecourts in high flights.
The 3D printer and the visitor use the same paths. Bring the two aerial exposures
to the middle and end of the physical actions, respectively. Never save this helper layer."""
def high_paths():
 co=group('48｜远景 · 轨迹降阶')
 people=[]
 for f in ['cast','court_cast','entry_cast']:
  people+=json.loads((root/('records/'+f+'.json')).read_bytes())
 routes=[]
 for f in ['court_tracks','entry_tracks']:
  routes+=json.loads((root/('records/'+f+'.json')).read_bytes())
 R.seed(3713409)
 # The old low-resolution extras were staged before the new planting. Replace those two areas only.
 other=[o for group0 in D.collections if group0.name.startswith('19e') for o in group0.objects]
 omitted=0
 for o in other:
  if o.type=='MESH' and abs(o.matrix_world.translation.x)<54.7 and -168<o.matrix_world.translation.y<-16:
   for prop in ('visible_camera','visible_shadow','visible_diffuse','visible_glossy','visible_transmission'):
    setattr(o,prop,False)
   omitted+=1
 cloth=[me for me in D.meshes if me.name.startswith('行路 · 衣') and len(me.polygons)==260]
 feet=[me for me in D.meshes if me.name.startswith('行路 · 足')]
 for rec in routes:
  role=people[rec['id']-1]
  if rec['id']==58:continue
  s=role['scale'];a=radians(role['direction']);speed=role['speed']
  src=pick(cloth).copy();src.name='略影 · '+role['name']
  dye=role.get('dye',19 if role['role']=='uniform' else pick([8,15,21,20,3,11]))
  src.materials[0]=D.materials['布匹 · %02d'%{0:7,5:14,23:13}.get(dye,dye)]
  ob=instance(src,(0,0,0),a,s,name='回廊 · '+role['name'])
  leg=[instance(pick(feet),(0,0,0),a,s,name='回廊 · 步履') for j in range(2)]
  pts=np.asarray(rec['points'])
  off=U(.0,2*pi)
  for first,length,phase in [(133,108,.201),(1249,192,.24)]:
   for i in range(-4,length+7,3):
    f=first+i;t=(f-first)/24
    j=min(len(pts)-1.0001,max(0,phase*6+i/6*min(1.,(len(pts)-3)*6/length)))
    l=int(j);x,y,z=pts[l]+(j-l)*(pts[l+1]-pts[l])
    step=off+(5.91+.732*speed)*t
    u=sin(step) if speed>.01 else 0.
    put(ob,f,(x,y,z+.012-.011*cos(2*step)*min(1,speed)),(.018+.014*sin(step),.013*cos(step),a+.055*u+.023*sin(t+off)))
    for sign,child in zip([-1,1],leg):
     put(child,f,(x+sign*.087*cos(a),y+sign*.087*sin(a),z+.854*s),(.284*u*speed*sign,0,a))
 note('AERIAL',len(co.objects)//3,'existing extras retired',omitted)
high_paths()
