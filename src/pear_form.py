"""Neutral topology for a single Shu Palace merchant. Units are mm here."""
import gzip, json, numpy as np
from pathlib import Path
from collections import Counter,defaultdict
dirp=Path(__file__).resolve().parents[1]
def head_cage():
    folder=dirp/'assets/mpfb'
    group='';eye=[set(),set()];quads=[];v=[]
    for line in (folder/'base.obj').read_text('utf8').splitlines():
        p=line.split()
        if not p: continue
        if p[0]=='v':v.append([float(c) for c in p[1:4]])
        if p[0]=='g':group=p[1]
        if p[0]=='f' and group in ('body','joint-l-eye','joint-r-eye'):
            q=[int(k.split('/')[0])-1 for k in p[1:]]
            if group=='body':quads.append(q)
            else:eye[int(group=='joint-r-eye')].update(q)
    v=np.array(v)
    for name,power in (('young',.807),('old',.193)):
        with gzip.open(folder/f'asian-male-{name}.target.gz','rt') as fi:
            for line in fi:
                r=line.partition('#')[0].split()
                if r:v[int(r[0])]+=power*np.float64(r[1:4])
    a,b=[v[sorted(r)].mean(0) for r in eye]
    v-=(a+b)*.5
    v=v[:,[0,2,1]]*np.array([100.,-100.,100.])+[0,-76,0]
    faces=np.array([q for q in quads if min(v[q,2])>=-164])
    idx=np.unique(faces.ravel())
    return v[idx],np.searchsorted(idx,faces),idx
def border(p,faces):
    edges=Counter(tuple(sorted((f[i-1],j))) for f in faces for i,j in enumerate(f))
    graph=defaultdict(list)
    for (a,b),c in edges.items():
        if c==1:
            graph[a].append(b);graph[b].append(a)
    out=[]
    while graph:
        a=min(graph);row=[]
        while a in graph:
            row.append(int(a));xx=graph.pop(a)
            if not any(j in graph for j in xx): break
            a=next(j for j in xx if j in graph)
        out.append(row)
    return out
if __name__=='__main__':
    p,faces,idx=head_cage()
    print(p.shape,faces.shape,p.min(0),p.max(0))
    x,y,z=p.T
    for ring in border(p,faces):
        print(len(ring),p[ring].mean(0).round(2),p[ring].min(0).round(2),p[ring].max(0).round(2))
    print('midline')
    print(' '.join('%d/%g/%g'%(j,round(y[j],1),round(z[j],1)) for j in np.argsort(-z) if abs(x[j])<.01 and y[j]<-60))

def adjacency(faces):
    neighbors=defaultdict(set)
    perface=defaultdict(list)
    for f in faces:
        for i,j in enumerate(f):
            neighbors[j].update((f[i-1],f[(i+1)%len(f)]));perface[j].append(f)
    return neighbors,perface
def strip(faces,start,nxt,n=60):
    nb,pf=adjacency(faces)
    a=[start,nxt]
    for _ in range(n):
        co,pr=a[-1],a[-2]
        more=nb[co]-{w for f in pf[co] if pr in f for w in f}
        if len(more)!=1:break
        cur=int(more.pop())
        if cur in a:break
        a.append(cur)
    return a
def showp(p,ids):
    print(' '.join('%d/%g/%g/%g'%(j,*p[j].round(1)) for j in ids))

def step(x):
    x=np.clip(x,0.,1.);return x*x*(3-2*x)
def gauss(x):return np.exp(-x*x)
def reflect(p):
    rev=np.empty(len(p),'i')
    lookup={tuple(r):k for k,r in enumerate(p.round(4))}
    for j,(x,y,z) in enumerate(p.round(4)):
        v=lookup.get((-x,y,z))
        rev[j]=v if v is not None else np.argmin(((p-[-x,y,z])**2).sum(axis=1))
    return rev
