"""Decline away from the eaves to read the entire board. Keep the frame number in the cut unchanged."""
def fresh_pan():
 key='bracket';path=root/'records/takes.json'
 rows=json.loads(path.read_bytes());row=next(r for r in rows if r[0]==key)
 A,B,G,H,lens=[-6.71,-21.998,7.618],[-1.279,-23.29,9.117],[-1.912,-15.76,12.331],[.164,-15.84,11.788],34.6
 row[5:10]=[A,B,G,H,lens]
 cam=D.objects['镜 · '+key]
 cam.animation_data_clear();cam.data.animation_data_clear()
 cam.data.lens=lens;cam.data.dof.aperture_fstop=7.1;row[11]=7.1
 prior=None;track=[]
 for i in range(-4,row[2]+4):
  f=row[3]+i
  v=i/(row[2]-1)
  u=v-.36*v*(1-v)*(1-2*v);b0=u+.607*u*(1.-u)
  p=V(A).lerp(V(B),u);q=V(G).lerp(V(H),b0)
  p.z+=.184*sin(pi*u);p.x+=.043*sin(pi*u);p.y+=.41*sin(pi*u)
  q.x+=.253*sin(pi*u);q.z-=.081*sin(pi*u)
  d=(q-p).normalized();r=d.to_track_quat('-Z','Y').to_euler()
  if prior is not None:r.make_compatible(prior)
  prior=r.copy()
  put(cam,f,tuple(p),r)
  dist=(V((-.073,-15.89,11.91))-p).length
  cam.data.dof.focus_distance=dist;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
  if 0<=i<row[2]:track.append([f,*[round(n,6) for n in (*p,*d,lens,dist)]])
 if 'edition' in args and 'proof' not in args and 'skip' not in args:
  if rows!=json.loads(path.read_bytes()):path.write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
  extra=root/'records/extra_cameras.json';t=json.loads(extra.read_bytes());t[key]=track
  if t!=json.loads(extra.read_bytes()):extra.write_text(json.dumps(t,ensure_ascii=False,separators=(',',':')),encoding='utf8')
  cam['重拍']='梁枋与格扇'
 note('LEGIBLE',track[0],track[-1])
fresh_pan()
