"""A prop anthology on a sloped, ruled spread. Du Fu's Chengdu poems are public domain.
Generate the ink as triangulated relief. No external font required in the saved file.
Title, poem, words and placement illustrate a possible reading, not a documented inventory."""
def book_ink():
 group('33｜西次间书具')
 verse=[
 ('堂成','背郭堂成蔭白茅緣江路熟俯青郊榿林礙日吟風葉籠竹和煙滴露梢暫止飛烏將數子頻來語燕定新巢旁人錯比揚雄宅懶惰無心作解嘲'),
 ('江村','清江一曲抱村流長夏江村事事幽自去自來堂上燕相親相近水中鷗老妻畫紙為棋局稚子敲針作釣鉤多病所須惟藥物微軀此外更何求'),
 ('客至','舍南舍北皆春水但見群鷗日日來花徑不曾緣客掃蓬門今始為君開盤飧市遠無兼味樽酒家貧只舊醅肯與鄰翁相對飲隔籬呼取盡餘杯'),
 ('南鄰','錦里先生烏角巾園收芋栗未全貧慣看賓客兒童喜得食階除鳥雀馴秋水纔深四五尺野航恰受兩三人白沙翠竹江村暮相送柴門月色新')]
 assert all(len(t)==56 for k,t in verse)
 # System Kai type is converted to an illustration in memory. No font bytes are distributed.
 font=D.fonts.load(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/simkai.ttf'))
 chars=sorted(set(''.join(''.join(p) for p in verse)))
 curve=D.curves.new('书页 · 活字临时稿','FONT');curve.font=font;curve.resolution_u=3
 curve.body=''.join(chars)
 ob=obj('曲线临时稿',curve);C.view_layer.update()
 # Bake once. Wide characters use one em advance. Keep the glyph outlines planar.
 mesh=D.meshes.new_from_object(ob.evaluated_get(C.evaluated_depsgraph_get()))
 mesh.calc_loop_triangles()
 verts=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',verts.ravel())
 tri=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',tri.ravel())
 size=(float(verts[:,0].max())+float(verts[:,0].min()))/len(chars)
 centers=verts[tri][:,:,0].mean(1)
 index=np.floor(centers/size).astype(int)
 corpus={}
 for j,ch in enumerate(chars):
  t=tri[index==j]
  if not len(t):raise ValueError('Kai character '+ch)
  ind,faces=np.unique(t,return_inverse=True)
  points=verts[ind].astype(float)
  points-=.5*(points.min(0)+points.max(0))
  points/=size
  corpus[ch]=(points,faces.reshape(-1,3))
 kill(ob);D.meshes.remove(mesh);D.curves.remove(curve);D.fonts.remove(font)
 M=Mesh();ink=mat('油松烟','墨池')
 R.seed(892518)
 z=3.362+.855
 for j,(title,poem) in enumerate(verse):
  sign=-1 if j<2 else 1
  for line,string in enumerate([title]+[poem[k:k+14] for k in range(0,56,14)]):
   slot=(j%2)*5+line
   i=10-slot if sign<0 else slot+1
   for row,ch in enumerate(string):
    x=-18.405+sign*(i+.5)*.237/12+U(-.00032,.00034)
    y=-2.145+.025+(row-6.5)*.01684+U(-.00019,.00019)
    if line==0:y+=.0326
    v,face=corpus[ch];k=len(M.v)
    xx=x-v[:,0]*.015;yy=y-v[:,1]*.015
    frac=(xx+18.405)*sign/.237
    local=(yy+2.145-.025)/.147
    a=i/12;b1=(i+1)/12
    curved=lambda t:z+.023+.018*sin(pi*(t+.091))+.0028*t
    def height(u):return .00036*sin(3.3*u+i*.26)
    # Match actual flat triangles of the paper, not a smooth approximation below it.
    zz=curved(a)+(frac-a)*12*(curved(b1)-curved(a))+height(-1)+.5*(local+1)*(height(1)-height(-1))+.000192
    M.v.extend(zip(xx,yy,zz))
    for p0,p1,p2 in face:M.poly((int(k+p0),int(k+p1),int(k+p2)),ink)
 obj0=M.finish('书阁 · 杜诗四首')
 obj0['诗篇']='　'.join([a for a,v in verse])
 (root/'records/verses.json').write_text(json.dumps(verse,ensure_ascii=False),encoding='utf8')
 note('Poems',len(chars),len(M.v),len(M.f),size)
book_ink()
