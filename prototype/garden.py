# East precinct. Garden proportions and reconstructed bridge details are interpretive.
# World transform and mesh batching are supplied by the host file.
def build_garden():
    from math import sin,cos,pi,hypot
    from random import Random
    r=Random(1379)
    U=r.uniform
    tau=pi*2
    def palette(name,colors,q=.76):
        return [mat('苑囿 · '+name+' '+str(i+1),c,q,2.75 if name in ['湖石','红砂岩','石栏','青砖铺面','水痕'] else 0,.32 if name=='湖石' else .11) for i,c in enumerate(colors.split())]
    stones=palette('红砂岩','865846 9e6a55 b77b61 925e50 aa725b',.64)
    dark=palette('水痕','513c37 5e4339 724f41',.37)
    tiles=palette('青砖铺面','747778 7a7e7e 838683 82827b 6d7270',.44)
    rail=palette('石栏','c6bfb0 b2afa5 bdb8aa',.56)
    foliage=palette('水草','566631 748743 4b692f 596e3a 8d9146 69723c 938043',.55)
    leafunderside=palette('残荷','997037 74743c 84863e 805532',.52)
    rock=palette('湖石','5c6255 6d7063 74756a 565c55 808077',.82)
    turf=mat('苑囿 · 苔地','526134',.91,.67,.35)
    silt=mat('苑囿 · 驳岸水垢','394139',.72)
    def span(x1,x2,y1,y2,z1,z2,m):
        box((x1+x2)/2,(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1,m)
    # No solid ground underneath the water above z=-1
    for sign in [-1,1]:
        box(0,sign*35.5,-.506,110,29,1,turf)
        box(sign*43.5,0,-.506,23,42,1,turf)
        box(0,sign*22.18,-.071,66,2.36,.14,brick)
        box(sign*33.18,0,-.071,2.36,42,.14,brick)
        box(-8,sign*36.68,-.075,3.1,26.64,.15,tiles[1])
    box(0,0,-.31,64,42,.12,water)
    box(0,0,-.52,20.8,15.6,1,brick)
    # Bonded paving slabs on all four margins, central terrace and landings
    def pavement(cx,cy,w,d,nx,ny,z):
        for i in range(nx):
            for j in range(ny):
                box(cx-w/2+w*(i+.5)/nx,cy-d/2+d*(j+.5)/ny,z-.026+U(-.001,.001),w/nx-.013,d/ny-.012,.052,r.choice(tiles))
    pavement(0,0,20.2,15,24,18,0)
    for sign in [-1,1]:
        pavement(0,22.33*sign,65.4,1.96,64,3,.006)
        pavement(33.32*sign,0,1.98,42.64,3,42,.006)
    def bank(x,y,dx,dy,L):
        def course(a,b,width,step,colors):
            n=max(1,round(L/step))
            for j in range(n):
                t=L*((j+.5)/n-.5)
                box(x+t*dx,y+t*dy,(a+b)/2,
                    (L/n-.011 if dx else width),(width if dx else L/n-.011),b-a,r.choice(colors))
        course(-.86,-.19,.34,1.15,dark)
        course(-.188,.005,.35,1.05,stones)
        course(.009,.087,.454,1.36,stones)
    for sign in [-1,1]:
        bank(0,sign*21.12,1,0,64.6)
        bank(sign*32.12,0,0,1,42)
        bank(0,sign*7.66,1,0,20.6)
        bank(sign*10.26,0,0,1,14.9)
    # Brick-and-sandstone segmental arch. Deck and arch barrel have independent curves.
    mid=-14.4
    bx=-8
    def arch(t):
        return 1.145-1.35*(t/5.0)**2
    def deck(t):
        return .092+.835*(1+cos(pi*t/6.73))
    def cross(X1,X2,t,z,v,h,s,m):
        a=(X1,mid+t,z); b=(X2,mid+t,z); c=(X2,mid+v,h); d=(X1,mid+v,h)
        e=(X1,mid+t,z-s); f=(X2,mid+t,z-s); g=(X2,mid+v,h-s); i=(X1,mid+v,h-s)
        for pts in [[a,b,c,d],[i,g,f,e],[e,f,b,a],[b,f,g,c],[c,g,i,d],[d,i,e,a]]:
            face(pts,m)
    for sign in [-1,1]:
        box(bx,mid+5.86*sign,-.29,3.18,1.72,1.00,brick)
        for o in [-1,1]:
            box(bx+o*1.54,mid+5.86*sign,-.33,.29,1.74,.96,stones[1])
    for j in range(41):
        u=-5+10*j/41
        v=-5+10*(j+1)/41
        a=arch(u); b=arch(v)
        for sign in [-1,1]:
            x=bx+sign*1.47
            cross(x-.12,x+.12,u+.004,a+.32,v-.004,b+.32,.32,stones[1] if j==20 else r.choice(rail))
        face([(bx-1.45,mid+u,a),(bx-1.45,mid+v,b),(bx+1.45,mid+v,b),(bx+1.45,mid+u,a)],brick)
    for j in range(46):
        t=-6.73+13.46*j/46
        v=-6.73+13.46*(j+1)/46
        a=deck(t); b=deck(v)
        cross(bx-1.65,bx+1.65,t+.003,a,v-.003,b,.133,r.choice(tiles))
        for sign in [-1,1]:
            x=bx+sign*1.44
            face([(x,mid+t,a-.12),(x,mid+v,b-.12),(x,mid+v,max(-.27,arch(v)+.23)),(x,mid+t,max(-.27,arch(t)+.23))][::-sign],brick)
            cross(x-.15,x+.15,t,a+.14,v,b+.14,.19,r.choice(rail))
    def post(x,y,z,sz=1):
        m=r.choice(rail)
        box(x,y,z+.52*sz,.192*sz,.192*sz,sz,m)
        for a,w,b in [(.17,.26,.14),(.275,.23,.05),(.91,.22,.052),(1.007,.265,.084),(1.082,.19,.06)]:
            box(x,y,z+sz*a,sz*w,sz*w,sz*b,m)
        def ring(z1,r1,z2,r2):
            for k in range(8):
                def pt(h,R,l):
                    return (x+sz*R*cos(l*pi/4),y+sz*R*sin(l*pi/4),z+sz*h)
                p=[pt(z1,r1,k),pt(z1,r1,k+1),pt(z2,r2,k+1)]
                if r2>0:p.append(pt(z2,r2,k))
                face(p,m)
        ring(1.10,.07,1.165,.123);ring(1.165,.123,1.245,.087);ring(1.245,.087,1.32,0)
    def railing(A,B,sz=1):
        def at(t,h):
            return tuple(a+(b-a)*t for a,b in zip(A,B))[:2]+(A[2]+t*(B[2]-A[2])+sz*h,)
        for h,w in [(.245,.099),(.77,.084),(.87,.13)]:
            beam(at(.01,h),at(.99,h),w*sz,w*sz,r.choice(rail))
        for t in [.2,.4,.6,.8]:
            beam(at(t,.26),at(t,.76),.059*sz,.066*sz,rail[1])
    for sign in [-1,1]:
        x=bx+1.43*sign
        for j in range(11):
            t=-6.73+13.46*j/10
            P=(x,mid+t,deck(t))
            post(*P)
            if j:railing(prev,P)
            prev=P
        for X,Y,dx,dy,L,n in [(sign*10.21,.05,0,1,14.65,9),(0,sign*7.57,1,0,11.95,7)]:
            for j in range(n+1):
                t=L*(j/n-.5)
                P=(X+dx*t,Y+dy*t,.07)
                post(*P,.82)
                if j:railing(prev,P,.82)
                prev=P
    # Opposed projections and textured ramps
    for sign in [-1,1]:
        y=sign*19.39
        box(20,y,-.48,7.4,3.34,1,stones[1])
        pavement(20,y,7.4,3.34,9,5,.065)
        bank(20,17.78*sign,1,0,7.5)
        for i in range(6):
            x=-20; yi=sign*(20.81-i*.36); zi=.06-i*.123
            box(x,yi,zi-.2,3.7,.38,.4,tiles[i%4])
            for o in [-1,1]:box(x+1.82*o,yi,zi-.14,.21,.38,.38,stones[2])
    # Broken banks of limestone, sedge clumps, aquatic leaves in shallow margins.
    def crag(x,y,z,h,w):
        n=8; m=r.choice(rock); a=U(0,tau); k=U(-.22,.22)
        f=[U(.61,1.34) for j in range(n)]
        for i,(s,q) in enumerate([(0,.82),(.16,1),(.6,.77),(.87,.64),(1,.29)]):
            ring=[]
            for j in range(n):
                ang=a+tau*j/n
                rad=q*w*f[j]*U(.8,1.22)
                ring.append((x+rad*cos(ang)+k*h*s,y+.73*rad*sin(ang),z+h*(s+U(-.086,.086))))
            if i:
                for j in range(n):
                    face([last[j-1],last[j],ring[j],ring[j-1]],m if r.random()<.87 else r.choice(rock))
            last=ring
        face(ring,m)
    def grass(x,y,z,h):
        for i in range(15):
            a=U(0,tau); b=U(.21,.94)*h; L=U(.4,1.21)*h; m=r.choice(foliage)
            def P(v,w):
                return (x+(v*v+.065)*b*cos(a)-w*sin(a), y+(v*v+.065)*b*sin(a)+w*cos(a), z+L*(1.65*v-.88*v*v))
            w=.026*h
            face([P(0,-w),P(0,w),P(.54,w),P(.54,-w)],m)
            face([P(.54,-w),P(.54,w),P(1,0)],m)
    for X,Y in [(-26,25),(23,27),(37,7),(-37,-15),(-17,-25),(16,-26),(-28,26),(38,-19),(-38,5),(-11,-31),(28,35),(-31,36)]:
        for i in range(11):
            h=U(1.9,4.2) if i==0 else U(.55,2)
            x=X+U(-2,2);y=Y+U(-1,1)
            crag(x,y,-.22,h,U(.45,1.47))
            grass(x+U(-1,1),y-.75,-.025,U(.65,1.28))
    for X,Y in [(30,17),(-28,-18),(27,-19),(-29,13),(7.8,-8.55),(-12,-5),(10.97,4),(14,-20.44),(-16.3,-20.39),(31,1),(-31,6),(5,20)]:
        for i in range(8):
            grass(X+U(-.47,.47),Y+U(-.32,.32),-.36,U(.46,1.49))
        for i in range(19):
            x=X+U(-2.36,2.36); y=Y+U(-1.49,1.49)
            if abs(x)>31.5 or abs(y)>20.6 or (abs(x)<10.75 and abs(y)<8.08):continue
            R=U(.124,.42); a=U(0,tau);z=-.244+(U(.095,.61) if r.random()<.45 else U(.001,.008))
            if z>-.19:rod((x+.06,y+.11,-.31),(x,y,z),.009,foliage[1],5)
            m=r.choice(foliage if r.random()<.84 else leafunderside)
            tilt=U(-.34,.34) if z>-.19 else .025
            def leaflet(t):
                return (x+R*cos(t),y+.9*R*sin(t),z+R*(.083+.044*cos(t*5)+tilt*sin(t)))
            for j in range(12):
                face([(x,y,z),leaflet(a+j*.5),leaflet(a+(j+1)*.5)],m)
    for j in range(130):
        x=U(-29,29);y=U(-20,-8.2);z=-.244+U(0,.004);a=U(0,tau)
        if abs(x+8)<2:continue
        face([(x+.094*cos(a+t),y+.053*sin(a+t),z) for t in [0,1.25,3.14,4.83]],r.choice(leafunderside))
build_garden()

