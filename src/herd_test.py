"""Fixed side, low three quarter and full profile lenses for the asset workshop."""
assert 'skip' in args and key=='animalProof'
for test_obj in list(S.objects):
 if test_obj.name.startswith(('石表 · 桥南','石狮 · 桥南')):test_obj.hide_render=True
cam=S.camera;cam.animation_data_clear();cam.data.animation_data_clear()
def workpose(f,x,y,z,dx,dy,dz,lens):
 p=V((x,y,z));q=V((dx,dy,dz));cam.location=p;point(cam,q)
 cam.data.lens=lens;cam.data.dof.focus_distance=(q-p).length;cam.data.dof.aperture_fstop=7.2
 for t in ('location','rotation_euler'):cam.keyframe_insert(t,frame=f)
 cam.data.keyframe_insert('lens',frame=f);cam.data.dof.keyframe_insert('focus_distance',frame=f)
for f in range(1,145):
 x=18.786-(f-1)/24*1.026
 if 'cow_only' in unit:
  if f<46:workpose(f,31.829,-244.18,1.274,29.512,-248.171,.882,55)
  elif f<100:workpose(f,29.385,-244.673,.914,29.693,-247.51,.932,48)
  else:workpose(f,32.19,-245.36,.806,29.593,-248.138,.71,41)
 elif 'hen_only' in unit:
  if f<74:workpose(f,40.62,-245.036,.289,42.757,-246.88,.266,48)
  else:workpose(f,36.451,-245.008,.384,37.254,-247.13,.302,51)
 elif f<37:workpose(f,x-.48,-256.47,1.174,x-.547,-250.88,.915,48)
 elif f<71:workpose(f,x-3.21,-253.242,1.346,x-.714,-250.849,.994,32)
 elif f<110:workpose(f,x-2.212,-249.01,1.486,x-.804,-250.83,1.239,53)
 else:workpose(f,x-1.19,-254.241,1.723,x-1.42,-250.945,1.229,56)
