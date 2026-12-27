"""Light two-sided panniers. The fabric compresses over the pad, and the cross
ties pass over the exposed load, rather than through the flanks."""
def horse_load(parent):
 R.seed(72902)
 M=Mesh();pad=hp('布匹 · 11');waste=hp('布匹 · 06');wood=hp('雨痕老木')
 def skin(x,t,dist=0):
  zz=.927+.037*x+.056*(x/.31)**2
  return V((x,(.325+dist)*sin(t),zz+(.371+dist)*cos(t)))
 heading=np.linspace(-1.81,1.81,49)
 M.grid([[skin(x,a) for a in heading] for x in np.linspace(-.289,.26,17)],pad,True,False,True)
 for x in (-.282,-.259,.221,.242):
  M.tube([skin(x,a,.006) for a in heading],.0071,cord,6)
 for j in (-1,1):
  for a in (1.72,1.794):M.tube([skin(x,a*j) for x in np.linspace(-.286,.249,15)],.0081,waste,7)
  for x in (-.19,.196):
   M.beam((x,-.323*j,1.136),(x,.117*j,1.456),.064,.044,wood)
   M.rod((x,j*.216,1.223),(x,.414*j,1.188),.027,wood,9)
   M.tube([(x,j*.446,.923),(x,j*.318,.955),(x,.226*j,.689),(x,.176*j,.632),(x,.0,.56)],.021,harness,10)
   for k in range(5):
    rope_loop(M,(x,.081*j,1.425+.005*k),(0,-j*.713,.7),.043,.004,twist)
  M.box(0,.23*j,1.232,.539,.06,.073,wood)
  # Small conical willow hampers. Slender stakes woven through alternating bands.
  def weft(a,v,offset=0):
   return V((.026*cos(3*a)*v+(.207+.042*v+offset)*cos(a),j*(.428+.036*v)+(.105+.034*v+offset)*sin(a),.807+.346*v+.015*cos(a)*v+.005*sin(3*a+1.04)))
  M.grid([[weft(a,v,-.004) for a in arange(47)] for v in np.linspace(0,1,14)],twist,True,True)
  for k in range(24):
   a=tau*k/24
   M.tube([weft(a,t,.0025) for t in np.linspace(.006,1.,10)],.0065,rush if k%4==0 else straw,5)
  for k in range(23):
   M.tube([weft(a,(k+1)/24,.0042+.0047*cos(12*a+pi*k)) for a in arange(48)+[0]],.0059,straw if k%6 else twist,5,False)
  for v in (0,.041,.972,1):M.tube([weft(a,v,.008) for a in arange(47)+[0]],.0089,rush,7,False)
  # Folded canvas sheltering the cargo from rain.
  c=hp('布匹 · 04') if j<0 else hp('布匹 · 02')
  M.grid([[weft(a,1)+(V((.0,j*.467,1.298))-weft(a,1))*v+Zaxis*(.037*sin(v*pi)+.0091*cos(a*15+v)*v) for a in arange(47)] for v in np.linspace(-.013,1.,14)],c,True,True)
  for x in (-.137,.113):
   u=-.19 if x<0 else .196
   M.tube([(u,.116*j,1.439),(u,.095*j,1.472),(u,.05*j,1.401),(x,.397*j,1.281),(x,.499*j,1.266),(x,j*.579,1.169),(x,j*.571,1.096),(x,.537*j,.877),(x,.51*j,.787),(x,.353*j,.788),(x,.317*j,.92)],.0093,strap,7)
 M.finish('驮马 · 旧毡与编篓',parent=parent,uv=True)
