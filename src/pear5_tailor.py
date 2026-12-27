"""Alter the physical TripoSR mesh. The input A-pose remains on disk."""
from mathutils.bvhtree import BVHTree
def garment():
 global cloth,p,tree,axes
 b.ops.wm.ply_import(filepath=str(base/'body-94-352/raw.ply'),import_colors='SRGB')
 tmp=C.active_object
 v=getpts(tmp).astype(float)
 v=v[:,[1,0,2]]*np.array([1.,-1.,1.])
 v*=1.742/np.ptp(v[:,2]);v[:,2]-=v[:,2].min();v[:,0]-=.5*(v[:,0].min()+v[:,0].max());v[:,1]+=.356
 x,y,z=v.T;a=abs(x);sg=np.sign(x)
 ix=np.empty(len(tmp.data.polygons)*3,'i');tmp.data.polygons.foreach_get('vertices',ix);ix=ix.reshape(-1,3)
 rgb=np.empty(len(v)*4,'f');tmp.data.color_attributes[0].data.foreach_get('color',rgb);rgb=rgb.reshape(-1,4)[:,:3]
 kill(tmp)
 # Separate the neck and hands at plain oblique cuffs. Retain the
 # measured garment, hem, sash, sleeves, shoes and trouser surfaces.
 span=.842*(.889-z)+.54*(a-.458)
 sleeve=smooth(a,.202,.27)*smooth(z,.72,.83)
 kill_v=(z>1.468)|((a>.349)&(span>-.036))
 ix=ix[~kill_v[ix].any(axis=1)]
 live=np.unique(ix.ravel());ix=np.searchsorted(live,ix)
 # Tailor excessive depth and leaning from the single-view prediction.
 armx=smooth(a+.45*(z-1.10),.178,.338)*smooth(z,.727,.82)*smooth(a,.107,.223)
 center=np.interp(z,[0.,.11,.22,.46,.62,.822,1.19,1.34,1.454],[-.031,-.024,-.009,-.007,.003,.026,.041,.046,.023])
 center=center*(1-armx)+armx*np.interp(z,[.8,.89,1.1,1.32],[-.039,-.019,.044,.058])
 sc=np.interp(z,[0,.103,.188,.35,.55,.658,.72,1.1,1.37,1.52],[1.,1.,.844,.825,.784,.708,.708,.789,.744,.732])
 depth=(y-center)*sc+armx*(.027-.05*smooth(a,.308,.461))
 depth+=.029*smooth(-y,.042,.121)*smooth(z,.624,.76)*smooth(z,1.18,.97)*gauss((x+.094)/.073)
 sag=smooth(z,.841,.641)*smooth(z,.608,.651)
 narrow=smooth(z,.602,.43)*smooth(z,.102,.22)
 px=x*(.931+.069*smooth(a,.184,.324)+.038*smooth(z,.73,.60))
 px-=.015*sg*smooth(a,.128,.213)*smooth(z,.9,.643)*smooth(z,.548,.64)
 px-=.117*narrow*(x-.126*sg)
 px+=.0052*sg*smooth(z,.29,.097)
 # Remove a mild leg-length error. A partly flat shoe underside is more
 # useful for ground contact than the original rounded neural surface.
 pz=z.copy()
 bottom=np.interp(z,[0.,.014,.027,.05,.101,.149],[.001,.002,.021,.047,.097,.149])
 pz=np.where(z<.149,bottom,pz)
 pz+=sag*(.0047*np.sin(x*34.+y*4.86)+.0031*np.cos(x*56.-2.9*y))
 pz-=.009*armx*smooth(a,.21,.349)
 # Roll the cut edge inward under the collar. The original stair-step
 # edge is concealed entirely inside the neck rather than by a flap.
 fneck=smooth(z,1.385,1.464)
 px*=1.-.604*fneck
 depth=depth*(1.-.634*fneck)-.009*fneck
 pz-=.016*fneck
 # Gather each original sleeve onto the actual forearm, so its opening
 # and the hand occupy the same plane even in mid swing.
 k0=smooth(span,-.156,-.034)*smooth(a,.304,.375)
 dx=a-.46;dz=z-.888
 wd=.846*dx+.534*dz
 dep=(y-np.interp(z,[.857,.901,1.08],[-.038,-.014,.042]))*.831
 radial=np.hypot(wd,dep)
 rr0=1.+smooth(span,-.114,-.04)*(.053/np.maximum(radial,.00001)-1.)
 fold=.0026*np.sin((span+.02)*159.)*smooth(span,-.185,-.11)
 rr0+=fold/.054
 px=(1-k0)*px+k0*sg*(.46+.846*wd*rr0+.534*span)
 depth=(1-k0)*depth+k0*(-.011-.116*span+dep*rr0)
 pz=(1-k0)*pz+k0*(.888+.534*wd*rr0-.846*span)
 # Relax sleeve compression folds across the inside of both elbows.
 folds=.0048*np.sin(107*span+27*dep+15*wd+sg+1.62*np.cos(34*span+sg))*np.exp(-((span+.229)/.109)**2)*armx
 depth+=folds*np.tanh(31*dep)
 px+=.83*sg*folds*np.tanh(wd*39)
 pz+=.53*folds*np.tanh(wd*39)
 pz-=.042*smooth(a,.066,.213)*smooth(z,1.169,1.36)
 px-=.010*np.sign(px)*smooth(a,.123,.22)*smooth(z,1.16,1.324)
 depth-=.012*armx*smooth(z,1.156,1.29)
 # Reduce excess volume along sleeves, taper to original at wrist seam.
 tay=.157*armx*smooth(span,-.121,-.207)*smooth(z,1.356,1.232)
 depth-=tay*(depth-.015)
 px-=.846*tay*sg*wd
 pz-=.534*tay*wd
 # Compress the belly and pick out long folds where the sash draws in linen.
 gather=smooth(z,.635,.72)*smooth(z,1.321,1.20)*(1.-armx)
 lines=.0052*np.sin(92*px+6*z+1.01*np.sin(22*z+sg))+.0024*np.cos(163*px+10*z)
 depth+=gather*(lines*np.tanh(depth*25)-depth*.058)
 px+=gather*lines*np.tanh(px*13)*.61
 p=np.stack([px,depth,pz],1)[live]
 ia,ib,ic=ix.T;u0=np.r_[ia,ib,ic,ib,ic,ia];v0=np.r_[ib,ic,ia,ia,ib,ic];cnt=np.bincount(u0)
 fade0=(smooth(p[:,2],1.103,1.161)*smooth(p[:,2],1.368,1.245)*smooth(abs(p[:,0]),.084,.124)*smooth(abs(p[:,0]),.26,.196))[:,None]
 for it in range(16):
  avg=np.stack([np.bincount(u0,p[v0,k])/cnt for k in range(3)],axis=1)
  p+=.74*fade0*(avg-p)
 # Transfer the unposed cloth weave by registered material coordinates.
 # Only the camera-facing cloth receives fabric details from the cutout.
 # The rear is dyed linen; a printed duplicate rear lapel is suppressed.
 uvx=508.+np.interp(z,[.0,.07,.155,.31,.52,.658,.9,1.24,1.394,1.53],[836.,805.,816.,836.,844.,812.,823.,815.,848.,853.])*x
 uvy=np.interp(z,[0.,.055,.114,.166,.286,.477,.631,.655,.808,.941,1.029,1.162,1.316,1.45,1.742],[1517.,1478.,1438.,1389.,1278.,1107.,976.,947.,820.,712.,641.,522.,397.,267.,14.])
 uvy=(1-armx)*uvy+armx*(1518.-864.*z)
 uv=np.c_[uvx/1024.,1.-uvy/1536.,np.zeros(len(v))]
 f=smooth(-depth,.008,.075)
 cuff=smooth(span,-.054,-.032)*armx
 waist=smooth(z,.915,.951)*(1.-smooth(z,1.019,1.044))*(1-armx)*smooth(a,.28,.218)
 band=smooth(z,.088,.116)*smooth(z,.205,.168)
 sole=smooth(pz,.028,.012)
 clotharea=smooth(z,.632,.663)
 area=clotharea*(1.-cuff)
 skin_top=gauss(x/.047)*smooth(z,1.342,1.415)
 # Preserve albedo variation on fabric, not the skin color of the
 # predicted head or the projected edges of the original sleeves.
 fade=f*(1.-skin_top)*smooth(z,.098,.173)*(1-.42*armx)*(1-.23*waist)
 fade*=1.-smooth(-x,.024,.052)*smooth(-x,.235,.201)*smooth(z,.65,.735)*smooth(z,1.001,.949)*(1-armx)
 fade*=1.-smooth(span,-.152,-.063)*armx
 dye=rgb*np.array([1.13,1.148,1.13])
 def blend(a,c,q):return a*(1-q[:,None])+np.asarray(c)*q[:,None]
 frontfold=gauss((x-(z-1.322)*.681)/.043)*smooth(-depth,.035,.109)*smooth(z,1.033,1.12)
 dye=blend(dye,col('b29572')[:3],area*.54)
 dye=blend(dye,col('ab8e6d')[:3],armx*.49)
 dye=blend(dye,col('ad8d68')[:3],smooth(-x,.028,.061)*smooth(-x,.235,.201)*smooth(z,.65,.735)*smooth(z,.948,.919)*(1-armx)*.89)
 dye=blend(dye,col('594335')[:3],cuff*.96)
 dye=blend(dye,col('ddc4a0')[:3],smooth(z,1.332,1.412)*smooth(.13-a,.00,.079))
 dye=blend(dye,col('48372e')[:3],waist*.978)
 dye=blend(dye,col('485155')[:3],(1.-clotharea)*.81)
 dye=blend(dye,col('62584a')[:3],band*.927)
 dye=blend(dye,col('302622')[:3],smooth(z,.127,.071)*.944)
 dye=blend(dye,col('9e8665')[:3],sole)
 # Pigment variation follows the original folds but the garment is plant blue.
 dye_mask=area*(1.-waist)
 dye_mask*=1.-smooth(z,1.303,1.39)*smooth(a,.079,.034)
 dye=blend(dye,col('40565a')[:3]*np.clip((.46+1.51*dye[:,0])[:,None],.42,1.48),dye_mask*.986)
 fade*=1.-dye_mask*.966
 t=Shader('商衣 · 麻布旧染','49626a',.706)
 def attr(n):
  at=t.add('Attribute');at.attribute_name=n;return at.outputs['Vector']
 im=D.images.load(str(base/'body.png'),check_existing=True)
 im.pack()
 tx=t.add('TexImage');tx.image=im;tx.interpolation='Cubic';tx.extension='EXTEND'
 t.connect(tx.inputs['Vector'],attr('裁片'))
 w0,_,_=t.split(attr('染布'))
 mul=lambda a,q:t.op('MULTIPLY',a,q)
 add=lambda a,q:t.op('ADD',a,q)
 pigment=t.mix(mul(w0,t.remap(tx.outputs['Alpha'],.61,.98,0.,.91,True)),attr('原色'),tx.outputs['Color'])
 pos=attr('定型')
 lightness=t.noise(pos,14.,4.6,.624,.57)
 weave0=t.noise(t.vec('MULTIPLY',pos,(1.,1.,2.65)),472.,3.51,.624,.25)
 grain=t.noise(pos,844.,2.8,.63,.24)
 pigment=t.mix(1.,pigment,t.remap(lightness,.232,.786,.548,1.31),'MULTIPLY')
 pigment=t.mix(1.,pigment,t.remap(weave0,.265,.75,.688,1.177),'MULTIPLY')
 # Map the linen in rest space to keep weave fixed during deformation.
 linen_tex=t.add('TexImage')
 linen_tex.image=D.images.load(str(root/'assets/rough_linen/rough_linen_disp_2k.jpg'),check_existing=True)
 linen_tex.image.colorspace_settings.name='Non-Color';linen_tex.image.pack()
 linen_tex.projection='BOX';linen_tex.projection_blend=.28
 t.connect(linen_tex.inputs['Vector'],t.vec('MULTIPLY',pos,(3.8,3.8,3.8)))
 fiber=linen_tex.outputs['Color']
 wash=t.noise(t.vec('MULTIPLY',pos,(1.5,1.4,1.05)),55.,4.7,.72,.126)
 pigment=t.mix(1.,pigment,t.remap(wash,.24,.769,.648,1.34),'MULTIPLY')
 pigment=t.mix(.85,pigment,t.remap(fiber,.19,.81,.61,1.27),'MULTIPLY')
 # Damp shoulders and splash-darkened gaiters, deliberately patchy at the edges.
 _,_,elevation=t.split(pos)
 mask=t.remap(add(elevation,mul(wash,.065)),1.294,1.435,0.,.61,True)
 mask=add(mask,t.remap(add(elevation,mul(wash,.074)),.088,.214,.92,0.,True))
 wet=mul(mask,t.remap(lightness,.26,.68,.11,1.,True))
 pigment=t.mix(wet,pigment,(.53,.61,.64,1.),'MULTIPLY')
 t.set('Base Color',pigment);t.set('Roughness',t.op('SUBTRACT',t.remap(lightness,.21,.766,.581,.847),mul(.23,wet)))
 t.set('Specular IOR Level',.142);t.set('Sheen Weight',.095)
 t.bump(add(add(mul(weave0,.42),mul(grain,.29)),mul(fiber,.84)),.64,.00094)
 cloth=meshobj('TripoSR · 交领衫裤与布鞋',p.tolist(),ix.tolist(),[t.m],smooth=True)
 cloth['来源']='VAST-AI-Research/TripoSR · body-94-352 · 0.94/352 · 独立分指及脸部'
 av(cloth,'裁片',uv[live]);av(cloth,'染布',np.c_[fade,area,band][live]);av(cloth,'原色',dye[live]);av(cloth,'定型',p)
 # Skin envelopes. At the armpit maintain a narrow transition at the fold.
 armwt=smooth(a,.157+.032*smooth(z,1.162,1.09),.253+.017*smooth(z,1.18,1.075))*smooth(z,.707,.903)
 armwt*=smooth(a,.111+.052*smooth(z,1.29,1.19),.224)*smooth(a+.426*(z-1.136),.081,.202)
 armwt=np.maximum(armwt,armx*.94)
 armwt=np.where((a>.263)&(z>.815),1.,armwt)
 elbow=smooth(.846*(1.106-z)+.534*(a-.332),-.099,.085)
 knee=smooth(z,.598,.392)
 foot=smooth(z,.175,.094)
 leg=smooth(z,.869,.621)
 hem=smooth(z,.877,.62)*smooth(z,.613,.645)
 rw=smooth(x,-.084,.084)
 chest=smooth(z,.89,1.235)
 weights={'Hips':(1.-chest)*(1.-leg)*(1.-armwt),'Spine':chest*(1.-armwt)}
 upper=smooth(z,1.063,1.24)
 weights['Chest']=weights['Spine']*upper
 weights['Spine']*=1-upper
 for s in (-1,1):
  d=side(s)
  limb=(rw if s==1 else 1.-rw)*leg*(1-armwt)
  weights['Thigh'+d]=limb*(1.-knee)
  weights['Shin'+d]=limb*knee*(1.-foot)
  weights['Foot'+d]=limb*knee*foot
  weights['UpperArm'+d]=armwt*(sg==s)*(1.-elbow)
  weights['Forearm'+d]=armwt*(sg==s)*elbow
  influence=(sg==s)*smooth(a,.069,.175)*smooth(z,1.21,1.318)*smooth(a,.292,.203)
  ww=weights['UpperArm'+d]*influence*.69
  wc=weights['Chest']*influence*.54
  weights['UpperArm'+d]-=ww;weights['Chest']-=wc
  weights['Clavicle'+d]=ww+wc
 assert np.max(abs(sum(weights.values())[live]-1.))<1e-4
 skin_to(cloth,{n:v[live] for n,v in weights.items()})
 cloth.shape_key_add(name='裁衣基准')
 # Secondary hem mobility, left and right delayed, with an extra central
 # pleat where a step would otherwise shear the skirt between both legs.
 for sign in (-1,1):
  k=cloth.shape_key_add(name='随步 · '+side(sign),from_mix=False)
  w0=smooth(z,.922,.652)*smooth(z,.617,.652)*smooth(sg*sign,.0,1.)*smooth(a,.0,.119)*smooth(a,.298,.224)
  w0*=1.-armwt
  delta=np.stack([sg*(.005+.007*np.sin(56.*x)),.025+.007*np.sin(x*53.9),.006+.008*np.cos(33.*x)],axis=1)
  k.slider_min=-1.24;k.slider_max=1.24
  k.data.foreach_set('co',np.ascontiguousarray(p+(delta*w0[:,None])[live],'f').ravel())
 breathe=cloth.shape_key_add(name='胸廓 · 吸气',from_mix=False)
 xx,yy,zz=p.T
 rib=gauss((zz-1.228)/.112)*smooth(abs(xx),.235,.133)
 breathe.data.foreach_set('co',np.ascontiguousarray(p+np.c_[xx*.019,yy*.027,.0026*np.ones_like(xx)]*rib[:,None],'f').ravel())
 # Elbow compression and lagging hanging folds, restricted to upper forearm.
 for sign in (-1,1):
  ax=xx*sign
  mid=.87*(1.105-zz)+.503*(ax-.326)
  radial=(ax-.326)*.87+(zz-1.105)*.503
  theta=np.arctan2(yy-.012,radial)
  edge=smooth(ax,.173,.25)*smooth(zz,.841,.962)*(1-smooth(zz,1.214,1.3))
  env=gauss((mid-.019)/.108)*edge
  bunch=cloth.shape_key_add(name='曲肘 · '+side(sign),from_mix=False)
  depth=(.0057*np.sin(107*mid+2.6*np.cos(theta)+sign*.5)+.0035*np.cos(187*mid+1.6*theta))*env
  radial3=np.column_stack([.87*sign*np.cos(theta),np.sin(theta),.503*np.cos(theta)])
  bunch.data.foreach_set('co',np.ascontiguousarray(p+radial3*depth[:,None],'f').ravel())
  hang=cloth.shape_key_add(name='袖底 · '+side(sign),from_mix=False)
  drop=smooth(-yy,.002,.07)*edge*gauss((mid-.105)/.128)
  hang.data.foreach_set('co',np.ascontiguousarray(p+np.c_[sign*.005*drop,-.011*drop,-.008*drop],'f').ravel())
  for f in range(-1,147):
   lift=(sm(f,100,118)-.62*sm(f,128,149)) if sign<0 else 0
   bunch.value=.28+.175*sign*sin(.218*f+.8)*(1-sm(f,79,107))+.66*lift
   hang.value=.29+.21*sign*sin(.218*f-.26)*(1-sm(f,84,108))+.62*lift
   for key in [hang,bunch]:key.keyframe_insert(data_path='value',frame=f)
 pol=cloth.modifiers.new('袖折 · 细分','SUBSURF');pol.levels=0;pol.render_levels=1
 tree=BVHTree.FromPolygons(p.tolist(),ix.tolist(),all_triangles=True)
 note('RETAINED',len(p),len(ix))
