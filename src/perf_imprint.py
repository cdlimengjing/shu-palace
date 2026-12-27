"""Uneven, rubbed paper edges and small ink titles in the west bay.
Prop texts suggest a reading room. This is not a book inventory."""
def written():
 group('33｜西次间书具')
 src0=(root/'src/poems.py').read_text('utf8')
 gazette=('華陽國志','杜工部集','文選','尚書','周易本義','史記','春秋','東坡集','詩集傳','漢書')
 nums='一二三四五六七八九十'
 ns=globals().copy()
 ns['verse']=[('卷'+nums,''.join(gazette))]
 exec('if True:\n'+src0[src0.index(' font=D.fonts.load'):src0.index(' M=Mesh();ink=mat')],ns)
 glyphs=ns['corpus']
 inks=[Shader('書根 · 鬆煙 '+str(i),c,.91).m for i,c in enumerate(('422f23','534331','634730','392d22'))]
 oldpaper=[Shader('書根 · 楮 '+str(i),c,.89).m for i,c in enumerate(('c2a983','e0c899','f5ebc9','8c7658','ad8764','957959'))]
 rng=random.Random(8261);rand=rng.uniform
 def tint(ob):
  for i,base in enumerate(list(ob.data.materials)):
   if not base or base.name.split('.')[0] not in ('宣纸绢边','书衣 · 麻','书衣 · 旧','书衣 · 青','书衣 · 褐','熟绢 · 暗花','CY | Page edges'):continue
   cloth='书衣' in base.name
   new=base.copy();ob.data.materials[i]=new
   t=Shader('',tree=new.node_tree)
   t.bs=next((v for v in t.nt.nodes if v.type=='BSDF_PRINCIPLED'),None)
   if not t.bs:continue
   sock=t.bs.inputs['Base Color']
   original=sock.links[0].from_socket if sock.is_linked else sock.default_value[:]
   pt=t.tex();grain=t.noise(t.vec('MULTIPLY',pt,(1.,1.,19.48)),49.,3.08,.617,.033)
   wrinkle=t.noise(t.vec('MULTIPLY',pt,(1.,1.,5.73)),22.3,4.822,.723,.63)
   s=t.noise(pt,8.3,3.54,.689,.47)
   attr=t.add('NewGeometry').outputs['Random Per Island']
   edge=t.mix(1.,original,t.remap(grain,.251,.742,.613,1.128),'MULTIPLY')
   edge=t.mix(1.,edge,t.remap(attr,.18,.84,.789,1.044),'MULTIPLY')
   stain=t.remap(t.op('ADD',t.op('MULTIPLY',s,.527),t.op('MULTIPLY',wrinkle,.473)),.509,.779,.0,.699,True)
   tint='3c2917' if cloth else '7e4f29'
   t.set('Base Color',t.mix(stain,edge,tint))
   t.set('Roughness',t.remap(wrinkle,.324,.752,.672,.945))
   t.bump(grain,.363,.00048,t.bs.inputs['Normal'].links[0].from_socket if t.bs.inputs['Normal'].is_linked else None)
 for item in ('架上 · 书函手卷与铜活','案头 · 墨绫线装与束卷'):
  shelf=D.objects[item];tint(shelf)
  me=shelf.data
  p=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
  leaves=Mesh();ink=Mesh();total=0;titles=0
  notes=[]
  if 'traceprint' in args:
   for face in [f for f in me.polygons if me.materials[f.material_index].name.startswith(('宣纸绢边','CY | Page edges'))][:16]:
    note('INSPECT',face.index,tuple(face.vertices),p[list(face.vertices)].round(3).tolist())
  for face in me.polygons:
   if len(face.vertices)!=4:continue
   n=min(face.vertices)
   if not tuple(face.vertices)==(n+3,n+2,n+1,n):continue
   if not me.materials[face.material_index].name.startswith(('宣纸绢边','CY | Page edges')):continue
   corners=p[n:n+8].astype(float)
   u=corners[1]-corners[0];v=corners[3]-corners[0];z=corners[4]-corners[0]
   w,d,h=[np.linalg.norm(t) for t in (u,v,z)]
   if not (.186<w<.312 and .215<d<.337 and .013<h<.039 and z[2]>.01):continue
   u/=w;v/=d
   ctr=corners.mean(0)
   if (np.max(np.abs(ctr))>5 or abs(u@v)>.01):continue
   y=round((ctr[1]+(.087 if ctr[0]<0 else .344))/.383+1.5)
   row=sum(ctr[2]>t for t in (.997,1.467,1.926,2.299))
   title=gazette[(row*3+y*2+int(ctr[0]>0))%len(gazette)] if item.startswith('架上') else ('文選' if ctr[0]>.25 else '杜工部集')
   if notes and notes[-1][0]==title:booknum=notes[-1][1]+1
   else:booknum=1
   notes.append([title,booknum])
   total+=1
   # Face looking towards the desk or towards the visitor. No flat image on a rectangular card.
   for outward in (1,-1):
    if item.startswith('案头') and outward>0:continue
    U=-outward*u;Y=outward*v;origin=ctr+Y*(d*.5);Z=np.array([0.,0.,1.])
    def P(x,t,r):return origin+x*U+t*Z+r*Y
    margin=w*.463
    # Uneven deckle, small gatherings of different stocks, and irregular edge shadows.
    nlines=rng.randint(9,17)
    for k in range(nlines):
     k0=rand(-margin,-.055);k1=rand(.057,margin)
     if k%4==0:k0=rand(-margin,margin*.3)
     if k%4==2:k1=rand(-margin*.35,margin)
     depth=rand(.00008,.00062)
     y0=(k+.5+rand(-.24,.24))*h/nlines-h*.5
     steps=tuple(np.linspace(k0,k1,9))
     r=rand(.000062,.000189)
     q=rand(0,6.28)
     edge=[P(x,y0+.00036*sin(q+45*x)+.00011*sin(191*x),depth) for x in steps]
     leaves.tube(edge,r,rng.choice(oldpaper),5,cap=True)
    if outward==-1 and h>.021 and rand(0,1)<.47:
     word=title+('卷'+nums[(booknum-1)%10] if booknum>1 else '')
     size=min(.016,h*.605);xi=rand(.048,.086)
     tone=rng.choice(inks)
     for letter in word:
      pts,tris=glyphs[letter];scaled=pts*size*rand(.934,1.044)
      xv=xi+scaled[:,0]+.043*scaled[:,1];zv=rand(-.00066,.00066)+scaled[:,1]
      a=origin+Y*.00027+xv[:,None]*U+zv[:,None]*Z
      i=len(ink.v);ink.v.extend(a.tolist())
      for tri in tris:ink.poly(tuple((tri+i).tolist()),tone)
      xi-=size*rand(.913,1.258)
     titles+=1
  assert total>=4,(total,item)
  for m,name in [(leaves,'书根 · 松紧错落'),(ink,'书根 · 手题')]:
   if m.f:
    made=m.finish(name,parent=shelf)
    made['说明']='情境陈设，用作拟景，不据蜀藩藏书目录'
  note('PAPER',item,total,titles,len(leaves.f),len(ink.f))
written()
