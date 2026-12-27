from pathlib import Path
import sys
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
base=root/'work/triposr'
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
S.world=D.worlds.new('天光');S.world.color=(.146,.152,.167)
group('原始输出')
S.render.engine='CYCLES';gpu()
S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.cycles.samples=10;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=3
S.camera=obj('审看',D.cameras.new('等距'))
S.camera.data.type='ORTHO'
S.camera.location=(0,-6,.5);point(S.camera,(0,0,.5))
S.render.resolution_y=820;S.render.resolution_x=2040
S.camera.data.ortho_scale=1.105*S.render.resolution_x/S.render.resolution_y
light('上方',(-1.63,-3.,2.8),(0,0,.55),422.,2.63,(1.,.92,.836))
light('侧面',(2.34,-2.,1.43),(0,0,.46),218.,2.1,(.83,.905,1.))
light('后方',(.37,1.,2.17),(0,0,.62),182.,2.22,(1.,.924,.81))
for path in sys.argv[sys.argv.index('--')+1:]:
 folder=base/path
 b.ops.wm.ply_import(filepath=str(folder/'raw.ply'),import_colors='SRGB')
 ob=C.active_object
 p=np.zeros((len(ob.data.vertices),3),'f')
 ob.data.vertices.foreach_get('co',p.ravel())
 lo=p.min(0);hi=p.max(0)
 p=(p-[(hi[0]+lo[0])*.5,(hi[1]+lo[1])*.5,lo[2]])/(hi[2]-lo[2])
 verts=p[:,[1,0,2]]*[1.,-1.,1.]
 ob.data.vertices.foreach_set('co',np.ascontiguousarray(verts,'f').ravel())
 ob.data.polygons.foreach_set('use_smooth',np.ones(len(ob.data.polygons),'?'))
 ob.data.update()
 t=Shader('TripoSR · '+path,'aaaaaa',.625)
 cl=t.add('VertexColor');cl.layer_name=ob.data.color_attributes[0].name;t.set('Base Color',cl.outputs[0]);t.set('Specular IOR Level',.178)
 ob.data.materials.clear();ob.data.materials.append(t.m)
 group1=[ob]
 for j in range(3):group1.append(instance(ob,(0,0,0)))
 for ind,(o,x,az) in enumerate(zip(group1,(-.978,-.258,.315,.964),(0.,-48.,-90.,180.))):
  o.location=(x,0.,0.);o.rotation_euler.z=radians(az)
 S.render.filepath=str(folder/'views.png')
 b.ops.render.render(write_still=True)
 for q in group1:kill(q)
 note('LOOK',path)

