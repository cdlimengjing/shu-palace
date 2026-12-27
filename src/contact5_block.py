"""Keep the still attendant's right shoe off the staircase at the foot of the dais."""
if key=='main8':
 attendant=D.objects['59 · 殿内侍立']
 attendant.delta_location.x+=.40
 attendant.delta_location.y-=1.24
 note('STEP ASIDE',attendant.name,tuple(attendant.delta_location))
if key in ('servants','side'):
 ids=('61 · ','62 · ') if key=='servants' else ('34 · ','35 · ','36 · ')
 tracks=json.loads((root/'work/repair5/grounded'/key/'moves.json').read_bytes())
 assert len(tracks)==len(ids)*240
 actors={a.get('源位'):a for a in S.objects if a.get('源位','').startswith(ids)}
 if args[4]=='print':
  assert len(actors)==len(ids) and {e[0] for e in tracks}==set(actors)
 rigs={n:next(p for p in a.instance_collection.objects if p.get('v5part')=='卖梨人 · 全身骨架') for n,a in actors.items()}
 count=0
 for n,f,bone,loc in tracks:
  if n not in rigs:continue
  p=rigs[n].pose.bones[bone]
  p.location=loc
  p.keyframe_insert(data_path='location',frame=f)
  count+=1
 note('FOOT KEYS',count,'grounded',list(actors))
 assert count==len(actors)*240
if key=='servants' or (key=='side' and 'independent' in args):
 # Keep the grip and lower shaft still, raising only the umbrella's crown
 # and ribs to clear the hair knot during the step over the highest stone.
 canopy=next(x for x in D.objects['61 · 过桥归榭' if key=='servants' else '36 · 侧桥通行'].children_recursive if x.name.startswith('油伞 · 三十二骨'))
 assert not canopy.data.shape_keys
 canopy.data=canopy.data.copy()
 def extend_shaft(umbrella,h):
  m=umbrella.data
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
  v[:,2]+=h*np.clip((v[:,2]-.16)/.27,0,1)
  m.vertices.foreach_set('co',v.ravel());m.update()
 rise=.024 if key=='servants' else .071
 extend_shaft(canopy,rise)
 if key=='side':
  # Bind edging, embroidery and resting drops to the new canopy plane.
  trims=[child for child in canopy.children if child.name.startswith('伞面 · ')]
  for child in trims:child.delta_location.z+=rise
  note('SIDE TRIMS',[o.name for o in trims])
  assert any(o.name.startswith('伞面 · 贴缝包边') for o in trims)
  # Release the falling beads at the raised rim. Keep the gravity curves intact.
  for bead in S.objects:
   if not bead.name.startswith('伞缘 · 放珠 36') or not bead.animation_data:continue
   action=bead.animation_data.action
   if not action:continue
   f=int(action.frame_range[0])+3
   S.frame_set(f)
   bead.delta_location+=canopy.matrix_world.to_3x3()@V((0,0,rise))
 note('CANOPY RISE',canopy.name,round(rise*1000))

