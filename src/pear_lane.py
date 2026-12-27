"""Re-stage the same merchant at his own stall. Bring only physical market
scenery into the motion test; the previous shot's actors aren't spectators."""
def lane():
 group('05   南街 · 果铺')
 setup=root/'work/performance/fruit.blend'
 with D.libraries.load(str(setup),link=False) as (src0,dst):
  dst.objects=[n for n in src0.objects if n.startswith(('沿河木铺','贮水壶','菜市 · 篾筐','檐下布幌','树池','市招木匾','摊头 · ','层土 · 分区','小菘菜','南街 · ','fruit_','food_pomegranate','市集 · 筐内衬','陶肆 · 釉色','果肆 · 稻草','云隙东光','铺内浅照','雨光入棚','沿河 · 街光'))]
  dst.worlds=src0.worlds[:1]
 if dst.worlds:S.world=dst.worlds[0]
 for o in dst.objects:
  if o and not o.parent:G.objects.link(o)
 C.view_layer.update()
 note('LANE',len(dst.objects),S.world.name)
 for o in D.objects:
  if o.type=='LIGHT':note('LAMP',o.name,o.data.energy)
 # Front of the awning. Local +X runs toward the pottery stall.
 place=T((39.716,-246.615,0.))@Rz(pi)
 arm.matrix_world=place
 C.view_layer.update()
 dg=C.evaluated_depsgraph_get()
 ground=D.objects['南街 · 补凿条石']
 street=BVHTree.FromObject(ground,dg)
 matrix=ground.matrix_world
 origin=matrix.inverted()@place
 def at(x,y):
  local=origin@V((x,y,.61))
  h=street.ray_cast(local,V((0.,0.,-1.)),.82)[0]
  return (matrix@h).z if h else .03
 def contact_height(center,dir0,s):
  points=solepts[s];mid=joints['Foot'+side(s)][0]
  sel=points[points[:,2]<.007]
  pts=(sel-np.array(mid)[None,:])@np.array(Rz(dir0).to_3x3()).T+np.array(center)
  a=np.array([at(x,y) for x,y,z in pts[::3]])
  return float(np.quantile(a,.99))-.00091
 def fit_path(marks):
  # Shift the entire arc a few cm, avoiding deep cracks and raised edges.
  nonlocal origin,place
  poses=[]
  for center,dir0,s in marks:
   points=solepts[s];mid=joints['Foot'+side(s)][0]
   sel=points[points[:,2]<.007]
   pts=(sel-np.array(mid)[None,:])@np.array(Rz(dir0).to_3x3()).T+np.array(center)
   poses.append(pts[::max(1,len(pts)//34),:2])
  def grade(dx,dy):
   scores=[]
   for pts in poses:
    h=[at(x+dx,y+dy) for x,y in pts]
    scores.append(max(h)-np.median(h)+.46*(max(h)-min(h)))
   return max(scores)+np.mean(scores)+.016*(abs(dx)+abs(dy))
  cost,dx,dy=min((grade(x,y),x,y)for x in np.arange(-.126,.131,.018) for y in np.arange(-.16,.085,.018))
  place=place@T((dx,dy,0.));origin=matrix.inverted()@place
  arm.matrix_world=place
  note('NEW PLACEMENT',cost,dx,dy)
 return place,contact_height,fit_path
place,ground_height,fit_path=lane()
