"""Ming court paving and life under the portico. Units in metres.
The levels came from surface probes, the block dimensions, traces of wear, fabric and staging are interpretive.
Only the gate and the verandah are in these two camera frusta. Preserve the unmodified survey.
"""
def apron(name,gate):
 if D.objects.get(name):return
 R.seed(136529 if gate else 827123)
 group('40｜门内与殿廊')
 z0=.04931 if gate else 3.36136
 # A weathered, stratified lime sandstone with darker bedding, damp grit and different repairs.
 t=Shader('旧条石 · '+name,'716958' if gate else '958876',.739)
 add=lambda a,b:t.op('ADD',a,b)
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 inv=lambda a:sub(1.,a)
 abs0=lambda a:t.op('ABSOLUTE',a)
 near=lambda a,b:t.op('MINIMUM',a,b)
 p=t.pos();x,y,z=t.split(p)
 island=t.add('NewGeometry').outputs['Random Per Island']
 u,v,_=t.split(t.tex('UV'))
 radius=near(near(u,v),near(inv(u),inv(v)))
 edge=t.remap(radius,.005,.052,1,.0,True)
 micro=t.noise(p,223.6,3,.621,.113)
 rough=t.noise(t.vec('MULTIPLY',p,(1,1.614,1)),18.6,5.63,.653,.13)
 grain=t.noise(t.vec('MULTIPLY',p,(1.071,2.67,1.)),3.846,5.2,.641,.53)
 patch=t.noise(p,2.38,5,.68,.328)
 dust=t.noise(p,5.721,5,.723,.372)
 seam=mul(edge,t.remap(rough,.211,.789,.165,.721,True))
 base=t.mix(t.remap(island,.03,.93,.05,.923),'645e56' if gate else '706c60','908d81' if gate else 'a19c8e')
 base=t.mix(1,base,t.remap(grain,.264,.723,.79,1.182),'MULTIPLY')
 base=t.mix(1,base,t.remap(micro,.164,.849,.65,1.34),'MULTIPLY')
 base=t.mix(1,base,t.remap(patch,.24,.716,.714,1.246),'MULTIPLY')
 # Persist only small spots of tenacious silt at the joint and where a foot brings it inside.
 base=t.mix(seam,base,'4b4135' if gate else '685c4d')
 track=t.remap(abs0(x) if gate else abs0(add(y,14.29)),.49 if gate else .235,2.15 if gate else 1.42,.93,.084,True)
 rim=t.remap(abs0(add(y,175.)) if gate else y,6.7 if gate else -15.86,10.28 if gate else -14.573,.129 if gate else .96,.947 if gate else .127,True)
 film=mul(t.remap(add(mul(patch,.61),mul(rough,.39)),.363,.681,.019,.96,True),add(mul(track,.32),mul(rim,.686)))
 base=t.mix(mul(1.027,film),base,'383834' if gate else '5c564d')
 scuff=t.remap(add(mul(dust,.562),mul(rough,.438)),.551,.694,0.,.389,True)
 base=t.mix(mul(scuff,track),base,'5a472a')
 t.set('Base Color',base)
 t.set('Roughness',t.mix(film,t.remap(rough,.16,.78,.571,.857),.286))
 t.set('Coat Weight',mul(film,.167));t.set('Coat Roughness',.333);t.set('Specular IOR Level',.24)
 n=t.bump(add(mul(rough,.636),mul(grain,.364)),.588,.00494)
 n=t.bump(micro,.452,.00162,n)
 t.bump(inv(seam),.395,.00426,n)
 M=Mesh();uv=[];count=0
 def block(l,r,b,h):
  nonlocal count
  count+=1
  bg=U(.0034,.0069);l+=bg;r-=bg;b+=bg;h-=bg
  w=r-l;d=h-b
  a=[U(.008,.037) for j in range(8)]
  outline=[(l+a[0],b),(r-a[1],b),(r,b+a[2]),(r,h-a[3]),(r-a[4],h),(l+a[5],h),(l,h-a[6]),(l,b+a[7])]
  pts=[];ch=[]
  for i,start in enumerate(outline):
   A=V(start);B=V(outline[(i+1)%8]);n=max(1,int((A-B).length/.057))
   for j in range(n):
    pt=A.lerp(B,j/n)
    pt+=V((U(-.00192,.00183),U(-.00165,.00184)))
    pts.append(pt)
    ch.append(U(.0039,.0081)+(U(.0041,.0182) if U(0,1)<.063 else 0))
  m=V(((r+l)*.5,(b+h)*.5))
  z=z0+U(-.001,.00105);a=U(-.0012,.0013);f=U(-.0011,.0012)
  phase=U(-pi,pi)
  for k in range(5):
   start=len(M.v)
   for p,e in zip(pts,ch):
    r0=(m-p).normalized()
    q=p+r0*(e*(0,.171,1.04,1.14,1.16)[k])
    q=q.lerp(m,(0.,0.,0.,.146,.729)[k])
    x,y=q;u,v=q-m
    z1=z+u*a+v*f
    z1+=.00087*sin(u*4.21+phase)*cos(v*4.57-phase)+U(-.00033,.00033)
    z1-=(.044,.83*e,0.,.00034,.00074)[k]
    M.v.append((x,y,z1));uv.append(((x-l)/w,(y-b)/d))
   if k:M.bridge(start-len(pts),start,len(pts),t.m,k>2)
  M.poly(tuple(range(start,start+len(pts))),t.m,True)
 if gate:lines=[(-185.4+i*.945,-185.4+(i+1)*.945,-8.74,8.74) for i in range(22)]
 else:lines=[(-17.395+i*.696,-17.395+(i+1)*.696,-32.899,32.899) for i in range(11)]
 for k,(y1,y2,left,right) in enumerate(lines):
  x=left
  while x<right-.003:
   w=U(1.046,1.538) if gate else U(1.046,1.694)
   if x==left and k%2:w*=.523
   if right-x<w+.471:w=right-x
   block(x,x+w,y1,y2);x+=w
 ob=M.finish(name)
 ids=np.empty(len(ob.data.loops),np.int32)
 ob.data.loops.foreach_get('vertex_index',ids)
 ob.data.uv_layers.new(name='石之边角').data.foreach_set('uv',np.asarray(uv,dtype='f')[ids].ravel())
 # Small debris settles on the leeward side of the threshold and along the post feet.
 M=Mesh();chips=[material('庭屑 '+str(j),c,.83) for j,c in enumerate(('867045','503e32','594d31','75582c','574e38','4c452a','95866e'))]
 for j in range(335 if gate else 249):
  if gate:
   x=U(-2.83,2.83);y=pick([-185.334,-164.717])+U(-.2,.2);level=.05008
   if j%4==0:x=pick([-1,1])*U(2.126,3.143);y=U(-184.92,-173.74)
  else:
   x=pick([-15,-9,-21])+U(-1.31,1.41);y=-15+U(-.532,.231);level=3.3625
  angle=U(-pi,pi);L=U(.004,.027)
  if R.random()<.873:
   M.ball((x,y,level),(L*.421,L*.248,L*.149),pick(chips),5,3,Matrix.Rotation(angle,3,'Z'));continue
  L*=U(1.54,2.81)
  pp=V((x,y,level));v=V((cos(angle),sin(angle),0))*L;w=V((-v.y,v.x,0))*U(.178,.49)
  M.grid([[pp+v*j+w*(1-j*j)*k+V((0,0,.0011+.008*j*j+.002*abs(k))) for k in (-1,0,1)] for j in (-.99,-.62,-.33,0,.43,.83,.99)],pick(chips),True)
 M.finish(name+' · 夹缝积砂')
 note('NEW_STONE',name,count,len(ob.data.vertices))
