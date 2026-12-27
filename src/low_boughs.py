"""Swap only close crowns; same seed and topology of the large branches.
Use a separate file so no aerial or previously approved view is downsampled."""
def close_leaves():
 R.seed(1035489)
 wanted={}
 for o in S.objects:
  if o.type!='MESH' or not o.data.name.startswith('樟朴 · 1级'):continue
  x,y,z=o.matrix_world.translation
  if (o.name.startswith('庭植 · 香樟') and -34<x<-28 and -46<y<-42) or (-249<y<-241 and 21<x<54 and o.name.startswith(('杂林 ·','庭中樟'))):
   wanted.setdefault(int(o.data.name[-2:]),[]).append(o)
 note('NEAR FANS',[(k,[(o.name,tuple(o.location))for o in obs])for k,obs in wanted.items()])
 if not wanted:raise RuntimeError('Missing the west tree')
 log=[]
 with (root/'work/newgrowth.bin').open('rb') as r:
  for i in range(6,14):
   k,nv,nf,leaves,sprays=[int(v) for v in np.fromfile(r,'<i4',5)]
   assert i==k
   if k not in wanted:
    r.seek(16*nv+20*nf,1);continue
   V0=np.fromfile(r,'<f4',nv*4).reshape((-1,4));faces=np.fromfile(r,'<i4',nf*5).reshape((-1,5))
   assert np.isfinite(V0).all() and faces[:,:4].min()>=0 and faces[:,:4].max()<nv
   p=V0[:,:3].copy();gain=np.clip(p[:,2]/4.75,0.,1.)
   p[:,0]*=1.+.097*gain;p[:,1]*=1.+.084*gain;p[:,2]*=1.04
   q=D.meshes.new('樟朴 · 西庑近枝%02d'%i);old=wanted[k][0].data
   for m in old.materials:q.materials.append(m)
   count=3+(faces[:,2]!=faces[:,3]).astype('i')
   idx=faces[:,:4][np.arange(4)[None,:]<count[:,None]].copy()
   q.vertices.add(nv);q.vertices.foreach_set('co',p.ravel())
   q.loops.add(len(idx));q.loops.foreach_set('vertex_index',idx)
   q.polygons.add(nf);q.polygons.foreach_set('loop_start',(np.cumsum(count)-count).astype('i'))
   q.polygons.foreach_set('material_index',faces[:,4].copy());q.polygons.foreach_set('use_smooth',np.ones(nf,'?'))
   q.update(calc_edges=True);del idx
   for o in wanted[i]:
    o.data=q;o['树相']=q.name;o['叶片']=leaves
    log.append([o.name,k,leaves,sprays,nf])
   a=wanted[i][0]
   a.shape_key_add(name='枝叶自然垂落');x,y,z=p.T
   phase=U(0.,tau)
   for j in range(2):
    kel=a.shape_key_add(name='细雨掠过低枝 '+str(j));kel.slider_min=-1.
    u=np.clip((z-.736)/2.93,0.,1.)**1.215*(.037 if j==0 else .018)
    # Smooth local vector field (including the petiole) keeps leaves attached.
    u*=.67+.327*np.sin(1.257*y-.961*z+phase+.37*j)+.253*np.cos(2.38*x+.731*y)
    pt=p.copy();pt[:,0]-=u;pt[:,1]+=u*(.484+.312*np.sin(1.44*x+2.143*y));pt[:,2]+=u*.433*np.cos(x*.811+y+z*.577)
    kel.data.foreach_set('co',pt.ravel())
    drive(kel,'value','0.68*sin(frame*%.7f+%.6f)+0.311*sin(frame*%.7f+%.6f)'%(.068+j*.036,phase,.143+j*.051,phase*1.843))
   del V0,faces,pt,p
  assert not r.read(1)
 if 'skip' not in args:(root/'records/leaf_heights.json').write_text(json.dumps(log,ensure_ascii=False),encoding='utf8')
 note('VEINS',log)
close_leaves()
