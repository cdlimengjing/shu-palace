def mask(t,kind,v,size):
 q=t.add('TexImage');q.image=D.images.load(str(root/'assets'/(kind+'.tga')),check_existing=True);q.image.colorspace_settings.name='Non-Color'
 t.connect(q.inputs[0],t.vec('SCALE',v,1/size));return t.split(q.outputs[0])
def alter(m):
 t=Shader('',tree=m.node_tree);t.bs=t.nt.nodes.get('Principled BSDF')
 def old(iname):
  a=t.bs.inputs[iname]
  if a.links:return a.links[0].from_socket
  return a.default_value[:] if hasattr(a.default_value,'__len__') else a.default_value
 return t,old
def patina(m,what):
 t,old=alter(m);c=old('Base Color');r=old('Roughness');p=t.pos();x,y,z=t.split(p)
 g=t.add('NewGeometry');nz=t.split(g.outputs['True Normal'])[2]
 rnd=g.outputs['Random Per Island']
 def mul(a,b):return t.op('MULTIPLY',a,b)
 def plus(a,b):return t.op('ADD',a,b)
 def lim(a,b):return t.op('MINIMUM',a,b)
 def at(axis,cen):return t.op('ABSOLUTE',t.op('SUBTRACT',axis,cen))
 def mix(a,b,c):return t.mix(a,b,c)
 uv=t.combine(plus(x,mul(y,.83)),z)
 if what=='wet':
  depth,capillary,grit=mask(t,'wetstone',p,7.8)
  awning=lim(at(y,-91),at(y,-175))
  if m==road:
   cover=t.remap(y,-249.16,-247.9,.09,1,True)
  elif m==brick:cover=t.remap(awning,6.5,10.6,.116,1,True)
  else:cover=t.remap(at(y,170+GN),4.54,6.39,.17,1,True)
  wet=mul(mul(depth,cover),t.remap(nz,.45,.92))
  d=mix(mul(capillary,.31),c,'35332d')
  t.set('Base Color',mix(mul(wet,.52),d,'242a25'))
  t.set('Roughness',mix(wet,plus(.282,mul(.436,grit)),.085))
  t.set('Coat Weight',mul(wet,.89));t.set('Coat Roughness',.049)
  # In depressions only, disturb the coat with the same physics as the pond.
  n=t.add('TexImage');n.image=D.images.get('R0001.png')
  n.image_user.frame_duration=480;n.image_user.use_auto_refresh=True;n.image_user.use_cyclic=True
  t.connect(n.inputs[0],t.vec('SCALE',p,1/10.5))
  nm=t.add('NormalMap');nm.space='WORLD';nm.inputs[0].default_value=.14;t.connect(nm.inputs[1],n.outputs[0]);t.set('Coat Normal',nm.outputs[0])
 elif what=='tile':
  u=t.combine(plus(x,mul(z,.47)),plus(y,mul(z,.24)))
  firing,film,deposit=mask(t,'firing',u,5.6)
  aged=t.remap(t.noise(p,.33,3),.33,.62,.24,1,True)
  bio=mul(film,aged)
  unit=t.remap(rnd,.18,.82,.57,1.13)
  dark=t.mix(1,c,mul(unit,t.remap(firing,.09,.9,.62,1.24)),'MULTIPLY')
  t.set('Base Color',mix(mul(bio,.43),mix(mul(aged,.14),dark,'594b37'),'605a36'))
  t.set('Roughness',plus(mul(r,.91),plus(mul(.33,bio),mul(.13,deposit))))
  t.set('Coat Weight',t.remap(bio,0,.56,.52,.08))
 elif what in ['paint','timber','wall']:
  streak,spall,chalk=mask(t,'chalk',uv,3.77)
  oldage=t.remap(t.noise(p,.174,3),.3,.689,.035,.97,True)
  if what=='wall':
   damp=t.remap(plus(z,mul(chalk,.5)),.79,2.18,.88,0,True)
   fade=mul(oldage,mul(chalk,.6))
   d=mix(mul(streak,.24),mix(fade,c,'a28671'),'52321f')
   d=mix(mul(spall,mul(oldage,.45)),d,'b89b7e')
   t.set('Base Color',mix(damp,d,'494335'));t.set('Roughness',t.remap(damp,0,.84,.81,.41))
  else:
   # Only upward ledges retain a heavy powder layer. Face-adjacent channels remain faint.
   upward=t.remap(nz,.12,.99,.026,1)
   powder=mul(mul(upward,chalk),t.remap(z,1.08,5,.29,1))
   ed=t.noise(p,28,4,.67,.22)
   paintloss=mul(oldage,mul(spall,t.remap(ed,.34,.624,.19,.89)))
   worn=mix(mul(streak,.09),c,'3c3022')
   d=mix(paintloss,worn,'896345' if what=='paint' else '5a4230')
   d=mix(mul(chalk,mul(oldage,.115)),d,'a78b74')
   t.set('Base Color',mix(powder,d,'877764'))
   t.set('Roughness',mix(t.op('MAXIMUM',paintloss,powder),r,.824))
 elif what=='stone':
  shift=t.combine(plus(x,mul(y,.947)),plus(z,mul(y,.226)))
  drip,patch,dust=mask(t,'chalk',shift,2.419)
  lower=t.remap(plus(z,mul(dust,.58)),-2.39,-1.04,.89,0,True)
  standing=t.remap(nz,.28,.98,.16,.92)
  tint=mix(.45,c,'877f71')
  hue=t.remap(rnd,0,1,.8,1.18)
  dd=t.mix(1,tint,hue,'MULTIPLY')
  aged=mix(mul(drip,.36),dd,'453f36')
  mossing=t.op('MAXIMUM',lower,mul(patch,mul(t.remap(z,0,5,.54,.05),.86)))
  t.set('Base Color',mix(mossing,aged,'44452d'))
  t.set('Roughness',mix(mul(standing,t.remap(dust,.14,.75,.89,.45)),r,.296))
