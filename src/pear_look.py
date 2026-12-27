"""Anatomical globes + eyelid, nose, jaw and cheek control channels.
Pupil directions are in head space, computed from the 3D parcel and shopper."""
def eyeball_shader():
 t=Shader('目 · 赭褐虹膜与泪膜','6f4022',.31)
 p=t.tex();x,y,z=t.split(t.vec('MULTIPLY',p,(1000.,1000.,1000.)))
 mul=lambda a,b:t.op('MULTIPLY',a,b)
 add=lambda a,b:t.op('ADD',a,b)
 sub=lambda a,b:t.op('SUBTRACT',a,b)
 r=t.op('SQRT',add(mul(x,x),mul(z,z)))
 u=t.op('ARCTAN2',z,x);n=t.noise(t.combine(mul(u,6.135),r,0.),5.12,3,.586,.104)
 k=t.noise(t.combine(mul(u,2.1),mul(r,.53),.1),2.85,4.2,.613,.137)
 scleral=t.noise(p,431.24,4.52,.68,.384)
 rim=t.remap(r,6.,13.,0.,1.,True)
 scl=t.mix(t.remap(scleral,.183,.788,.0,.86),'b29c90','907469')
 scl=t.mix(rim,scl,'8b5448')
 veins=t.noise(t.vec('MULTIPLY',p,(.37,.54,1.)),649.42,3.8,.662,.52)
 scl=t.mix(mul(t.remap(veins,.621,.744,0.,.34),t.remap(r,6.,10.,0.,1.)),scl,'884239')
 iris=t.mix(t.remap(add(mul(n,.691),mul(k,.309)),.25,.78,.0,1.,True),'1e140e','53372a')
 iris=t.mix(t.remap(r,4.33,5.21,0.,1.,True),iris,'1e1918')
 iris=t.mix(t.remap(r,2.02,2.53,0.,1.,True),'0c0a08',iris)
 brown=t.remap(r,5.35,6.56,1.,0.,True)
 rgb=t.mix(brown,scl,iris)
 # Dispersion in the peripheral conjunctiva and occlusion from lid rim.
 world=t.add('TexCoord');world.object=sceneunit
 xx,yy,zz=t.split(t.vec('MULTIPLY',world.outputs['Object'],(1000.,1000.,1000.)))
 span=t.op('ABSOLUTE',sub(t.op('ABSOLUTE',xx),30.35))
 micro=add(zz,mul(mul(span,span),.038))
 fall=mul(t.remap(micro,-1.88,3.8,1.,.31,True),t.remap(span,5.91,12.57,1.,.23,True))
 rgb=t.mix(1.,rgb,fall,'MULTIPLY')
 t.set('Base Color',rgb);t.set('Roughness',t.remap(r,5.21,6.31,.208,.313,True))
 t.set('Specular IOR Level',.218);t.set('IOR',1.375)
 t.set('Coat Roughness',.109);t.set('Coat IOR',1.372);t.set('Coat Weight',t.remap(r,4.89,6.3,.647,.24))
 return t.m
