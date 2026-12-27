"""Wood-turning, chasework and fresh branches on the two side tables."""
def dais_final():
 group('56｜承运殿内陈设推演');R.seed(712835)
 old=D.objects['前殿 · 屏座书案'];mt=D.materials
 bm=bmesh.new();bm.from_mesh(old.data)
 remove=[];posts=[2.43,3.84,5.21,6.60]
 for f in bm.faces:
  p=old.matrix_world@f.calc_center_median();x,y,z=abs(p.x),p.y,p.z
  m=old.data.materials[f.material_index].name
  if (m in ('CY | Patinated bronze','鎏金','CY | Dark hardwood') and 2.693<x<3.97 and 3.204<y<4.157 and 4.104<z<5.689) or (m in ('CY | Glazed porcelain','CY | Underglaze') and 6.806<x<7.414 and 6.342<y<6.889 and 4.426<z<5.251) or (m in ('鎏金','CY | Dark hardwood') and z>5.034 and z<5.287 and abs(y-2.39)<.147 and min(abs(x-k)for k in posts)<.162):
   remove.append(f)
 bmesh.ops.delete(bm,geom=remove,context='FACES')
 bm.to_mesh(old.data);bm.free();old.data.update()
 gold=mt['暗金 · 销金'];burn=mt['雕屏 · 旧金箔'];shade=mt['镂铜 · 氧化'];w=mt['暖阁 · 宝座 · 牙板']
 iron=mt['炉 · 雨洗铜绿 -1'];blue=mt['青花 · 落笔'];jade=mt['青白 · 窑火'];paste=mt['卵白釉']
 M=Mesh()
 # Double lotus bud on the handrail. The chased bands are set into the finial.
 def bud(x,y,z,s=1.):
  def turn(profile,mat):M.lathe((x,y,z),[(r*s,h*s)for r,h in profile],mat,48)
  turn([(.086,-.011),(.102,.004),(.099,.021),(.124,.034),(.127,.05),(.105,.066),(.105,.079),(.122,.093),(.126,.101),(.113,.131),(.073,.179),(.023,.222),(.004,.236)],iron)
  for h,r in [(.021,.104),(.033,.126),(.045,.131),(.066,.111),(.086,.12)]:
   turn([(r*.951,h-.003),(r,h),(r*.98,h+.003)],gold)
  for j in range(2):
   for k in range(12):
    a=(k+j*.5)*tau/12
    def point(t,v):
     h=(.066+.146*t if j==1 else .062+.121*t)
     r=np.interp(h,[.061,.086,.101,.129,.18,.231],[.109,.12,.127,.119,.079,.019])
     r=(r+.022+.007*sin(t*pi)+.0038*(1-abs(v)))*(1.-.098*j)
     ph=a+.33*v*(.23+.87*sin(pi*t**.779))
     return x+r*s*cos(ph),y+r*s*sin(ph),z+h*s
    M.grid([[point(t,v) for v in np.linspace(-1,1,9)]for t in np.linspace(0,1,13)],burn if j else gold,True)
    M.tube([point(t,0)for t in np.linspace(.12,.896,14)],.0028*s,shade,5)
 for sign in (-1,1):
  for x in posts:bud(sign*x,2.39,5.041)
 M.finish('楯首 · 双瓣莲蕾与细錾线',uv=True)
 M=Mesh()
 # Slender, unlit cast candle stands. Two-dimensional OCT rings from the
 # underlay are replaced by the turned moulding of a single curved profile.
 wax=Shader('殿内 · 香蜡','b48346',.623);wax.set('Subsurface Weight',.127);wax.set('Subsurface Scale',.009)
 for sign in (-1,1):
  x=3.33*sign;y=3.68;z=4.11
  def turn(profile,mat):M.lathe((x,y,z),profile,mat,69)
  turn([(.249,.001),(.264,.024),(.257,.041),(.229,.052),(.197,.105),(.151,.136),(.114,.157),(.094,.169),(.105,.181),(.091,.2),(.069,.229),(.057,.368),(.046,.538),(.067,.571),(.099,.59),(.103,.646),(.089,.676),(.053,.732),(.051,1.018),(.076,1.055),(.091,1.112),(.117,1.156),(.117,1.187),(.089,1.208)],iron)
  for h,r in [(.032,.267),(.068,.221),(.125,.176),(.18,.108),(.207,.089),(.561,.068),(.583,.099),(.652,.106),(.698,.077),(1.01,.055),(1.122,.104)]:
   turn([(r*.864,h-.008),(r,h-.004),(r*1.012,h+.007),(r*.893,h+.01)],burn)
  for h,r in [(.752,.173),(1.207,.266)]:
   turn([(.068,h-.058),(.092,h-.031),(r*.873,h-.018),(r,h+.009),(r,h+.026),(r*.937,h+.029),(r*.877,h+.012),(.086,h)],iron)
   turn([(r*.97,h+.027),(r*1.018,h+.034),(r*.961,h+.038)],gold)
   for j in range(21):
    a=tau*j/21
    M.tube([(x+cos(a+.112*t)*r*(1-.3*t*t),y+sin(a+.112*t)*r*(1-.3*t*t),z+h+.0124-.032*t)for t in np.linspace(0,1,10)],.00371,shade,7)
  turn([(.107,1.209),(.113,1.221),(.088,1.25),(.072,1.274),(.081,1.309),(.074,1.336)],gold)
  turn([(.061,1.319),(.059,1.53),(.057,1.626),(.049,1.634),(.04,1.617),(.01,1.608)],wax.m)
  M.tube([(x,y,z+1.601),(x+.006,y+.004,z+1.618),(x+.009,y+.002,z+1.63)],.0034,mt['牛角'],8)
  for j in range(6):
   a=U(0,tau);h=U(.018,.213)
   M.tube([(x+.057*cos(a+.028*t),y+.057*sin(a+.029*t),z+1.625-h*t)for t in np.linspace(0,1,13)],[.0042+.00281*sin(j*2.67)for j in range(13)],wax.m,6)
  x=7.1*sign;y=6.62;z=4.47
  turn([(.118,0),(.144,.014),(.142,.034),(.133,.062),(.178,.149),(.209,.262),(.213,.317),(.188,.388),(.127,.431),(.092,.479),(.083,.57),(.098,.634),(.092,.651),(.074,.65),(.069,.544)],jade)
  for h,r in [(.041,.141),(.057,.139),(.312,.212),(.333,.211),(.477,.093),(.613,.093)]:turn([(r,h-.005),(r+.003,h+.003)],blue)
  for j in range(18):
   a=j*tau/18
   M.tube([(x+r*cos(a+.135*sin(pi*t)),y+r*sin(a+.135*sin(pi*t)),z+.097+.213*t)for t in np.linspace(0,1,16) for r in [np.interp(t,[0,.24,.778,1.],[.157,.18,.21,.214])]],.0038,blue,7)
 M.finish('殿侧 · 铜烛台与长颈胆瓶',uv=True)
 # Matte patterns on the two narrow runners down the centre of the steps.
 M=Mesh();m=mt['绫缎 · 织金床缘'];edge=mt['绫缎 · 丝绳']
 # Echo the geometry of the woven runners; no alteration of tread height.
 for side in [-1,1]:
  for j in range(5):
   x=side*(1.021+j*.032)
   M.rod((x,-3.895,3.375),(x,.146,3.375),.0028 if j%2 else .0043,edge if j%2 else m,6)
 M.finish('殿毯 · 捻线与旧边',uv=True)
 note('GALLERY FURNITURE',len(remove))
dais_final()
