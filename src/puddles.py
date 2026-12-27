"""Shallow road water. One open boundary, not a slab of coloured glass.
Surface response from a Fresnel reflection lobe, with essentially zero optical path in mm of runoff.
Apply only to the shopping street. Other stone has its own response and existing coverage."""
o=D.objects.get('南街 · 浅洼雨水')
if o and not o.data.materials[0].name.startswith('南街 · 清水薄层'):
 m=o.data.materials[0].copy()
 m.name='南街 · 清水薄层'
 o.data.materials[0]=m
 o.location.z-=.00192
 nt=m.node_tree;nodes=nt.nodes;link=nt.links.new
 old=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
 out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
 def node(k,x,y):
  n=nodes.new('ShaderNode'+k)
  n.location=(x,y)
  return n
 fres=node('Fresnel',150,410);fres.inputs['IOR'].default_value=1.333
 gloss=node('BsdfAnisotropic',150,-95)
 through=node('BsdfTransparent',150,151)
 through.inputs['Color'].default_value=(.839,.839,.805,1)
 gloss.inputs['Color'].default_value=(.972,.976,.988,1)
 link(old.inputs['Roughness'].links[0].from_socket,gloss.inputs['Roughness'])
 norm=old.inputs['Normal'].links[0].from_socket
 link(norm,gloss.inputs['Normal']);link(norm,fres.inputs['Normal'])
 mix=node('MixShader',450,330)
 link(fres.outputs[0],mix.inputs[0])
 link(through.outputs[0],mix.inputs[1]);link(gloss.outputs[0],mix.inputs[2])
 out.location=(680,360);link(mix.outputs[0],out.inputs[0])
 note('STREET WATER',o.name,m.name)
