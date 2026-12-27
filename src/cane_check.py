def report_cane():
 parts=[o for o in D.objects['02 · 青衫伞客'].children_recursive if o.name.startswith(('掌','腕与里袖','油伞'))]
 cane=next(o for o in parts if o.name.startswith('油伞'))
 for f in (1,31,72,95,113,120,132):
  S.frame_set(f)
  for ob in parts:
   if ob==cane:continue
   T=cane.matrix_world.inverted()@ob.matrix_world
   p=T@V((0,0,.274)) if ob.name.startswith('腕') else T.translation
   if p.length<.167:note('GRIP',f,ob.name,np.round(np.array(p)*1000,2),np.round(np.array(T.to_3x3().col[2]),3))
report_cane()