for m in [red,teal,blue,paint,edgered,redwood,cream]:patina(m,'paint')
for m in [wood,timber,ebony,boards]:patina(m,'timber')
for m in [stone,white]+[m for m in D.materials if m.name.startswith('苑囿 · 石栏')]:patina(m,'stone')
patina(wall,'wall')
for m in [green,tile,bluegreen,pinegreen,greenware,edgegreen,bronzetile]:patina(m,'tile')
for m in [road,brick]+[m for m in D.materials if m.name.startswith('苑囿 · 青砖')]:patina(m,'wet')
def motifs():
 group('12｜修补与石作')
 P=Mesh();W=Mesh();K=Mesh()
 repaired=lacquer('补漆 · 深朱','70281a')
 patched=grain('补缀 · 赭粉','9e5242',.79,.33)
 newlime=grain('补缀 · 浅灰','af9981',.75,.21)
 # Add contrasting, irregular plaster repairs, not grime painted on every surface.
 for py,ht,xx,xe in [(-175.828,9.4,29,220),(-91.83,4.3,27,91)]:
  for i in range(round((xe-xx)*.38)):
   x=U(xx,xe);y=py-U(.0004,.0018);z=U(.97,ht-.4);w=U(.12,.84);h=U(.065,.39)
   for s in ([1,-1] if py<100 else [1]):
    mat=pick([patched,patched,patched,newlime])
    ps=[]
    for ang in arange(34):
     r=U(.63,1.22);ps.append((s*x+w*cos(ang)*r,y,max(.802,z+h*sin(ang)*r)))
    P.face(ps,mat)
 # Cut stone rail caps with lobed finials. Avoid the old stack of flat prisms.
 def finial(M,x,y,z,r=.17):
  M.lathe((x,y,z),[(r*.97,0),(r*1.09,.059),(r*.8,.11),(r*.71,.139),(r*1.04,.198),(r*.98,.24),(r*.65,.31),(r*.12,.405)],white,12)
  for i in range(8):
   a=tau*i/8;M.tube([(x+q*r*cos(a),y+q*r*sin(a),z+v) for q,v in [(.69,.116),(.97,.179),(1,.23),(.7,.292),(.36,.356)]],[.009,.026,.028,.019,.004],white,5)
 cap=Mesh();finial(cap,0,0,0);sp=cap.finish('莲瓣望柱',uv=True)
 for x in [-18,0,18]:
  for s in [-1,1]:
   xx=x+s*(4.3 if not x else 3.35)
   for i in range(27):instance(sp,(xx,-241+38*i/26,1.907),0,U(.94,1.04))
 # Seal the underside of the main hall and add a carved skirt to the dais.
 for a in [-1,1]:
  for i in range(3):
   L,H=[(4.22,21.87),(26.39,35.44),(.01,0)][i]
   if L>H:continue
   n=ceil((H-L)/2)
   for j in range(n+1):
    x=a*(L+j*(H-L)/n);instance(sp,(x,-17.27,4.677),0,.89)
    if j==n:continue
    mx=a*(L+(j+.5)*(H-L)/n)
    for sg in [-1,1]:
     K.beam((mx,-17.347,3.91+sg*.16),(mx+.65,-17.347,3.91),.058,.048,stone)
     K.beam((mx,-17.347,3.91+sg*.16),(mx-.65,-17.347,3.91),.058,.048,stone)
    K.ball((mx,-17.425,3.89),(.149,.056,.132),stone)
   for j in range(round((H-L)*1.1)):
    x=a*(L+(j+.5)*(H-L)/round((H-L)*1.1))
    for lev in (1.03,2.17):K.box(x,-17.551,lev,.832,.076,.126,white)
    K.box(x,-17.549,1.61,.09,.064,1.1,white)
   K.box(a*(L+H)/2,-17.71,.29,H-L,.144,.156,stone)
  for i in range(9 if a<0 else 0):
   x=-24+i*6
   if x==0:continue
   for k in range(4):
    xx=x+(k-1.5)*1.43
    W.box(xx,-10.17,5.44,1.32,.132,1.32,wood)
    for t in [-1,1]:
     W.box(xx+t*.627,-10.246,5.44,.046,.045,1.32,red)
     W.box(xx,-10.246,5.44+t*.62,1.26,.044,.045,red)
     W.beam((xx,-10.25,5.44+t*.41),(xx+.45,-10.25,5.44),.036,.032,edgered)
     W.beam((xx,-10.25,5.44+t*.41),(xx-.45,-10.25,5.44),.036,.032,edgered)
   if a<0:
    for t in range(8):
     W.box(x+(t-3.5)*.664,-10.12,8.805,.047,.126,4.66,red)
 # Curving stone piers, bolsters, time-darkened timber and carved trim.
 for i in range(12):
  x=-33+i*6
  K.lathe((x,-15,3.36),[(.672,0),(.67,.121),(.59,.139),(.575,.213),(.62,.254),(.608,.331),(.514,.435),(.52,.474),(.39,.523)],stone,36)
  for a in arange(20):
   K.ball((x+.545*cos(a),-15+.545*sin(a),3.697),(.046,.045,.084),white,6)
  for h,r0 in [(.51,.432),(.552,.41)]:W.rod((x,-15,3.36+h),(x,-15,3.36+h+.038),r0,repaired,48)
 for x in [-21,-14,-6,6,14,21]:
  K.lathe((x,-199,.038),[(.876,0),(.887,.166),(.741,.219),(.795,.27),(.711,.37),(.722,1.133),(.76,1.218),(.63,1.33),(.487,1.41)],stone,24)
  W.lathe((x,-199,9.985),[(.514,0),(.542,.081),(.514,.132),(.438,.178),(.388,.426),(.181,.624),(.031,.822)],bronzetile,32)
  W.rod((x,-199,10.062),(x,-199,10.1),.551,edgegreen,32)
 for y,n,w in [(-175,9,52),(-91,7,45)]:
  for s in [-1,1]:
   for ix in [2,3]:
    xx=s*ix*w/n
    W.box(xx,y-4.08,3.38,w/n-.2,.17,6.81,wall)
    W.box(xx,y-4.18,.48,w/n-.1,.26,.94,stone)
    for mark in [-1,1]:
     W.box(xx+mark*(w/n*.5-.29),y-4.24,3.62,.31,.23,6.56,edgered)
 for t in [-1,1]:
  for i in range(21):
   # Worn centre of the ceremonial stair, with intact edges.
   roll=.002+.025*(.5+.5*sin(i*2.1));y=-17.5-.349-(20-i)*.34;z=(i+1)*.16
   for j in range(4):
    x=t*(j+.5)*.993
    K.box(x,y+.178,z+.003,.988,.343,.014,pick([stone,white,white]))
    K.box(x,y,z-.086,.984,.023,.111,stone)
    if j<2:K.box(x,y+.018,z-.019,.984,.028,roll,white)
 # A few swapped-out grey masonry sections.
 W.finish('格扇 · 抱鼓与修漆',uv=True)
 K.finish('月台 · 雕栏和阶面',uv=True,bev=.004)
 P.finish('局部补灰',uv=True)
 kill(sp)
motifs()
