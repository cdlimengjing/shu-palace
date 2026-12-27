"""Measure extant placement and openings of the south front. No rendering."""
def panel_survey():
 C.view_layer.update()
 bb=[]
 for o in S.objects:
  if o.type!='MESH' or o.hide_render:continue
  if not any(x in o.name for x in ('刻字','門','格扇','额枋','菱花','承运殿','旋子','彩画','版门','槅扇','门窗','廊下','木柱','抱鼓','帘栊','雀替')):continue
  a=np.array([(o.matrix_world@V(p))[:] for p in o.bound_box])
  if not (a[:,1].min()<-7 and a[:,1].max()>-22 and a[:,0].max()>-33 and a[:,0].min()<33 and a[:,2].max()>4):continue
  v=a.min(axis=0).round(3).tolist();u=a.max(axis=0).round(3).tolist()
  n=[o.name,o.users_collection[0].name,len(o.data.vertices),v,u,[m.name if m else '' for m in o.data.materials]]
  bb.append(n)
  if '.' not in o.name:note('PANEL',*n[:5])
 def pieces(o):
  me=o.data;bm=bmesh.new();bm.from_mesh(me);allp=[]
  for v in bm.verts:v.tag=False
  for v in bm.verts:
   if v.tag:continue
   a=[v];v.tag=True
   for u in a:
    for e in u.link_edges:
     w=e.other_vert(u)
     if not w.tag:w.tag=True;a.append(w)
   pts=np.array([(o.matrix_world@u.co)[:] for u in a])
   x,y,z=(pts.max(axis=0)+pts.min(axis=0))*.5
   if not -15.99<y<-9.4 or abs(x)>17 or not 3.49<z<14.19 or abs(x)>7 and z<11.55:continue
   allp.append([len(a),me.materials[v.link_faces[0].material_index].name,np.round([x,y,z],4).tolist(),np.ptp(pts,axis=0).round(4).tolist()])
  bm.free();return allp
 info={q[0]:pieces(D.objects[q[0]]) for q in bb if len(D.objects[q[0]].data.vertices)<300000 and (q[0]=='承运殿 · 十一间' or q[0].startswith(('门窗','菱花','额枋','格扇','槅扇','帘栊','雀替','彩画 · 门钉')))}
 (root/'work/plaque_data.json').write_text(json.dumps([bb,info],ensure_ascii=False),encoding='utf8')
 note('PIECES',[(n,len(xs)) for n,xs in info.items()])
panel_survey()
