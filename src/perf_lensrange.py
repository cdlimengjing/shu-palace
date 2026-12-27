"""Only applied to the shallow-focus insert in the pavilion.
All surfaces within 22 m, the reflected pond, the beams, fog, foreground,
sunlights and shadow casters directly around the set remain in Cycles.
Measure against the uncut framing before accepting this optimisation."""
def short_lens():
 assert key=='terrace' and 'teadetail' in args
 center=V((152.55,271.72,1.372))
 groups={o:c.name for c in D.collections for o in c.objects}
 erased=[]
 for o in S.objects:
  if o.type!='MESH' or o.hide_render:continue
  g=groups.get(o,'')[:2]
  if g in ('09','19') or o.name.startswith(('榭下','奉茗','侍茶','池心榭','回池 · ','回字水池','晨岚','天穹','雨脚','榭柱','天光','雾','茶盘','茶壶','地面','天际','榭内','庭院','水榭','静沏')):continue
  a=np.array(o.bound_box)
  T=np.array(o.matrix_world);b=a@T[:3,:3].T+T[:3,3]
  if not np.isfinite(b).all():continue
  dist=np.linalg.norm(np.maximum(np.maximum(b.min(axis=0)-np.array(center),np.array(center)-b.max(axis=0)),0.))
  if dist>max(23.,b[:,2].max()*1.04+9.):
   o.hide_render=True;erased.append(o.name)
 note('RANGE',len(erased),len(S.objects))
 # Cover the full work range in focus without additional destructive copies.
 if 'quietmotion' in args:
  for o in S.objects:
   if o.type!='MESH' or o.hide_render or not o.data.shape_keys:continue
   if o.name.startswith(('掌','通裁','里衣','杯','奉茗','腕与','衣','手','面 · ','通袖')):continue
   o.cycles.use_deform_motion=False
short_lens()
