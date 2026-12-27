"""West window to table. Both new camera movements have shutter handles, and
the trajectories for all visible frames are also exported to the visitor/audio index."""
def desk_cameras():
 import json
 path=root/'records/extra_cameras.json';series=json.loads(path.read_bytes())
 pmain=root/'records/cameras.json';main=json.loads(pmain.read_bytes())
 for key,n,start in [('library',144,747),('main9',72,937)]:
  cam=D.objects['镜 · library' if key=='library' else '09｜展卷']
  cam['重拍']='绢帘内外' if key=='library' else '杜诗案头'
  cam.animation_data_clear();data=cam.data;data.animation_data_clear()
  data.dof.use_dof=True;data.dof.aperture_fstop=4.89 if key=='library' else 5.36
  data.dof.aperture_blades=9;data.clip_start=.024
  track=[];prior=None
  for j in range(-3,n+3):
   fr=start+j;u=j/(n-1);u=.741*u+.259*u*u*(3-2*u);s=sin(u*pi)
   def focus(u):u=max(0.,min(1.,u));return u*u*(3.-2.*u)
   if key=='library':
    origin=(1.389-1.742*u+.071*s,-3.713+.886*u,1.54-.251*u-.033*s)
    end=(-.408+.001*u,.343+.051*s,1.319-.15*u)
    lens=37.7+3.51*u
    on=focus((u-.081)/.392);off=focus((u-.679)/.263)
    distance=4.069+1.025*on-1.316*u-1.021*off
   else:
    origin=(-.383+.671*u,.684-.072*s,1.434-.073*u+.066*s)
    end=(-.112+.227*u,.061+.003*u,.874-.012*s)
    lens=41.14+2.517*u
    distance=None
   a=V(studyWorld(origin));b0=V(studyWorld(end));d=(b0-a).normalized()
   if distance is None:distance=(a-b0).length-.002+.024*cos(1.341*pi*u)
   q=d.to_track_quat('-Z','Y')
   if prior and q.dot(prior)<0:q.negate()
   put(cam,fr,tuple(a),q);prior=q
   data.lens=lens;data.keyframe_insert(data_path='lens',frame=fr)
   data.dof.focus_distance=distance;data.dof.keyframe_insert(data_path='focus_distance',frame=fr)
   if 0<=j<n:track.append([fr]+[round(k,7)for k in (*a,*d,lens,distance)])
  if key=='library':series[key]=track
  else:
   for i,line in enumerate(main):
    if start<=line[0]<start+n:main[i]=track[line[0]-start]
  note('REFOCUS',key,track[0],track[-1])
 if 'skip' not in args:
  path.write_text(json.dumps(series,ensure_ascii=False,separators=(',',':')),encoding='utf8')
  pmain.write_text(json.dumps(main,ensure_ascii=False,separators=(',',':')),encoding='utf8')
desk_cameras()
