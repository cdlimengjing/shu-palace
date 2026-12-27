"""Make four dissimilar outcrops. C++20 library expected at work/scholar_rock.dll or .so.
Kept separate from Blender so the mesh caches work on any platform."""
from pathlib import Path
import os,ctypes as ct, numpy as np
root=Path(__file__).resolve().parents[1]
lib=ct.CDLL(str(root/'work'/('scholar_rock.dll' if os.name=='nt' else 'scholar_rock.so')))
field=lib.rock
field.argtypes=[ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.POINTER(ct.c_int)]
field.restype=ct.c_int
def extract(n,seed):
    v=np.zeros((n**3,3),'f')
    q=np.zeros((n**3*3,4),'i')
    nf=ct.c_int(-1)
    nv=field(n,seed,v.ctypes.data,q.ctypes.data,ct.byref(nf))
    assert nv>100 and nf.value>100
    v=v[:nv].copy()
    q=q[:nf.value].copy()
    assert q.min()==0 and q.max()<nv
    # Connected stone only. Drop any grains that a deep occlusion disconnected.
    component=np.arange(nv)
    for k in range(800):
        last=component.copy()
        label=component[q].min(axis=1)
        for j in range(4):np.minimum.at(component,q[:,j],label)
        component=component[component]
        if np.array_equal(last,component):break
    main=component==np.bincount(component).argmax()
    mask=main[q[:,0]]
    q=np.asarray((np.cumsum(main)-1)[q[mask]],np.int32)
    v=v[main]
    # A small volume preserving pass leaves striations visible in silhouette.
    ix=q.ravel();iy=np.roll(q,-1,1).ravel()
    count=np.bincount(ix)
    assert np.all(count>0)
    for s in (.39,-.247,.29,-.137):
        pts=np.stack([np.bincount(ix,x[iy])/count for x in v.T],1)
        v+=s*(pts-v)
    volume=np.sum(np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,3]]-v[q[:,0]])*v[q[:,0]])/3
    assert volume>.025
    print('Sculpture',seed,len(v),len(q),float(volume),v.min(0),v.max(0),flush=True)
    return v,q
if __name__=='__main__':
    data={}
    for k,(n,s) in enumerate(((116,3619),(95,2151),(109,8618),(87,3824),(78,4535))):
        data['v'+str(k)],data['q'+str(k)]=extract(n,s)
    np.savez_compressed(root/'records/karst.npz',**data)
