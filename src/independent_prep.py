import bpy as b, numpy as np, pathlib,sys,math,json,csv
from mathutils import Matrix as M
root=pathlib.Path(__file__).resolve().parents[1]
dst=root/'阶段交付/六代群像'
work=root/'work/cast6/ind';work.mkdir(exist_ok=True)
data=list(csv.reader((dst/'Tripo独立人物.csv').read_text('utf-8-sig').splitlines()))[1:]
for i in map(int,sys.argv[sys.argv.index('--')+1:]):
 row=data[[0,2,3,4,5,1][i]]
 file=pathlib.Path.home()/'Downloads'/(row[1].split('/')[-1]+'.glb')
 print('PREP',i,file,flush=True)
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=str(file),merge_vertices=False)
 C=b.context
 o,=[o for o in C.scene.objects if o.type=='MESH']
 print('INPUT',i,len(o.data.polygons),o.dimensions[:],[(im.name,im.size[:]) for im in b.data.images],flush=True)
 mat=M.Rotation(-math.pi/2,4,'Z')@o.matrix_world
 o.parent=None;o.matrix_world=mat;C.view_layer.update()
 C.view_layer.objects.active=o;b.ops.object.select_all(action='DESELECT');o.select_set(True)
 b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 m=o.modifiers.new('精简','DECIMATE');m.ratio=325000/len(o.data.polygons);m.use_collapse_triangulate=True
 b.ops.object.modifier_apply(modifier=m.name)
 b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.remove_doubles(threshold=.00005);b.ops.object.mode_set(mode='OBJECT')
 b.ops.object.shade_smooth()
 o.name='raw'+str(i)
 p=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',p.ravel())
 p-=np.r_[(p.max(0)[:2]+p.min(0)[:2])/2,p.min(0)[2]]
 p*=[0,1.63,1.808,1.795,1.755,1.665][i]/p.max(0)[2]
 o.data.vertices.foreach_set('co',p.ravel());o.data.update()
 print('OUTPUT',i,p.min(0),p.max(0),len(p),flush=True)
 np.save(work/f'geo{i}.npy',p)
 b.data.libraries.write(str(work/f'raw{i}.blend'),{o},fake_user=True,compress=True)
 print('DONE',i,flush=True)
