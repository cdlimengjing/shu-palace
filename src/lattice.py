"""South face of Chengyun Hall. Five horizontal rails, three-way muntins
and six-leaved blossoms. Pattern and proportions are an interpretation."""
def flower_windows():
 R.seed(563014)
 group('49｜承运殿 · 髹金额与格心')
 mat=D.materials
 panel=mat['褪赭 · 格扇'];c2=mat['题额 · 剔红角牙'];c3=mat['题额 · 土朱浅刻'];light=mat['题额 · 留金线']
 gold=mat['铜包件 · 陈'];c4=mat['望板 · 赭'];old=mat['雨痕老木']
 oldbox=[o for o in D.objects if o.name.startswith('五抹格扇 · 透光棂心')]
 assert len(oldbox)==8
 removed=0;installed=[]
 for o in oldbox:
  coords=[];ob=o.data
  bm=bmesh.new();bm.from_mesh(ob)
  for v in bm.verts:v.tag=False
  cut=[]
  for u in bm.verts:
   if u.tag:continue
   stack=[u];u.tag=True
   for v in stack:
    for e in v.link_edges:
     q=e.other_vert(v)
     if not q.tag:q.tag=True;stack.append(q)
   if len(stack)!=8:continue
   p=np.array([v.co[:] for v in stack]);cen=p.mean(axis=0);w,d,h=np.ptp(p,axis=0);x,y,z=cen
   nm=ob.materials[u.link_faces[0].material_index].name
   if nm.startswith('隔纸'):coords.append((float(x),float(y),float(z)))
   if (6.39<z<11.661 and -10.316<y<-10.245 and
        (h<.546 and w<1.176 or 5.143<h<5.284 and w<.056 and abs(y+10.286)<.021)):
    cut.extend(stack)
  assert len(coords)==4 and len(cut)==4*(13*7+2)*8,(o.name,len(coords),len(cut))
  bmesh.ops.delete(bm,geom=cut,context='VERTS');bm.to_mesh(ob);bm.free();ob.update()
  removed+=len(cut)//8
  installed.append(sorted(coords))
 # Each panel is made from one of four patterns. Light catches the half-laps
 # on the face, with the individual six-lobed rosettes projecting another 18 mm.
 def proto(j):
  m=Mesh();b0=Mesh()
  cl=panel if j!=2 else c2
  cl2=c2 if j!=1 else c3
  span=1.17;pitch=span/3
  h=5.204/16
  for i in range(17):
   z=(i-8)*h
   if i>0 and i<16:m.box(0,-.087,z,span+.017,.054,.0294,cl)
   if i==16:continue
   for k in range(3):
    x=pitch*(k-1)
    for s in [-1,1]:
     a=x+s*pitch*.5;z0=z if i%2==0 else z+h
     z1=z+h if i%2==0 else z
     m.beam((a,-.083,z0),(x,-.083,z1),.032,.048,cl2 if s==1 else cl)
  n=0
  for i in range(1,16):
   z=(i-8)*h
   for x in ([-.39,.0,.39] if i%2 else [-.195,.195]):
    n+=1
    # Six open lobes face the gaps between the slats. Two opposing beads retain traces of leaf.
    delta=U(-.006,.006)
    for k in range(6):
     a=(k+.5)*tau/6+delta
     d=V((cos(a),0.,sin(a)));e=V((-sin(a),0,cos(a)))
     t=V((x,-.125,z))
     row=[t+d*v+e*u+V((0.,-b1,0.)) for v,u,b1 in [
       (.012,.009,.002),(.031,.017,.012),(.061,.023,.013),(.073,.012,.009),(.077,0.,.006),
       (.073,-.012,.009),(.061,-.023,.013),(.031,-.017,.012),(.012,-.009,.002)]]
     b0.tube(row,[.009,.0094,.0088,.0081,.0085,.0081,.0089,.0094,.009],cl2,4,False)
     if k%3==0 and j in (0,3):
      b0.tube([row[2]-V((0.,.007,0)),row[3]-V((0.,.007,0)),row[4]-V((0.,.007,0))],.00344,light,4,False)
    b0.ball((x,-.126,z),(.023,.019,.023),gold if j!=2 else c3,8,4)
  for s in [-1,1]:
   m.box(s*.574,-.119,0,.027,.04,5.262,cl)
   m.box(s*.563,-.143,0,.0092,.014,5.228,c3)
   for u in [-1,1]:
    for z0 in (-3.329,-4.636):
     m.box(s*.477,-.178,z0+.391*u,.115,.021,.032,c2)
     m.box(s*.52,-.177,z0+.345*u,.027,.021,.117,c2)
     m.box(s*.492,-.192,z0+.365*u,.033,.029,.035,gold,(0,.783,0))
  for z0 in [-3.315,-4.623]:
   for k in range(6):
    q=k*tau/6;a=V((sin(q),0,cos(q)));e=V((cos(q),0,-sin(q)))
    t=V((0,-.168,z0))
    b0.tube([t+a*v+e*u for v,u in [(.041,.016),(.109,.041),(.135,.036),(.174,0),(.135,-.036),(.109,-.041),(.041,-.016)]],.0123,c2,5)
   b0.ball((0,-.187,z0),(.046,.024,.046),gold,8,4)
  # A projecting lip below the paper throws a fine shadow on the horizontal rail.
  m.box(0.,-.148,-2.638,1.269,.076,.033,c2)
  m.box(0.,-.143,2.599,1.239,.047,.029,c2)
  body=m.finish('槅心 · 三交')
  rosette=b0.finish('棂心 · 六椀')
  for ob in [body,rosette]:
   ar=np.empty((len(ob.data.vertices),3),'f');ob.data.vertices.foreach_get('co',ar.ravel());x,y,z=ar.T.copy()
   ar[:,0]+=.0018*np.sin(z*8.134+x*2.763+j*.973)
   ar[:,1]+=.0016*np.cos(z*3.69+j+.532*x)
   ar[:,2]+=.0024*np.sin(x*5.114+j*.63+z*.747)
   ob.data.vertices.foreach_set('co',ar.ravel());ob.data.update()
  return body,rosette,n
 pats=[proto(j) for j in range(4)]
 for p in installed:
  for j,cen in enumerate(p):
   k=(j+round(sum(q[0] for q in p)/6.6)+int(p[1][0]<0))%4
   for t in pats[k][:2]:instance(t,cen,name=t.name.split('.')[0])
 for a,b1,n in pats:kill(a);kill(b1)
 note('JOINERY · THREE DIRECTIONS',removed,len(installed)*4,n)
 (root/'records/leafwork.json').write_text(json.dumps(dict(bays=len(installed),leaves=4*len(installed),rails=5,rosettes=n*4*len(installed),threeWay=True,centres=installed),ensure_ascii=False,indent=1),encoding='utf8')
flower_windows()
