"""Fitted collision guide on the animated doublet, plus independent C++ cloth."""
def apron_motion():
 import subprocess
 W,H=21,23
 x,g=np.meshgrid(np.linspace(-1.,1.,W),np.linspace(0,1,H));x=x.ravel();g=g.ravel()
 xx=x*(.141+.023*g)-.014*g
 zz=.953-.417*g+.012*x*g+.004*np.cos(6*x)*g**2
 # Cull hands and sleeves from collision rays in the bind pose.
 r=getpts(cloth)
 mask=(r[:,2]>.385)&(r[:,2]<1.035)&(abs(r[:,0])<.24)
 ii=np.empty(len(cloth.data.polygons)*3,'i')
 cloth.data.polygons.foreach_get('vertices',ii);ii=ii.reshape(-1,3)
 ii=ii[mask[ii].all(1)]
 sub=np.unique(ii);ii=np.searchsorted(sub,ii).tolist()
 frames=range(-1,147);guides=[];basis=[]
 for f in frames:
  S.frame_set(f);dg=C.evaluated_depsgraph_get()
  surface=getpts(cloth.evaluated_get(dg))[sub]
  M=np.array(arm.pose.bones['Hips'].matrix@arm.data.bones['Hips'].matrix_local.inverted())
  basis.append(M);A=M[:3,:3]
  v=(surface-M[:3,3])@A
  tree=BVHTree.FromPolygons(v.tolist(),ii,all_triangles=True)
  def depth(x,z):
   hit=tree.ray_cast(V((x,-.44,z)),V((0.,1.,0.)),.43)[0]
   return min(hit.y,-.058) if hit else -.058
  guides.append([depth(a,h) for a,h in zip(xx,zz)])
 # Drape over convex cloth folds, avoiding capture in trouser gaps.
 depth=np.array(guides).reshape(-1,H,W)
 for dx,dy in [(1,0),(0,1),(1,0),(0,1)]:
  a=np.pad(depth,((0,0),(dy,dy),(dx,dx)),mode='edge')
  ax=1 if dy else 2
  depth=np.minimum(depth,.003+.5*(a.take(range(depth.shape[ax]),axis=ax)+a.take(range(2,depth.shape[ax]+2),axis=ax)))
 dep=depth.reshape(len(frames),-1)
 dep=np.minimum(dep,-.115+.043*x*x+.016*g)
 dep-=.011+.016*smooth(g,.36,.83)+.0031*np.cos(16*x+3*g)
 dep=(dep+np.minimum(dep,np.roll(dep,1,axis=0))*.3+np.minimum(dep,np.roll(dep,-1,axis=0))*.3)/1.6
 dep[0]=dep[1];dep[-1]=dep[-2]
 poses=[];local=[]
 for M,yy in zip(basis,dep):
  A=M[:3,:3];verts=np.stack([xx,yy,zz],1)
  local.append(verts);poses.append(np.vstack([-A[:,1],verts@A.T+M[:3,3]]))
 inp=np.array(poses,dtype='<f8')
 result=subprocess.run([str(base/'drape4.exe')],input=inp.tobytes(),stdout=subprocess.PIPE,check=True)
 pts=np.frombuffer(result.stdout,'<f8').reshape(len(frames),H*W,3)
 pts=np.array([(p-M[:3,3])@M[:3,:3]for M,p in zip(basis,pts)])
 assert np.isfinite(pts).all()
 # Follow the closest garment envelope at final animated x and z.
 for i in range(len(pts)):
  u=np.clip(np.rint(((pts[i,:,0]+.014*g)/(.141+.023*g)+1)*.5*(W-1)).astype(int),0,W-1)
  v=np.clip(np.rint((.953-pts[i,:,2]+.012*x*g)*(H-1)/.417).astype(int),0,H-1)
  pts[i,:,1]=np.minimum(pts[i,:,1],dep[i,v*W+u]+.002)
 ripple=(.0052*np.sin(21*x+1.6*np.cos(3*g))+.0019*np.sin(39*x+g*1.6))*smooth(g,0,.24)
 pts[:,:,1]+=ripple-.002
 # Low-rank motion permits efficient GLB morph playback.
 mean=pts.mean(axis=0);diff=(pts-mean).reshape(len(pts),-1)
 U,h,Vt=np.linalg.svd(diff,full_matrices=False)
 n=32;coeff=U[:,:n]*h[:n];scale=np.max(abs(coeff),0)+1e-10
 err=diff-coeff@Vt[:n]
 data=dict(points=H*W,substeps=6,iterations=10,modes=n,rms_mm=float(1000*np.sqrt(np.mean(err**2))),max_offset_mm=float(1000*np.max(np.linalg.norm(pts-np.array(local),axis=2))))
 (out/'cloth.json').write_text(json.dumps(data,indent=2));note('DRAPE',data)
 # Unbleached hemp with a doubled, worn selvedge.
 cols=[]
 for name,c0,c1 in [('围布 · 熟褐','614d39','886e52'),('卷边 · 墨茶','3d322c','725b43'),('纬线 · 本白','a38b69','bea688')]:
  t=Shader(name,c0,.762);attr=t.add('Attribute');attr.attribute_name='织纹定位'
  pos=attr.outputs['Vector'];rough=t.noise(pos,27.,4.7,.67,.39)
  work=t.noise(t.vec('MULTIPLY',pos,(1.,1.,2.8)),502.,3.,.63,.24)
  pigment=t.mix(t.remap(rough,.29,.734),c0,c1)
  aging=t.noise(pos,113.,5.,.66,.35)
  pigment=t.mix(.72,pigment,t.remap(aging,.22,.71,.58,1.34),'MULTIPLY')
  t.set('Base Color',t.mix(.79,pigment,t.remap(work,.21,.76,.58,1.31),'MULTIPLY'))
  t.set('Sheen Weight',.13);t.set('Specular IOR Level',.145);t.bump(work,.55,.00094)
  cols.append(t.m)
 quads=[];mi=[]
 for j in range(H-1):
  for i in range(W-1):
   a=j*W+i;quads.append((a,a+W,a+W+1,a+1))
   mi.append(1 if j==H-2 or i in (0,W-2) else 0)
 ob=meshobj('果行 · 围腰',mean.tolist(),quads,cols,mi,smooth=True)
 av(ob,'织纹定位',mean)
 attach_bone(ob,'Hips',Matrix.Identity(4))
 ob.shape_key_add(name='布面 · 平均')
 for i in range(n):
  key=ob.shape_key_add(name='围腰 · %02d'%i,from_mix=False)
  key.data.foreach_set('co',np.ascontiguousarray(mean.ravel()+Vt[i]*scale[i],'f'))
  key.slider_min=-1.; key.slider_max=1.
  for f,val in zip(frames,coeff[:,i]/scale[i]):
   key.value=float(val);key.keyframe_insert(data_path='value',frame=f)
 md=ob.modifiers.new('柔化','SUBSURF');md.levels=1;md.render_levels=2
 md=ob.modifiers.new('双层','SOLIDIFY');md.thickness=.0026
 S.frame_set(1)
apron_motion()