def field(knot,delta,p,smooth=.32):
    # Polyharmonic displacement with an affine tail in 3D. No time-varying
    # mapping: the identity is modelled once, before expression animation.
    def dist(a,b):return np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)
    def aug(a):return np.c_[a,np.ones(len(a))]
    A=aug(knot)
    K=np.block([[dist(knot,knot)-np.eye(len(knot))*smooth,A],[A.T,np.zeros((4,4))]])
    sol=np.linalg.solve(K,np.r_[delta,np.zeros((4,delta.shape[1]))])
    return np.vstack([np.c_[dist(q,knot),aug(q)]@sol for q in np.array_split(p,1+len(p)//420)])
def head_shape():
    p,f,baseid=head_cage()
    rev=reflect(p)
    x,y,z=p.T
    controls={}
    def setpt(i,a,b,c):
        assert x[i]>-.01
        controls[i]=[a,b,c]
        controls[rev[i]]=[-a,b,c]
    # Independently measured sagittal silhouette, with additional internal
    # landmarks to preserve the septum, philtrum and folds of the lip.
    for i,b,c in [(1003,-76,82.5),(971,-83,74),(1681,-89,64),(251,-92,57),(244,-94.5,45),(1758,-97,34),(234,-101.35,19.5),(227,-101,12.6),(169,-99.3,4),(132,-97.8,-3.3),(135,-100.8,-12.1),(1501,-107.8,-22.1),(201,-113,-29.4),(1572,-116.1,-35.6),(294,-116.5,-38.5),(297,-115.3,-43.1),(302,-112.8,-45.7),(307,-109.6,-47.25),(317,-104.5,-47.5),(343,-104,-49.3),(1780,-104.6,-54.4),(362,-105.9,-58.6),(455,-106.5,-60.9),(466,-106.3,-62.2),(467,-106,-63.9),(509,-104.8,-65.8),(468,-102.3,-66.6),(474,-100,-66.84),(520,-98.6,-66.99),(537,-98.5,-67.12),(540,-98.5,-67.20),(523,-98.6,-67.31),(493,-100,-67.77),(494,-102.3,-68.58),(513,-103.7,-70.75),(495,-104.3,-73.45),(496,-103.9,-75.1),(492,-102.4,-77.05),(1775,-100.2,-79.82),(491,-99.3,-82.91),(733,-101.4,-91.2),(1600,-102.5,-97.55),(1649,-101.6,-101.85),(1663,-98.47,-106.4),(732,-91.86,-109.9),(780,-74,-111.1)]:
        setpt(i,0,b,c)
    for it in [
        (2436,15.2,-98.7,13.3),(2405,31.9,-95.6,12.4),(2434,38.3,-93.3,14.4),(2477,49.5,-84.1,13.1),
        (2406,25.9,-96.4,12.2),(2315,30.2,-89.96,-11.47),(2312,42.2,-85.7,-9.6),(2318,15.8,-91,-9.34),
        (2327,29.3,-91.3,7.04),(2322,47.3,-81.4,.15),(2334,13.2,-91.1,-3.8),(2391,45.1,-86.05,6.83),
        (2501,8.35,-109.3,-31.97),(2513,6.6,-114.1,-37.4),(2505,16.9,-99.62,-34.54),
        (3633,19.51,-96.5,-41.3),(3636,18.43,-100.4,-39.2),(2551,18.2,-101.8,-42.9),
        (2509,14.56,-104.3,-43.12),(2549,11.8,-101,-45.49),(2556,3.8,-102.6,-47.55),
        (2519,6.76,-111.2,-43.41),(2542,9.3,-106,-42.3),(2552,18.14,-97.88,-44.39),(2522,4.35,-105.1,-45.39),
        (3714,20.18,-93,-47.94),(3713,14.6,-96.13,-50.5),(3725,29.3,-89.3,-35.95),(3873,42.4,-86.65,-36.92),
        (3891,50.34,-81.1,-40.61),(3893,58.4,-75.1,-31.22),
        (2571,3.01,-106.2,-58.45),(2667,3.31,-106.8,-60.72),(2675,3.12,-106.44,-62.28),
        (2664,12.79,-103.28,-62.16),(2623,19.7,-98.71,-62.16),(2588,23.33,-95.4,-60.96),
        (2589,28.27,-90.41,-58.9),(2674,6.87,-102.11,-66.38),(2666,12.3,-100.12,-65.49),
        (2679,12.15,-98.85,-65.89),(2632,19.19,-95.48,-64.74),(2650,20.95,-94.16,-64.99),
        (2642,25.19,-91.25,-63.61),(2648,24.3,-92.1,-63.6),(2621,24.3,-93.33,-62.81),
        (2651,20.75,-95.1,-65.9),(2684,16.51,-97.84,-67.18),(2690,12.1,-100.02,-67.99),(2696,6.22,-101.95,-68.75),
        (2689,12.3,-99.1,-66.9),(2695,6.25,-99.9,-67.61),(3925,12.94,-97.12,-66.1),(2733,11.94,-97.31,-66.35),
        (2698,6.1,-102.78,-74.7),(3723,33.2,-87.5,-62.9),(3721,33.2,-85.3,-72.6),(3749,39.83,-80.26,-70.24),
        (3813,54.1,-46.8,-79.09),(3814,59.42,-44.52,-68.02),(3815,63.31,-41.52,-56.59),
        (2913,47.32,-26.44,-81.4),(3038,40.5,-45.8,-90.42),(3523,33.23,-30.41,-106.41),(3172,27.7,-29.6,-130.4),
        (3677,69.3,-28.3,-35.3),(3017,70.2,-31.1,-22.6),(3965,70.7,-27,.8),(3961,70,-32,14.4),
        (4123,68.51,-30.3,30.6),(4114,66.1,-35.72,44.57),(3147,62.63,-30,61.98),
        (4002,84.6,14.22,-3.7),(4004,82.69,18.8,-14.5),(4014,77.9,-1.34,-46.4),(4028,71.9,-10.9,-33.5),(3976,79.7,1.4,8.2)
    ]:setpt(*it)
    for i in np.flatnonzero((y>30)&(x>=0)&(np.arange(len(p))%6==0)):
        setpt(i,x[i],y[i],z[i])
    for i in np.flatnonzero((z<-129)&(x>=0)&(np.arange(len(p))%3==0)):
        setpt(i,x[i]*1.026,y[i]-2.13,z[i])
    upper=np.array([0,1,2,3,4,5,6,7,23,24,25,26,27])
    # A sequence of 28-point closed anatomical loops from the conjunctiva
    # to the outer crease. The upper and lower margins meet at both canthi.
    ri=np.array([strip(f,*a) for a in ((3191,3190),(4332,4333),(2238,2237),(3579,3580),(2240,2239),(2242,2241),(2327,2326))])
    assert ri.shape==(7,28)
    offsets=np.array([0.,3.45,6.44,8.45,10.06,11.12,11.96,12.56,12.85,12.4,11.34,10.09,8.28,5.83,3.02,0.,-3.27,-6.79,-9.09,-10.4,-11.4,-12.,-12.49,-12.39,-11.56,-9.62,-6.65,-3.31])
    heights=np.array([3.81,3.62,3.15,2.52,1.79,1.07,.42,-.08,-.63,-1.16,-1.67,-2.36,-2.98,-3.44,-3.78,-3.95,-3.94,-3.7,-3.42,-3.25,-3.13,-3.2,-3.36,-2.88,-2.31,-.27,2.16,3.42])
    arc_y=-77.56-np.sqrt(np.maximum(2.,13.45**2-.87*offsets**2-heights**2))
    arc_y-=.59
    for j,k in enumerate(ri[3]):
        setpt(k,30.35+offsets[j],arc_y[j],heights[j])
    pick=np.array(list(controls.keys()))
    new=p+field(p[pick],np.array(list(controls.values()))-p[pick],p,.60)
    # Corrections for the upper lid fold and internal turn under the rim.
    # Place the actual margin on the ocular globe, without displacing the
    # base of the epicanthal fold at the tear duct.
    rings=[];eyes=[]
    for sign in (-1,1):
        ids=ri if sign>0 else rev[ri]
        rings.append(ids)
        cc=np.array([sign*30.35,-77.56,.205*sign])
        eyes.append(cc)
        for i,k in enumerate(ids[:6]):
            u,v,w=new[k].T
            outer=step((abs(offsets)-7.2)/5.7)
            relation=(np.isin(np.arange(28),upper)*2-1)
            rim=np.array([-1.52,-.72,-.31,0.,.68,1.93])[i]
            dx=offsets+np.sign(offsets)*outer*rim
            dz=heights+rim*(1.-.6*outer)*relation
            on=-np.sqrt(np.maximum(1.,13.45**2-.87*dx**2-dz**2))
            vec=np.array([dx*sign,on+[1.35,.61,.09,-.45,-1.18,-1.62][i],dz]).T+cc
            if i>=4:
                w0=np.minimum(.75,(i-3)*(.136+.5*outer))[:,None]
                vec=vec*(1-w0)+new[k]*w0
            new[k]=vec
    # Very slight asymmetry: a higher left cheek, the knot of the nose,
    # and one side of the answering smile. Never morph the silhouette per view.
    X,Y,Z=new.copy().T;mask=step((-Y-37)/51)
    def patch(a,b,u,v):return gauss((abs(X)-a)/u)*gauss((Z-b)/v)*mask
    new[:,0]+=.72*patch(3,-39,18,21)+.53*patch(3,-90,26,22)
    new[:,1]+=.53*np.sign(X)*patch(46,-43,25,31)
    new[:,2]+=np.sign(X)*(.77*patch(23,-64,21,17)+.424*patch(41,-27,24,22)+.73*patch(32,18,21,7))
    # The alar groove, nasolabial plane, lower orbital pad and chin.
    # A resting mouth is not perfectly level but is less raised at rest.
    def g2(dx,dz,sx,sz):return mask*gauss((abs(X)-dx)/sx)*gauss((Z-dz)/sz)
    new[:,2]-=3.31*g2(24.,-64.3,11.65,14.4)+.49*g2(12.,-66.5,9.,12.5)
    new[:,1]+=1.53*g2(23.,-61.9,10.2,12.5)+.37*g2(27.,-67.,3.8,4.7)
    new[:,1]+=.78*g2(14.,-10.4,8.65,4.8)
    new[:,1]-=1.47*g2(32.,-9.78,14.6,3.8)+1.2*g2(44.,-24.,17.,11.)
    new[:,1]+=.72*g2(33.,-14.65,15.,2.71)+.64*g2(15.,-5.,5.,5.2)
    new[:,1]+=.94*g2(20.1,-43.,3.3,10.45)
    new[:,1]+=1.18*g2(21.3-.467*(Z+48.),-54.,3.55,14.04)
    new[:,1]-=.82*g2(13.7,-40.2,4.42,5.7)+.62*g2(4.,-38.4,4.7,5.4)
    new[:,1]-=.65*g2(3.47,-54.4,1.96,6.1)+.52*g2(33.,17.,17.,6.)
    new[:,1]+=1.33*g2(47.8,-52.,13.4,17.1)+.46*g2(0.,-91.6,2.1,5.9)
    new[:,1]-=.93*g2(9.7,-74.,5.2,2.9)
    return new,f,np.array(rings),np.array(eyes)
def frontpx(p):
    x,y,z=p.T
    v=658.-z/.201
    u=527.+.026*(v-658.)+x/.215
    return np.stack((u,v),axis=1)
def sidepx(p):
    x,y,z=p.T
    return np.stack((574.+y/.215,651.-z/.2245),axis=1)

