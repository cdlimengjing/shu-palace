def routecheck(fix=False):
 result=dict(moving=0,idle=0,changed=[],backward=[],step_mismatch=[],life_mismatch=[],min_alignment=1.,max_speed_delta=0.)
 for name,inst,col,a,z,speed,rate,lod in json.loads(D.texts['五代·roles.json'].as_string()):
  if lod!='远':continue
  ob=D.objects[inst];ad=ob.animation_data
  fc={(f.data_path,f.array_index):f for la in ad.action.layers for st in la.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for f in bag.fcurves}
  if name.startswith('行路 · 衣'):
   h=fc.get(('hide_render',0))
   if not h or h.evaluate((a+z)/2)>.5 or h.evaluate(60)<.5 or h.evaluate(175 if a>1000 else 1310)<.5:result['life_mismatch'].append(name)
  moving=speed>.05
  if (rate>0)!=moving:result['step_mismatch'].append(name)
  if not moving:result['idle']+=1;continue
  result['moving']+=1
  result['max_speed_delta']=max(result['max_speed_delta'],abs(rate*ob.scale.x-speed))
  fx,fy=(fc['location',i] for i in [0,1]);yaw=fc['rotation_euler',2]
  angle=atan2(fx.evaluate(z)-fx.evaluate(a),fy.evaluate(a)-fy.evaluate(z))
  offset=angle-yaw.evaluate((a+z)/2)
  if fix and cos(offset)<.5:
   for q in yaw.keyframe_points:
    q.co.y+=offset;q.handle_left.y+=offset;q.handle_right.y+=offset
   yaw.update();result['changed'].append(name)
  align=min(cos(angle-yaw.evaluate(t)) for t in range(a,z+1,4))
  result['min_alignment']=min(result['min_alignment'],align)
  if align<0:result['backward'].append(name)
 note('DISTANT AUDIT',result)
 return result

