"""Small changes visible from the cameras under two sets of eaves.
The dress never stretches vertically. The tea set is built on the carrier so that it
keeps the tray's movement, with spout clearance between the two cups."""
def under_eaves():
 R.seed(250174)
 group('19d｜东苑水榭')
 o=D.objects['63 · 榭下奉茶']
 for ch in o.children:
  if ch.name.startswith(('衣纹 · thigh','衣纹 · shin')):
   for v in ch.data.vertices:
    v.co.x*=.658;v.co.y*=.663
  if ch.name.startswith('衣裾'):
   for key in ch.data.shape_keys.key_blocks:
    q=np.empty(len(key.data)*3,dtype='f');key.data.foreach_get('co',q)
    p=q.reshape(-1,3);w=np.clip((.061-p[:,2])/.192,0,1)
    p[:,1]*=1+.226*w;p[:,0]*=1+.088*w;p[:,1]-=w*.044
    key.data.foreach_set('co',q)
 # Keep central circulation clear and replace only the tea set on this tray.
 tray=next(it for it in o.children if it.name.startswith('茶盘'))
 bm=bmesh.new();bm.from_mesh(tray.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.0326 or (v.co.z>.0101 and abs(v.co.x)<.192 and abs(v.co.y)<.104)],context='VERTS')
 bm.to_mesh(tray.data);bm.free()
 M=Mesh();tea=mat('黄褐 · 窑变');blue=mat('青花 · 落笔');pot=mat('青白 · 流釉');clay=mat('乌褐 · 罐')
 M.lathe((0,.022,.0095),[(.033,.0),(.045,.002),(.047,.006),(.046,.012),(.057,.019),(.066,.032),(.076,.053),(.078,.072),(.075,.084),(.069,.096),(.061,.105),(.048,.11),(.046,.119),(.05,.123),(.046,.125),(.041,.126)],tea,46)
 M.lathe((0,.022,.0095),[(.047,.125),(.05,.128),(.048,.131),(.038,.137),(.022,.141),(.009,.142),(.009,.148),(.013,.155),(.012,.159),(.006,.162)],tea,39)
 for h,r in [(.009,.0466),(.099,.067),(.105,.061),(.128,.0495)]:
  M.tube([(r*cos(a),.022+r*sin(a),h+.0095) for a in np.linspace(0,tau,80)],.00122,clay,5)
 # Side-handle and spout are rotated away from the guest's cup.
 M.tube([(.023,.061,.106),(.06,.098,.127),(.08,.108,.116),(.096,.102,.091),(.092,.096,.068),(.071,.079,.048),(.041,.053,.043)],[.013,.009,.0084,.008,.0083,.0093,.011],tea,10)
 sp=[(-.041,-.014,.062),(-.066,-.033,.071),(-.079,-.046,.086),(-.094,-.057,.117),(-.112,-.067,.133),(-.119,-.071,.138)]
 M.tube(sp,[.023,.021,.017,.0128,.012,.0123],tea,15)
 M.rod(sp[-1],V(sp[-1])+V((-.0004,-.0003,.0003)),.0097,clay,15)
 for x in [-.141,.14]:
  p=V((x,-.008,.0095))
  M.lathe(p,[(.022,.0),(.024,.004),(.022,.012),(.023,.016),(.034,.021),(.046,.036),(.051,.052),(.053,.068),(.051,.071),(.048,.07),(.046,.054),(.042,.039),(.032,.026),(.019,.023)],pot,42)
  for r,h in [(.052,.061),(.0525,.066),(.024,.005),(.048,.042)]:
   M.tube([p+V((r*cos(a),r*sin(a),h)) for a in np.linspace(0,tau,61)],.00095,blue,5)
  for i in range(14):
   a=tau*i/14
   M.tube([p+V(((.048+.0039*sin(t))*cos(a+t*.13),(.048+.0039*sin(t))*sin(a+t*.13),.042+.016*sin(t))) for t in np.linspace(0,pi,14)],.00093,blue,5)
 ware=M.finish('榭下 · 沏茶一壶双盏',uv=True);ware.parent=tray
 run('deck')
 # Soft side-light under the eaves.
 light('榭下 · 荷塘返光',(150.37,269.25,2.38),(152.764,272.02,1.37),32,1.556,(.85,.91,.96))
under_eaves()

def breakfast():
 group('34｜百货与市棚')
 R.seed(543211)
 ob=D.objects['摊头 · 早食']
 bm=bmesh.new();bm.from_mesh(ob.data)
 fs=[f for f in bm.faces if ob.data.materials[f.material_index].name=='蒸饼']
 note('Replace dough',len(fs))
 bmesh.ops.delete(bm,geom=fs,context='FACES');bm.to_mesh(ob.data);bm.free()
 flour=[]
 for shade,base in enumerate(['c7ad88','d7c19e','ccb692','d1bd9b','ccb18b']):
  t=Shader('麦面 · '+str(shade),base,.724)
  p=t.tex();q=t.noise(p,273.11,4,.661,.248);w=t.noise(p,966,2,.641)
  t.set('Subsurface Weight',.21);t.set('Subsurface Scale',.00356)
  t.set('Base Color',t.mix(1,base,t.remap(q,.26,.742,.74,1.191),'MULTIPLY'))
  t.bump(t.op('ADD',w,q),.274,.000641)
  flour.append(t.m)
 M=Mesh();bamboo=mat('篾条')
 def pleat(x,y,z,r):
  n=R.choice([6,7,8,9,10,11]);a0=U(0,tau)
  cx=U(-.14,.26);cy=U(-.21,.21);h=U(1.229,1.411);roundness=U(.911,1.071)
  top=U(.041,.191);tilt=U(-.127,.124)
  # A pinched spiral and a rolled skin, not separate triangular tabs.
  def pt(a,v,r0):
   a+=a0+.477*v**2
   turn=n*a+1.19*sin(a*3.0)+.35*sin(6*a+v)+5.28*v
   wrinkle=(.5+.5*cos(turn))**3
   w=v**2.86
   u=r0*(1-.278*wrinkle*w+.04*cos(a*3+v*5.11)+.026*sin(5*a-v*2.133))+.012*sin(a*5+w)
   return (x+r*(u*cos(a)*roundness+cx*w),y+r*(u*sin(a)+cy*w),z+r*(h*v+w*(.091*sin(3*a)+.062*cos(turn)-.043*wrinkle)+tilt*r0*cos(a)+.019*sin(3*a+v*4)))
  rings=[(.004,.685),(.023,.832),(.081,.901),(.242,.955),(.409,1),(.532,.976),(.67,.918),(.728,.856),(.811,.726),(.864,.619),(.913,.481),(.955,.378),(.991,.278),(1.,.182),(.941,top),(.88,.029)]
  c=pick(flour);M.grid([[pt(a,v,u) for a in arange(69)] for v,u in rings],c,True,True)
  M.ball((x+r*cx*.688,y+r*cy*.688,z+r*.887*h),r*.163,c,11)
 for x,k in [(45.854,1),(46.514,0)]:
  y=-248.17;z=1.068+.119*k+.079
  M.lathe((x,y,z-.015),[(.218,0),(.228,.006),(.228,.016)],bamboo,32)
  for j in range(3):
   n=[1,6,12][j];a0=U(0,tau)
   for i in range(n):
    a=a0+i*tau/n+U(-.033,.031)
    d=(.0939*j+U(-.006,.004))
    pleat(x+cos(a)*d,y+sin(a)*d,z-.0025,U(.0397,.0463) if j else .047)
 M.finish('市肆 · 笼中蒸饼',uv=True)
breakfast()