garment()

brown=weave('赭边 · 粗麻','202928','414942')
ivory=weave('里层 · 本白','ac9472','f6e1ba')
taupe=weave('腰带 · 竹褐','321e17','70412c')
pale=weave('缠腿 · 旧棉','675641','957f62')
linen=weave('粗麻 · 背衬','83684b','c4a785')
shoe=weave('纳底 · 灰黄','675439','bca782')
sole=weave('草履 · 深布','231915','453630')
thread=weave('线 · 旧棉','837152','d7c19a')
def verticals():
 # A real overlapping strip along the two turns of the neck.
 def front(x,z):
  hit=tree.ray_cast(V((x,-.44,z)),V((0.,1.,0.)),.57)[0]
  return hit.y if hit else -.069
 def tailored(m,name):
  o=m.finish(name)
  h=getpts(o)[:,2];c=smooth(h,.89,1.235)
  upper=smooth(h,1.063,1.24)
  skin_to(o,{'Hips':1-c,'Spine':c*(1-upper),'Chest':c*upper})
  md=o.modifiers.new('边缘 · 圆角','SUBSURF');md.levels=1;md.render_levels=1
  return o
 # Continuous curved turn from nape across clavicle and down to waist.
 for half in (-1,1):
  M=Mesh();rows=[]
  for u in np.linspace(-.38,1.,128):
   row=[]
   for k in range(13):
    t=k/12.
    if u<0:
     phi=1.07-u/.38*(pi-1.07+.014)
     r=.057+.029*t
     x=half*sin(phi)*r
     y=-.024-(r+.005)*cos(phi)
     z=1.449-.048*t-.022*sm(u,-.28,0.)-.009*sm(u,-.22,.0)*(1.-t)
    else:
     z=1.418-(.412 if half>0 else .197)*u-.039*t*(1-sm(u,0.,.42))
     x=(.057+.029*t)*sin(1.07)*half*(1-u)+(-.143 if half==1 else .043)*u+(t-.5)*.045*half*sm(u,.0,.35)
     x+=.004*sin(2*pi*u)*half
     hit=front(x,z)
     y0=-.024-(.062+.029*t)*cos(1.07)
     y=min(y0*(1-sm(u,.0,.14))-.018*sm(u,.0,.14),hit-.004-.003*(half==1)-.002*sin(pi*t)-.00066*sin(23*u+4*t))
     if half<0:y+=.035*sm(u,.53,.88)
     else:y+=.032*sm(u,.968,1.)
    if u<0 and phi<1.53:
     y=min(y,front(x,z)-.0047-.003*(half==1))
    row.append((x,y,z))
   rows.append(row)
  for _ in range(16):
   for j in range(1,len(rows)-1):
    for k in range(13):
     x,y,z=rows[j][k];rows[j][k]=(x,min(y+.00016,.25*(rows[j-1][k][1]+2*y+rows[j+1][k][1])),z)
  M.grid([r[:4] for r in rows],ivory,True,False,half<0)
  M.grid([r[3:] for r in rows],brown,True,False,half<0)
  M.tube([r[12] for r in rows],.00135,taupe,6)
  M.tube([r[3] for r in rows],.00106,brown,6)
  for j in range(2,len(rows)-2,2):
   M.tube([V(rows[j][10])+V((0,-.00089,0)),V(rows[j+1][10])+V((0,-.00089,0))],.00056,thread,5)
  M.tube([r[11] for r in rows],.00096,linen,6)
  ob=tailored(M,'右衽 · '+('外襟' if half==1 else '内襟'))
  thick=ob.modifiers.new('滚边厚度','SOLIDIFY');thick.thickness=.00132
 # Layered belt, leave the short knot end free from the thigh.
 def radius(a,z,r0=.136):
  s=V((sin(a),-cos(a),0.))
  h=tree.ray_cast(s*.252+V((0,0,z)),-s,.208)[0]
  return float(h.dot(s)) if h else r0
 M=Mesh()
 for j in range(3):
  bands=[]
  for w0 in np.linspace(0.,1.,9):
   row=[]
   for a in arange(108):
    z=.928+j*.026+w0*.041+.0067*cos(a*2.35+j)+.004*sin(3*a+j+.39*w0)
    r=radius(a,z)+.0043+.0046*j+.0037*sin(w0*pi)+.00168*cos(7*a+j)
    row.append((r*sin(a),-r*cos(a),z))
   bands.append(row)
  M.grid(bands,taupe,True,True)
  M.tube(bands[-1]+bands[-1][:1],.0017,taupe,6)
 for j in range(3):
  belt=[]
  for u in np.linspace(-1.,1.,7):
   row=[]
   for a in arange(24):
    r=.022+.0026*cos(4*a+j)+.003*cos(u*pi)
    row.append((-.095+.015*(j-1)+.012*u+.008*sin(a),-.13-r*cos(a)-.009*(j==1),.967+r*sin(a)-.007*u))
   belt.append(row)
  M.grid(belt,taupe,True,True)
  M.tube(belt[-1]+belt[-1][:1],.00184,brown,6)
 tailored(M,'束腰 · 折带')
 M=Mesh()
 for j in (0,1):
  stripe=[]
  for u in np.linspace(0.,1.,27):
   h=.973-u*(.103+j*.069)
   x0=-.079-.035*sin(1.65*u)+.035*j*u
   stripe.append([(x0+t,-.138-.006*cos(t*193)-.009*cos(u*5.)-.012*j+.003*sin(u*8.6)+.017*(1-sm(u,0.,.32))-.046*sm(u,.1,.76),h+.003*sin(t*200)) for t in np.linspace(-.018,.018,10)])
  M.grid(stripe,taupe,True)
  M.tube([r[0] for r in stripe],.00132,brown,5)
  M.tube(stripe[-1],.00135,linen,6)
 ob=M.finish('束腰 · 活结')
 attach_bone(ob,'Belt',Matrix.Identity(4))
 md=ob.modifiers.new('厚度','SOLIDIFY');md.thickness=.0022
 # Flax purse with a gathered mouth and drawstrings.
 M=Mesh();rows=[]
 for z,r in [(.991,.018),(.981,.025),(.962,.018),(.947,.013),(.94,.014),(.926,.031),(.905,.044),(.86,.053),(.841,.049),(.832,.037),(.826,.013),(.825,.001)]:
  row=[]
  for a in arange(48):
   radius=r*(1+.085*sin(7*a+17*z)+.045*cos(11*a-4*z))
   row.append((.113+.014*sm(z,.954,.868)+radius*cos(a),-.119-.058*sm(z,.971,.909)+.65*radius*sin(a),z+.0033*cos(5*a)*sm(z,.832,.958)))
  rows.append(row)
 M.grid(rows,weave('钱袋 · 微赭','573d29','bc9161'),True,True,True)
 for j in (0,3,4,8):M.tube(rows[j]+rows[j][:1],.0023,taupe if j!=8 else thread,7)
 for a in (0,24):M.tube([r[a]for r in rows],.0017,taupe,7)
 for j in (0,1):
  M.tube([(.119,-.103,.999),(.118,-.119,1.006),(.114,-.133,.958),(.115,-.138,.943),(.115+.014*j,-.194,.916),(.127-.026*j,-.209,.88-.021*j)],.0024,taupe,8)
 ob=M.finish('钱囊 · 抽绳');attach_bone(ob,'Purse',Matrix.Identity(4))
 md=ob.modifiers.new('布褶','SUBSURF');md.levels=1;md.render_levels=2
