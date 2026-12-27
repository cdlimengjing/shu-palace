"""Metric camera and focus. All 120 time samples preserved in the edit."""
def lift_over_shoal():
 cam=D.objects['03｜金水三桥'];data=cam.data
 data.dof.aperture_fstop=6.28
 samples=[]
 for fr in range(239,363):
  x,y,z,u,v,w,lens,focus=fj.camera((fr-241)/24)
  put(cam,fr,(x,y,z),V((u,v,w)).to_track_quat('-Z','Y').to_euler())
  data.lens=lens;data.keyframe_insert(data_path='lens',frame=fr)
  data.dof.focus_distance=focus;data.dof.keyframe_insert(data_path='focus_distance',frame=fr)
  if 241<=fr<=360:samples.append([fr]+[round(float(q),7) for q in (x,y,z,u,v,w,lens,focus)])
 if 'edition' in args and 'skip' not in args:
  path=root/'records/cameras.json';q=json.loads(path.read_bytes())
  q=sorted([r for r in q if r[0]<241 or r[0]>360]+samples,key=lambda r:r[0])
  path.write_text(json.dumps(q,ensure_ascii=False),encoding='utf8')
  (root/'records/river_lens.json').write_text(json.dumps(samples,ensure_ascii=False,indent=1),encoding='utf8')
 note('EAST ARCH CAMERA',samples[0],samples[-1])
lift_over_shoal()
