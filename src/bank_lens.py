"""Glide over the southern leaves, hold the raised hall against the northern
stand, then descend to water height on a cut. Keep every view tied to world space."""
def grade_garden():
 cam=D.objects['镜 · park'];data=cam.data
 path=[]
 for i in range(144):
  fr=1034+i
  u=i/143;u=.72*u+.28*u*u*(3-2*u)
  s=sin(u*pi)
  pos=V((194.21-14.11*u+.71*s,237.16+7.9*u-.88*s,34.58-15.71*u-.163*s))
  look=V((153.766+1.174*u,273.612+1.03*u,2.171+1.349*u))
  axis=(look-pos).normalized();rotation=axis.to_track_quat('-Z','Y')
  put(cam,fr,tuple(pos),rotation if cam.rotation_mode=='QUATERNION' else rotation.to_euler())
  lens=48.19+4.421*u;data.lens=lens;data.keyframe_insert(data_path='lens',frame=fr)
  focus=(pos-look).length-.741;data.dof.focus_distance=focus;data.dof.keyframe_insert(data_path='focus_distance',frame=fr)
  path.append([fr]+[round(v,7) for v in (*pos,*axis,lens,focus)])
 data.dof.aperture_fstop=7.61
 if 'skip' not in args:
  p=root/'records/extra_cameras.json';cd=json.loads(p.read_bytes());cd['park']=path
  p.write_text(json.dumps(cd,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 cam['重拍']='锦城 · 水榭林隙'
 # Keep the eye contact at natural scale, a little rim colour on the crown.
 for o in list(D.objects):
  if o.name.startswith('凫眼 · 瞬膜'):
   o.location.y+=copysign(.00168,o.location.y)
 for m in D.materials:
  if m.name.startswith('凫羽 · '):
   t=Shader('',tree=m.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
   t.set('Coat Weight',.057 if not m.name.endswith(('墨绿','翼镜')) else .149)
   t.set('Sheen Weight',.043)
   p=t.tex();q=t.vec('MULTIPLY',p,(1.,3.72,9.12))
   raw=t.noise(q,23.236,3.71,.637,.689)
   slot=t.bs.inputs['Base Color'];c=slot.links[0].from_socket if slot.is_linked else slot.default_value[:]
   if m.name.endswith(('芦白','穗黄','白颈','狸黄','湿灰')):
    c=t.mix(.154,c,'927749' if not m.name.endswith(('芦白','白颈')) else 'b9af99')
   t.set('Base Color',t.mix(1.,c,t.remap(raw,.268,.718,.713,1.164),'MULTIPLY'))
 for im in D.images:
  if im.users and im.source=='FILE' and not im.packed_file:
   if Path(b.path.abspath(im.filepath)).is_file():im.pack()
   assert im.packed_file,im.name
 note('PLANNED',len(path),path[0],path[-1])
grade_garden()
