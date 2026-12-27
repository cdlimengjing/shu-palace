"""Reflected canopy, surface detail and a fish occupy distinct depths.
Adaptation of the optical principle in cpp-3d-styles #581. Unlike the atlas
raster example, refraction and reflection see the actual Cycles scene."""
def lens_analyser():
 if 'unfiltered' in args:return
 t,old=alter(water)
 def mul(x,y):return t.op('MULTIPLY',x,y)
 def sq(x):return mul(x,x)
 def add(x,y):return t.op('ADD',x,y)
 def sub(x,y):return t.op('SUBTRACT',x,y)
 def dot(x,y):return t.vec('DOT_PRODUCT',x,y)
 def s(ray,k):return t.vec('SCALE',ray,k)
 ray=t.add('NewGeometry').outputs['Incoming']
 n=old('Normal')
 c=t.op('MINIMUM',1,t.op('MAXIMUM',.0061,dot(ray,n)))
 ct=t.op('SQRT',sub(1,mul(.562782,sub(1,sq(c)))))
 rs=sq(t.op('DIVIDE',sub(c,mul(1.333,ct)),add(c,mul(1.333,ct))))
 rp=sq(t.op('DIVIDE',sub(mul(1.333,c),ct),add(mul(1.333,c),ct)))
 # The camera basis comes from the keyed pose, including tilt. Polarisation
 # is directional and affects only reflected light at a dielectric surface.
 axis=t.add('CombineXYZ')
 amount=t.add('Value')
 for fr in [1,1006]+list(range(1008,1129,2))+[1131,1440]:
  S.frame_set(fr)
  def ease(q):
   q=min(1,max(0,q));return q*q*(3-2*q)
  u=fr-1009
  angle=pi*(.052+.438*ease((u-1)/31)+.423*ease((u-44)/39))
  coeff=(1-ease((u-52)/39)) if 1008<=fr<=1128 else 0.
  a=S.camera.matrix_world.to_3x3()@V((cos(angle),sin(angle),0))
  for ix in range(3):
   node=axis.inputs[ix];node.default_value=a[ix];node.keyframe_insert(data_path='default_value',frame=fr)
  amount.outputs[0].default_value=coeff
  amount.outputs[0].keyframe_insert(data_path='default_value',frame=fr)
 d=axis.outputs[0]
 side=t.vec('NORMALIZE',t.vec('CROSS_PRODUCT',ray,n))
 project=t.vec('NORMALIZE',t.vec('SUBTRACT',d,s(ray,dot(d,ray))))
 a=sq(dot(side,project))
 fr=add(rp,mul(sub(rs,rp),a))
 ref=t.add('BsdfRefraction');ref.inputs['IOR'].default_value=1.333
 ref.inputs['Color'].default_value=(.688,.779,.636,1)
 t.connect(ref.inputs['Normal'],n);t.connect(ref.inputs['Roughness'],mul(.48,old('Roughness')))
 spec=t.add('BsdfAnisotropic')
 spec.inputs['Color'].default_value=(.922,.964,.977,1)
 t.connect(spec.inputs['Normal'],n);t.connect(spec.inputs['Roughness'],mul(.69,old('Roughness')))
 def blend(w,u,v):
  m=t.add('MixShader')
  for j,q in enumerate((w,u,v)):t.connect(m.inputs[j],q)
  return m.outputs[0]
 glazed=blend(fr,ref.outputs[0],spec.outputs[0])
 strength=mul(amount.outputs[0],t.add('LightPath').outputs['Is Camera Ray'])
 t.connect(next(n for n in t.nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0],blend(strength,t.bs.outputs[0],glazed))
 S.frame_set(1)
lens_analyser()
group('26｜水生群落')
def shallow():
 R.seed(11458)
 m=Mesh()
 p=V((163.83,150.854+GN,-.867))
 shales=[grit('水下碎石 · '+str(i),c,.713) for i,c in enumerate(['56573c','777451','393d2b','5c523c','69644e','726858','88805b'])]
 for j in range(488):
  r=U(.0,2.81);a=U(.0,tau);q=p+V((r*cos(a),r*sin(a)*.61,U(-.06,.027)))
  if q.y<GN+149.22:continue
  rad=U(.018,.077) if j%7 else U(.086,.185)
  m.ball(q,(rad,rad*U(.59,.89),rad*U(.27,.549)),pick(shales),17,9,Euler((U(-.083,.172),U(-.12,.12),U(-pi,pi))).to_matrix())
 for j in range(31):
  q=p+V((U(-2,2),U(-1,1),.024))
  for k in range(14):
   a=k*2.427+U(-.4,.4)
   curveleaf(m,q,U(.091,.327),U(.003,.015),a,U(.29,1.29),pick(aqualily),U(-.577,.68),7,.431,.256,.11)
 # Dissolve the perfectly round silhouettes. River stones have bedding planes.
 m.v=[(x+.0023*sin(x*39.57+y*31.733+z*29.12),y+.0022*cos(x*26.3-y*18.1+z*32),z+.0033*cos(x*17.3+y*26.4)) for x,y,z in m.v]
 m.finish('苑 · 沉砂卵石与藻',uv=True)
 lamp=light('浅水 · 返照',(163.931,GN+150.794,-.265),(163.513,GN+150.542,-.613),20.77,1.76,(.943,.957,.831));lamp.visible_glossy=False;lamp.visible_transmission=False
 cluster(164.66,150.995,6,.479);lotus(164.38,151.04,1.12,.223,.921,.185)
 weed(True,164.37,150.59,.444,.281,8)
shallow()
