"""Faces built along the muzzle, independent ear roots and movable mandibles.
The pivot for nods is the poll. The halter follows the whole skull."""
def animal_head(o,ox,frames):
 M=Mesh();tone=hide2 if ox else sorrel;other=hide if ox else darkbay
 nm='牛 · ' if ox else '马 · '
 # Station, mid depth, facial width, dorsal and ventral heights.
 if ox:
  profiles=[(-.157,.0,.041,.052),(-.129,-.016,.118,.109),(-.063,-.01,.151,.145),(.014,-.009,.154,.147),(.088,-.023,.131,.138),(.154,-.033,.104,.124),(.188,-.042,.089,.108),(.266,-.035,.077,.096),(.322,-.038,.087,.088),(.363,-.045,.094,.082),(.398,-.056,.088,.064),(.419,-.049,.052,.039),(.423,-.049,.009,.013)]
 else:
  profiles=[(-.153,-.014,.038,.043),(-.124,-.031,.082,.095),(-.068,-.036,.113,.144),(-.014,-.034,.119,.163),(.039,-.042,.107,.16),(.087,-.043,.101,.144),(.146,-.043,.088,.128),(.201,-.043,.078,.115),(.276,-.041,.069,.098),(.321,-.038,.078,.092),(.365,-.035,.084,.093),(.401,-.039,.082,.081),(.438,-.049,.068,.064),(.459,-.053,.049,.043),(.469,-.051,.004,.007)]
 def ridge(q,p,a):
  q.y*=1-.089*swell(p.x,.172,.071)*cos(a*2.33)**2+.086*swell(p.x,.382,.048)
  q.z+=.021*swell(p.x,.328,.11)*sin(a)**2-.006*cos(3*a)*swell(p.x,.131,.21)
  return q
 ellipse(M,[(x,0,z,w,d,0) for x,z,w,d in profiles],lambda p:muzzle if p.x>(.337 if ox else .351) else tone,42,4,ridge)
 # A curved blaze terminates before the nostrils and continues between the eyes.
 if not ox:
  def facelimit(x):
   p=np.array(list(catmull(profiles,6)));return [np.interp(x,p[:,0],p[:,i]) for i in (1,2,3)]
  rows=[]
  for j in range(41):
   u=j/40;x=-.079+.379*u;z,w,d=facelimit(x)
   width=(.003+.013*(1-u)**2+.018*swell(u,.27,.112)+.003*sin(pi*u*5)**2)*(.05+sin(pi*u)**.31)
   rr=[]
   for k in range(7):
    y=(k/3-1)*width+.006*sin(6.4*u)+.0028*cos(17*u)+.0017*cos(j*4.7+k*.63)
    a=acos(y/w)
    p=V((x,0,z));q=ridge(V((x,y,z+d*sin(a))),p,a);q.z+=.0008;rr.append(tuple(q))
   rows.append(rr)
  M.grid(rows,cream,True,False,True)
 # Lips, chin and the soft cheek. Jaw pivot is just below the auditory meatus.
 jaw=Mesh()
 ellipse(jaw,[(-.079,0,-.101,.077,.054,0),(-.031,0,-.12,.123 if ox else .11,.088,0),(.04,0,-.133,.11 if ox else .096,.082,0),(.096,0,-.136,.093,.059,0),(.173,0,-.136,.07,.038,0),(.296,0,-.122,.057,.031,0),(.359,0,-.113,.061,.034,0),(.403 if ox else .433,0,-.1,.062,.033,0),(.411 if ox else .445,0,-.095,.024,.02,0)],lambda p:other if p.x<.301 else muzzle,28)
 # Looped rope halter, not a shiny metal bit.
 noseX=.278 if ox else .26
 rope_loop(M,(noseX,0,-.032),(1,0,0),.091,.01,harness)
 M.tube([(noseX+.006*cos(2*a),.087*cos(a),-.037+.126*sin(a)) for a in arange(51)+[0]],.0078,strap,7,False)
 for s in (-1,1):
  p=V((.052 if ox else .042,s*(.119 if ox else .092),.044 if ox else .047))
  # eyelids and corneal dome project laterally
  lens0=RY(.217)
  M.ball(p+V((-.001,-s*.003,-.005)),(.051,.017,.036),other,24,12,lens0)
  M.ball(p+V((.0,s*.009,.0)),(.032,.017,.023),lash,22,12,lens0)
  M.ball(p+V((.003,s*.015,.0002)),(.026,.017,.019),iris,24,14,lens0)
  M.ball(p+V((.004,s*.026,-.0001)),(.019,.006,.0095),pupil,23,12,lens0)
  for g in (-1,1):
   pts=[p+lens0@V((.031*cos(a),s*(.011+.011*sin(a)),g*(.019 if g>0 else .016)*sin(a))) for a in np.linspace(0,pi,18)]
   M.tube(pts,.00392,lash if g>0 else tone,8)
  for a in np.linspace(.31,2.78,11):
   start=p+lens0@V((.031*cos(a),s*(.011+.011*sin(a)),.018*sin(a)))
   M.rod(start,start+V((.006*cos(a),s*.015,.006*sin(a))),.0012,lash,4,.00021)
  M.tube([(x,s*w,z) for x,w,z in [(-.119,.113 if not ox else .155,.066),(-.013,.126 if not ox else .159,-.011),(.091,.119 if not ox else .138,-.028),(.177,.091 if not ox else .113,-.04),(noseX,.092,-.059)]],.009,harness,8)
  rope_loop(M,(noseX,s*.091,-.058),(0,1,0),.019,.0047,bronze_herd)
  # Nostrils are oval slits surrounded by a raised, reflected wing.
  np0=V((.378 if ox else .392,s*(.077 if ox else .071),-.004))
  turn=RZ(-s*.276)@RY(.348)
  M.ball(np0,(.042,.017,.026),muzzle,23,12,turn)
  M.ball(np0+turn@V((0,s*.015,.0)),(.027,.0037,.0142),shadow,19,10,turn)
  M.tube([np0+turn@V((.029*cos(a),s*.014,.015*sin(a))) for a in arange(23)+[0]],.0043,muzzle,7,False)
  mouth=[(.337,.069,-.099),(.371,.073,-.089),(.39,.067,-.091),(.417,.061,-.09),(.44,.039,-.085),(.452,.0,-.083)]
  M.tube([(x*(.914 if ox else 1),s*y,z) for x,y,z in mouth],.00295,shadow,7)
  for j in range(18):
   a=U(.352,.441)*(.917 if ox else 1)
   zz=U(-.084,-.041);yy=s*(.072 if a<.421 else .047)
   M.rod((a,yy,zz),(a+.016,yy+s*U(.014,.04),zz-U(.007,.024)),.00061,cream,4,.00012)
  if ox:
   # Short horns curve sideways first and then backwards, with dark distal keratin.
   path=[(-.041,s*.083,.066,.049),(-.061,s*.138,.097,.047),(-.079,s*.196,.109,.042),(-.11,s*.237,.124,.032),(-.149,s*.277,.141,.023),(-.191,s*.295,.165,.013),(-.239,s*.297,.185,.00087)]
   p1=list(catmull(path,5))
   M.tube([p[:3] for p in p1],[p[3] for p in p1],horn,15)
   M.tube([p[:3] for p in p1[-9:]],[p[3]*1.037 for p in p1[-9:]],hoof,15)
   for k in range(2,11,2):
    ori=V(p1[k+1][:3])-V(p1[k-1][:3])
    rope_loop(M,p1[k][:3],ori,p1[k][3]+.0001,.00094,horn)
  ear=Mesh()
  if ox:
   rows=[(0,0,0,.026,.023),(.018,.051,.007,.051,.023),(.047,.118,-.002,.061,.019),(.067,.183,-.038,.04,.014),(.069,.209,-.064,.006,.004)]
  else:
   rows=[(0,0,0,.025,.024),(-.029,.009,.036,.037,.023),(-.063,.019,.078,.041,.022),(-.077,.033,.096,.029,.013),(-.101,.039,.138,.009,.004),(-.107,.039,.143,.002,.001)]
  outer=[];inner=[]
  for x,y,z,r,r2 in catmull(rows,3):
   pt=V((x,s*y,z))
   l=V((.93,0,.368)) if ox else V((0,s,0));k=V((.363,.0,-.931)) if ox else V((.798,0,.605))
   outer.append([pt+l*r*cos(a)+k*r2*sin(a) for a in arange(18)])
   inner.append([pt+l*r*.844*u+k*(r2*sqrt(1-(u*.844)**2)+.00061) for u in np.linspace(-1,1,9)])
  ear.grid(outer,other,True,True,flip=s<0 if ox else s>0)
  ear.grid(inner[2:-2],inside,True)
  ext=ear.finish(nm+'听风',parent=o)
  pos=V((-.042,s*.133,.019)) if ox else V((-.098,s*.063,.052))
  def gesture(f):
   t=f/24;flick=swell(t,1.11+.48*s,.148)+swell(t,3.47-.691*s,.144)
   return pos,(s*(.111+.581*flick+.08*sin(t*2+s)),.096*cos(t*2.3+s),s*(.22*sin(1.76*t)+.532*flick))
  hkeys(ext,frames,gesture)
 # Ears and jaw are driven relative to the poll. Lip curls stay under the noseband.
 skull=M.finish(nm+'眼睫与鼻镜',parent=o)
 jawob=jaw.finish(nm+'下颌',parent=o)
 hkeys(jawob,frames,lambda f:((.0031*sin(f*.217) if ox else 0,0,0),(0,(.029 if ox else .006)*(.5+.5*cos(f*.231)),0)))
 return V((noseX,.091,-.058))
