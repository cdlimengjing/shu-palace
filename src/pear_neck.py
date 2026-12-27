"""An animated neck bridge, embedded in head coordinates but anchored in
the tunic yoke. Inverse rigid transforms have low rank for a 4 s gesture."""
def fit_throat():
 torso=D.objects['交领短袍.002']
 v=pts0(torso)
 # The old hidden core extended into the jaw. Keep the low anchor while
 # replacing the top three rings with the new nape.
 assert len(v)==1836
 v[:120,:2]*=np.repeat([.92,.76,.648,.57,.45],24)[:,None]
 v[:120,2]-=np.repeat([0.,.019,.031,.042,.062],24)
 torso.data.vertices.foreach_set('co',v.ravel());torso.data.update()
 x,y,z=P.T
 mask=step((-z-67.)/66.)*step((y+64.)/40.)
 mask=np.maximum(mask,step((-z-110.)/31.))
 # Anchor at the bottom of the V. Cuts through the open neck are hidden
 # underneath both layers, and the rear follows the back of the collar.
 phi=np.arctan2(x,-y+18.)
 direction=np.c_[np.sin(phi),-np.cos(phi)]
 radius=52.1+step((-z-109.)/44.)*4.62
 collar=np.empty_like(P)
 collar[:,0]=direction[:,0]*radius
 collar[:,1]=direction[:,1]*(radius-.8)-4.5-2.9*gauss((phi/.21))
 collar[:,2]=709.+z-51.2*step((-z-113.)/35.)
 mask=mask[:,None]
 poses=[];times=list(range(13,119))
 skin0=P*.001
 for t in times:
  S.frame_set(t)
  back=np.array(sceneunit.matrix_world.inverted()@torso.matrix_world)
  pos=collar*.001@back[:3,:3].T+back[:3,3]
  fitted=skin0+(pos-skin0)*mask
  T=np.linalg.inv(back)
  unit=fitted@T[:3,:3].T+T[:3,3]
  # Behind the innermost lay of the V. This is measured in chest space,
  # so a nod cannot cause a piece of throat to be visible below the wrap.
  newy=np.maximum(unit[:,1],-.0505-.0049*step((unit[:,2]-.558)/.03))
  cut=step((.605-unit[:,2])/.051)*step((.063-abs(unit[:,0]))/.025)
  unit[:,1]+=(newy-unit[:,1])*cut
  fitted=unit@back[:3,:3].T+back[:3,3]
  poses.append((fitted-skin0).ravel())
 a=np.array(poses)
 u,d,v=np.linalg.svd(a,full_matrices=False)
 rank=int((d>3.e-6).sum())
 for i in range(rank):
  q=u[:,i]*d[i];amp=np.max(abs(q))
  rigkey(face,'领内 · %02d'%(i+1),skin0+v[i].reshape(-1,3)*amp,zip(times,q/amp),-1.08,1.08)
 note('喉颈',rank,'max error mm',round(float(np.max(abs(a-(u[:,:rank]*d[:rank])@v[:rank]))*1000),4))
 S.frame_set(97)
fit_throat()
