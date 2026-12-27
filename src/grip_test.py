"""Test in bowl space at every sampled frame, including geometry modifiers.
Check both sides of the ceramic shell, table clearance and first contact."""
def bowl_check():
 from mathutils.bvhtree import BVHTree
 dish=D.objects['陶肆 · 正在放下的青碗']
 palms=sorted((o for o in S.objects if o.name.startswith('五指 · 承碗')),key=lambda o:o.name)
 stand=D.objects['窑口 · 器座']
 assert len(palms)==2 and dish.parent
 data=[]
 for f in range(14,110):
  S.frame_set(f)
  dg=C.evaluated_depsgraph_get()
  a=dish.evaluated_get(dg)
  p0=np.asarray([v.co[:] for v in a.data.vertices[:72*31]],float).reshape(31,72,3)
  angle=np.linspace(0,tau,73)
  # Padded support: the shape of the foot and the top face are exact
  # geometric references. Sub-millimetre paint is intentionally excluded.
  wo=a.matrix_world;w0=wo.inverted();world=np.asarray(wo)
  foot=np.min(p0[0]@world[2,:3]+world[2,3])-.849
  row=[f,round(foot*1000,4)]
  for ob in palms:
   current=ob.evaluated_get(dg)
   A=np.asarray(w0@current.matrix_world)
   m=current.data;xy=np.empty(3*len(m.vertices),'f')
   m.vertices.foreach_get('co',xy)
   p=xy.reshape(-1,3).astype(float)@A[:3,:3].T+A[:3,3]
   worldp=p@world[:3,:3].T+world[:3,3]
   pt=worldp[np.maximum(abs(worldp[:,0]-world[0,3])-.18,abs(worldp[:,1]-world[1,3])-.13)<0,2]
   hand_min=(np.min(pt)-.849) if len(pt) else 1.
   rad=np.hypot(p[:,0],p[:,1]);az=np.mod(np.arctan2(p[:,1],p[:,0]),tau)
   # Interpolate the actual turned profile at the meridian of each vertex.
   # Closest distance to each segment of the outer wall and top return,
   # signed by the ray-crossing parity of the closed section.
   close=(rad<.109)&(p[:,2]<.113)
   z=p[close,2];r=rad[close];az=az[close]
   if not len(r):
    row.append([99.,0,round(1000*hand_min,3)]);continue
   arc=az*(72/tau);j=np.floor(arc).astype(int)%72;t=arc-np.floor(arc)
   q=p0[:,j,:]*(1.-t[None,:,None])+p0[:,(j+1)%72,:]*t[None,:,None]
   rs=np.hypot(q[:,:,0],q[:,:,1]);zs=q[:,:,2]
   inside=np.zeros(len(r),bool);d2=np.full(len(r),1.)
   for k in range(30):
    dx=rs[k+1]-rs[k];dy=zs[k+1]-zs[k]
    a1=r-rs[k];b1=z-zs[k]
    cross=((zs[k]>z)!=(zs[k+1]>z))&(a1<dx*b1/(dy+1e-14))
    inside^=cross
    u=np.clip((dx*a1+dy*b1)/(dx*dx+dy*dy+1e-16),0,1)
    d2=np.minimum(d2,(dx*u-a1)**2+(dy*u-b1)**2)
   clearance=np.sqrt(d2)*np.where(inside,-1.,1.)
   row.append([round(1000*np.min(clearance),3),int(np.sum(clearance<-.00045)),round(1000*hand_min,3)])
  data.append(row)
 for i in (2,3):
  note('PALM CLEARANCE',i-2, 'shell',min(data,key=lambda r:r[i][0]),'seat',min(data,key=lambda r:r[i][2]))
 note('BOWL',data[67], 'floor',min(data,key=lambda r:r[1]))
 checks={'set_down_master':81,'set_down_shot':68,'shell_mm':[],'table_mm':[],'rows':data}
 for i in (2,3):
  checks['shell_mm'].append(min(r[i][0] for r in data))
  checks['table_mm'].append(min(r[i][2] for r in data))
 dst=(root/'work'/('palm-'+subdir+'.json')) if 'skip' in args else root/'records'/'palm-clearance.json'
 dst.write_text(json.dumps(checks))
 assert abs(data[67][1])<.035 and min(checks['table_mm'])>=0
 assert min(checks['shell_mm'])>=0 and max(checks['shell_mm'])<.155,checks['shell_mm']
bowl_check()