def timber_and_door(gate):
 item='端礼门' if gate else '承运殿 · 十一间'
 bottom=.51 if gate else 3.914
 ob=D.objects[item+' · 木柱']
 for o in [ob,D.objects[item]]:
  for i,m in enumerate(list(o.data.materials)):
   timber=m.name.startswith('营柱')
   if not timber and not m.name.startswith(('朱漆','鎏金')):continue
   new=m.copy();o.data.materials[i]=new;new.name='外廊积尘 · '+item+' · '+m.name
   t=Shader('',tree=new.node_tree);t.bs=next(it for it in t.nt.nodes if it.type=='BSDF_PRINCIPLED')
   n=t.bs.inputs[0];src=n.links[0].from_socket if n.links else n.default_value[:]
   p=t.pos();x,y,z=t.split(p)
   def op(f,a,b):return t.op(f,a,b)
   drag=t.noise(t.vec('MULTIPLY',p,(3.761,3.124,.623)),3.21,5,.67,.368)
   grain=t.noise(t.vec('MULTIPLY',p,(12.34,12.21,.936)),8.691,4,.636,.171)
   spots=t.noise(p,39.54,3,.628,.217)
   age=t.noise(p,1.567,6,.739,.271)
   v=op('SUBTRACT',z,bottom)
   dust=t.remap(op('ADD',v,op('MULTIPLY',age,.463)),.197,.632,.878,0,True)
   contact=t.remap(t.op('ABSOLUTE',op('SUBTRACT',v,.784)),.078,.654,1,0,True)
   bias=op('ADD',op('MULTIPLY',dust,.079),op('MULTIPLY',contact,.038))
   mask=op('ADD',op('ADD',op('MULTIPLY',drag,.43),op('MULTIPLY',grain,.175)),op('ADD',op('MULTIPLY',spots,.163),op('MULTIPLY',age,.232)))
   peel=t.remap(op('ADD',mask,bias),.61 if timber else .622,.673,0,.824,True)
   if m.name.startswith('鎏金'):
    t.set('Base Color',t.mix(t.remap(drag,.219,.737,.086,.556),src,'5a4328'))
    t.set('Roughness',t.remap(spots,.19,.81,.31,.586))
   else:
    darker=t.mix(t.remap(grain,.23,.796,0,1),'482d1c','9a714a')
    col=t.mix(peel,src,darker)
    col=t.mix(1,col,t.remap(drag,.263,.739,.662,1.198),'MULTIPLY')
    t.set('Base Color',t.mix(dust,col,'351e13' if gate else '513c2c'))
    t.set('Roughness',t.remap(grain,.167,.83,.471,.795));t.set('Specular IOR Level',.182)
    old=t.bs.inputs['Normal'].links
    normal=t.bump(grain,.31,.0016,old[0].from_socket if old else None)
    t.bump(op('SUBTRACT',1,peel),.628,.00315,normal)
