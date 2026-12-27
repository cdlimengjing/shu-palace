"""Bind the tunic inside the skirt, below the sash. Keep neck, collar and
shoulders unchanged, even while the woman looks down at the fruit."""
def underlap():
 who=D.objects['06 · 问价']
 jacket=next(v for v in who.children_recursive if v.name.startswith('交领'))
 skirt=next(v for v in who.children_recursive if v.name.startswith('衣裾'))
 assert len(skirt.data.vertices)==1500 and jacket.data.users==skirt.data.users==1
 def step(x):
  x=min(1.,max(0.,x));return x*x*(3-2*x)
 old=jacket.data
 tail=0
 for v in old.vertices:
  x,y,z=v.co
  if z>=.083 or v.index>=1092:continue
  # Clamp the lower three rings well behind the facing piece. This gives
  # an overlap even in the low bend with the greatest forward pitch.
  a=step((.083-z)/.078)
  v.co.x=x*(1-.264*a);v.co.y=y*(1-.292*a)
  tail+=1
 assert 180<=tail<=260,tail
 old.update()
 for key in skirt.data.shape_keys.key_blocks:
  a=np.empty((1500,3),'f');key.data.foreach_get('co',a.ravel())
  x,y,z=a.T
  t=np.clip((.073-z)/.068,0,1);t=t**2*(3-2*t)*np.exp(-((z+.024)/.126)**2)
  x*=1+.039*t;y*=1+.067*t
  key.data.foreach_set('co',a.ravel())
 for leg in who.children_recursive:
  if not leg.name.startswith('衣纹 · thigh'):continue
  assert leg.data.users==1
  for v in leg.data.vertices:
   k=1-.235*step((.236-v.co.z)/.226)
   v.co.x*=k;v.co.y*=k
  leg.data.update()
 note('TUCK',tail)
underlap()
