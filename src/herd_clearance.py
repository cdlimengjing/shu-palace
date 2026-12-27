"""Horizontal traffic envelopes evaluated at every relevant integer frame.
Their radii are conservative approximations. They do not claim mesh intersection tests."""
def check_market():
 import itertools
 closest={};crowd={};counts=collections.Counter()
 def actor_location(ob,f):
  if ob not in crowd:
   ad=ob.animation_data
   crowd[ob]={c.array_index:c for l in ad.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for c in bag.fcurves if c.data_path=='location'}
  return V(tuple(crowd[ob][i].evaluate(f) for i in range(3)))
 def dist(group,f,who,label,clear):
  counts[group]+=1
  if group not in closest or clear<closest[group]['metres']:
   closest[group]=dict(frame=f,subject=who,other=label,metres=round(clear,5))
 def box(P,x,y,rx,ry):return hypot(max(0.,abs(P.x-x)-rx),max(0.,abs(P.y-y)-ry))
 for f in range(1,363):
  step=actor_location(pony,f);man=actor_location(handler,f)
  H=[(step+V((x,0,0)),r) for x,r in [(-1.041,.169),(-.689,.211),(-.388,.286),(.053,.622),(.531,.273),(.728,.177)]]
  for tag,x,y,w,d in [('石表',13.664,-252.91,1.126,1.083),('石狮',12.47,-248.732,1.081,1.372)]:
   dist('horse-vs-marker',f,'马',tag,min(box(p,x,y,w,d)-r for p,r in H))
   dist('handler-vs-marker',f,handler.name,tag,box(man,x,y,w,d)-.272)
  dist('horse-vs-leader',f,'马',handler.name,min((p.xy-man.xy).length-r-.272 for p,r in H))
  if 241<=f<=360:
   walk=[(r['object'],actor_location(D.objects[r['object']],f),.282) for r in herd_log['background']]
   for (a,p,r),(b,q,s) in itertools.combinations(walk,2):
    dist('passers',f,a,b,(p.xy-q.xy).length-r-s)
   for who,p,r in walk:
    dist('west-traffic',f,who,'马队',min([(p.xy-q.xy).length-s-r for q,s in H]+[(p.xy-man.xy).length-r-.259]))
  if f>139:continue
  if f==1:
   cast=json.loads((root/'records/cast.json').read_bytes())[:33]
   people=[]
   for i,a in enumerate(cast,1):
    ob=D.objects.get('%02d · %s'%(i,a['name']))
    if ob is None and i==11:ob=D.objects.get('11 · 陶肆伙计')
    if ob is not None:people.append((a,ob))
   if 'edition' in args:assert len(people)==33
   ox=herd_log['motion']['ox']
   T=RZ(ox['angle']);O=V(ox['origin'])
   B=[(O+T@V((.0,0,0)),.348),(O+T@V((-.56,0,0)),.302),(O+T@V((.544,0,0)),.309),(O+T@V((.849,.0,0)),.355),(O+T@V((1.06,.0,.0)),.212)]
  chicks=[(d['label'],actor_location(D.objects[d['label']],f),.1791*d['scale']) for d in herd_log['bird']]
  for (a,p,r),(b,q,s) in itertools.combinations(chicks,2):
   dist('birds',f,a,b,(p.xy-q.xy).length-r-s)
  for row,ob in people:
   t=actor_location(ob,f);radius=.274*row['scale'];passages=[(t,radius)]
   if row['prop']=='pole':
    for side in [-1,1]:passages.append((t+RZ(radians(row['direction']))@(V((-.175,.843*side,0))*row['scale']),.274*row['scale']))
   for p,q in passages:
    for tag,xy,rad in chicks:dist('birds-vs-crowd',f,tag,ob.name,(xy.xy-p.xy).length-rad-q)
    dist('ox-vs-crowd',f,'黄牛',ob.name,min((xy.xy-p.xy).length-rad-q for xy,rad in B))
    dist('horse-vs-crowd',f,'马',ob.name,min((xy.xy-p.xy).length-rad-q for xy,rad in H))
   for xx,yy in [(28.84,-247.38),(36.124,-247.48),(49.721,-247.411),(64.951,-247.359)]:
    # Include high umbrellas over the pedestrian's forward hand.
    if row['prop']=='umbrella':
     centre=t+RZ(radians(row['direction']))@(V((.193,-.306,0))*row['scale'])
     dist('cover-vs-sign',f,ob.name,'幌',hypot(centre.x-xx,centre.y-yy)-.643*row['scale']-.224)
    if row['scale']*1.727>1.53:dist('head-vs-sign',f,ob.name,'幌',hypot(t.x-xx,t.y-yy)-.164*row['scale']-.224)
 # Diagnostic numbers are deliberately saved even when a conservative radius fails.
 herd_log['clearance']=dict(nearest=closest,tests=dict(counts),model='horizontal envelopes at each source frame, metres')
 note('MARKET ENVELOPES',sum(counts.values()),closest)
 if 'edition' in args:assert min(x['metres'] for x in closest.values())>0
check_market()
