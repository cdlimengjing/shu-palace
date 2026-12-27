"""Opt-in range optimisation for the garden sets. Keep the whole camera
move and use one visibility set for the entire take. No per-frame popping.
The pond, all east-garden actors, the reflection canopy, the atmosphere
and every near shadow are carried intact. Compare to the reference frames
before conform. No changes written to the original .blend."""
def gardenview():
 import collections
 assert key in ('park','pool')
 garden=key=='park'
 c=np.array([155.,275.]) if garden else np.array([164.,256.])
 S.frame_set(1063 if garden else 1024 if 'fishtake' in args else 1081);S.camera=cam
 C.view_layer.update()
 rows=[];n=0;never=[];seen=set()
 distance_limit=next((float(v[6:]) for v in args if v.startswith('zones=')),65. if garden else 69.)
 excluded=('榭下','奉茗','侍茶','池心榭','回池 · ','回字水池','晨岚','天穹','雨脚','榭柱','天光','雾','茶盘','茶壶','地面','天际','榭内','庭院','水榭','静沏','池鱼 · ','水鸭','水禽','莲叶','光斑','盘底','泻水','檐前 · 水','池心 · ')
 labels={o:c.name for c in reversed(list(D.collections)) for o in c.objects}
 for o in S.objects:
  if o.type!='MESH' or o.hide_render:continue
  label=labels.get(o,'else')
  group=label[:3]
  box=np.array(o.bound_box);T=np.asarray(o.matrix_world)
  b0=box@T[:3,:3].T+T[:3,3]
  lo=b0.min(0);hi=b0.max(0)
  if not np.isfinite(b0).all() or np.ptp(b0)<.00001:continue
  dist=float(np.linalg.norm(np.maximum(np.maximum(lo[:2]-c,c-hi[:2]),0.)))
  far=dist>max(distance_limit,hi[2]*1.65+31.)
  protect=label.startswith(('09','19','52a','50a')) or o.name.startswith(excluded) or hi[2]>85.
  omit=bool(far and not protect)
  if 'norenderzone' in args:omit=False
  if omit:o.hide_render=True;n+=1
  if 'stillfar' in args and not protect and not omit and dist>37. and o.data.shape_keys is None and not o.animation_data and not len(o.modifiers):
   o.cycles.use_deform_motion=False
  q=len(o.data.polygons)
  copies=0 if o.data.name in seen else 1
  if not omit:seen.add(o.data.name)
  sub=max([0]+[k.render_levels for k in o.modifiers if k.type=='SUBSURF' and k.show_render])
  rows.append([label,o.name,round(dist,2),np.round(lo,2).tolist(),np.round(hi,2).tolist(),q,o.data.name,omit,q*4**sub,int(copies),[m.type for m in o.modifiers if m.show_render]])
 by=collections.defaultdict(lambda:[0,0,0,0])
 for r in rows:
  d=by[r[0]];d[0]+=1;d[1]+=int(r[7]);d[2]+=r[8]*r[9]*(not r[7]);d[3]+=r[8]*int(r[7])
 if 'tile12' in args:
  S.cycles.use_auto_tile=True;S.cycles.tile_size=1280
 if 'balanced' in args:
  S.cycles.debug_use_compact_bvh=True
 (out/'view.json').write_text(json.dumps(dict(limit=distance_limit,total=len(rows),hidden=n,groups=by,objects=rows),ensure_ascii=False),encoding='utf8')
 note('GARDEN CULL',key,distance_limit,n,len(rows),'PROMINENT',sorted(by.items(),key=lambda a:-a[1][2])[:8])
gardenview()
