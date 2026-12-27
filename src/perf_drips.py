"""Reproject the hanging drops to the new umbrella before detachment, then solve the
change in launch velocity in world space. Keep the original weight, wind and gravity."""
def droplets():
 raw=(root/'src/paper_rain.py').read_text('utf8')
 snippet=raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')]
 ns=globals().copy();exec('if True:\n'+snippet,ns)
 world,curves=ns['at'],ns['curves']
 idx=36 if key=='side' else 2
 owner=next((o for o in S.objects if o.name.startswith('%02d · '%idx) and o.type=='EMPTY'),None)
 if not owner:return []
 cane=next(o for o in owner.children_recursive if o.name.startswith('油伞'))
 prefix='伞缘 · 放珠 '+str(idx)
 items=[o for o in S.objects if o.name.split('.')[0]==prefix]
 report=[]
 for ob in items:
  cs=curves(ob)
  if ('location',0) not in cs:continue
  t=[k.co.x for k in cs['location',0].keyframe_points]
  release=t[3]
  def position(f):return V([cs['location',i].evaluate(f) for i in range(3)])
  pos=position(release)
  q=world(cane,release).inverted()@pos
  velocity=(world(cane,release+.25)@q-world(cane,release-.25)@q)*48.
  report.append((ob,t,q,pos,velocity,[position(f) for f in t]))
 return report,cane
def refresh(payload):
 raw=(root/'src/paper_rain.py').read_text('utf8')
 ns=globals().copy()
 exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 world=ns['at']
 if not payload:return
 drops,cane=payload
 for ob,t,q,pos,before,points in drops:
  release=t[3];loc=world(cane,release)@q
  delta=(world(cane,release+.25)@q-world(cane,release-.25)@q)*48.-before
  for f,p in zip(t,points):
   origin0=world(cane,f)@q if f<=release else p+(loc-pos)+delta*((f-release)/24)
   put(ob,f,tuple(origin0))
  for ch in ns['curves'](ob).values():
   for kpt in ch.keyframe_points:kpt.interpolation='LINEAR'
 note('DRIP TRACKS',len(drops))
if key in ('market','bridge','side'):drops_cache=droplets()
run('perf_ensemble')
if key in ('market','bridge','side') and drops_cache:
 cane0=drops_cache[1]
 # The near brim tips up as the passer chooses a line around the load.
 rim_keys=([(0,-.018),(52,-.035),(87,-.047),(105,-.134),(118,-.149),(127,-.119),(136,-.092)] if key!='side' else [(239,-.038),(287,-.061),(315,-.102),(338,-.126),(363,-.075)])
 assert cane0.rotation_mode=='XYZ'
 for ch in cane0.animation_data.action.layers[0].strips[0].channelbag(cane0.animation_data.action_slot).fcurves:
  if ch.data_path=='rotation_euler' and ch.array_index==0:
   for pt in ch.keyframe_points:
    pt.co.y+=float(np.interp(pt.co.x,*zip(*rim_keys)))
   ch.update()
if key in ('market','bridge','side'):refresh(drops_cache)
