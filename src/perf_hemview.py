"""Dry fit in lens coordinates. Rays through the actual chest, lining,
outside bands and inside turns. Report sub-millimetre reveal points."""
def hemview():
 from mathutils.bvhtree import BVHTree
 layers=[D.objects[k] for k in ('通裁 · 05 · 果摊主人','市衣 · 交领右衽 05','梨摊 · 里衽压边','交领短袍.002')]
 if '梨摊 · 里衫叠领' in D.objects:layers.insert(3,D.objects['梨摊 · 里衫叠领'])
 points={80:[[480,603],[482,603],[480,599],[493,600],[543,630],[565,651],[563,669],[566,676],[571,683],[565,692],[565,698],[570,697],[606,654],[566,615],[587,618],[574,646],[541,569],[666,572],[627,599],[623,603],[620,604],[631,595],[619,581]],53:[[562,254],[563,251],[639,294],[654,310],[652,318],[648,322],[657,323],[651,330],[646,339],[652,346],[655,352],[650,357],[660,361]]}
 report={}
 for frame,pairs in points.items():
  S.frame_set(take[3]+frame-1);C.view_layer.update()
  deps=C.evaluated_depsgraph_get();trees=[];P=layers[-1].matrix_world.inverted()
  for o in layers:
   ev=o.evaluated_get(deps);me=ev.to_mesh();T=P@ev.matrix_world
   xyz=[(T@v.co)[:] for v in me.vertices]
   faces=[tuple(f.vertices) for f in me.polygons]
   trees.append(BVHTree.FromPolygons(xyz,faces));ev.to_mesh_clear()
  k=P@cam.matrix_world;cx=k.translation;R=k.to_quaternion();F=2080*36**-1*cam.data.lens
  report[frame]=[]
  for x,y in pairs:
   dx=x+int(.294*2080)-1039.5;dy=584.5-y
   ray=(R@V((dx/F,dy/F,-1.))).normalized()
   hits=[]
   for name,t in zip(('robe','band','under','insert','core') if len(trees)==5 else ('robe','band','under','core'),trees):
    q,no,j,dist=t.ray_cast(cx,ray,3.8)
    if q is None:continue
    hits.append([round(dist*1000.,3),name,np.round(np.array(q)*1000,1).tolist(),int(j)])
   hits=sorted(hits)
   report[frame].append([x,y,hits])
   note('TEST',frame,x,y,hits[:2])
 (out/'rays.json').write_text(json.dumps(report),encoding='utf8')
hemview()
