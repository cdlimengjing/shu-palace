from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
rows=json.loads(D.texts['五代·roles.json'].as_string())
cam=D.objects['镜 · street'];S.timeline_markers.clear()
out=root/'work/rev5'
history={}
for frame in (1347,1371):
 S.frame_set(frame)
 M=cam.calc_matrix_camera(C.evaluated_depsgraph_get(),x=1920,y=1080)@cam.matrix_world.inverted()
 obs={}
 for label,inst,c,a,z,speed,rate,lod in rows:
  o=D.objects[inst];p=o.matrix_world.translation;px=M@p.to_4d()
  if px.w<=0 or abs(px.x)>1.1*px.w or abs(px.y)>1.15*px.w or p.y>-166:continue
  if label.startswith("行路") and o.hide_render: continue
  arm=next(x for x in o.instance_collection.objects if x.type=='ARMATURE')
  toe=arm.pose.bones['Foot.R'].head
  obs[label]=[round(960*(1+px.x/px.w)),round(540*(1-px.y/px.w)),*[round(q,4)for q in p],round(toe.y,4),a,z,round(speed,2),o.hide_render]
 history[frame]=obs
 note('FRAME',frame,len(obs))
(out/'before.json').write_text(json.dumps(history,ensure_ascii=False,indent=1),encoding='utf8')
for k,x in history[1347].items():
 if x[3]<-280:continue
 y=history[1371].get(k)
 note(k,x,'move',None if not y else round(hypot(x[2]-y[2],x[3]-y[3]),3))
for n in ('宮垣 · 内外城及三桥','三桥 · 错缝桥面','金水河外 · 驰道','南街 · 补凿条石','石狮 · 桥南','石表 · 桥南'):
 o=D.objects[n]
 note(n,[tuple(round(v,2) for v in o.bound_box[j])for j in (0,6)])
 if n.startswith('石'):continue
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromObject(o,C.evaluated_depsgraph_get())
 for x,y in [(17,-219),(19,-233),(2,-244),(15,-245),(8,-250),(10,-260),(14,-274),(8,-280),(9,-288)]:
  p,*_=tree.ray_cast(V((x,y,1)),V((0,0,-1)),1.5)
  if p:note(n,x,y,round(p.z,4))
