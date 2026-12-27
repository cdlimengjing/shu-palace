# Range starts are zero-based seconds, positions in metres.
shots=[
 (0,'汲市晨炊',(51.5,-247.25,1.63),(45.5,-246.52,1.57),(33,-242.85,1.57),(21,-236.4,2.62),29,9.0,3.4),
 (5.5,'城南看府',(136,-552,102),(108,-492,122),(0,-82,8),(0,-38,14),43,480,8),
 (10,'金水三桥',(39.93,-239.41,-1.038),(34.48,-237.1,-.81),(4,-217,2.25),(-4,-204,4.43),27,31,5.6),
 (15,'棂星门',(1.88,-226,2.06),(1.93,-216.25,2.18),(0,-188,6.3),(0,-183,8.35),28,26,5.6),
 (20,'一道门影',(-.65,-95.8,1.69),(-.42,-83.8,1.82),(0,0,8),(0,0,10.9),37,77,8.0),
 (26,'承运殿',(-31.5,-53.01,2.14),(-23.18,-53.11,3.24),(-6,0,12.644),(-3.62,0,13.55),24,49,8),
 (32,'雨落檐前',(-18.742,-19.647,14.134),(-17.376,-19.614,14.247),(-16.843,-18.551,14.621),(-15.827,-18.558,14.61),52,2.114,4.8),
 (36,'殿内浮香',(-1.17,-9,5.03),(-.73,-6.6,5.04),(0,5,5.95),(.16,5,5.92),32,13,4.0),
 (39,'展卷',(1.248,-6.643,4.822),(1.919,-6.694,4.603),(1.603,-5.959,4.233),(2.139,-6.025,4.264),47,1.02,5.6),
 (42,'回池芙蓉',(164.952,149.324,.861),(162.488,149.59,1.086),(163.834,150.637,-.232),(153.21,165.62,3.12),29,15,4.9),
 (47,'行过石桥',(135.593,157.014,2.897),(139.127,159.674,4.688),(147.01,152.021,1.917),(147,156.168,2.237),42.7,11.43,4.35),
 (52,'一城烟树',(237,-746,535),(287,-998,784),(0,4,15),(-4,20,12),30.5,1088,8)
]
for ind in (9,10):
 s=list(shots[ind])
 for j in range(2,6):s[j]=(s[j][0],s[j][1]+GN,s[j][2])
 shots[ind]=tuple(s)
def camera_build():
 group('07｜摄影')
 S.timeline_markers.clear()
 for o in list(S.objects):
  if o.type=='CAMERA':kill(o)
 for k,(start,name,p,q,g,h,lens,focus,stop) in enumerate(shots):
  first=round(start*24)+1;last=round(shots[k+1][0]*24) if k+1<len(shots) else 1440
  d=D.cameras.new(name);d.lens=lens;d.clip_end=75000;d.clip_start=.035 if focus<17 else .11
  d.dof.use_dof=True;d.dof.aperture_fstop=stop;d.dof.focus_distance=focus;d.dof.aperture_blades=9
  cam=obj('%02d｜%s'%(k+1,name),d);S.timeline_markers.new(name,frame=first).camera=cam
  if not k:S.camera=cam
  for fr in range(first-2,last+3):
   f=(fr-first)/(last-first);u=f+.18*f*(1-f)*(2*f-1)
   t=(fr-first)/24
   A=V(p).lerp(V(q),u);B=V(g).lerp(V(h),u)
   if k in [0,2,3,4,6,7,9,10]:
    r=[.016,.01,.007,.013,.016,.012,.007,.004,.002,.009,.006,.001][k]
    A+=V((r*sin(t*4.84),r*.35*cos(t*3.37),r*.68*sin(t*9.68)+.006*cos(t*2.2)))
    B+=V((.009*sin(t*1.8),0,.018*cos(t*2.1)))
   def easy(v):
    v=min(1,max(0,v));return v*v*(3-2*v)
   if k==9:
    # Track at fish speed, then raise the axis toward the trays and umbrellas.
    reveal=easy((f-.22)/.594)
    A=V(p)+V((.514*f,.218*f,.043*f))
    A=A.lerp(V(q),1.0*easy((f-.237)/.8))
    close=V(g)+V((1.411*f,.631*f,-.114*easy(f/.176)))
    B=A+((close-A).normalized().lerp((V(h)-A).normalized(),reveal)).normalized()*((close-A).length*(1-reveal)+reveal*16.)
    d.lens=37.7-10.2*reveal;d.keyframe_insert(data_path='lens',frame=fr)
   if k==0:
    # Notice the market exchange, then slip to the river side to let the umbrella by.
    attention=easy((f-.126)/.38)-easy((f-.561)/.338)
    passby=easy((f-.583)/.413)
    A.y+=.148*attention+.272*passby
    B.y-=1.37*attention+.474*passby
    A.z+=.017*sin(2*pi*f)
   rot=(B-A).to_track_quat('-Z','Y').to_euler()
   put(cam,fr,tuple(A),rot)
   fd=(B-A).length if k==8 else focus
   if k==0:fd=5.12+.511*u-1.643*attention-1.81*passby
   if k==10:fd=(B-A).length-.31
   if k==6:fd=(B-A).length-.14+.198*sin(pi*u)
   if k==9:fd=1.936+.087*easy(f/.273)+14.611*easy((f-.431)/.391)**2
   d.dof.focus_distance=fd;d.dof.keyframe_insert(data_path='focus_distance',frame=fr)
 S.frame_set(1)
 (root/'records/shots.json').write_text(json.dumps(shots,indent=1,ensure_ascii=False),encoding='utf8')
camera_build()
