# Chengyun Hall. Distances in metres, local origin on finished floor.
def chengyun_furnishings():
    from math import sin, cos, pi, exp
    from random import Random
    rng=Random(1600)
    rose=mat('CY | Suanzhi','732F1C',.32,7,.007)
    rose2=mat('CY | Lacquer edge','8D4530',.31)
    dark=mat('CY | Dark hardwood','331E1A',.29)
    cinn=mat('CY | Vermilion silk','993326',.53)
    moss=mat('CY | Inset damask','345047',.38)
    saffron=mat('CY | Chair brocade','C6954F',.52)
    pag=mat('CY | Bamboo paper','F5E0AF',.69,74,.001)
    paper2=mat('CY | Page edges','C7AA75',.62)
    bone=mat('CY | Glazed porcelain','EEE9D7',.17)
    cobalt=mat('CY | Underglaze','29486B',.16)
    tea=mat('CY | Tea','976429',.10)
    ink=mat('CY | Ink','1A1818',.24)
    ink2=mat('CY | Scumbled ink','625B4A',.66)
    ink3=mat('CY | Distant peaks','A19374',.69)
    bronze=mat('CY | Patinated bronze','73583D',.30,7,.02,.48)
    russet=mat('CY | Runner','803423',.71,14,.01)
    bamboo=mat('CY | Bamboo','AB783D',.39)
    verm=mat('CY | Seal','AB3623',.68)
    if hasattr(rose,'node_tree'):
        nt=rose.node_tree
        tex=next(n for n in nt.nodes if n.type=='TEX_NOISE')
        coord=next(n for n in nt.nodes if n.type=='TEX_COORD')
        stretch=nt.nodes.new('ShaderNodeVectorMath')
        stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=(.35,7.1,2.9)
        nt.links.new(coord.outputs['Object'],stretch.inputs[0])
        nt.links.new(stretch.outputs[0],tex.inputs[0])
    def lathe(x,y,z,profile,sides=24):
        ring=lambda r,h:[(x+r*cos(2*pi*i/sides),y+r*sin(2*pi*i/sides),z+h) for i in range(sides)]
        loop=None
        for r,h,m in profile:
            top=ring(r,h)
            if loop is not None:
                for j in range(sides):
                    face([loop[j-1],loop[j],top[j],top[j-1]],m)
            else: face(top[::-1],m)
            loop=top
        face(loop,profile[-1][-1])
    def line(points,r,m,n=6):
        for p,q in zip(points,points[1:]): rod(p,q,r,m,n)
    def rosette(x,y,z,r,m,k=10):
        for a in [pi*2*i/k for i in range(k)]:
            p=[(x+r*l*cos(a+t),y,z+r*l*sin(a+t)) for t,l in ((0,.13),(.17,.55),(0,1),(-.17,.55))]
            face(p[::-1],m)
        rod((x,y,z),(x,y-.008,z),r*.2,m,16)
    def sill(x,y,z,w,d,t,m,edge):
        box(x,y,z,w,d,t,m)
        box(x,y,z+t*.3,w+.028,d+.028,t*.22,edge)
        box(x,y,z-t*.35,w+.018,d+.018,t*.13,edge)
    def table(x,y,z,w,d,h,hero=False):
        sill(x,y,z+h-.045,w,d,.09,rose,rose2)
        box(x,y,z+h-.098,w-.14,d-.14,.055,dark)
        box(x,y,z+h-.12,w-.16,d-.16,.012,gold if hero else rose2)
        for a in (-1,1):
            px=x+a*(w*.5-.155); py=y+a*(d*.5-.155)
            box(x,py,z+h-.186,w-.30,.068,.119,rose)
            box(px,y,z+h-.186,.068,d-.30,.119,rose)
            box(x,py,z+h-.245,w-.29,.074,.016,rose2)
            box(px,y,z+h-.245,.074,d-.29,.016,rose2)
            box(px,y,z+.21,.054,d-.26,.052,rose)
            for b in (-1,1):
                q=y+b*(d*.5-.155)
                box(px,q,z+(h-.135)*.5,.089,.089,h-.135,rose)
                for lev,s,t in [(0.027,.111,.054),(.064,.101,.013),(h-.25,.099,.029)]:
                    box(px,q,z+lev,s,s,t,rose2)
                beam((px,q,z+h-.38),(px-.18*a,q,z+h-.214),.058,.058,rose)
                beam((px,q,z+h-.345),(px,q-.116*b,z+h-.214),.05,.05,rose)
                if hero:
                    for t in (-1,1): box(px+t*.03,q-.045,z+.32,.004,.002,.48,rose2)
            if hero:
                for i in range(-5,6):
                    rosette(x+i*.143,py+a*.035,z+h-.184,.044,gold,6)
        if hero:
            for a in (-1,1):
                box(x,y+a*(d*.5-.044),z+h+.0003,w-.08,.003,.001,bamboo)
                box(x+a*(w*.5-.044),y,z+h+.0003,.003,d-.08,.001,bamboo)
    # Raised dais, central stair and runners.
    for z,w,d,h,m in [(.07,13.8,6.9,.14,dark),(.17,13.65,6.76,.075,rose2),(.405,13.37,6.55,.40,rose),(.64,13.63,6.77,.11,rose2),(.72,13.8,6.9,.06,rose)]:
        box(0,5.5,z,w,d,h,m)
    for i in range(5):
        y=0.61+.33*i; h=(i+1)*.15
        box(0,y,h*.5,4.3,.345,h,dark)
        box(0,y,h-.02,4.37,.36,.04,rose2)
        box(0,y-.017,h+.004,2.45,.348,.011,russet)
        box(0,y-.184,h-.07,2.45,.014,.15,russet)
        for a in (-1,1): box(a*1.135,y-.017,h+.012,.024,.346,.006,saffron)
    box(0,-1.76,.007,2.45,4.45,.013,russet)
    for a in (-1,1):
        for j in (1.10,1.16): box(a*j,-1.76,.016,.02,4.45,.004,saffron)
        for j in range(5):
            x=a*(2.53+.893*j)
            rosette(x,2.211,.401,.159,gold)
            for k in (-1,1): box(x+.39*k,2.203,.401,.038,.043,.37,rose2)
        for x in (2.43,3.84,5.21,6.60):
            lathe(x*a,2.39,.75,[(.125,0,dark),(.125,.08,rose2),(.089,.13,rose),(.084,.93,rose),(.125,.965,gold),(.138,1.03,rose2),(.08,1.12,gold),(.024,1.16,gold)],12)
        for h in (1.02,1.58): box(4.52*a,2.39,h,4.24,.085,.092,rose2)
        for i in range(21):
            x=(2.45+.205*i)*a
            beam((x,2.39,1.06),(x+.143*a,2.39,1.54),.035,.045,rose)
            beam((x+.143*a,2.39,1.06),(x,2.39,1.54),.035,.045,rose)
    # Seven leaves, silk ground with gilt petal and cloud bands.
    for j in range(-3,4):
        x=j*1.47; y=7.1-.19*abs(j)**1.62; h=4.92-.35*abs(j)
        box(x,y,.75+h*.5,1.45,.15,h,rose)
        box(x,y-.086,.75+h*.55,1.225,.04,h*.80,moss if j else cinn)
        for sign in (-1,1):
            box(x+sign*.64,y-.14,.75+h*.50,.046,.06,h-.04,gold)
            box(x+sign*.562,y-.122,.75+h*.55,.018,.025,h*.76,gold)
            for edge in (.172,.93):
                box(x,y-.12,.75+h*edge,1.13,.035,.033,gold)
            box(x+sign*.696,y, .75+h*.5,.071,.26,h+.12,rose2)
        sill(x,y,.75+h,1.51,.315,.108,rose,gold)
        rosette(x,y-.135,.75+h*.546,.486,gold,12)
        for z in (.75+h*.298,.75+h*.79):
            rosette(x,y-.136,z,.221,saffron,8)
            for a in (-1,1):
                pts=[]
                for i in range(23):
                    t=i/22; ang=pi*(.34+2.22*t)
                    pts.append((x+a*(.308+cos(ang)*(.186-.16*t)),y-.164,z+sin(ang)*(.21-.185*t)))
                line(pts,.013,gold)
    # Elevated seat.
    sill(0,5.58,.847,3.0,1.85,.19,dark,rose2)
    for a in (-1,1):
        for b in (-1,1):
            x=a*.99;y=5.58+.56*b
            box(x,y,1.20,.154,.154,.55,dark)
            for z in (1.01,1.427): box(x,y,z,.18,.18,.041,gold)
        box(a*1.015,5.58,1.844,.083,1.23,.67,rose2)
        rod((a*1.015,4.88,2.157),(a*1.015,6.23,2.157),.074,gold)
        rosette(a*1.015,4.875,2.157,.06,dark)
        box(a*1.013,6.139,2.26,.146,.19,1.79,rose2)
    sill(0,5.58,1.51,2.33,1.47,.16,rose,gold)
    box(0,5.48,1.654,1.868,1.095,.122,saffron)
    box(0,6.142,2.28,1.975,.14,1.546,rose)
    box(0,6.039,2.395,1.61,.085,1.112,cinn)
    rosette(0,5.99,2.39,.476,gold)
    sill(0,6.132,3.097,2.33,.235,.16,rose,gold)
    def vase(x,y,z):
        lathe(x,y,z,[(.113,0,bone),(.123,.028,cobalt),(.112,.043,bone),(.19,.176,bone),(.221,.325,bone),(.214,.371,cobalt),(.19,.404,bone),(.098,.457,bone),(.076,.50,cobalt),(.073,.61,bone),(.115,.664,bone),(.113,.675,cobalt),(.095,.675,bone),(.083,.622,dark)])
    for a in (-1,1):
        table(4.72*a,5.21,.75,1.47,.89,1.05)
        vase(4.72*a,5.21,1.80)
        for j in range(3):
            table(a*(8.3+5.86*j),6.62,0,3.78,1.18,1.11)
            for b in (-1,1): vase(a*(8.3+5.86*j)+b*1.20,6.62,1.11)
        for y in (-2.45,2.52,7.45):
            table(23.91*a,y,0,3.13,1.08,.93)
            vase(23.91*a,y,.93)
        for x,y,base in [(3.33,3.68,.75),(6.4,-.89,0),(11.92,-4.47,0)]:
            lathe(a*x,y,base,[(.38,0,bronze),(.38,.074,bronze),(.33,.098,gold),(.31,.224,bronze),(.14,.354,bronze),(.093,.628,bronze),(.174,.715,gold),(.27,.754,bronze),(.425,.96,bronze),(.39,1.137,bronze),(.43,1.161,gold),(.41,1.188,bronze),(.305,1.188,dark),(.253,1.238,bronze),(.18,1.345,bronze),(.066,1.398,gold),(.074,1.497,gold),(.003,1.548,gold)])
            for b in (-1,1):
                xp=a*x
                line([(xp+b*.39,y,1.067+base),(xp+b*.529,y,1.16+base),(xp+b*.563,y,1.326+base),(xp+b*.415,y,1.304+base),(xp+b*.34,y,1.16+base)],.031,bronze)
    # Scholar's table and a handscroll with mountain vignette.
    table(1.65,-5.90,0,2.10,.96,.86,True)
    lathe(2.21,-6.07,.86,[(.052,.001,bone),(.055,.006,bone),(.075,.009,bone),(.090,.016,cobalt),(.090,.018,bone),(.072,.014,bone),(.048,.011,bone)])
    lathe(2.21,-6.07,.871,[(.027,0,bone),(.029,.008,cobalt),(.027,.014,bone),(.038,.019,bone),(.050,.034,bone),(.057,.050,cobalt),(.061,.068,bone),(.063,.071,cobalt),(.063,.074,bone),(.060,.074,bone),(.059,.066,bone),(.056,.058,bone),(.0558,.057,tea)],48)
    for j in range(16):
        t=j*pi/8
        coords=[(2.21+cos(t+dt)*r,-6.07+sin(t+dt)*r,.871+h) for dt,r,h in [(0,.039,.019),(.11,.051,.034),(0,.056,.047),(-.11,.051,.034)]]
        face(coords,cobalt)
    x=2.04;y=-5.72
    for z,dx,dy,dz,m in [(.868,.162,.201,.016,dark),(.884,.155,.197,.017,ink2),(.9,.147,.189,.017,ink)]:
        box(x,y,z,dx,dy,dz,m)
    for a in (-1,1):
        box(x+a*.067,y,.911,.013,.19,.011,dark)
        box(x,y+a*.089,.911,.129,.012,.011,dark)
    rod((x,y+.035,.909),(x,y+.035,.911),.043,ink,26)
    for i in range(3):
        x=2.275+i*.043
        rod((x-.02,-5.832,.869),(x+.017,-5.628,.869),.009,bamboo,12)
        rod((x-.02,-5.832,.869),(x-.023,-5.855,.869),.009,ink,12)
        for j in range(7):
            rad=.008*(1-.126*j)
            rod((x-.023-.001*j,-5.855-.005*j,.869),(x-.024-.001*j,-5.860-.005*j,.869),rad,ink if j>=3 else ink2,9)
    for j in range(3):
        x=.875+j*.091
        rod((x,-6.19,.902),(x,-5.65,.902),.041,pag if j!=1 else paper2,24)
        rod((x,-6.22,.902),(x,-6.193,.902),.014,dark,12)
        rod((x,-5.642,.902),(x,-5.615,.902),.014,dark,12)
        for q in (-.013,.013): rod((x,-5.928+q,.902),(x,-5.917+q,.902),.0425,russet,24)
    # Rolling silk edge and cabinet-maker's spindle finials.
    for sgn in [-1,1]:
        x=1.49+sgn*.342
        rod((x,-6.229,.886),(x,-5.746,.886),.026,paper2,36)
        rod((x,-6.241,.886),(x,-6.229,.886),.018,dark,20)
        rod((x,-5.746,.886),(x,-5.733,.886),.018,dark,20)
        rod((x,-6.25,.886),(x,-6.24,.886),.012,bamboo,20)
    box(1.49,-5.988,.861,.683,.47,.00197,paper2)
    box(1.49,-5.988,.8623,.636,.396,.00058,pag)
    for i in [-1,1]:
        for j in [-1,1]:
            box(1.49,-5.988+i*.202+j*.002,.86265,.641,.001,.00018,bronze)
    # Ink layers with disconnected crags, trees, delicate ripples and seals.
    def paint(pts,z,m):
        face([(1.49+x,-5.988+y,z) for x,y in pts],m)
    for k in range(3):
        mat0=[ink3,ink2,ink][k]
        z=.8628+k*.00018
        def height(x):
            h=-.023-k*.029
            for x0,y0,w0 in [(-.213,.148,.072),(-.088,.088,.053),(.053,.184,.058),(.152,.139,.051),(.242,.053,.046)]:
                h+=y0*(1-k*.18)*exp(-((x-x0-.023*k)/w0)**2)
            return h+.005*sin(248*x)+.004*cos(104*x)+rng.uniform(-.005,.005)
        x=-.299; h0=height(x)
        for i in range(175):
            x1=x+.0034; h1=height(x1)
            depth=rng.uniform(.004,.019)+.2*max(h0,0)
            paint([(x,h0-depth),(x1,h1-.011),(x1,h1),(x,h0)],z,mat0)
            if rng.random()<.63:
                paint([(x,h0-.006),(x-.012,h0-depth-.024),(x+.002,h0-.006)],z+.00002,mat0)
            x=x1;h0=h1
    for k in range(7):
        x0=rng.uniform(-.207,-.099); y0=rng.uniform(-.128,-.106)
        ht=rng.uniform(.043,.088)
        paint([(x0-.002,y0),(x0+.002,y0),(x0+.006,y0+ht)],.8634,ink)
        for j in range(16):
            r=rng.uniform(.2,1)
            dx=rng.uniform(-.022,.022)*(1.2-r)
            paint([(x0+.005*r,y0+ht*r),(x0+.005*r+dx,y0+ht*r-.008),(x0+.005*r,y0+ht*r-.004)],.8635,ink)
    for i in range(45):
        x=rng.uniform(-.263,.192); y=rng.uniform(-.168,-.127)
        paint([(x,y),(x+rng.uniform(.009,.089),y),(x+.007,y+.001)],.8636,ink2)
    for a in (-1,1):
        x=.263; y=.123
        box(1.49+x+a*.012,-5.988+y,.86362,.002,.026,.0001,verm)
        box(1.49+x,-5.988+y+a*.012,.86362,.026,.002,.0001,verm)
        box(1.49+x+a*.005,-5.988+y,.86362,.0019,.016,.0001,verm)
    box(1.753,-5.865,.86362,.014,.00165,.0001,verm)
chengyun_furnishings()

