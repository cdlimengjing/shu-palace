"""North bank view of the south market. Reuse the seven pierced wood frames
under the eaves. Four hanging signs have different dyestuffs, a hem and cords.
The lettering is a reconstruction by trade, not a list of documented shops."""
def shopsigns():
 R.seed(94221)
 layer=group('58｜南市 · 木招与布幌')
 table=json.loads((root/'work/trade_ink.json').read_bytes())
 names=table['labels'];ma=D.materials
 boards=sorted((o for o in S.objects if o.name.startswith('市招木匾')),key=lambda o:o.name)
 assert len(boards)==len(names)
 pale=[]
 for i,base in enumerate(['d6b170','b69049','cfbf94','d8a671']):
  t=Shader('市招 · 旧粉 %d'%i,base,.713)
  v=t.tex();fine=t.noise(t.vec('MULTIPLY',v,(2,.71,2.81)),72,3,.68,.19)
  chip=t.noise(v,41,4.42,.667,.1)
  d=t.mix(t.remap(chip,.574,.725),base,'835432')
  t.set('Base Color',t.mix(t.remap(fine,.633,.713),d,'4a3724'))
  t.set('Specular IOR Level',.184)
  t.bump(chip,.32,.00084)
  pale.append(t.m)
 metal=ma['油松烟'];ink=ma['漆木 · 烟褐'];nail=ma['棕绳'];beam=ma['篾条']
 stats=[]
 for i,(board,name) in enumerate(zip(boards,names)):
  # Read actual coordinates of the existing plank (bottom, top, left, right)
  # instead of repeating the facade's parameters.
  pts=np.array([v.co[:] for v in board.data.vertices])
  y=-249.30;z=2.310
  good=pts[(np.abs(pts[:,2]-2.493)<.0002)]
  assert len(good)==4 and abs((good[:,1].max()+good[:,1].min())*.5-y)<.0001
  xx=float(good[:,0].mean())
  assert np.max(np.abs(np.abs(good[:,0]-xx)-.0315))<.0001,(xx,good)
  m=Mesh();sz=U(.212,.235) if len(name)>1 else .262
  base=pale[[0,2,3,2,0,1,3][i]]
  for sign in (-1,1):
   # Both sides are legible, with each inscription read from right to left.
   for j,ch in enumerate(name):
    data=table['geometry'][ch];gap=.1415*(len(name)-1-2*j)
    size=sz*U(.965,1.031);dy=U(-.008,.009);dz=U(-.011,.011);angle=U(-.046,.043)
    off=len(m.v);N=len(data['v'])
    for depth in [.0307,.0315+U(.0024,.0061)]:
     for u,v in data['v']:
      m.v.append((xx+sign*depth,y+sign*(gap+dy+size*(u*cos(angle)-v*sin(angle))),z+dz+size*(u*sin(angle)+v*cos(angle))))
    for tri in data['f']:
     m.poly(tuple(off+k for k in reversed(tri)),ink)
     m.poly(tuple(off+N+k for k in tri),base)
    for a,bb in data['edges']:m.poly((off+a,off+bb,off+N+bb,off+N+a),pale[1])
   for a in (-1,1):
    for h in (-1,1):
     m.ball((xx+sign*.044,y+a*.309,z+h*.161),(.0036,.0082,.0076),metal,8,4)
   # Small patches of exposed wood and worm tracks near the lower moulding.
   for j in range(23):
    yy=y+U(-.291,.29);zz=z+U(-.149,.147)
    m.ball((xx+sign*.03142,yy,zz),(.00053,U(.003,.025),U(.0005,.0023)),pick([ink,metal]),7,4)
  o=m.finish('双面木招 · '+name,uv=False,parent=board)
  o['识读']=name;o['读向']='右起';stats.append(dict(name=name,x=xx,faces=len(m.f)))
  # Tilt together, around the eyelets in the timber. Do not displace arm or peg.
  v=board.data.vertices
  for pt in v:
   p=pt.co
   if p.z<2.543 and p.z>2.095:
    p.z+=((p.y-y)*[.019,-.032,.026,-.009,-.016,.013,-.029][i])
  for pt in o.data.vertices:pt.co.z+=((pt.co.y-y)*[.019,-.032,.026,-.009,-.016,.013,-.029][i])
 # Several canopy pole feet originally stopped just above the pavement.
 # Short stone sockets, two binding turns and a leaking gutter at each pole.
 posts=sorted([o for o in S.objects if o.name.startswith('檐下布幌')],key=lambda o:o.name)
 collars=Mesh();stone=ma['岸石 · 苔衣']
 anchor={}
 for i,post in enumerate(posts):
  verts=post.data.vertices
  for side,k in enumerate([1136,1206]):
   x,y,h=verts[k].co
   a=V((x,y+.07,.002));tip=V((x,y,h));anchor[i,side]=tip
   r=U(.071,.108)
   collars.lathe(a,[(r*1.02,0),(r,.075),(r*.83,.114),(r*.66,.124)],stone,9)
   collars.rod(a+V((0,0,.059)),a.lerp(tip,.083),.049,ma['青篾'],10,.047)
   for j in range(4):
    collars.lathe(a,[(.05,.135+.009*j),(.052,.138+.009*j),(.05,.144+.009*j)],nail,10,cap=False)
 collars.finish('棚脚 · 石窝与麻缚',uv=True)
 def fabric(name,stencil,ground,stroke):
  t=Shader('市幌 · '+name,ground,.736)
  uv=t.tex('UV');u,v,_=t.split(uv)
  # A lining lets the other side be written independently.
  back=t.add('NewGeometry').outputs['Backfacing']
  uu=t.op('ADD',u,t.op('MULTIPLY',back,t.op('SUBTRACT',1,t.op('MULTIPLY',2,u))))
  im=D.images.load(str(root/'assets/lettering'/('stencil-'+stencil+'.png')),check_existing=True)
  im.colorspace_settings.name='Non-Color'
  if not im.packed_file:im.pack()
  n=t.add('TexImage');n.image=im;n.extension='EXTEND'
  t.connect(n.inputs['Vector'],t.combine(uu,v,0))
  g=t.vec('MULTIPLY',uv,(1,2.1,1))
  dye=t.noise(g,12.6,4,.67,.27)
  f=t.noise(t.vec('MULTIPLY',g,(1,4.77,1)),72.3,3,.58,.05)
  yarn=t.img('rough_linen',g,'diff')
  salt=t.op('MULTIPLY',n.outputs['Color'],t.remap(f,.572,.709,.995,.64))
  cloth=t.mix(salt,ground,stroke)
  cloth=t.mix(1,cloth,t.remap(dye,.238,.674,.618,1.26),'MULTIPLY')
  wet=t.op('ADD',t.op('MULTIPLY',dye,.14),v)
  cloth=t.mix(1,cloth,t.remap(wet,.05,.35,.565,1),'MULTIPLY')
  t.set('Base Color',t.mix(1,cloth,t.remap(yarn,.044,.64,.62,1.313),'MULTIPLY'))
  t.set('Specular IOR Level',.158);t.set('Sheen Weight',.135)
  t.bump(yarn,.423,.0027)
  return t.m
 def sign(id,side,name,stencil,clr,stroke,thread,w,h,turn,cant,stagger):
  tip=anchor[id,side];T=V((cos(turn),sin(turn),0));N=V((T.y,-T.x,0));Z=V((0,0,1))
  base=tip-Z*.128+N*.023
  # The bamboo extends from the corner into the available air above the stall.
  c=base+T*(w*.5+.085)-Z*.028
  press=fabric(name,stencil,clr,stroke)
  edge=ma[thread];p=Mesh()
  p.rod(base-T*.117,c+T*(w*.5+.08)-Z*.007,.018,beam,11,.014)
  # An upper stay keeps the pivot clear of the cloth even at maximum billow.
  a0=tip+Z*.004;end=c+T*(w*.5+.033)
  p.tube([a0,a0.lerp(end,.38)-Z*.002,a0.lerp(end,.67)-Z*.005,end+Z*.009],.0052,nail,6)
  for j in range(4):
   loc=end-T*j*.006-Z*.005
   p.tube([loc+(Z*sin(a)+N*cos(a))*.0164 for a in arange(11)+[0]],.0032,nail,5,False)
  for n in range(7):
   t=tip-Z*(.121+.00696*n)+V((0,.004,0))
   p.tube([t+V((.041*cos(a),.043*sin(a),.004*sin(2*a))) for a in arange(14)+[0]],.0041,nail,6,False)
  for n in (-1,1):
   t=c+T*w*.447*n-Z*.0075*n
   p.tube([t-Z*.052+N*.004,t-Z*.014+N*.016,t+N*.019,t+Z*.021,t-N*.019,t-N*.012-Z*.033,t-Z*.052],.0062,nail,7)
   p.rod(t-T*.011,t+T*.014,.018,nail,9)
  p.finish('市幌 · 斜挑竿 '+name,uv=True)
  # Warp and weft have distinct scales. The top edge remains sewn to its loops.
  ox=c-Z*.049
  def pt(u,v,t):
   A=t*1.82+stagger;ph=7.4*v-2.76*t+stagger
   wave=sin(12.42*u+.31*sin(ph)+v*2.73+stagger)
   luff=sin(A-.855*v)+.41*cos(ph)+.21*sin(10.7*u+ph)
   lift=h*(.0043*sin(17*u+v*3.1)+(.0087*cos(ph+5*u)+.012*luff*luff)*v*v)
   # Ground coordinates are generated locally to minimise loss of precision.
   dx=(u-.5)*w*(.996-.013*v)+.008*sin(ph)*v+cant*v**1.71
   dz=-h*v+lift*v-.016*(1-(u*2-1)**2)-.015*(u-.5)
   dep=.009*wave*v+.004*cos(28*u-v*2.1+stagger)*v+v*(.027*wave+.063*luff)*v
   return T*dx+N*dep+Z*dz
  m=Mesh();q=[];Nu=31;Nv=47
  for r in range(Nv+1):
   for j in range(Nu+1):
    u=j/Nu;v=r/Nv
    q.append((u,v));m.v.append(tuple(pt(u,v,0)))
    if r and j:
     k=len(m.v)-1
     tint=edge if (j in (1,Nu) or r in (1,2,Nv-2,Nv-1,Nv)) else press
     m.poly((k-Nu-2,k-1,k,k-Nu-1),tint,True)
  # Yarns end at slightly different lengths, most noticeably on the windward edge.
  for k in range(83):
   u=U(.005,.995);a=U(.002,.024);d=U(-.012,.012);i=len(q)
   for v,x in [(1,u),(1+a,u+d),(1,u+.0028)]:q.append((x,v));m.v.append(tuple(pt(x,v,0)))
   m.poly((i,i+1,i+2),edge,True)
  o=m.finish('迎风布招 · '+name,pos=ox)
  uv=o.data.uv_layers.new(name='织面')
  for i,l in enumerate(o.data.loops):
   u,v=q[l.vertex_index];uv.data[i].uv=(u,1-v)
  o.shape_key_add(name='挂线')
  # Six frames between bases with smooth temporal partition of unity.
  prev=None
  for f in range(-5,151,5):
   key=o.shape_key_add(name='市风 %03d'%f)
   key.data.foreach_set('co',np.array([tuple(pt(u,v,(f-1)/24)) for u,v in q],np.float32).ravel())
   for ff,value in ((f-5,0),(f,1),(f+5,0)):
    key.value=value;key.keyframe_insert(data_path='value',frame=ff)
  o['识读']=name;o['悬挑']=tip[:]
  return dict(name=name,origin=list(ox),width=w,height=h,stencil=stencil)
 flags=[
  sign(0,1,'茶','tea','8e4230','e2c092','篷布1',.374,.587,2.437,.026,.1),
  sign(1,1,'陶器','porcelain','364b50','ead7a5','篷布1',.393,.784,2.489,-.021,1.92),
  sign(3,1,'蒸餅','dough','d8b67e','402516','篷布1',.392,.771,2.241,.025,.83),
  sign(4,1,'酒','wine','c8b589','282721','篷布6',.447,.718,2.009,.041,-1.84)]
 if 'skip' not in args:(root/'records/shops.json').write_text(json.dumps(dict(wood=stats,flags=flags,font=table['typeface'],supplement=table['supplement']),ensure_ascii=False,indent=2),encoding='utf8')
 note('SHOP LETTERS',len(stats),sum(s['faces'] for s in stats),'tri/quad',len(flags),'textiles, sockets',2*len(posts))
shopsigns()
