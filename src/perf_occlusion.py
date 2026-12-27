"""Check both the head and the burden on the evaluated geometry on every frame."""
def occlusion():
 from bpy_extras.object_utils import world_to_camera_view
 head=D.objects['面 · 捧卷过廊' if key=='column' else '面 · 果摊主人']
 item=D.objects['所捧 · 书函与手卷' if key=='column' else '梨三枚 · 包纸']
 rows=[]
 for n in range(1 if key=='column' else 41,take[2]+1):
  S.frame_set(origin+n-1);g=C.evaluated_depsgraph_get();row=[]
  for ob in (head,item):
   p=ob.matrix_world.translation.copy()
   if ob==item and key!='column':p.z+=.072
   eye=cam.matrix_world.translation
   v=(p-eye).normalized()
   hit,h,_,_,thing,_=S.ray_cast(g,eye,v,distance=(p-eye).length)
   loc=world_to_camera_view(S,cam,p)
   row.append(dict(uv=[round(float(t),4) for t in loc[:2]],block=thing.name if hit else '',ahead=round((p-h).length,3) if hit else 0))
  rows.append([n,*row])
 (out/'rays.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
 note('OCCLUSION',[(n,r['block']) for n,r,k in rows if r['ahead']>.31])
occlusion()