def glance():
 global face_motion,pupils
 from mathutils.bvhtree import BVHTree
 def sm(a,b,f):return float(step((f-a)/(b-a)))
 def pulse(q,w,u):return exp(-((u-q)/w)**2)
 def norm(x):return x/max(1e-8,np.linalg.norm(x))
 def timed(t,keys):return float(np.interp(t,[v[0] for v in keys],[v[1] for v in keys]))
 def eyetrack():
  angles=[]
  for t in range(14,118):
   if basic or 'calibrate' in args:
    angles.append([t,(0.,0.),(0.,0.)]);continue
   S.frame_set(t)
   inv=sceneunit.matrix_world.inverted()
   a=np.array(inv@D.objects['梨三枚 · 包纸'].matrix_world@V((.022,-.035,.162)))
   b=np.array(inv@D.objects['面 · 问价'].matrix_world@V((-.016+.031*sm(83.,85.,t)-.025*sm(102.,105.,t),-.083,.001)))
   hand=sm(67.72,71.32,t)+1.-sm(19.2,24.3,t);v=[]
   for sign,c in zip((-1,1),eyes):
    unit=norm(norm(a-c*.001)*(1.-hand)+norm(b-c*.001)*hand)
    pan=float(np.clip(atan2(unit[0],-unit[1]),-.454,.454))+.023*sign+.031*(1.-sm(40,42,t))
    tilt=float(np.clip(asin(unit[2]),-.464,.23))-.054+.021*pulse(71.6,1.38,t)+.046*sm(76.,90.,t)
    v.append((pan,tilt))
   angles.append([t,*v])
  return angles
 angles=eyetrack()
 (out/'eyetrack.json').write_text(json.dumps(angles),encoding='utf8')
 eyesurf=eyeball_shader();pupils=[]
 for i,(side,center) in enumerate(zip((-1,1),eyes)):
  eye=Mesh();rows=[]
  for q in np.linspace(-89.5,89.5,84):
   angle=radians(q);rr=13.45*cos(angle)
   row=[]
   for a in arange(80):
    x=rr*cos(a);z=rr*sin(a)
    k=1.-step((q-24.)/39.)
    y=13.45*sin(angle)-.319*(max(0.,1.-(rr/6.075)**2)**1.37 if q<0 else 0.)
    row.append(tuple(np.array([x*(1.+.069*k),y,z])*.001))
   rows.append(row)
  eye.grid(rows,eyesurf,True,True,True)
  eye.poly(tuple(range(79,-1,-1)),eyesurf,True)
  eye.poly(tuple(range(len(eye.v)-80,len(eye.v))),eyesurf,True)
  ob=eye.finish('眸 · '+('右' if i==0 else '左'),pos=center*.001,parent=sceneunit)
  if ob.data.polygons[1278].normal.dot(ob.data.polygons[1278].center)<0:ob.data.flip_normals()
  polish(ob,1);pupils.append(ob)
  for a in angles:
   pan,tilt=a[1+i]
   put(ob,a[0],None,(-tilt,0.,pan))
 # Relative corrective shapes. The eyelid descends in an arc on the globe.
 x,y,z=P.T;ax=abs(x);front=step((-y-35.)/38.)
 def field(u,v,w,d):return front*gauss((ax-u)/w)*gauss((z-v)/d)
 face_motion=[]
 def shape(n,dx,dy,dz,keys):
  q=np.stack([np.broadcast_to(k,x.shape) for k in (dx,dy,dz)],1)
  face_motion.append([n,q,list(keys)])
 def lidpath(closure,lookdown=False):
  p=P.copy()
  for i,(ids,c) in enumerate(zip(rings,eyes)):
   dx,d,e=(P-c).T
   a=abs(dx)
   lid=step((16.04-a)/4.3)*step((-y-72.)/9.)
   weight=lid*step((14.-abs(e))/8.42)
   high=e>-.96-.009*dx*dx
   for j,inds in enumerate(ids):
    # Lateral wet corner remains essentially fixed.
    high[inds]=np.isin(np.arange(28),[0,1,2,3,4,5,6,7,23,24,25,26,27])
    weight[inds]=[1.,1.,1.,.992,.944,.802,.56][j]*np.clip((14.-a[inds])/2.39,0.,1.)
   if lookdown:
    newz=e-closure*np.where(high,4.61,.71)*weight
   else:
    rim=-2.37+.0076*dx*dx+.97*dx/13.4*(i*2-1)
    newz=e+(rim-e)*weight*closure
    for j,k in enumerate(ids):
     if j>=5:continue
     edge=(.118 if j<3 else -.058 if j==3 else -.64)
     newz[k]+=np.where(high[k],-1.,1.)*edge*closure
   zdiff=np.sqrt(np.maximum(.1,13.45**2-.87*dx*dx-newz*newz))-np.sqrt(np.maximum(.1,13.45**2-.87*dx*dx-e*e))
   p[:,2]+=newz-e
   p[:,1]-=np.clip(zdiff,-.85,2.56)*np.minimum(1.,weight*3.1)
   p[:,1]-=weight*closure*(.21 if lookdown else np.where(high,.753,.272))
  return (p-P).T
 close=[(14,0.),(44,0.),(46,.46),(47,.95),(48,.73),(51,0.),(86,0.),(88,.09),(89,.55),(90,1.),(91,.971),(92,.45),(94,.02),(96,0),(117,0)]
 shape('01 · 合睑',*lidpath(1.),close)
 shape('02 · 向下看',*lidpath(1.,True),[(t,max(0.,min(1.,-(a[1]+b[1])/.968))*(1.-timed(t,close))) for t,a,b in angles])
 cheek=field(42.,-30.,20.,19.)
 corner=field(24.,-65.,12.5,10.)
 outer=field(30.,-61.,9.2,15.)
 smile=field(16.,-68.,21.,10.4)
 under=field(36.,-8.,16.,6.5)
 drop=field(12.,-85.,29.,17.)
 brow=field(30.,15.,20.,9.)
 asym=(1.+.242*np.sign(x))
 smile_curve=[(14,.05),(31,.04),(49,.08),(63,.0),(72,.06),(80,.21),(88,.354),(98,.64),(106,.73),(116,.51)]
 shape('03 · 笑意',np.sign(x)*(corner*1.67+cheek*.69),.65*corner-1.42*cheek-.51*under,asym*(2.31*corner+.63*smile+.31*outer)+2.19*cheek+1.24*under,smile_curve)
 # The orbicularis moves both lids; the upper edge shades the iris.
 q0=field(30.,3.,15.44,5.13);q1=field(31.,-5.,15.26,4.4)
 shade=[(t,(.19+.83*timed(t,smile_curve)+.21*pulse(77.,4.7,t)+.14*pulse(53.,6.,t))*(1.-timed(t,close))) for t,a,b in angles]
 shape('07 · 眯眼',0.,-.27*q0-.19*q1,.79*q1-1.23*q0,shade)
 shape('04 · 眉峰',brow*np.sign(x)*.337,-.322*brow,brow*(1.9+.43*np.sign(x)),[(15,.02),(39,.31),(47,.03),(60,.04),(71,.79),(75,.98),(83,.41),(93,.14),(105,.31),(116,.18)])
 shape('05 · 收颌',0.,-.59*drop,.71*drop+.21*smile,[(14,.33),(43,.71),(57,.36),(72,.51),(80,.07),(86,.41),(107,.88),(116,.64)])
 shape('06 · 吸气',np.sign(x)*field(14.,-41.,7.1,6.2)*.521,-.28*field(12.,-44.,13.,9.7),.24*field(16.,-46.,13.,8.21),[(14,.58),(23,.84),(46,.14),(63,.37),(72,.69),(92,.31),(114,.19)])
 face.shape_key_add(name='中立')
 for name,diff,vals in face_motion:
  rigkey(face,name,.001*(P+diff),vals)
glance()

