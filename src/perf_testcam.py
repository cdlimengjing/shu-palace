def closer():
 cam.animation_data_clear();cam.data.animation_data_clear()
 S.render.use_motion_blur=False
 cam.data.lens=64.;cam.data.dof.use_dof=False
 a=key=='column'
 for i in [int(k) for k in frames.split(',')]:
  u=origin+i-1;S.frame_set(u)
  ob=D.objects['面 · 捧卷过廊' if a else '面 · 果摊主人']
  direction=V((.5,-1,.082)) if a else V((-.48,1,.056))
  target=ob.matrix_world.translation
  dist=1.07
  if i%10 in (6,7):
   hand=D.objects['所捧 · 书函与手卷' if a else '梨三枚 · 包纸']
   target=hand.matrix_world.translation+V((0,0,-.021 if a else .075))
   direction=V((.43,-1,-.15)) if a else V((-.53,1,.17))
   dist=1.05
   if a and i%10==6:direction=V((1,-.28,-.48))
  if i%10==8:direction=V((1,-.29,.21)) if a else V((-.98,.51,.21))
  put(cam,u,target+direction.normalized()*dist,(-direction).to_track_quat('-Z','Y').to_euler())
closer()
