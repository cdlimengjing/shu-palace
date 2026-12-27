"""Rebuild the water sheet at mixed sampling intervals, preserving the original
wind-driven Fourier waves. The second field physically displaces the mesh in Z.
The already-present optical filter follows the retimed low camera orientation."""
import sys,hashlib
sys.path.insert(0,str(root/'src'))
import waterfowl_clock as fowl
def real_wake():
 p=root/'records/wake.json'
 record=json.loads(p.read_bytes())
 assert record['clock']==hashlib.sha256((root/'src/waterfowl_clock.py').read_bytes()).hexdigest()
 assert record['source']==hashlib.sha256((root/'src/kelvin.cpp').read_bytes()).hexdigest()
 waterobj=D.objects['回字水池 · 随风'];mat=waterobj.data.materials[0]
 assert mat.name=='双水 · 浅影'
 ox,oy,oz=waterobj.location
 assert abs(ox-155)<.001 and abs(oy-275)<.001 and abs(oz+.25)<.001
 def axis(a,b,n,x0,x1):
  old=np.linspace(a,b,n,dtype='f');fine=np.linspace(x0,x1,467,dtype='f')
  return np.r_[old[old<x0-.026],fine,old[old>x1+.026]]
 xx,yy=np.meshgrid(axis(-32.07,32.07,410,3.5,15.5),axis(-21.09,21.09,277,-21.,-9.))
 ny,nx=xx.shape
 pos=np.stack((xx,yy,np.zeros_like(xx)),axis=2).reshape(-1,3)
 i=np.arange(nx*ny,dtype='i').reshape(ny,nx)[:-1,:-1].ravel()
 fs=np.column_stack((i,i+1,i+nx+1,i+nx))
 me=D.meshes.new('回池 · 分区采样')
 me.vertices.add(len(pos));me.vertices.foreach_set('co',pos.ravel())
 me.loops.add(fs.size);me.loops.foreach_set('vertex_index',fs.ravel())
 me.polygons.add(len(fs));me.polygons.foreach_set('loop_start',np.arange(0,fs.size,4,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype='?'));me.materials.append(mat);me.update(calc_edges=True)
 uv=me.uv_layers.new(name='水面 · 实距')
 texel=.5/record['n']
 coords=(pos[:,:2]+np.array((ox-record['x0'],oy-record['y0']),'f'))/12.+texel
 uv.data.foreach_set('uv',coords[fs.ravel()].ravel())
 waterobj.data=me
 waterobj.shape_key_add(name='平流')
 modes=[(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]
 for j,(kx,ky,amp,vel) in enumerate(modes):
  a=xx*kx+yy*ky+.37*np.sin(xx*2+yy*.6+j*.42)
  for i,fn in enumerate([np.sin,np.cos]):
   k=waterobj.shape_key_add(name='微风 %d·%d'%(j,i));k.slider_min=-1
   pos[:,2]=(fn(a)*amp).ravel()
   k.data.foreach_set('co',pos.ravel());drive(k,'value',('cos' if i==0 else 'sin')+'(frame*%.8f)'%(vel/24))
 image=D.images.load(str(root/'water/wakes/Q0001.png'),check_existing=True)
 image.source='SEQUENCE';image.colorspace_settings.name='Non-Color';image.filepath='//water/wakes/Q0001.png'
 tex=D.textures.new('漪 · 逐帧水位',type='IMAGE')
 tex.image=image;tex.extension='EXTEND'
 if hasattr(tex,'use_mipmap'):tex.use_mipmap=False
 if hasattr(tex,'use_interpolation'):tex.use_interpolation=True
 user=tex.image_user;user.frame_start=record['first'];user.frame_duration=record['count']
 user.use_cyclic=False;user.use_auto_refresh=True
 mod=waterobj.modifiers.new('双凫 · 尾波','DISPLACE')
 mod.texture=tex;mod.texture_coords='UV';mod.uv_layer=uv.name
 mod.mid_level=record['center'];mod.strength=record['strength'];mod.direction='Z'
 waterobj.cycles.use_deform_motion=False
 note('LAGRANGIAN',len(pos),len(fs),image.filepath)
 # Confirm both position and scale of the wake on evaluated frames, against
 # the C++ field. This catches flipped images, clamped channels or stale sequences.
 raw=np.memmap(root/'work/wakes.f32',mode='r',dtype='<f4',shape=(256,512,512))
 report=[]
 xx0=xx.ravel();yy0=yy.ravel();sample=(xx0>4.)&(xx0<15.)&(yy0>-20.6)&(yy0< -10.)
 x=xx0[sample];y=yy0[sample];u=(x-3.5)*512./12.;v=(y+21.)*512./12.
 ix=u.astype('i');iy=v.astype('i')
 for fr in [1016,1065,1104,1203]:
  S.frame_set(fr)
  ob=waterobj.evaluated_get(C.evaluated_depsgraph_get())
  m=ob.to_mesh()
  actual=np.empty_like(pos);m.vertices.foreach_get('co',actual.ravel())
  ob.to_mesh_clear()
  wind=sum(amp*np.sin(x*kx+y*ky+.37*np.sin(x*2+y*.6+j*.42)+vel*fr/24) for j,(kx,ky,amp,vel) in enumerate(modes))
  d=actual[sample,2]-wind
  a=raw[fr-1001]
  ideal=sum(a[iy+j,ix+i]*(1-np.abs(u-ix-i))*(1-np.abs(v-iy-j)) for j in [0,1] for i in [0,1])*.74
  err=d-ideal
  row=[fr,round(float(np.corrcoef(d,ideal)[0,1]),5),round(float(1000*d.min()),4),round(float(1000*d.max()),4),round(float(1e3*np.sqrt(np.mean(err*err))),5),round(float(1e3*np.max(abs(err))),5)]
  note('EVALUATED WATER',row)
  report.append(row)
 assert all(v[1]>.976 and v[4]<.14 for v in report),report
 if 'edition' in args and 'skip' not in args:(root/'records/wake_check.json').write_text(json.dumps(dict(fields=['sourceFrame','pearson','minActual_mm','maxActual_mm','rmsError_mm','maximumError_mm'],data=report),indent=1),encoding='utf8')
def pond_camera():
 cam=D.objects['10｜回池芙蓉']
 md=cam.data
 path=[];md.dof.aperture_fstop=5.71
 mat=D.materials['双水 · 浅影'];nt=mat.node_tree
 cb=nt.animation_data.action.layers[0].strips[0].channelbag(nt.animation_data.action_slot)
 names={fc.data_path.split('"')[1] for fc in cb.fcurves if fc.data_path.startswith('nodes[')}
 axes=[n for n in nt.nodes if n.type=='COMBXYZ' and n.name in names]
 values=[n for n in nt.nodes if n.type=='VALUE' and n.name in names]
 assert len(axes)==len(values)==1,(axes,values,names)
 for fr in range(1007,1131):
  x,y,z,u,v,w,lens,focus=fowl.camera((fr-1009)/24.)
  rot=V((u,v,w)).to_track_quat('-Z','Y')
  put(cam,fr,(x,y,z),rot.to_euler())
  md.lens=lens;md.dof.focus_distance=focus
  md.keyframe_insert(data_path='lens',frame=fr);md.dof.keyframe_insert(data_path='focus_distance',frame=fr)
  alpha=pi*(.061+.435*fowl.eased((fr-1007)/21)+.424*fowl.eased((fr-1038)/38))
  a=rot@V((cos(alpha),sin(alpha),0))
  for j in range(3):
   node=axes[0].inputs[j];node.default_value=a[j];node.keyframe_insert(data_path='default_value',frame=fr)
  node=values[0].outputs[0]
  node.default_value=(1-fowl.eased((fr-1031)/26)) if 1008<=fr<=1128 else 0.
  node.keyframe_insert(data_path='default_value',frame=fr)
  if 1009<=fr<=1128:path.append([fr]+[round(k,7) for k in (x,y,z,u,v,w,lens,focus)])
 if 'edition' in args and 'skip' not in args:
  p=root/'records/cameras.json';data=json.loads(p.read_bytes())
  for j,v in enumerate(data):
   if 1009<=v[0]<=1128:data[j]=path[v[0]-1009]
  p.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
  (root/'records/pond_camera.json').write_text(json.dumps(path,ensure_ascii=False,indent=1),encoding='utf8')
 note('CAMERA',len(path))
real_wake()
pond_camera()
