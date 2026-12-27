from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
base=D.objects['63 · 榭下奉茶']
tray=next(o for o in base.children if o.name.startswith('茶盘'))
hands=sorted([o for o in base.children if o.name.startswith('掌')],key=lambda o:o.name)
board=next(o for o in base.children if o.name.startswith('水榭 · 置茶小案'))
for ob in [*hands,tray,*tray.children,board,D.objects['面 · 榭下奉茶'],D.objects['面 · 扫花径']]:
 note(ob.name,len(ob.data.vertices),[m.name for m in ob.data.materials],[(m.name,m.type) for m in ob.modifiers],ob.data.shape_keys and list(ob.data.shape_keys.key_blocks.keys())[:8])
def pt(m):return np.array(m).round(4).tolist()
for j in [1010,1038,1058,1088,1097,1105,1113,1128]:
 S.frame_set(j)
 tr=base.matrix_world.inverted()
 note('TRAY',j,pt((tr@tray.matrix_world).translation))
 for i,o in enumerate(hands):
  Q=tray.matrix_world.inverted()@o.matrix_world
  w=np.array([tuple(Q@v.co) for v in o.data.vertices])
  if i==1:note('WRIST',pt(Q.translation),pt(Q.to_3x3()),'ext',pt(w.min(0)),pt(w.max(0)))
 if j==1088:note('WORLD',pt(base.matrix_world),pt(tray.matrix_world))
for ob in [D.objects['100 · 扫花径'],D.objects['58 · 捧卷过廊']]:
 for o in ob.children_recursive:
  if o.name.startswith(('掌','竹帚','面 · ','履')):
   note(o.name,len(o.data.vertices),list(o.data.shape_keys.key_blocks.keys())[:9] if o.data.shape_keys else '-',o.name.startswith('掌') and [m.name for m in o.data.materials])
