"""Maintain one rough finished surface beneath the pavilion, continuous with the bridge."""
def slate_floor():
 # Lower the old substrate below the independent courses. Do not touch the column bases.
 old=D.objects['池心榭']
 for f in old.data.polygons:
  w=old.matrix_world@f.center
  if f.area>95 and abs(w.z)<.003 and old.data.materials[f.material_index].name.startswith('楠木'):
   for vid in f.vertices:old.data.vertices[vid].co.z-=.021
   old.data.update();break
 # Cool blue-grey stone with restrained differences in dry and exposed areas.
 pavilion=D.objects['回池 · 水道与桥']; me=pavilion.data; trans=pavilion.matrix_world.copy();inv=trans.inverted()
 t=Shader('榭地 · 砂斑青灰石','635c53',.713)
 p=t.pos();x,y,z=t.split(p);q=t.noise(p,.936,5,.681,.372);fine=t.noise(p,44.4,5,.654,.407)
 a=t.noise(t.vec('MULTIPLY',p,(.772,2.68,1)),5.661,5,.638,.393)
 m=t.add('NewGeometry').outputs['Random Per Island']
 base=t.mix(t.remap(m,.04,.96,.021,.51),'5d584c','807768')
 c=t.mix(1,base,t.remap(a,.231,.66,.513,1.466),'MULTIPLY')
 s=t.mix(t.remap(q,.3,.721,.03,.616),c,'3c3c34')
 t.set('Base Color',s);t.set('Specular IOR Level',.26);t.set('Roughness',t.remap(q,.168,.778,.829,.463))
 t.bump(t.op('ADD',a,t.op('MULTIPLY',fine,.62)),.527,.00621)
 me.materials.append(t.m);idx=len(me.materials)-1
 count=0
 for f in me.polygons:
  x,y,z=trans@f.center
  if abs(x-155)<8.86 and abs(y-275)<7.17 and abs(z)<.339 and me.materials[f.material_index].name.startswith('苑囿 · 青砖'):
   f.material_index=idx;count+=1
 # Preserve paving variation but perturb the exposed corners of individual islands.
 for v in me.vertices:
  x,y,z=trans@v.co
  if abs(x-155)<8.86 and abs(y-275)<7.163 and abs(z)<.012:
   v.co=inv@V((x,y,z+.00116*sin(1.32*x+.865*y)+.00087*cos(1.247*x-2.341*y)))
 note('tea / pavilion paving',count)
 if count<200:raise RuntimeError('pavilion coordinates')
slate_floor()