verticals()
solepts={}
wrist_keys={}
def extremities():
 ns=globals().copy();raw=(root/'src/ceramics.py').read_text('utf8')
 exec(raw[raw.index('def potter_hand()'):raw.index('def potter():')],ns)
 raw=(root/'src/perf_hands.py').read_text('utf8')
 exec('if True:\n'+raw[raw.index(' def smooth('):raw.index(' def curved(')],ns)
 p0,faces=ns['potter_hand']();ns['p0']=p0
 t=Shader('双手 · 指节','ad6745',.565)
 pos=t.tex();grain=t.noise(pos,132.,4.62,.61,.217)
 t.set('Base Color',t.mix(t.remap(grain,.22,.756),'814b31','cf9267'))
 t.bump(t.noise(pos,602.,3.92,.56,.45),.34,.00036)
 t.set('Subsurface Weight',.163);t.set('Subsurface Scale',.0012)
 for sg in (-1,1):
  d=side(sg);wrist=joints['Hand'+d][0]
  def palm(v):
   p0=ns['free'](sg,v)
   reach=smooth(-p0[:,2],.013,.107)
   p0[:,1]*=1.-.278*reach
   p0[:,0]+=sg*(.005*reach-.009*smooth(-p0[:,2],.081,.136))
   p0[:,1]+=.008*smooth(-p0[:,1],.017,.064)
   p0[:,2]-=.013*smooth(-p0[:,1],.026,.061)
   # Flex distal finger joints more than the palm, index least.
   flex=smooth(-p0[:,2],.072,.141)*smooth(p0[:,1],-.052,-.023)
   amt=(.35+.64*smooth(p0[:,1],-.032,.029))*flex*v
   p0[:,0]-=.007*sg*amt
   p0[:,2]+=.007*amt
   # Rotate the distal phalanx toward the palm and vary by finger.
   zone=smooth(p0[:,1],-.035,-.018)
   rx=sg*p0[:,0];rz=p0[:,2]
   for pivotX,pivotZ,amount in [(-.013,-.089,.174),(-.029,-.111,.31)]:
    theta=amount*v*zone*smooth(-rz,-pivotZ-.012,-pivotZ+.019)
    vx=rx-pivotX;vz=rz-pivotZ
    rx=pivotX+vx*np.cos(theta)+vz*np.sin(theta)
    rz=pivotZ-vx*np.sin(theta)+vz*np.cos(theta)
   p0[:,0]=rx*sg;p0[:,2]=rz
   return p0
  # Extrude the actual 20-point open hand boundary into the sleeve.
  from collections import Counter
  edges=Counter(tuple(sorted((i,j))) for poly in faces for i,j in zip(poly,poly[1:]+poly[:1]))
  start={i:j for poly in faces for i,j in zip(poly,poly[1:]+poly[:1]) if edges[tuple(sorted((i,j)))]==1}
  ring=[min(start)]
  for _ in range(len(start)-1):ring.append(start[ring[-1]])
  assert len(set(ring))==20 and start[ring[-1]]==ring[0]
  polys=faces[:];palm0=palm(.37);rv=palm0[ring].copy()
  prev=ring;loops=[]
  for h,rad in [(.038,1.08),(.054,1.19),(.072,1.28),(.093,1.32)]:
   new=rv.copy();new[:,:2]*=rad;new[:,2]=h
   ids=list(range(len(palm0)+len(loops)*20,len(palm0)+(len(loops)+1)*20))
   for j in range(20):polys.append((prev[j],prev[j-1],ids[j-1],ids[j]))
   prev=ids;loops.append(new)
  pts=np.vstack([palm0,*loops])
  hand=meshobj('手 · 五指'+d,pts.tolist(),polys if sg>0 else [f[::-1] for f in polys],[t.m],smooth=True)
  md=hand.modifiers.new('指骨 · 柔化','SUBSURF');md.levels=1;md.render_levels=2
  attach_bone(hand,'Hand'+d,T(wrist)@Rz(.09*sg))
  hand.shape_key_add(name='放松');k=hand.shape_key_add(name='指尖内收',from_mix=False);k.data.foreach_set('co',np.ascontiguousarray(np.vstack([palm(1.73),*loops]),'f').ravel())
  curl=hand.shape_key_add(name='小指与无名指 · 迟放',from_mix=False)
  q=pts.copy();inward=smooth(pts[:,1],-.016,.028)*smooth(-pts[:,2],.079,.148)
  q[:,0]-=.009*sg*inward;q[:,2]+=.010*inward
  curl.data.foreach_set('co',np.ascontiguousarray(q,'f').ravel())
  for f in range(-1,147):
   greet=sm(f,105,119)-sm(f,130,148)*.74 if sg<0 else 0
   k.value=.571+.103*sin(f*.218+.76*sg)-.52*greet+.206*pulse(f,98,6);k.keyframe_insert(data_path='value',frame=f)
   curl.value=.67+.145*sin(f*.214-1.26*sg)-(.465*sm(f,109,122) if sg<0 else .13*sm(f,102,127));curl.keyframe_insert(data_path='value',frame=f)
  # Fan adjacent digits on the offered hand; thumb and fingertips respond independently.
  for ii in range(2):
   key=hand.shape_key_add(name=('展掌 · 指间','拇指 · 外展')[ii],from_mix=False)
   fan=pts.copy();x,y,z=pts.T
   if ii==0:
    field=smooth(-z,.071,.149)*smooth(y,-.045,-.026)
    fan[:,1]+=.238*(y+.002)*field
    fan[:,0]+=sg*.0065*field*smooth(-y,-.022,.03)
   else:
    field=smooth(-y,.031,.051)*smooth(-z,.018,.062)
    fan[:,1]-=.008*field;fan[:,0]-=.009*sg*field;fan[:,2]+=.004*field
   key.data.foreach_set('co',np.ascontiguousarray(fan,'f').ravel())
   for f in range(-1,147):
    key.value=.09+.064*sin(.18*f+ii)+((.76+.06*ii)*(sm(f,108-ii*4,120-ii*4)-.85*sm(f,129+ii,147)) if sg<0 else .0)
    key.keyframe_insert(data_path='value',frame=f)
  M=Mesh();axis=(wrist-joints['Forearm'+d][0]).normalized();u,v=basis(axis)
  wrist_keys[sg]=[]
  for i,name in enumerate(('展','屈','缩')):
   key=hand.shape_key_add(name='腕部 · '+name,from_mix=False)
   key.slider_min=-1.;key.slider_max=1.
   ext=pts.copy();ext[:,i]+=np.maximum(0.,pts[:,2]) * smooth(pts[:,2],-.005,.032)
   key.data.foreach_set('co',np.ascontiguousarray(ext,'f').ravel())
   wrist_keys[sg].append(key)
  # Three nested outlines let the sleeve end retain its own thickness.
  ring=[]
  for k,r in [(-.071,.035),(-.069,.055),(-.060,.059),(-.033,.059),(-.030,.056),(-.029,.052),(-.035,.041),(-.051,.021)]:
   ring.append([wrist+axis*(k+.004*sin(a+sg))+(u*cos(a)+v*sin(a))*(r*(1.+.037*cos(4*a))) for a in arange(32)])
  M.grid(ring,brown,True,True)
  M.tube(ring[3]+ring[3][:1],.00185,taupe,6)
  for rr in (1,3):M.tube(ring[rr]+ring[rr][:1],.00141,linen,7)
  fore=M.finish('腕与衬袖'+d);attach_bone(fore,'Forearm'+d,Matrix.Identity(4))
  # Measured foot outline around the original shoe, with a second
  # cloth layer wrapped around the heel. Shoe stays rigid in world stance.
  M=Mesh();a0=joints['Foot'+d][0]
  center=V((sg*.171,-.052,0.));pad=[]
  for a in arange(54):
   ray=V((sin(a),-cos(a),0.))
   start=center+V((0.,0.,.042))
   hit=tree.ray_cast(start+ray*.187,-ray,.187)[0]
   span=(hit-start).dot(ray) if hit else .05
   pad.append(center+ray*(span+.004))
  for j in range(4):
   h=.0052+.0054*j
   M.tube([q+V((0,0,h)) for q in pad+[pad[0]]],.0032,shoe if j else sole,7)
  M.grid([[q+V((0,0,h)) for q in pad] for h in (.002,.01,.021)],shoe,True,True)
  M.poly(tuple(range(len(M.v)-len(pad)*3,len(M.v)-len(pad)*2))[::-1],sole)
  solepts[sg]=np.r_[np.array(M.v),p[(sg*p[:,0]>.0)&(p[:,2]<.074)]]
  oo=M.finish('布鞋 · 层底'+d)
  attach_bone(oo,'Foot'+d,Matrix.Identity(4))
  M=Mesh()
  for j in range(4):
   rings=[]
   for u0 in [0.,.22,.68,1.]:
    ring=[]
    for a in arange(35):
     r=.0494+.002*j+.00136*cos(3*a+j)+.00092*sin(pi*u0)
     ring.append((sg*(.163-.002*j)+r*cos(a),r*sin(a)-.001,.095+.017*j+.016*u0+.006*sin(a*.99+j)))
    rings.append(ring)
   M.grid(rings,pale,True,True)
  oo=M.finish('绑腿 · 缠布'+d)
  attach_bone(oo,'Shin'+d,Matrix.Identity(4))
extremities()
