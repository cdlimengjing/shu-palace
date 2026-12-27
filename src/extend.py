"""Add the second unit setups to the packed core. No source collection is deleted."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
C.preferences.filepaths.save_version=0
g=(root/'src/greenery.py').read_text(encoding='utf8')
exec(g[g.index('def curveleaf'):g.index('def tree_proto')],globals())
mater=(root/'src/surfaces.py').read_text(encoding='utf8')
exec(mater[mater.index('def surface('):mater.index('def glaze(')],globals())
def mat(name,sub=None):
 return D.materials.get(name) or next((m for m in D.materials if m.name.startswith(name)),None) or (D.materials.get(sub) if sub else None)
if not 'checkonly' in args:
 run('verges')
 if (root/'src/writing_room.py').exists():run('writing_room')
 if (root/'src/poems.py').exists():run('poems')
 if (root/'src/bazaar.py').exists():run('bazaar')
 if (root/'src/ceramics.py').exists():run('ceramics')
 if (root/'src/season.py').exists():run('season')
 if (root/'src/overlap.py').exists():run('overlap')
 if (root/'src/avenue.py').exists():run('avenue')
 if (root/'src/parcel.py').exists():run('parcel')
 if (root/'src/everyday.py').exists():run('everyday')
 if (root/'src/texturelife.py').exists():run('texturelife')
 if (root/'src/dwellings.py').exists():run('dwellings')
group('32｜补拍机位')
def frame_camera(row):
 key,name,n,first,number,p,q,g,h,lens,focus,stop,setup=row
 if p is None:return
 d=D.cameras.new('取景 · '+name);d.lens=lens;d.clip_end=45000;d.clip_start=.028 if setup not in ('sky','street','park') else .066
 d.dof.use_dof=True;d.dof.aperture_fstop=stop;d.dof.aperture_blades=9
 cam=obj('镜 · '+key,d)
 prior=None
 track=[]
 for i in range(-2,n+2):
  f=first+i;v=i/(n-1);u=v-.436*v*(1-v)*(1-2*v)
  t=i/24.;A=V(p).lerp(V(q),u);B=V(g).lerp(V(h),u)
  if setup not in ['sky','street']:
   angle=(B-A).to_track_quat('-Z','Y')
   r=.008 if setup not in ('food','interior') else .0043
   A+=angle@V((.048*sin(pi*u)+r*cos(t*3.41),.021*sin(u*tau)+.64*r*sin(t*7.83),r*sin(t*2.11)))
   B+=V((.006*cos(t*1.43),.012*sin(t*1.267),.008*sin(t*1.46)))
  if key=='fruit':
   a=sqrt(.541+.458*cos(t*1.811))
   B.z+=a*.113
  if key=='stove':B.z+=.106*sin(v*pi)
  if key=='column':B.z+=.198*sin(v*pi)
  if key=='street':A.x+=.74*sin(pi*v)
  if key=='rear':A.z+=5.71*sin(pi*v)
  if key=='park':A.y+=1.63*sin(pi*v)
  if key=='terrace':A.z+=.034*sin(3.46*t)
  dist=focus if focus>0 else (B-A).length
  direction=(B-A).normalized()
  rot=direction.to_track_quat('-Z','Y').to_euler()
  if prior is not None:rot.make_compatible(prior)
  prior=rot.copy()
  put(cam,f,tuple(A),rot)
  d.dof.focus_distance=dist;d.dof.keyframe_insert(data_path='focus_distance',frame=f)
  if 0<=i<n:track.append([f,*[round(v,6) for v in [*A,*direction,lens,dist]]])
 return track
takes=json.loads((root/'records/takes.json').read_bytes())
tracks={}
for row in takes:
 if len(row)>5:tracks[row[0]]=frame_camera(row)
(root/'records/extra_cameras.json').write_text(json.dumps(tracks,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if 'probe' in args:
 C.view_layer.update()
 from mathutils.bvhtree import BVHTree
 m=D.objects['承运殿 · 十一间'];ms=m.data
 vault=BVHTree.FromPolygons([v.co for v in ms.vertices],[p.vertices[:] for p in ms.polygons])
 for x in [-10,-12,-13,-14,-15,-16,-17,-18,-19,-20]:
  print('west',x,[(y,tuple(round(v,2) for v in hit) if hit else '-',ms.materials[ms.polygons[i].material_index].name if hit else '-') for y in [-6,-4,-2,-1,0,1,3,5] for hit,_,i,dt in (vault.ray_cast(V((x,y,6.1)),V((0,0,-1)),4),)])
 print('interior',[(o.name,list(o.location)) for o in S.objects if o.type=='MESH' and o.users_collection[0].name.startswith('23')][:41])
 print('materials',[m.name for m in D.materials if ('墨' in m.name or '纸' in m.name or '绢' in m.name or '木' in m.name or '楠' in m.name or '漆' in m.name or 'CY |' in m.name)])
S.frame_set(88)
outname='work/cover.blend' if 'proof' in args else 'JinCheng-150.blend'
for f in sorted((root/'src').glob('*.py'))+[root/'records/takes.json']:
 if f.name in D.texts:D.texts.remove(D.texts[f.name])
 D.texts.load(str(f),internal=True)
note('EXTENDED',len(S.objects),'objects',sum(len(me.polygons) for me in D.meshes if me.users),'faces',len(D.materials),'materials')
b.ops.wm.save_as_mainfile(filepath=str(root/outname),compress=True,relative_remap=True)
note('Extended file',outname)
