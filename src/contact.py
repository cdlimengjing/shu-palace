"""Query the rendered mesh at ground contacts rather than assuming a logical floor."""
from pathlib import Path
import bpy as b,json
from mathutils import Vector as V
from math import radians,sin,cos,hypot
root=Path(__file__).resolve().parents[1]
S=b.context.scene
D=b.data
cast=json.loads((root/'records/cast.json').read_bytes())
obs=[o for o in S.objects if o.type=='MESH' and (o.name.startswith(('层土 · 分区','路沟与道牙','丹墀 · 土床','宮垣','回池 · 水道','市面铺石','南街 · 补凿','三桥 · 错缝','丹墀 · 青石','金水河外 · 驰道','南街 · 填缝','承运殿 · 十一间','承运门','棂星门','池心榭','前殿 · 屏座','端礼门')) and not ('瓦' in o.name or '滴水' in o.name or '飞檐' in o.name))]
meshes=[(o,o.matrix_world.inverted(),o.matrix_world.copy()) for o in obs]
def ray(x,y,z):
 ans=[]
 for o,t,m in meshes:
  ok,v,n,ide=o.ray_cast(t@V((x,y,z)),t.to_3x3()@V((0,0,-1)),distance=3.0)
  if not ok:continue
  ans.append(((m@v).z,o.name))
 return max(ans,default=(-10,'void'))
step=json.loads((root/'records/steps.json').read_bytes())
log=[]
for i,item in enumerate(cast):
 n=item['name'];x,y=item['xy'];a=radians(item['direction'])
 o=D.objects.get('%02d · %s'%(i+1,n));z=o.location.z
 start=item['first'];end=item['last']
 if not item['speed']:
  cs=[(x,y,z)]
 else:
  cs=[(u,v,h) for nm,f,side,u,v,h,person in step if person==i+1 and start-.02<=f<=end+.02]
 if not cs:cs=[(x,y,z)]
 vals=[]
 for x1,y1,z1 in cs:
  # Ignore cracks narrower than the sole. Compare inclination-corrected height on the two foot edges.
  floor,ob=sorted([ray(x1+.034*cos(a)*j,y1+.034*sin(a)*j,z1+.251) for j in (-1,0,1)])[1]
  if z1-floor>.012:
   near=[ray(x1+.073*sin(a)*j,y1-.073*cos(a)*j,z1+.251) for j in [-1,1]]
   if min(v[0] for v in near)>floor+.012:floor,ob=(sum(v[0] for v in near)/2,near[0][1])
  mid,ob2=ray(x1,y1,z1+1.75)
  vals.append([round((floor-z1)*1000,2),ob,round((mid-z1)*1000,2),ob2,x1,y1])
 bad=[v for v in vals if abs(v[0])>12 or v[2]>251]
 if bad:print('CONTACT',i+1,n,len(bad),len(vals),bad[0])
 log.append(dict(number=i+1,name=n,locations=vals))
(root/'records/contacts.json').write_text(json.dumps(log,ensure_ascii=False),encoding='utf8')
print('PROBES',sum(len(z['locations']) for z in log))
