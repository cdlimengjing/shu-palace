"""The prince's principal south front. New brushwork, carved moulding, scrolls,
pigment wear, metal leaf and a five-rail lattice. Interpretation, c. 1600.
Coordinates around the sign are in a local plane, x right, z up, y negative to the street.
"""
def new_roundel():
 R.seed(156043)
 co=group('49｜承运殿 · 髹金额与格心')
 mt=D.materials
 base=D.objects['承运殿 · 十一间']
 bm=bmesh.new();bm.from_mesh(base.data)
 gone=[]
 for v in bm.verts:v.tag=False
 for u in bm.verts:
  if u.tag:continue
  stack=[u];u.tag=True
  for a in stack:
   for e in a.link_edges:
    q=e.other_vert(a)
    if not q.tag:q.tag=True;stack.append(q)
  if len(stack)!=8:continue
  p=np.array([t.co[:] for t in stack]);x,y,z=p.mean(axis=0)
  if abs(x)<.02 and abs(y+15.03)<.1 and abs(z-12.209)<.02 and 6.13<np.ptp(p[:,0])<6.49:gone.extend(stack)
 assert len(gone)==16 and base.data.users==1
 bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(base.data);bm.free();base.data.update()
 kill(D.objects['殿運承 · 刻字'])
 def glaze(label,a,b,c,k,r,metal=0,grain=False):
  t=Shader(label,b,r,metal)
  p=t.pos()
  vec=t.vec('MULTIPLY',p,(.611,2.041,9.03) if grain else (1.083,.92,1.227))
  body=t.noise(vec,2.91,5.1,.693,.568)
  fibers=t.noise(vec,39 if grain else 128,3.91,.712,.377)
  broad=t.noise(p,4.9,5,.683,1.037)
  stain=t.noise(t.vec('MULTIPLY',p,(5.4,5.2,.487)),7.721,4,.719,1.244)
  mask=t.op('ADD',t.op('MULTIPLY',body,.26),t.op('ADD',t.op('MULTIPLY',broad,.394),t.op('MULTIPLY',fibers,.346)))
  d=t.mix(t.remap(body,.198,.781,0.,.99),a,b)
  d=t.mix(t.remap(mask,.628,.692,.0,.926,True),d,c)
  t.set('Base Color',t.mix(1,d,t.remap(stain,.159,.751,k,1.071),'MULTIPLY'))
  t.set('Roughness',t.remap(fibers,.211,.741,r-.071,min(.916,r+.161)))
  if not metal:t.set('Specular IOR Level',.126 if '黛青' in label else .236)
  if metal:t.set('Metallic',t.remap(mask,.606,.721,metal,.144))
  normal=t.bump(body,.31,.0026 if grain else .00172)
  t.bump(fibers,.462,.00115 if grain else .00046,normal)
  return t.m
 gild=glaze('题额 · 泥金薄叶','c78d3a','fcd87d','884520',.747,.369,.604)
 bevelg=glaze('题额 · 转刀洒金','ba792c','ffcb64','603526',.707,.337,.74)
 shadow=glaze('题额 · 字脚赭衣','55251c','b46e25','442622',.572,.459,.31)
 umber=glaze('题额 · 椴木胎','200f0e','632b1c','966341',.579,.622,0.,True)
 field=glaze('题额 · 黛青髹漆','0b121c','1d3040','4f332a',.627,.667,0.,True)
 rim=glaze('题额 · 剔红角牙','421d17','773424','a06843',.656,.521,0.,True)
 scroll=glaze('题额 · 土朱浅刻','53251b','964b2d','663728',.582,.527,0.,True)
 rubbed=glaze('题额 · 留金线','9e5d28','deac5d','532a19',.563,.369,.48)
 azurite=glaze('枋画 · 石青','19313d','32637a','24322e',.516,.693)
 jade=glaze('枋画 · 空青','185757','468478','69362e',.721,.682)
 leaf=glaze('枋画 · 杏黄','cea152','f3ce7a','6a4030',.729,.452,.29)
 madder=glaze('枋画 · 丹砂','661c13','af4828','9c694a',.693,.623)
 chalk=glaze('枋画 · 蛤粉','a49977','efdfba','786955',.646,.689)
 Origin=(0.,-15.794,11.944)
 arm=obj('承運殿 · 南面题额',pos=Origin,angle=(.092,0.,-.0014))
 arm['匾文']='承運殿';arm['次序']='从右向左';arm['题额']='拟写。未见原件，未据此推定御笔、题者或竖式九龙额。'
 def finished(m,name,bev=0):
  o=m.finish(name,parent=arm,uv=True,bev=bev)
  return o
 M=Mesh()
 # A rear lid and a tongue-and-groove board project beyond their two suspension cleats.
 M.box(0,.119,0,5.978,.252,2.548,umber)
 for x in [-2.202,-1.288,1.288,2.202]:
  M.box(x,.277,.117,.224,.129,2.111,umber)
  M.box(x,.394,.976,.163,.448,.301,mt['老漆木'])
  M.box(x,.481,1.107,.097,.148,.821,shadow)
 M.box(0,-.021,0,5.404,.088,2.053,field)
 def rail(span,height,bal,depth,cy,m):
  # Butt joints on a hidden, dark foundation. Visible face mitres meet on the diagonal.
  for side in (-1,1):
   for vert in [False,True]:
    if vert:pts=[(side*span,-height),(side*span,height),(side*(span-bal),height-bal),(side*(span-bal),-height+bal)]
    else:pts=[(-span,side*height),(span,side*height),(span-bal,side*(height-bal)),(-span+bal,side*(height-bal))]
    if (vert and side==-1) or (not vert and side==1):pts.reverse()
    M.block([(x,y,z) for y in [cy+depth/2,cy-depth/2] for x,z in pts],m)
 for dims,m in [
  ((3.012,1.303,.372,.131,-.046),umber),
  ((2.991,1.286,.311,.044,-.118),rim),((3.029,1.318,.049,.075,-.118),scroll),
  ((2.971,1.262,.034,.052,-.154),umber),((2.947,1.238,.0165,.037,-.17),rubbed),
  ((2.708,1.009,.079,.051,-.154),umber),((2.671,.974,.038,.055,-.184),bevelg),
  ((2.632,.935,.047,.107,-.101),rim),((2.598,.902,.021,.052,-.109),rubbed),
  ((2.58,.884,.022,.032,-.077),umber)]:rail(*dims,m)
 finished(M,'髹额 · 压边起线',.0068)
 # A relief vine runs uninterrupted around the rim. Stem, scrolls, split leaves and pea-sized beads.
 M=Mesh()
 def relief(P,r,m):M.tube(P,r,m,6,True)
 def at(p,rx,rz,theta=0,depth=.026,m=scroll):
  M.ball(p,(rx,depth,rz),m,9,5,Matrix.Rotation(theta,3,'Y'))
 def rosette(M,x,y,z,r,m,f,skin,rot=0,n=8):
  center=V((x,y,z))
  for j in range(n):
   a=j*tau/n+rot;d=V((sin(a),0,cos(a)));e=V((cos(a),0,-sin(a)))
   rows=[]
   for p,b,dep in [(.101,.026,.061),(.429,.17,.138),(.746,.224,.115),(.942,.128,.056),(.997,.011,.018)]:
    rows.append([center+d*(r*p)+e*(r*b*side)+V((0,-r*dep*(1.08-.585*abs(side))-.002,0)) for side in (-1.,-.316,.316,1.)])
   M.grid(rows,m if j%2 else f,True)
   if r>.091:M.tube([row[1]+e*.002 for row in rows],[.0045,.0058,.0052,.0032,.0005],skin,4)
  M.ball((x,y-r*.132,z),(r*.226,r*.109,r*.226),skin,12)
 for side in (-1,1):
  for vert in [False,True]:
   count=5 if vert else 13;span=1.128 if vert else 2.821
   def point0(u,v,d):return (side*(2.825+v),-d,u) if vert else (u,-d,side*(1.112+v))
   period=2*span/count
   for j in range(count):
    center=-span+(j+.5)*period
    if not vert and j==6 or vert and j==2:
     rosette(M,*point0(center,0,.164),.115,scroll,rim,rubbed,.028)
     for k in (-1,1):
      relief([point0(center+k*t,0,.156) for t in [.089,.14,period*.5]],[.009,.021,.014],scroll)
     continue
    def p(u,sg,dep):return point0(center+u*period,sg,.14+dep)
    flip=(-1)**(j+int(vert))
    path=[p(t,flip*.041*sin(t*tau),.017) for t in np.linspace(-.5,.5,22)]
    relief(path,.017,scroll)
    for f in (-1,1):
     pts=[];rad=[]
     for t in np.linspace(0.,1.,18):
      d=.078*(1-.83*t);a=pi*.5-1.71*pi*t
      pts.append(point0(center+f*(.113+d*cos(a)),flip*f*(-.032+d*sin(a)),.157+.009*sin(t*pi)))
      rad.append(.0048+.01*(1-t)+.009*sin(t*pi)**4)
     relief(pts,list(map(float,rad)),scroll);at(pts[-1],.017,.016,0,.013,rubbed)
     at(p(f*.081,-flip*f*.057,.024),.0165 if vert else .058,.058 if vert else .018,-flip*.625,.014,scroll)
     relief([p(f*t,-flip*f*(.081-.246*t),.031) for t in [.015,.095,.19]],[.002,.005,.001],rubbed)
     at(p(.437*f,.087*flip*f,.019),.019,.017,0,.019,rim)
   if not vert:
    for s in [-1,1]:
     rosette(M,2.813*s,-.183,1.113*side,.137,scroll,rim,rubbed,.21,9)
 finished(M,'髹额 · 缠枝与团花')
 # Extruded ink. Rounded shoulders catch specular light independently of the timber and of the sidewalls.
 letters=json.loads((root/'records/inscriptions.json').read_bytes())
 counts={}
 for nm,mid,dx,dz,up,roll in [('承',1.694,1.553,1.707,.006,.0061),('運',-.001,1.648,1.78,-.008,-.0054),('殿',-1.703,1.556,1.819,-.005,-.008)]:
  data=letters[nm];Vt=[]
  for u,v,h in data['v']:
   x=(u-500)*dx*.958/1000;z=(v-500)*dz*.937/1000
   u,v=x+roll*z,z-roll*x
   Vt.append((mid+u,-.0653-.001536*h+.000479*sin(40*u)*cos(51*v),up+v))
  g=meshobj('髹额 · '+nm,Vt,data['f'],[gild,bevelg,shadow,umber],data['m'],[k<2 for k in data['m']],parent=arm)
  g['字']=nm;g['凸起_m']=.0573;counts[nm]=len(g.data.polygons)
  assert not g.data.validate(verbose=False),nm
 # Slender painted head beams. The old interrupted spiral has a new pigment ground and a three-leaf cloud head.
 A=Mesh()
 def path(pts,w,m,y=-15.548):A.tube([(x,y,z) for x,z in pts],w,m,5,False)
 for j in [-5,-4,-3,-2,-1,1,2,3,4,5]:
  x=6.*j;z=13.36
  A.box(x,-15.474,z,5.213,.086,.819,azurite)
  for h,c,ww,yy in [(.411,umber,.063,-15.509),(.359,leaf,.025,-15.536),(.303,jade,.071,-15.522)]:
   for side in (-1,1):A.box(x,yy,z+h*side,5.253,.039,ww,c)
  for s in [-1,1]:
   for u,c,w in [(2.51,jade,.08),(2.412,leaf,.016),(1.824,chalk,.016),(1.926,leaf,.024),(.567,leaf,.015),(.616,jade,.043)]:
    A.box(x+s*u,-15.542,z,w,.023,.67,c)
   # The central flower is embraced by a pair of ruyi heads on a continuous stalk.
   # Their three lobes are drawn in reverse on the two sides. Keep pigment nearly flush.
   for sg in [-1,1]:
    def trans(u,v,depth=-15.557):return (x+s*u,depth,z+sg*v)
    def stroke(seq,col0,r=.0088,d=-15.557):
     A.tube([trans(float(u),float(v),d) for u,v in seq],r,col0,5,False)
    stroke([(.587,.252),(.706,.236),(.80,.247),(.882,.182),(.9,.112),(1.,.048),(1.14,.033),
        (1.21,.092),(1.241,.161),(1.32,.233),(1.49,.277),(1.667,.258),(1.78,.186)],leaf,.0123)
    stroke([(.585,.18),(.676,.147),(.74,.052),(.785,0),(.871,-.048),(1.06,-.045)],jade,.022)
    stroke([(1.133,.008),(1.285,.076),(1.37,.17),(1.482,.219),(1.632,.214),(1.746,.154)],chalk,.0061)
    stroke([(1.042,.001),(1.229,-.033),(1.366,.004),(1.453,.066),(1.568,.07),(1.652,.0)],jade,.023,-15.542)
    for a0,b0,t in [(.831,.13,-.54),(1.31,.145,.492),(1.634,.173,.869)]:
     A.ball(trans(a0,b0,-15.568),(.073,.009,.028),jade,9,4,Matrix.Rotation(s*sg*t,3,'Y'))
   rosette(A,x+s*2.181,-15.566,z,.219,chalk,jade,leaf,.27,10)
   rosette(A,x+s*1.581,-15.561,z,.138,leaf,jade,madder,.077,8)
   for u in [1.814,1.89,2.48]:
    for k in range(6):A.ball((x+s*u,-15.565,z+(k-2.5)*.107),(.0128,.009,.021),leaf,6,3)
   # A stepped wooden spandrel is let into the beam behind the column. Its lower edge returns to the post.
   base=x+3*s;level=12.746
   profile=[(.093,-1.081),(.362,-1.028),(.396,-.969),(.57,-.957),(.586,-.897),(.617,-.809),(.719,-.697),(.817,-.659),
     (.934,-.624),(.995,-.644),(1.048,-.617),(1.083,-.525),(1.173,-.501),(1.282,-.491),(1.36,-.422),
     (1.376,-.357),(1.506,-.316),(1.612,-.324),(1.719,-.306),(1.794,-.226),(1.847,-.176),(1.98,-.141),(2.169,-.119)]
   def P(a,b0,d0):return (base-s*a,d0,level+b0)
   for p,q in zip(profile,profile[1:]):
    for axes,shade0 in [((-.308,.485,-.086),umber),((-.351,.089,-.073),jade)]:
     fy=-15+axes[0];by=fy+axes[1];low=axes[2]
     if p[0]<.258 or q[0]<.258:continue
     shape=[(p[0],p[1]-low),(q[0],q[1]-low),(q[0],.015),(p[0],.015)]
     if s==1:shape.reverse()
     A.block([P(u,v,r) for r in [by,fy] for u,v in shape],shade0)
   for dz,rr,c,dp in [(.085,.031,umber,-15.359),(.144,.014,leaf,-15.377),(.186,.011,jade,-15.382)]:
    A.tube([P(u,v+dz,dp) for u,v in profile[1:-2]],rr,c,7,True)
   for p0,hh,rad in [(.633,-.336,.196),(.943,-.191,.128),(1.193,-.129,.085)]:
    for a0 in [0,.74*pi]:
     A.tube([P(p0+s0*rad*cos(6.4*(1-s0)+a0),hh+s0*rad*sin(6.4*(1-s0)+a0),-15.375) for s0 in np.linspace(.06,1.,18)],.011,leaf,5,False)
   rosette(A,base-.629*s,-15.405,12.395,.091,chalk,leaf,madder,.14,7)
  A.ball((x,-15.538,z),(.38,.028,.372),jade,24,12)
  for rad,c,wid in [(.373,leaf,.014),(.31,azurite,.026),(.277,chalk,.008)]:
   path([(x+rad*cos(u),z+rad*sin(u)) for u in np.linspace(0,tau,39)],wid,c,-15.57)
  rosette(A,x,-15.591,z,.262,leaf,chalk,madder,.188,12)
 A.finish('承运殿 · 青绿花心枋',uv=True)
 # Cooler bounced skylight in the low porch. A broad card well beyond the camera's flanks.
 light('牌额 · 天井回光',(-2.89,-20.16,9.78),(0,-15.51,11.836),299.,5.89,(.864,.906,1.))
 L=D.objects['牌额 · 天井回光'];L.data.shape='RECTANGLE';L.data.size_y=3.18
 light('牌额 · 东墀反光',(5.069,-19.82,11.62),(.018,-15.9,12.089),271.,3.971,(1.,.829,.641))
 L=D.objects['牌额 · 东墀反光'];L.data.shape='RECTANGLE';L.data.size_y=1.882
 note('TABLET',counts)
 (root/'records/tablet.json').write_text(json.dumps(dict(label='承運殿',reading='right to left',faces=counts,parts=[o.name for o in co.objects],source='原创笔道，字体、匾式与雕花推演'),ensure_ascii=False,indent=1),encoding='utf8')
new_roundel()
