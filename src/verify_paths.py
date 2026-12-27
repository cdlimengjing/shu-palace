"""Check motion at all 24-Hz print instants against other walkers, hand-carried loads,
the actual two swing paths and the measured envelopes of the planting. Metres."""
from pathlib import Path
import sys,bpy as b,json,numpy as np,math,itertools
root=Path(__file__).resolve().parents[1]
read=lambda f:json.loads((root/('records/'+f+'.json')).read_bytes())
old=read('cast');inner=read('court_cast');entry=read('entry_cast');allp=old+inner+entry
objects=b.data.objects
def loc(o,fs):
 curves={c.array_index:c for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves if c.data_path=='location'}
 return np.array([[curves[i].evaluate(f) for i in range(3)] for f in fs])
def check(name,players,first,last):
 fs=range(first,last+1)
 bags=[];poses=[]
 for idx in players:
  c=allp[idx-1];o=objects[c.get('object','%02d · %s'%(idx,c['name']))]
  p=loc(o,fs)
  a=math.radians(c['direction']);s=c['scale']
  r=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])
  def add(key,center,radius,height):
   bags.append((idx,key,p+s*(np.asarray(center)@r),radius*s,height*s))
  add('人',(.0,0,.021),.286,1.525)
  if c['prop'] in ('tray','parcel'):add('手中',(.0,-.286,.837),.248,.416)
  if c['prop']=='broom':
   brush=next(x for x in o.children if x.name.startswith('竹帚'))
   add('帚',loc(brush,fs),.247,.319)
   basket=next((x for x in o.children if x.name.startswith('庭下')),None)
   if basket:add('箩',basket.location[:],.325,.325)
  poses.append(dict(id=idx,first=first,last=last,source=c['name'],points=np.round(p[::6],4).tolist()))
 if name=='entry':
  q=objects['43 · 侧廊移步']
  bags.append((43,'随员',loc(q,fs)+np.array((2.02,38.6,.0073)),.331,1.688))
 features=[t for t in read('flowerbeds') if (t['center'][1]<-90)==(name=='entry')]
 nearest=[];nearest_static=[];hard=[]
 def report(rows,a,b,dists):
  j=int(np.argmin(dists))
  if dists[j]<8.:rows.append([round(float(dists[j]),4),first+j,a,b])
 for (k,u,p,r,h),(l,v,q,t,g) in itertools.combinations(bags,2):
  if k==l:continue
  gap=np.linalg.norm((p-q)[:,:2],axis=1)-r-t
  gap[(p[:,2]>q[:,2]+g)|(q[:,2]>p[:,2]+h)]=1e5
  report(nearest,str(k)+u,str(l)+v,gap)
 for k,u,p,r,h in bags:
  for i,o in enumerate(features):
   z=1.83 if o['category']=='bed' else o['height']
   w,d=np.array(o['extent'])/2
   v=np.abs(p[:,:2]-np.array(o['center']))
   if o['category']=='pot':delta=np.linalg.norm(v,axis=1)-w-r
   else:delta=np.linalg.norm(np.maximum(v-[w,d],0),axis=1)-r
   delta[p[:,2]>=z+.051]=1e5
   report(nearest_static,str(k)+u,str(i)+o['type'],delta)
 for (i,a),(j,d) in itertools.combinations(enumerate(features),2):
  v=np.abs(np.array(a['center'])-d['center'])
  if a['category']=='pot' and d['category']=='pot':q=np.linalg.norm(v)-.5*(d['extent'][0]+a['extent'][0])
  elif a['category']=='pot' or d['category']=='pot':
   small,rect=(a,d) if a['category']=='pot' else (d,a)
   q=np.linalg.norm(np.maximum(v-np.array(rect['extent'])/2,0))-small['extent'][0]/2
  else:q=np.max(v-.5*(np.array(a['extent'])+d['extent']))
  if q<.005:hard.append([i,j,round(float(q),3),a['center'],d['center']])
 print(name,'CLOSE',sorted(nearest)[:6])
 print(name,'OBJECTS',sorted(nearest_static)[:8])
 print(name,'BED_TO_BED',hard)
 each=dict(actors=len(poses),first=first,last=last,checks=len(list(fs)),features=features,nearest=sorted(nearest)[:15],nearestStatic=sorted(nearest_static)[:15],bedOverlap=hard)
 (root/('records/'+name+'_tracks.json')).write_text(json.dumps(poses,ensure_ascii=False),encoding='utf8')
 return each
checks={'court':check('court',list(range(44,59))+[q['id'] for q in inner],481,768),'gate':check('entry',[q['id'] for q in entry],361,480)}
(root/'records/path_audit.json').write_text(json.dumps(checks,ensure_ascii=False,indent=1),encoding='utf8')
