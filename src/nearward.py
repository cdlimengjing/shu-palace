"""A mid-level oblique flight along the sequence of courtyard roofs.
Prepared trials do not write editorial data. Once the lens is selected it is folded into the artist scene."""
def inward():
 choices={
 'court':([-132,54,94],[-118,110,79],[10,163,6],[12,230,6],44),
 'medium':([-155,43,101],[-141,101,88],[12,165,8],[15,232,8],44),
 'near':([-98,84,69],[-83,135,60],[6,176,8],[7,224,7],43),
 'high':([-274,-24,152],[-250,75,137],[46,141,10],[54,226,13],46)}
 which=next((k for k in choices if 'rear_'+k in args),'court')
 path=root/'records/takes.json'
 rows=json.loads(path.read_bytes());row=next(r for r in rows if r[0]=='rear')
 A,B,G,H,lens=choices[which]
 row[5:10]=[A,B,G,H,lens]
 cam=D.objects['镜 · rear']
 cam.animation_data_clear();cam.data.animation_data_clear()
 cam.data.lens=lens;cam.data.dof.aperture_fstop=8
 prior=None;track=[]
 for i in range(-3,row[2]+3):
  f=row[3]+i
  v=i/(row[2]-1);u=v-.29*v*(1-v)*(1-2*v)
  p=V(A).lerp(V(B),u);q=V(G).lerp(V(H),u)
  p.z+=1.33*sin(pi*u);p.x-=1.04*sin(pi*u);p.y+=.87*sin(pi*u)
  d=(q-p).normalized();r=d.to_track_quat('-Z','Y').to_euler()
  if prior is not None:r.make_compatible(prior)
  prior=r.copy()
  put(cam,f,tuple(p),r)
  dist=(q-p).length
  cam.data.dof.focus_distance=dist;cam.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
  if 0<=i<row[2]:track.append([f,*[round(n,6) for n in (*p,*d,lens,dist)]])
 if 'edition' in args and 'skip' not in args:
  path.write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
  extra=root/'records/extra_cameras.json';t=json.loads(extra.read_bytes());t['rear']=track
  extra.write_text(json.dumps(t,ensure_ascii=False,separators=(',',':')),encoding='utf8')
  cam['重拍']='重殿与后寝'
 note('NEARWARD',which,track[0],track[-1])
inward()
