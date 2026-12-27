"""Sample the true uneven paving, including the shallow pools and joints. The
height grid is only used for bending bristles, curling wet leaves and contact QA."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
from mathutils.bvhtree import BVHTree
dst=root/'work/performance'
actor=D.objects['100 · 扫花径']
cam=D.objects['镜 · courtyard']
S.camera=cam
keep=set([actor,*actor.children_recursive,cam])
b.data.batch_remove(ids=[o for o in S.objects if o not in keep])
with D.libraries.load(str(root/'JinCheng-Rcounter.blend'),link=False,relative=False) as (a,d):
 d.objects=[n for n in a.objects if n.startswith(('丹墀 · 青石错缝','丹墀 · 土床','丹墀 · 局部浅洼','云隙东光'))]
for o in d.objects:S.collection.objects.link(o);o.hide_render=False;note('EXTRACT',o.name)
C.view_layer.update()
S.frame_set(642);g=C.evaluated_depsgraph_get()
iv=actor.matrix_world.inverted()
verts=[];polys=[]
for ob in d.objects:
 if ob.type!='MESH':continue
 v=ob.evaluated_get(g);me=v.to_mesh()
 p=np.empty(3*len(me.vertices),'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 T=np.asarray(iv@ob.matrix_world)
 q=p@T[:3,:3].T+T[:3,3]
 pass0=(abs(q[:,0])<4.2)&(abs(q[:,1])<4.1)
 off=len(verts)
 add0=[tuple(i+off for i in f.vertices) for f in me.polygons if len(p)<1000 or any(pass0[i] for i in f.vertices)]
 if add0:polys+=add0;verts.extend(q.tolist())
 v.to_mesh_clear()
bvh=BVHTree.FromPolygons(verts,polys);note('PAVING',len(verts),len(polys))
u0=-2.2;v0=-2.2;pitch=.004;xx=np.arange(1025)*pitch+u0;yy=np.arange(979)*pitch+v0
z=np.array([[bvh.ray_cast((float(x),float(y),.6),(0,0,-1),1.)[0].z for x in xx] for y in yy],dtype='f')
np.savez(dst/'floor-west.npz',u0=u0,v0=v0,pitch=pitch,z=z)
note('FLOOR',np.percentile(z,[0,1,25,50,95,100]))
br=next(o for o in actor.children if o.name.startswith('竹帚'))
arms=sorted([o for o in actor.children if o.name.startswith('掌')],key=lambda o:o.name)
for f in [628,632,641,649,651,660,674,714,730]:
 S.frame_set(f)
 R=iv@br.matrix_world
 tip=np.array([tuple(R@v.co) for v in br.data.vertices if v.co.z<.029])
 note(f,np.round(R.translation[:],3),np.percentile(tip[:,2],[0,30,50,90,100]).round(4),'left',np.round((br.matrix_world.inverted()@arms[0].matrix_world).translation[:],3))
for o in [*arms,br]:
 note(o.name,len(o.data.vertices),[m.name for m in o.data.materials],o.rotation_mode,'parent',o.parent.name)
b.ops.wm.save_as_mainfile(filepath=str(dst/'rehearsal_yard.blend'),compress=False,check_existing=False)
