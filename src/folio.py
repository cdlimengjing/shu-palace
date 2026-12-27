"""A folded stack of thread-bound books and two small manuscript rolls.
One wrist frame carries both the full 3D palms and the tied cargo, across the
walking motion. Anatomical mesh is the same CC0 base as the two stall hands.
"""
import ast,collections
from mathutils.bvhtree import BVHTree
def archive_bearer():
 R.seed(163846)
 actor=D.objects['58 · 捧卷过廊']
 def one(pre):return next(o for o in actor.children if o.name.startswith(pre))
 carrier=one('布包')
 arm_parent=actor.users_collection[0]
 group(arm_parent.name)
 mt=D.materials
 # Re-use the geometry of an existing hair and garment detail pass on its own clock.
 raw=(root/'src/closework.py').read_text(encoding='utf8')
 raw=raw[:raw.index('def better_pot():')].replace('range(611,765)','range(758,871)')
 exec(compile(raw,'finishing_the_bearer','exec'),globals())
 for ob in actor.children:
  if ob.type=='MESH' and ob.data.users>1 and ob.name.startswith(('通袖','衣裾','面 ·','交领','掌')):
   ob.data=ob.data.copy()
 torso=one('交领');head=one('面 ·')
 skin=next(m for m in torso.data.materials if m.name.startswith('面色'))
 lapels(actor);complexion(head)
 cloth_lift(actor,False);hairline(actor)
 for o in actor.children:
  if o.modifiers.get('软折') and o.modifiers.get('廊下衣褶'):o.modifiers.remove(o.modifiers['软折'])
 note('BIND',actor.name,head.name)
 # Pared wooden roller knobs with a thin worn metal ring.
 honey=mt['题额 · 留金线'];rose=mt['漆木 · 烟褐'];edge=mt['棕绳']
 # Marks on dry linen. There is no pseudo-text or Latin on the exposed volume.
 def leaf(nm,a0,a1):
  s=Shader(nm,a0,.782)
  q=s.tex();k=s.noise(s.vec('MULTIPLY',q,(1.41,1.052,11.57)),113,3.01,.693,.284)
  w=s.noise(q,2174.,3.1,.62,.518)
  s.set('Base Color',s.mix(s.remap(k,.21,.679,.111,.94),a0,a1));s.set('Specular IOR Level',.158)
  s.bump(w,.37,.000317)
  return s.m
 cream=leaf('册页 · 黄竹','af8d58','e5d5a3');light=leaf('册页 · 粉笺','bbab83','eee1c1')
 navy=leaf('册页 · 靛蓝','253136','516269');cord=leaf('册页 · 棉线','71513a','bc9967')
 ribbon=leaf('册页 · 绦带','6c2a1d','ad422a');teal=leaf('册页 · 青绢','26443d','6a7962')
 # Transform only the item inside the animated local package frame.
 carrier.data=carrier.data.copy();carrier.name='所捧 · 书函与手卷'
 off=-.063
 w=.282;dp=.206
 book=Mesh()
 for j,(bh,cov,col,rc) in enumerate([(.0215,navy,light,.0),(.0196,teal,cream,.0039),(.021,navy,light,-.0061)]):
  z=off;w0=w-j*.0034
  width=dp-.004*j;cx=(j%2)*.0016;cy=-.0021*j
  def pos(a,v,height):return (cx+a*cos(rc)-v*sin(rc),cy+a*sin(rc)+v*cos(rc),z+height)
  for k in range(13):
   sl=bh-.004
   book.box(*pos(0.,0.,.002+(k+.5)*sl/13),w0-.0031+U(-.0008,.0011),width-.0024+U(-.00043,.00057),sl/13+.00008,cream if k%4==2 else col,rc)
  for level in [.00089,bh-.00089]:
   book.box(*pos(.0,0.,level),w0,width,.00188,cov,rc)
  line=-width*.5+.002
  book.box(*pos(0.,line,bh*.5),w0-.001,.0036,bh-.001,cov,rc)
  for u in [-.431,-.157,.152,.432]:
   x=w0*u
   # Four paired holes and an edge binding on the long side of each volume.
   book.tube([pos(x,line+a,v) for a,v in [(.011,bh-.005),(.011,bh+.0003),(.002,bh+.00079),(-.0031,bh),(-.0031,.001),(.0,-.0001),(.011,.0001),(.011,.006)]],.00087,cord,6)
   book.ball(pos(x,line+.011,bh),(.00137,.00163,.0016),cord,7)
  for h in [.001,bh-.00052]:
   book.tube([pos(u*w0,line+.011,h) for u in [-.50,-.431,-.157,.152,.432,.5]],.00074,cord,6)
  for s in [-1,1]:
   for q in [.071,.086]:
    book.box(*pos(.105*s,q,.001),.051,.008,.00237,cov,rc)
  off+=bh+.00048
 lib=book.finish('书函 · 三册针脚',parent=carrier,uv=True,bev=.00019)
 # Ivory-coloured rolled faces are close spirals, not circular planes painted on.
 for j,(cy,rad,span,cloth) in enumerate([(-.045,.0383,.292,teal),(.0345,.03374,.307,cream)]):
  cx=.005 if j==0 else -.013
  z=off+rad;M=Mesh();turn=Matrix.Rotation(pi*.5,3,'Y')
  layers=[(rad*.989,-span/2),(rad,-span/2+.0031),(rad,span*.5-.0031),(rad*.989,span*.5)]
  M.lathe((cx,cy,z),layers,cloth,46,turn,False)
  for side in [-1,1]:
   end=cx+span*.5*side
   M.rod((end-side*.003,cy,z),(end+side*.0003,cy,z),rad*.983,cream if j else light,36)
   for i in range(3,18):
    r0=rad*(.18+i*.0443)
    M.tube([(end+side*.00049,cy+r0*cos(t),z+r0*sin(t)) for t in np.linspace(0,tau,39)],.000279,cord if i%4==0 else cream,4,False)
   M.rod((end-.00022*side,cy,z),(end+side*.019,cy,z),.0094,rose,22)
   M.rod((end+side*.012,cy,z),(end+side*.018,cy,z),.0107,honey,19)
   M.rod((end+side*.018,cy,z),(end+side*.0201,cy,z),.0081,rose,16)
   M.lathe((cx+side*(span*.5-.016),cy,z),[(rad+.00074,-.003),(rad+.00074,.003)],edge,48,turn,False)
  for x,bandwidth,mm in [(.001,.0191,ribbon),(.001-.0091,.00113,cord),(.001+.0091,.0011,cord)]:
   M.lathe((cx+x,cy,z),[(rad+.0012+.00032*(mm==cord),-bandwidth*.5),(rad+.00121+.00032*(mm==cord),bandwidth*.5)],mm,46,turn,False)
  for k in [-1,1]:
   M.tube([(cx+.001,cy,z+rad),(cx+.019*k,cy-.003,z+rad+.013),(cx+.043*k,cy+.002,z+rad+.017),(cx+.033*k,cy+.009,z+rad+.006),(cx+.013*k,cy+.011,z+rad+.003)],.0028,ribbon,6)
  M.ball((cx,cy,z+rad+.005),(.012,.009,.0064),ribbon,11,5)
  M.finish('小卷 · 束带',parent=carrier,uv=True)
 # The old clay-shaped bundle served as a transform handle only. Replace that mesh
 # with a protective board, which supports both the books and the thumbs at the sides.
 B=Mesh();B.box(0.,0.,-.064,.281,.204,.003,navy)
 shell=B.finish('卷底 · 素衬',uv=True)
 carrier.data=shell.data;kill(shell)

 # Lower four fingers under the stiff slipcase. A smooth exclusion surface
 # around its basal corner avoids denting the joints along a flat wall.
 text=(root/'src/ceramics.py').read_text(encoding='utf8')
 exec(compile(text[text.index('def potter_hand()'):text.index('def potter():')],'grip','exec'),globals())
 pts,faces=potter_hand()
 old=[ob for ob in actor.children if ob.name.startswith('掌')];assert len(old)==2
 for ob in old:kill(ob)
 base=.141;floor=-.0655
 hands=[]
 for sign in (-1,1):
  x,y,z=pts.T.copy()
  def ease(u):
   u=np.clip(u,0.,1.)
   return u*u*(3.-2.*u)
  # Thenar mass opposes the folded fingertips. The distal thumb lies beside
  # the upper binding, clear of both projecting roller knobs.
  thumb=ease((z-.026)/.024)*ease((y+.112)/.022)*ease((.002-x)/.018)
  far=ease((-y-.046)/.108);tip=ease((-y-.093)/.074)
  reach=(.62+.045*sign)
  tilt=(.826+.362*far)-.43*thumb
  u=x*np.cos(tilt)+z*np.sin(tilt)
  h=z*np.cos(tilt)-x*np.sin(tilt)
  X=.172+u*cos(reach)+y*sin(reach)+.004*far
  Y=.063-u*sin(reach)+y*cos(reach)+.0037*sign*tip
  Z=-.056+h-.037*ease((-y+.009)/.091)-.011*tip+.012*ease((z-.013)/.021)*far
  X+=thumb*(.025-.001*sign);Y-=.015*thumb
  Z+=thumb*(.0019+.001*sign)
  Z+=ease((.143-X)/.039)*ease((-.068-y)/.061)*.0176
  # Contact with wood, tangent to the real sloping corner. Blend relief rather
  # than pinching an entire knuckle to a single point.
  bottom=floor-.00028
  c=.5+.5*np.tanh(((X-base)+(Z-floor)+.010*thumb)/.013)
  shift=np.maximum(0,.00123-np.maximum(X-base,bottom-Z))
  a=shift+.00117
  X+=a*c;Z-=a*(1-c)
  below=X<base+.00067
  Z[below]=bottom-np.logaddexp(0.,(bottom-Z[below])*670.)/670.-.00013
  medial=(Z>floor-.00093)&(~below)
  X[medial]=base+.00065+np.logaddexp(0.,(X[medial]-base-.00065)*565.)/565.
  # Subdivision rounds a folded polygon inward around the rigid 90 degree
  # corner. Reserve room for the interpolated surface on adjacent phalanges.
  def tangency():
   nonlocal X,Z
   a=X-base;d=floor-Z
   # The non-supporting pad leaves room for two folded sheets and button thread.
   X+=np.maximum(0,.0033-a)*ease((Z-floor+.006)/.011)*ease((X-.111)/.018)
   chamfer=np.exp(-((X-base)/.016)**2-((floor-Z)/.016)**2)
   X+=chamfer*.0072;Z-=chamfer*.0085
  tangency()
  Z=np.minimum(floor-.00018,Z+.00304*ease((.126-X)/.024))*(X<.126)+Z*(X>=.126)
  # A real thumb can wrap the board but cannot pass through the end disk.
  for yc,rr,end in [(-.045,.0383,.146+.005*sign),(.0345,.03374,.1535-.013*sign)]:
   r=np.hypot(Z-(rr+off),Y-yc)
   dx=np.maximum(0,end+.0029-X)*ease((rr+.0081-r)/.0079)
   X+=dx
   X+=np.maximum(0,end+.0218-X)*ease((.019-r)/.008)
  co=np.c_[X*sign,Y,Z]
  objh=meshobj('卷底 · 承托 '+('左' if sign>0 else '右'),co.tolist(),faces if sign>0 else [q[::-1] for q in faces],[skin],parent=carrier,uv=True,smooth=True)
  m=objh.modifiers.new('指节','SUBSURF');m.render_levels=2;m.levels=2
  hands.append(objh)
  note('HAND FIT',sign,'fingertips',np.round(co[y<-.156].mean(axis=0),4).tolist(),'thumb',np.round(co[thumb>.97].mean(axis=0),4).tolist())
 S.frame_set(814);graph=C.evaluated_depsgraph_get()
 def shape(ob):
  q=ob.evaluated_get(graph);me=q.to_mesh()
  pts=[p.co[:] for p in me.vertices];polys=[p.vertices[:] for p in me.polygons]
  tree=BVHTree.FromPolygons(pts,polys)
  q.to_mesh_clear()
  return tree,pts
 box=[carrier]+[o for o in carrier.children if o not in hands]
 bounds=[shape(o)[0] for o in box]
 stats=[]
 for palm in hands:
  tree,verts=shape(palm)
  touching=[len(k.overlap(tree)) for k in bounds]
  supported=[(abs(z-floor),x,y) for x,y,z in verts if abs(x)<.132 and abs(y)<.095]
  row=dict(side=palm.name,overlap=touching,gap=min(supported)[0],support=sum(d<.0012 for d,x,y in supported))
  note('GRIP',row)
  stats.append(row)
  if any(touching):
   bad=np.array([p for p in verts if abs(p[0])<.1411 and p[2]>floor and abs(p[1])<.103])
   if len(bad):note('penetration',len(bad),bad.min(0),bad.max(0))
 assert all(not any(r['overlap']) and r['gap']<.0014 and r['support']>=6 for r in stats),stats
 if 'edition' in args and 'skip' not in args:(root/'records/bearer.json').write_text(json.dumps(stats,ensure_ascii=False,indent=1),encoding='utf8')
archive_bearer()
