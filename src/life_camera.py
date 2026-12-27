"""The west garden pickup moves across the wet paving toward the steward's eye level."""
def framing():
 row=next(r for r in json.loads((root/'records/takes.json').read_bytes()) if r[0]=='courtyard')
 key,title,n,first,num,start,end,a,b,lens,focus,stop,kind=row
 camera=D.objects['镜 · '+key];d=camera.data
 camlist=root/'records/extra_cameras.json';tracks=json.loads(camlist.read_bytes())
 camera.animation_data_clear();d.animation_data_clear()
 d.lens=lens;d.dof.use_dof=True;d.dof.aperture_fstop=stop;d.dof.aperture_blades=9
 track=[]
 for i in range(-3,n+3):
  v=i/(n-1);u=v-.47*v*(1-v)*(1-2*v);t=i/24
  A=V(start).lerp(V(end),u)+V((.087*sin(pi*u),-.133*sin(pi*u),.015*sin(4.93*t)+.045*sin(pi*u)))
  B=V(a).lerp(V(b),u)+V((.011*sin(2.16*t),.018*cos(1.29*t),.007*cos(5.381*t)))
  p=V((-33.78,-46.95,.77))
  dist=(p-A).length-.358+.131*u
  direction=(B-A).normalized()
  put(camera,first+i,tuple(A),direction.to_track_quat('-Z','Y').to_euler())
  d.dof.focus_distance=dist;d.dof.keyframe_insert(data_path='focus_distance',frame=first+i)
  if 0<=i<n:track.append([first+i,*[round(v,6) for v in [*A,*direction,lens,dist]]])
 camera['重拍']=title
 tracks[key]=track
 camlist.write_text(json.dumps(tracks,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 note('FRAMING',key,track[0],track[-1])
framing()
