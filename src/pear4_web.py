import bpy as b, sys,json, numpy as np,gzip,struct
from pathlib import Path
D=b.data;S=b.context.scene;out=Path(__file__).resolve().parents[1]/'work/triposr/v4Final'
arm=D.objects['卖梨人 · 全身骨架']
objects=sorted([o for o in arm.children_recursive if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
for o in objects:print(o.name,len(o.data.vertices),[m.name for m in o.data.materials],[m.type for m in o.modifiers])
print('PACKED',[(i.name,list(i.size))for i in D.images if 'portrait' in i.name or 'profile' in i.name or 'body' in i.name])

from mathutils import Matrix
arm.matrix_world=Matrix.Identity(4)
S.frame_set(1)
b.ops.object.select_all(action='DESELECT')
arm.select_set(True)
def get(o,k):
 a=np.empty(3*len(o.data.vertices),'f');o.data.attributes[k].data.foreach_get('vector',a);return a.reshape(-1,3)
def tex(name,uv):
 im=D.images[name];w,h=im.size
 a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
 x,y=(np.clip(uv[:,:2],0,.999999)*[w,h]).astype(int).T
 return a.reshape(h,w,4)[y,x]
def mix(a,c,x):
 x=np.clip(x,0.,1.).reshape(-1,1);return a*(1.-x)+c*x
for o in objects:
 o.select_set(True)
 o.data.calc_loop_triangles()
 vv=o.data.vertices
 base=np.empty(3*len(vv),'f');vv.foreach_get('co',base);base=base.reshape(-1,3)
 rgb=np.array([m.diffuse_color[:3]for m in o.data.materials])
 color=np.tile(rgb[0],(len(vv),1))
 if len(rgb)>1:
  for p in o.data.polygons:color[list(p.vertices)]=rgb[p.material_index]
 if o.name.startswith('TripoSR'):
  fabric=tex('body.png',get(o,'裁片'))
  color=mix(get(o,'原色'),fabric[:,:3],get(o,'染布')[:,0]*np.clip((fabric[:,3]-.61)/.37,0.,1.)*.91)
 if o.name.startswith('刘记'):
  front=tex('portrait.png',get(o,'经纬 · 正'))[:,:3]
  profile=tex('profile.png',get(o,'经纬 · 侧'))[:,:3]
  side,edge,lip=get(o,'面域').T
  lid,flush,occlusion=get(o,'睑缘').T
  color=mix(mix(front,profile,side),np.array([.52,.27,.15]),edge)
  color=mix(mix(color,np.array([.17,.05,.04]),lid*.8),np.array([.37,.11,.08]),lip*.35)
  color=mix(color,np.array([.018,.009,.005]),get(o,'发缘')[:,0])
  color*=1.-.77*occlusion[:,None]
  color*=np.array([.793,.648,.55])
 if o.name.startswith(('手 · 五指','腕与衬袖')):
  color+=np.where((color[:,0]>.24)[:,None],[.052,.058,.042],[0.,0.,0.])
 if o.name.startswith('眸'):
  color=np.where((np.linalg.norm(base[:,[0,2]],axis=1)<.0059)[:,None],[.022,.012,.008],[.34,.234,.186])
 if o.name.startswith('梨摊 · 睫'):
  color[:]=[.03,.017,.013]
 ca=o.data.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
 ca.data.foreach_set('color',np.ascontiguousarray(np.c_[color,np.ones(len(vv))],dtype='f').ravel())
 o.data.color_attributes.active_color=ca
 o.data.materials.clear()
for o in arm.children_recursive:
 if o.type=='EMPTY':o.select_set(True)
S.frame_set(1);b.context.view_layer.update()
path=out/'walk.glb'
b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True,export_materials='NONE',export_vertex_color='ACTIVE',export_skins=True,export_force_sampling=True,export_frame_range=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,export_anim_slide_to_zero=True,export_morph_normal=False,export_texcoords=False,export_copyright='ShuPalace / WBDS 31C + 31S, Fukuchi et al., CC BY 4.0, adapted. doi:10.6084/m9.figshare.5722711.v6')
with path.open('rb') as src:
 src.seek(12);size,tag=struct.unpack('<II',src.read(8));r=json.loads(src.read(size))
 print('Exported',path.stat().st_size,len(r['meshes']),len(r['skins']),len(r['animations']),len(r['animations'][0]['channels']),r['meshes'][0]['primitives'][0]['attributes'])
 (out/'glb-info.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8')