def other_side():
 # A parcel passes across the further courtyard while the camera approaches the gate.
 layer=group('40｜门内与殿廊')
 origin=D.objects['43 · 侧廊移步']
 holder=obj('门里 · 西来小径',pos=(2.02,38.6,.0073))
 def move(o,parent):
  v=o.copy();layer.objects.link(v);v.name='门里 · '+o.name;v.parent=parent
  for child in list(o.children):move(child,v)
 move(origin,holder)
 note('CROSSING',holder.location[:])
def runner():
 # The carrier looks down briefly to negotiate the worn threshold.
 owner=D.objects['58 · 捧卷过廊']
 for o in owner.children:
  if o.name.startswith(('通袖','交领','衣裾','掌')) and not o.modifiers.get('廊下衣褶'):
   sub=o.modifiers.new('廊下衣褶','SUBSURF');sub.render_levels=1;sub.levels=1
 head=next(o for o in owner.children if o.name.startswith('面 ·'))
 for j in range(765,868):
  S.frame_set(j);t=(j-769)/24
  f=exp(-((j-816)/12.1)**2)
  put(head,j,rot=(.033+.217*f+.034*sin(4.59*t),.024*cos(5.83*t),-.043-.167*f+.081*sin(2.65*t)))
 gaze=head.data.shape_keys.key_blocks.get('视线跟随')
 if gaze:
  for j,x in [(769,-.12),(783,-.27),(798,-.32),(803,.48),(814,.59),(817,.07),(825,-.197),(859,-.296)]:
   gaze.value=x;gaze.keyframe_insert(data_path='value',frame=j)
if 'gate' in args or 'edition' in args:
 if not D.objects.get('门下 · 旧条石'):
  apron('门下 · 旧条石',True);timber_and_door(True);other_side()
if 'column' in args or 'edition' in args:
 if not D.objects.get('承运殿 · 前廊石'):
  apron('承运殿 · 前廊石',False);timber_and_door(False);runner()
