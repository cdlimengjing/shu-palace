"""Neutral head reshaping in millimetres. Keep all existing smile, eye and beard keys registered."""
def resculpt():
 def sculpt(v):
  x,y,z=(v.astype(float)*1000.).T;ax=np.abs(x);sg=np.tanh(x/12.)
  front=smooth(-y,13.,79.)
  def feature(a,b,c,d):
   return front*gauss((ax-a)/c)*gauss((z-b)/d)
  # Keep the wet margin and the globe coincident even during a blink.
  protected=smooth(np.hypot((ax-30.35)*.58,z),7.8,13.2)
  plane=smooth(-y,-5.,36.)*smooth(-z,2.,18.)*smooth(-z,123.,99.)
  dx=sg*plane*(2.81*gauss((z+73.)/23.)*smooth(ax,17.,45.)+1.9*gauss((z+94.)/16.)*smooth(ax,5.,24.)-.83*gauss((z+49.)/17.)*smooth(ax,37.,64.))
  dx+=sg*(.94*feature(50,-24,18,14)-.69*feature(17,-40,6,9)+.88*feature(23,-66,10,9))
  dx-=1.17*feature(5,-96,33,18)+.78*feature(2,-32,11,15)
  dy=-2.06*feature(45,-25,19,12)+1.79*feature(44,-50,13,16)-1.41*feature(53,-74,15,12)
  dy-=2.14*feature(7,-96,22,12)+1.4*feature(7,-26,8.5,23)
  dy+=.75*feature(11,-82,11,5)+.72*feature(18-.45*(z+42),-52,4.2,12)
  dy+=.86*feature(29,-14,13,3.2)-1.05*feature(35,-10.8,15,3.2)
  dy-=1.23*feature(26,16,19,6)+.82*feature(9,12,8,7)
  dy+=sg*(.65*feature(42,-51,20,19)-.46*feature(11,-44,9,10))
  dz=-1.65*feature(24,-66,12,11)-.27*feature(13,-67,11,9)
  dz+=.91*feature(0,-95,20,16)+sg*(.82*feature(40,-29,14,18)-.35*feature(20,-65,11,7))
  dz-=1.43*feature(31,16,17,9)+1.11*feature(1,-39,8,12)
  # Narrow the angle of the jaw without moving the chin whiskers off the lip.
  dx-=sg*(3.28*feature(55,-70,18,24)+1.23*feature(49,-51,12,16)+1.24*feature(14,-38,7,9))
  dy+=1.34*feature(35,-44,14,13)-1.53*feature(13,-22,11,26)-.92*feature(20,14,14,9)
  dz+=1.48*feature(26,-65,11,9)-1.56*feature(4,-98,21,12)+.88*sg*feature(36,15,16,10)
  ear=smooth(ax,63.,71.)*smooth(y,-50.,-7.)*smooth(z,22.,1.)*smooth(z,-67.,-47.)
  dx-=sg*ear*(2.37+3.16*gauss((z+46)/10))
  dz+=ear*(4.68*gauss((z+45)/12)+1.3*sg)
  dy-=ear*2.35*gauss((z+32)/11)
  # Fine folds from the cheek to the upper lip; relax pinched ear tips.
  dy+=.86*feature(19-.50*(z+44),-54,3.8,11)-1.04*feature(39.,-31.,14.,11.)
  dx+=sg*(.85*feature(55.,-49.,18,18)-1.52*feature(44.,-79.,17.,11.))
  dz+=.91*feature(19,-62,9,10)-.94*feature(35.,17.,16.,12.)
  dx+=sg*ear*(1.9*gauss((z+31)/12)-1.22*gauss((z+50)/6))
  return .001*protected[:,None]*np.column_stack([dx,dy,dz])
 for ob in live:
  if ob.type!='MESH' or not ob.name.startswith(('刘记','梨摊 · 睫眉','睫缘')):continue
  # The identical delta is applied to basis and each expression so their local offsets survive.
  ref=getpts(ob); d=sculpt(ref)
  if ob==face:
   a=ref.copy()+d
   et=np.array([e.vertices[:]for e in ob.data.edges]);src0,dst0=np.r_[et[:,0],et[:,1]],np.r_[et[:,1],et[:,0]]
   wt=smooth(abs(ref[:,0]),.063,.070)*smooth(ref[:,1],-.044,-.011)*smooth(-ref[:,2],-.015,.002)*smooth(-ref[:,2],.067,.048)
   for _ in range(4):
    avg=np.array([np.bincount(src0,w[dst0])/np.bincount(src0) for w in a.T]).T
    a+=.29*wt[:,None]*(avg-a)
   d=a-ref
  targets=[ob.data.vertices]+([q.data for q in ob.data.shape_keys.key_blocks] if ob.data.shape_keys else [])
  for k in targets:
   co=np.empty(ref.size,'f');k.foreach_get('co',co)
   k.foreach_set('co',np.ascontiguousarray(co.reshape(-1,3)+d,'f').ravel())
  ob.data.update()
  note("SCULPT",ob.name,len(ref),np.round(1000*np.max(abs(d),axis=0),3))
resculpt()
