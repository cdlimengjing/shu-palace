"""Unlink the first aerial rib proxies after their supporting massing roofs were replaced.
The originals on other buildings stay in place. Re-fit the ribs to the inset rear rooms."""
def old_ribs():
 layer=D.collections['36｜后殿瓦作与坊肆']
 retired=[];moved=0
 for o in list(layer.objects):
  if not o.name.startswith('寝殿 · 瓦垄 · '):continue
  src=o.name.split(' · ',2)[-1].split('.')[0]
  if src in ('寝殿','后寝','圜殿','存心殿','配殿'):
   retired.append(o.name);kill(o)
   continue
  if src!='礼仪庭与内外署院':continue
  me=o.data
  assert me.users==1 and o.matrix_world==Matrix.Identity(4)
  p=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',p.ravel())
  edge=np.empty((len(me.edges),2),'i');me.edges.foreach_get('vertices',edge.ravel())
  for y in [135.,282.]:
   for x in [-67.,-40.,40.,67.]:
    sel=(np.abs(p[:,0]-x)<12.556)&(np.abs(p[:,1]-y)<5.483)
    assert np.all(sel[edge[:,0]]==sel[edge[:,1]])
    scale=.407 if y==135 and abs(x)>54 else .636
    end=y+(2.541 if scale==.407 else 4.872)
    p[sel,1]=end+(p[sel,1]-(y+4.92))*scale
    p[sel,2]*=.833 if scale<.5 else .919
    moved+=int(sel.sum())
  me.vertices.foreach_set('co',p.ravel());me.update()
 note('FITTED',retired,moved)
 assert len(retired)==12 and moved>800
old_ribs()
