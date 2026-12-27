"""Travel through the arch. Mesh swell carries the levelling of loose leaves."""
import sys,hashlib
sys.path.insert(0,str(root/'src'))
import river_clock as fj
run('river_glass')
def section_river():
 ob=D.objects['金水河 · 随风']
 assert ob.data.materials[0]==D.materials['双水 · 浅影']
 mt=make_jinshui();outer_water(mt)
 ax=np.concatenate([np.linspace(a,c,n,endpoint=False,dtype='f') for a,c,n in [(-181,-28,221),(-28,18,208),(18,38,275),(38,54,69),(54,181,166)]]+[[181.]]).astype('f')
 ay=np.concatenate([np.linspace(a,c,n,endpoint=False,dtype='f') for a,c,n in [(-19.05,-17,16),(-17,-1.5,211),(-1.5,10.8,84),(10.8,19.05,42)]]+[[19.05]]).astype('f')
 xx,yy=np.meshgrid(ax,ay);h,w=xx.shape
 # Time-mean for optical shear, oscillatory component in the trajectory data.
 speed=fj.sample(fj.A[:,:,:,:3].mean(axis=0),xx,yy).astype('f')
 speed[abs(yy)>18.5]=(.086,.0,.0)
 speed[(xx< -41.9)|(xx>53.9),0]=.418*(1-.771*np.exp(-.689*np.maximum(0.,18.55-abs(yy[(xx< -41.9)|(xx>53.9)]))))
 speed[:,:,1]*=np.clip((xx+42)*.13,0.,1.)*np.clip((54.-xx)*.13,0.,1.)
 velocity=speed[:,:,0];v=speed[:,:,1];wake=speed[:,:,2]
 ramp=np.minimum(np.clip((181-abs(xx))/.631,0.,1.),np.clip((19.05-abs(yy))/.7,0.,1.))
 # Local pressure relief. Downstream V-shaped seams spread from each
 # shoulder. Irregular phase, unequal wavelengths, no uniform sine train.
 drop=np.clip((.418**2-velocity**2-v**2)/19.62,-.012,.009)*.521*ramp
 phase=np.zeros_like(xx)
 for side in [-1,1]:
  r=xx-21.71;cross=np.abs(yy-6.35*side)
  line=cross-.828-.171*r-.085*np.sin(1.49*r+side*2)
  mask=np.where(r>0,np.clip(r*1.4,0.,1.)*np.exp(-np.maximum(0,r)*.13)*np.exp(-np.square((line-.12)/.871)),0)
  phase+=mask
  drop+=mask*.0094*np.sin(10.73*line+.32*np.sin(2.1*cross))
 coords=np.stack((xx,yy,drop),axis=-1).reshape(-1,3)
 me=D.meshes.new('金水 · 东桥细分水皮')
 i=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
 fs=np.column_stack((i,i+1,i+w+1,i+w))
 me.vertices.add(len(coords));me.vertices.foreach_set('co',coords.ravel())
 me.loops.add(fs.size);me.loops.foreach_set('vertex_index',fs.ravel())
 me.polygons.add(len(fs));me.polygons.foreach_set('loop_start',np.arange(0,fs.size,4,dtype='i'))
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype='?'));me.materials.append(mt);me.update(calc_edges=True)
 velocity_attribute(me,speed)
 ob.data=me;ob.shape_key_add(name='水头与肩波')
 ob['水道推演']='按西向东缓流推演。桥下加速，背墩缓流，近岸减速。寸尺及流速并无同时代实测。'
 modes=[(2.09,1.46,.0063,1.086),(.974,-3.196,.0037,.839),(5.636,-1.887,.00308,2.547),(8.09,5.821,.001982,3.048),(9.715,-7.066,.001352,4.393)]
 fields=[drop.copy()];rates=[(0,0)]
 for j,(kx,ky,amp,s) in enumerate(modes):
  a=kx*xx+ky*yy+.74*np.sin(xx*1.071+yy*1.327+j*2.41)+.371*np.cos(yy*3.55+.62*xx+j*.884)+v*3.65
  envelope=ramp*(.753+.22*np.sin(.436*xx-.617*yy+j*1.944))*(1+.862*wake+phase*.38)
  if j>=3:envelope*=.422+1.83*wake+.527*phase
  value=np.empty_like(coords);value[:,:2]=coords[:,:2]
  for n,fn in enumerate([np.sin,np.cos]):
   f=fn(a)*amp*envelope
   key=ob.shape_key_add(name='行波 %02d·%s'%(j+1,'甲乙'[n]));key.slider_min=-1.
   value[:,2]=(drop+f).ravel()
   key.data.foreach_set('co',value.ravel())
   drive(key,'value',('cos' if n==0 else '-sin')+'((frame-241)*%.12f)'%(s/24))
   fields.append(f.astype('f'));rates.append((n,s))
 ob.cycles.use_deform_motion=False
 note('RIVER MESH',len(coords),len(fs),len(fields),float(wake.max()))
 # Evaluate the surface directly on the same vertices as the mesh in Blender,
 # using its local triangle and tangent plane. No sim handlers are required.
 def heights(fr,x,y):
  i=np.clip(np.searchsorted(ax,x)-1,0,w-2);j=np.clip(np.searchsorted(ay,y)-1,0,h-2)
  dx=ax[i+1]-ax[i];dy=ay[j+1]-ay[j]
  fx=(x-ax[i])/dx;fy=(y-ay[j])/dy
  weights=[(cos if n==0 else lambda q:-sin(q))((fr-241)*s/24) for n,s in rates]
  def extract(aa,bb):return sum(F[j+bb,i+aa]*coeff for F,coeff in zip(fields,weights))
  p=extract(0,0);q=extract(1,0);r=extract(0,1);s=extract(1,1)
  z0=p+fx*(q-p)+fy*(r-p)+np.minimum(fx,fy)*(s+p-r-q)
  return z0,((s-r)*fy+(q-p)*(1-fy))/dx,((s-q)*fx+(r-p)*(1-fx))/dy
 return heights
get_swell=section_river()
