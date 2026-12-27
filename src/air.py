def relight():
 group('09｜天光与晨雾')
 for o in list(S.objects):
  if o.type=='LIGHT':kill(o)
 S.render.engine='CYCLES';S.render.fps=24;S.frame_start=1;S.frame_end=1440
 S.render.resolution_percentage=100;S.render.use_persistent_data=True;S.render.resolution_x=3840;S.render.resolution_y=2160
 S.render.use_motion_blur=True;S.render.motion_blur_shutter=.43
 S.cycles.samples=40;S.cycles.max_bounces=6;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=3;S.cycles.transmission_bounces=4
 S.cycles.transparent_max_bounces=10;S.cycles.volume_bounces=0;S.cycles.sample_clamp_indirect=3.7
 S.cycles.use_denoising=True;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.027
 S.cycles.use_auto_tile=False
 S.render.image_settings.file_format='PNG';S.render.image_settings.compression=15;S.render.image_settings.color_mode='RGB'
 S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.06
 S.world=D.worlds.new('川西｜天青');S.world.use_nodes=True
 t=Shader('',tree=S.world.node_tree);w=t.nt.nodes.get('Background')
 env=t.add('TexEnvironment');env.image=D.images.load(str(next((root/'assets').glob('overcast_soil*/*4k.hdr'))),check_existing=True)
 v=t.tex('Generated')
 # For a cloud base around 960 m, 3.6 m/s to the northwest. The horizon stays put.
 rot=t.add('Mapping');t.connect(rot.inputs[0],v);rot.inputs['Rotation'].default_value=(0,0,-.22)
 rx,ry,rz=t.split(rot.outputs[0])
 advect=t.vec('SCALE',t.combine(t.value('frame*.000137'),t.value('-frame*.000064'),0),t.op('MAXIMUM',0,rz))
 t.connect(env.inputs[0],t.vec('ADD',rot.outputs[0],advect))
 radiance=t.vec('MINIMUM',t.vec('MULTIPLY',env.outputs['Color'],(.63,.71,.87)),(7.3,7.35,7.48))
 sky=t.mix(t.remap(rz,.0,.132,.46,0,True),radiance,(.72,.791,.867,1))
 t.connect(w.inputs[0],sky);w.inputs[1].default_value=1.05
 sun=light('云隙东光',(8,-4,4.55),(0,0,0),4.38,.087,(1,.804,.608),'SUN')
 for fr,e in [(1,2.2),(135,2.66),(245,2.93),(475,3.5),(617,4.6),(850,5.16),(1060,4.37),(1300,5.1),(1440,5.5)]:
  sun.data.energy=e;sun.data.keyframe_insert(data_path='energy',frame=fr)
 light('窗纸柔光',(4,-9.65,9),(1,-4,4),470,5.3,(1,.81,.67))
 light('廊下漫射',(-2,-8.2,8),(0,5,5),630,5.2,(.84,.91,1))
 light('格扇返照',(-5,3,9),(.3,5,5),320,3.2,(1,.69,.39))
 # Slight aerial extinction. Sky remains driven by the environment.
 S.view_layers[0].use_pass_mist=True;mist=S.world.mist_settings
 mist.start=2;mist.depth=8900;mist.falloff='LINEAR'
 S.render.film_transparent=True;S.view_layers[0].use_pass_environment=True
 nt=S.compositing_node_group
 nt.nodes.clear()
 def node(kind,x,y):
  n=nt.nodes.new(kind);n.location=(x,y);return n
 def op(kind,a,c,x,y):
  n=node('ShaderNodeMath',x,y);n.operation=kind;assign(nt,n.inputs[0],a);assign(nt,n.inputs[1],c);return n.outputs[0]
 rl=node('CompositorNodeRLayers',-950,50)
 out=node('NodeGroupOutput',550,0)
 # Subtract sky coverage before mapping the mist pass. Applying the exponential to a mixture
 # of distant sky and nearby leaves creates an extremely visible halo along their silhouettes.
 skyfraction=op('SUBTRACT',1,rl.outputs['Alpha'],-780,-345)
 fgdist=op('SUBTRACT',rl.outputs['Mist'],skyfraction,-660,-485)
 dist=op('DIVIDE',fgdist,rl.outputs['Alpha'],-530,-556)
 scale=op('MULTIPLY',op('MAXIMUM',dist,0,-450,-554),-4.19,-730,-200)
 tran=op('POWER',2.7182818,scale,-540,-200)
 haze=op('SUBTRACT',1,tran,-350,-200)
 mask=op('MULTIPLY',haze,.91,-170,-200)
 def cmix(fac,a,b,mode,x,y):
  n=node('ShaderNodeMix',x,y);n.data_type='RGBA';n.blend_type=mode
  assign(nt,n.inputs[0],fac);assign(nt,n.inputs[6],a);assign(nt,n.inputs[7],b);return n.outputs[2]
 mistc=cmix(1,rl.outputs['Alpha'],(.61,.706,.80,1),'MULTIPLY',-75,-444)
 mix=node('ShaderNodeMix',55,0);mix.data_type='RGBA'
 assign(nt,mix.inputs[0],mask);assign(nt,mix.inputs[6],rl.outputs['Image']);assign(nt,mix.inputs[7],mistc)
 note('PASSES',rl.outputs.keys())
 combined=cmix(1,mix.outputs[2],next(o for o in rl.outputs if 'env' in o.name.lower()),'ADD',310,78)
 opaque=node('CompositorNodeSetAlpha',500,75);assign(nt,opaque.inputs[0],combined);opaque.inputs['Alpha'].default_value=1
 if 'Mode' in opaque.inputs:opaque.inputs['Mode'].default_value='Replace Alpha'
 assign(nt,out.inputs[0],opaque.outputs[0])
 S.render.use_compositing=True
 gpu()
relight()
