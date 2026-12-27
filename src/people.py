run('robes');run('carry');run('actors')
group('19｜行旅与执事')
if 'cast' in args:
 # A neutral review stage. This branch is excluded from production.
 for o in list(S.objects):
  if o.type=='MESH' or o.type=='LIGHT':o.hide_render=True
 m=Mesh();m.box(0,0,-.131,90,90,.258,stone);m.box(0,6,2,90,.5,8,lime);m.finish('身段台',uv=True)
 light('软光',(-5,-4,5),(0,0,.8),740,4,(1,.8,.69))
 light('轮廓光',(3,1,5),(0,0,.8),530,3,(1,.92,.88))
 for i,x in enumerate([-1.49,0,1.49]):
  action(['挑夫','伞客','执事'][i],(x,2.91),0,0,1,133,[1.132,1.006,1.04][i],['porter','robe','service'][i],['pole','umbrella','tray'][i],i==2,[2,20,11][i],[6,22,13][i],6,['band','cap','woman'][i],[1,.986,.937][i],[.43,.21,.18][i],2,i,.34)
 S.timeline_markers.clear()
 for first,p,q,lens in [(1,(3.7,-5.4,1.43),(0,.309,1.13),41),(70,(2.81,-2.6,1.539),(-1.46,-.173,1.213),57),(90,(-1.46,-3.512,1.52),(-1.52,-1.51,1.39),58),(102,(.01,-3.46,1.536),(0,-1.48,1.42),65),(115,(1.57,-3.65,1.512),(1.49,-2.08,1.329),47)]:
  d=D.cameras.new('试装');d.lens=lens;cam=obj('试装',d,p);point(cam,q)
  S.timeline_markers.new('试装',frame=first).camera=cam
  if first==1:S.camera=cam
else:run('blocking')
end_cast()
