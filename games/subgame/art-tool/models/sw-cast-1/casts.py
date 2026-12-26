# Coordinates are local to each plinth. All the feet have the same datum.
HEIGHT=.144
centres=(-3,-1.8,-.6,.6,1.8,3)
def side(j):
    return tile('lead',j,.21,.12,.86) if j%2 else tile('lead',j,.22,.03,.98)
def plinth(n,w=.59,d=.55,holes=None):
    a=rect(w/2,d/2,0)
    b=rect(w/2-.016,d/2-.016,HEIGHT)
    cap(a,('bar',.07,.54,.88,.93))
    join(a,b,lambda j:'p'+str(n) if not j else side(j+1))
    if holes is not None:cap(b,('bar',.03,.04,.81,.59),holes)
    return b
def window(n):
    h=HEIGHT
    front=[];back=[]
    height=[None,.758,.729][n]
    t=.031 if n==1 else .051
    x0,x1,x2=-.302,0,.204 if n==1 else .29
    y=.138 if n==1 else .045
    for sgn,A in [(-1,front),(1,back)]:
        A.extend([(x0,y+sgn*t,h),(x1+sgn*t*(.48 if n==1 else .21),y+sgn*t,h),(x2+sgn*t*(.78 if n==1 else .38),-y+sgn*t*(.62 if n==1 else .93),h)])
    plinth(n,.7,.54,[front+back[::-1]])
    def up(A):return [(x,y,height) for x,y,z in A]
    for j in [0,1]:
        def loc(A,x,z):
            a,b=A[j:j+2]
            return tuple(u+(v-u)*x for u,v in zip(a[:2],b[:2]))+(z,)
        cuts=[]
        for a,b in ([(h+.059,.465),(.507,height-.06)] if n==1 and j==0 else [(h+.061,height-.059)] if n==1 else [(h+.093,height-.105)]):
            l=(.165 if j==0 else .132) if n==1 else .226
            def hole(A):
                coords=[(l,a),(1-l,a),(1-l,b),(l,b)]
                if n==2:coords=[(l,a),(1-l,a+.02),(1-l,b),(l,b-.014)]
                return [loc(A,f,z) for f,z in coords]
            cuts.append([hole(front),hole(back)])
        for f,b in cuts:join(f,b,lambda j:tile('lead',j,.13,.04 if j!=2 else .6,.45 if j!=2 else .97))
        for i,A in enumerate([front,back]):
            P=A[j:j+2]
            cap(P+up(P)[::-1],'rail',[a[i] for a in cuts],(0,2))
        poly(strip(up(front)[j:j+2],up(back)[j:j+2]),('bar',0,.04,.8,.31))
    for j in (0,2):poly([front[j],back[j],up(back)[j],up(front)[j]],tile('lead',j+3,.13))
def dog(n):
    # Cross sections follow the sculpt in the turnaround from nose to tail.
    h=HEIGHT
    if n==1:
        stations=[(355,937,942,949,.044,-.062),(375,926,933,957,.092,-.054),(387,902,916,959,.132,-.042),(405,887,902,959,.153,-.021),(424,890,909,959,.182,0),(449,895,919,959,.161,.032),(484,897,919,959,.189,.027),(510,907,926,959,.17,.024),(527,935,948,957,.09,.02)]
    elif n==2:
        stations=[(361,931,937,956,.08,-.035),(388,904,919,959,.142,-.03),(408,891,909,959,.172,-.02),(439,902,919,959,.17,.012),(478,902,918,959,.195,.017),(510,911,928,959,.166,.01),(524,934,944,959,.101,.005)]
    else:
        stations=[(366,924,938,959,.119,0),(401,897,910,959,.167,0),(436,910,928,959,.18,0),(488,907,925,959,.189,0),(520,928,939,959,.143,0)]
    if n==1:stations.pop(5)
    if n==2:stations.pop(3)
    R=[];start=0
    for j,(x,z,r,b,w,y) in enumerate(stations):
        a=(x-441)*.00466
        def p(f,v):return (a,y+f*w,h+(959-v)*.00502)
        if b!=959 and j<4:start=j+1
        R.append([p(-.74,b),p(-1,r),p(0,z),p(1,r),p(.75,b)])
    if n==1:
        # The planes of the little black nose meet in a blunt point.
        R[0][1]=R[0][3]=(R[0][2][0],-.062,R[0][2][2])
    end=max(i for i,t in enumerate(stations) if t[3]==959)
    footprint=[R[i][0] for i in range(start,end+1)]+[R[i][-1] for i in range(end,start-1,-1)]
    plinth(n,.885,.56,[footprint])
    for j,(u,v) in enumerate(zip(R,R[1:])):
        for i,(a,b) in enumerate(zip(pairs(u),pairs(v))):
            if i==4 and start<=j<end:continue
            P=[a[0],b[0],b[1],a[1]]
            P=list(dict.fromkeys(P))
            if n==2 and i in (0,1,2,3):
                def erode(x,y,z):
                    u=(x/.00466+441-352)/184
                    v=(959-(z-h)/.00502-883)/79
                    if u<.254:return u,v
                    return .537+max(0,u-.428)*.815,.19+v*.779
                poly(P,uv=tex('dog',[erode(*p) for p in P]))
            elif n==1 and i in (0,1,2,3):
                uv=tex('dog',[((x/.00466+441-352)/184,(959-(z-h)/.00502-883)/79) for x,y,z in P])
                poly(P,uv=uv)
            elif i in [1,2]:poly([a[0],a[1],b[1],b[0]],tile('lead',j,.112,.07,.49))
            else:
                poly(P,tile('lead',j,.093,.48,.91) if i==3 else tile('lead',j,.093,.91,.48))
    cap(list(dict.fromkeys(R[0])),('iron',.2,.04,.27,.39) if n==1 else tile('lead',3,.15),ax=(1,2))
    cap(R[-1],tile('lead',2,.17),ax=(1,2))
def kettle(n):
    h=HEIGHT
    N=6
    x=.051
    def ring(w,z):return hring(x,0,z,w,w,N,pi-pi/N)
    A=ring(.178,h)
    B=ring(.245,.277)
    C=ring(.236,.426)
    D=ring(.164,.535 if n==1 else .501)
    plinth(n,.653,.566,[A])
    for low,high,t,b in [(A,B,.72,1),(B,C,.29,.72),(C,D,0,.29)]:
        for j,(a,c) in enumerate(zip(pairs(low),pairs(high))):
            if low==B and j==0:continue
            left=(j/N+.25)%1
            u=.5-.49*cos(left*tau)
            v=.5-.49*cos((left+1/N)*tau)
            if abs(v-u)<.08:v=u+.085 if u<.5 else u-.085
            poly(strip(a,c),('pot',u,t,v,b))
    foot=[B[0],B[1],C[1],C[0]]
    def p(x,z,dx,dz,w):return [(x+a*dx,y*w,z+a*dz) for a,y in [(-1,1),(-1,-1),(1,-1),(1,1)]]
    if n==1:
        sweep([foot,p(-.267,.49,.04,.024,.047),p(-.365,.563,.008,.031,.049)],lambda i,j:tile('lead',j+i,.125,.03 if i==2 else .42,.46 if i==2 else .98))
        poly(p(-.365,.563,.008,.031,.049),('iron',.2,.12,.32,.47))
    else:
        sweep([foot,p(-.329,.508,.004,.055,.061)],lambda i,j:tile('lead',i,.11),end=True)
    # bent strap, integral at the two mounts
    w=.024 if n==1 else .041
    z=D[0][2]
    width=.104 if n==1 else .091
    L=rect(w,w,z,x-width,0);R=rect(w,w,z,x+width,0)
    cap(D,('lead',.21,.02,.49,.37),[L,R])
    rows=[L]
    for a in ([.175,.724,1.276,1.825] if n==1 else [.39,1.61]):
        t=a*pi/2
        dx=-cos(t)*(.16 if n==1 else .131)
        v=z+sin(t)*(.214 if n==1 else .154)+.025
        rows.append([(x+dx+i*w*cos(t),j*w,v-i*w*sin(t)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    rows.append([R[i] for i in [1,0,3,2]])
    sweep(rows,lambda i,j:tile('lead',j,.08,.53 if i==1 else .1,.92 if i!=3 else .42))
def umbrella(n):
    # One surface from the punch-marked foot to the return of the crook.
    # The rack roof starts at y=-.18, 81 cm up. Bring the crook just past it.
    first=n==1
    x=-.060
    w=.020 if first else .027
    def loop(z,dx,y,r,angle):
        return hring(dx,y,z,r,r,4,math.radians(angle))
    def point(angle,r,x,y,z):
        a=math.radians(angle)
        return x+r*cos(a),y+r*sin(a),z

    toe=loop(HEIGHT,-.052,-.157,w*math.sqrt(2),-152)
    seam=[(a,b,z+.05) for a,b,z in toe]
    plinth(n,.56,.52,[toe])
    join(toe,seam,lambda i:('pot',.026,.07,.947,.309) if i%2==0 else ('ingot',.19,.098,.7,.428))

    # Four ribs turn as the cloth gathers into the tie. In the first pour
    # a second, inset edge runs down the return of each fold.
    turn=-104 if first else -117
    ribs=[.082,.065,.081,.068] if first else [.098,.083,.09,.074]
    px=-.031 if first else -.032
    pleats=[]
    for i,r in enumerate(ribs):
        a=turn+90*i
        pleats.extend([point(a,r,px,-.184,[.473,.442,.469,.432][i]),
                       point(a+44,r*.786,px,-.186,[.418,.431,.411,.404][i])])
    tie=loop(.516 if first else .518,-.045,-.20,.046 if first else .056,turn+4)
    rim=loop(.553 if first else .558,-.047,-.204,.046 if first else .053,turn+6)
    # Align the dark cuts of the existing folded lead trim with the mesh,
    # avoiding both horizontal bands in the source on the tall panels.
    def fold(i,v,r):
        return ((1+i%2+r-1.2*v**1.35)/4.5,v)
    for i in range(4):
        j=(i+1)%4
        a=seam[i],seam[j],pleats[i*2],pleats[i*2+1],pleats[j*2],tie[i],tie[j]
        uv=[fold(i,v,t) for v,t in [(.781,.125),(.781,2.333),(.32,.041),(.419,1.105),(.313,2.205),(.203,-.015),(.203,2.154)]]
        faces=[(0,1,2),(1,3,2),(1,4,3),(2,3,5),(3,6,5),(3,4,6)] if first else [(0,1,2),(1,4,2),(2,4,5),(5,4,6)]
        for f in faces:
            poly([a[t] for t in f],uv=tex('fold',[uv[t] for t in f]))
    join(tie,rim,lambda i:('pot',.015,.067,.973,.297) if i%2==0 else ('pot',.878,.067,.117,.297))
    hem=rim
    if first:
        hem=[point(-109+i*90,r,-.045,-.21,z)
             for i,(r,z) in enumerate([(.067,.592),(.06,.586),(.066,.593),(.056,.579)])]
        join(rim,hem,lambda i:('fold',.16+.22*(i%2),.245,.59+.22*(i%2),.667))

    # A 12 cm plain shank, then a half circle of 8 cm outside radius.
    # Keep the front and rear strokes continuous right round the bend.
    def section(a,z):
        c,s=cos(a),sin(a)
        return [(x+.08-(.08-w-u*w)*c,-.214-.041*(1-c)*.5+v*w,z+(.08-w-u*w)*s/crown)
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    count=6 if first else 5
    crown=1 if first else sin(2*pi/5)
    pole=section(0,.62)
    join(hem,pole,('fold',.286,.204,.71,.535))
    shaft=[pole]+[section(pi*i/count,.74) for i in range(count+1)]
    if first:
        shaft[-1]=[(a,b,c-.014) for a,b,c in shaft[-1]]
    else:
        shaft[-1]=[(a if j in [0,3] else a+.002,b,c-(.027 if j in [0,3] else .021)) for j,(a,b,c) in enumerate(shaft[-1])]
    tone=[.85,.658,.595,.472,.355,.447,.573,.729] if first else [.84,.634,.512,.339,.465,.614,.736]
    for j,(a,b) in enumerate(zip(shaft,shaft[1:])):
        h0,h1=tone[j:j+2]
        for i,(p,q) in enumerate(zip(pairs(a),pairs(b))):
            if i in (0,2):
                l,r=(.006,.851) if i==0 else (.851,.006)
                poly(strip(p,q),uv=tex('pot',[(l,h0),(r,h0),(r,h1),(l,h1)]))
            else:
                u,v=(.076+.82*j/(count+1),.076+.82*(j+1)/(count+1))
                poly([p[0],q[0],q[1],p[1]],('ingot',u,.49,v,.943) if i==1 else ('ingot',u,.056,v,.23))
    a,b,c,d=shaft[-1]
    if first:
        e,f,g=[(x+.08+.06+u,-.255+v,z) for u,v,z in [(-.013,-.01,.704),(.008,-.011,.702),(-.006,.015,.706)]]
        for p in [[a,b,e],[a,e,f],[a,f,d],[d,f,g],[d,g,c],[b,c,g],[b,g,e],[e,f,g]]:
            poly(p,('pot',.154,.645,.894,.807))
    else:
        tip=(x+.08+.05,-.265,.702)
        for a,b in pairs(shaft[-1]):poly([a,b,tip],('pot',.154,.675,.894,.807))
def chair(n):
    # Mortises run through to the outside corners of the seat. A single
    # continuous surface goes up the legs and around both back openings.
    h=HEIGHT
    a=math.radians(25)
    w,d=(.19,.156) if n==1 else (.195,.161)
    lo,z,H=(.398,.442,.759) if n==1 else (.377,.434,.728)
    bar=.045 if n==1 else .059
    def pt(x,y,t):
        return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)-.012,t)
    def corner(j,t):
        # A 57 mm right triangle is 40.3 mm across its narrowest axis.
        e=(.057 if n==1 else .061)+(.002 if t==lo else 0)
        W=w+(.018 if t==h else 0)
        D=d+(.017 if t==h else 0)
        u,v=[(-1,-1),(1,-1),(1,1),(-1,1)][j]
        Q=[pt(u*W,v*D,t),pt(u*(W-e),v*D,t),pt(u*W,v*(D-e),t)]
        if t==h:
            inset=.011 if n==1 else .008
            Q[1]=pt(u*(W-e-inset*.5),v*(D-inset),t)
            Q[2]=pt(u*(W-inset),v*(D-e-inset*.5),t)
        return Q if j%2==0 else [Q[0],Q[2],Q[1]]
    feet=[corner(j,h) for j in range(4)]
    seat=[corner(j,lo) for j in range(4)]
    plinth(n,.61,.578,feet)
    for j,(L,R) in enumerate(zip(feet,seat)):
        join(L,R,lambda k:tile('ingot',2*j+k,.215,
                [.136,.035,.065][k] if j<2 else [.023,.039,.014][k],
                [.988,.747,.811][k] if j<2 else [.641,.567,.742][k]))
    cap(sum(([Q[2],Q[1]] for Q in seat),[]),('bar',.13,.59,.9,.97))
    def skirt(j):
        A,B=seat[j],seat[(j+1)%4]
        return [A[0],A[1],B[2],B[0]]
    P=[pt(-w,-d,z),pt(w,-d,z)]
    cap(skirt(0)+P[::-1],('rail',.006,.048,.994,.984),ax=(0,2))
    def post(x,t,f):
        return pt(x,d+(t-lo)*(.151 if n==1 else .131)-bar*f,t)
    L,R=post(-w,z,1),post(w,z,1)
    F,G=[post(x,H,1) for x in (-w,w)],[post(x,H,0) for x in (-w,w)]
    cap(skirt(1)+[G[1],F[1],R,P[1]],tile('ingot',2,.75,.037,.857),ax=(1,2))
    cap(skirt(3)+[P[0],L,F[0],G[0]],tile('ingot',3,.74,.055,.802),ax=(1,2))
    cap(F+G[::-1],('bar',.04,.021,.94,.24))
    def cut(bottom,top,f):
        r=w-bar
        return [post(x,t,f) for x,t in [(-r,bottom),(r,bottom),(r,top),(-r,top)]]
    def aperture(f):
        return [cut(z,.558 if n==1 else .528,f),cut(.604 if n==1 else .587,H-bar*1.27,f)]
    A,B=aperture(1)
    C,D=aperture(0)
    cap([L,A[0],A[3],A[2],A[1],R,F[1],F[0]],'rail',[B],(0,2))
    cap(skirt(2)+G,('rail',.998,0,.002,1),[C,D],(0,2))
    cap(P+[R,A[1],C[1],C[0],A[0],L],('bar',0,.015,.996,.672))
    def edge(j):
        return [('bar',.24,.06,.87,.21),tile('ingot',3,.215,.121,.71),
                ('bar',.056,.64,.988,.961),tile('ingot',5,.255,.033,.735)][j]
    join(A,C,edge,[0])
    join(B,D,edge)
def map_dims(n):
    # Face width, sloping length, normal thickness, Y at toe, inclination.
    return [None,(.601,.59,.121,-.21,30),(.565,.529,.171,-.213,31),(.499,.412,.224,-.216,35)][n]
def path_paint(n):
    return [None,'link',('lane',0,0,1,31/140),('groove',308/504,3/36,411/504,35/36)][n]
def lane(n):
    W,H,D,y,angle=map_dims(n)
    s,c=sin(math.radians(angle)),cos(math.radians(angle))
    h=HEIGHT
    def point(u,v,d):
        return (W*(u-.5),y+(1-v)*H*s-d*c,h+(1-v)*H*c+d*s)
    p,q=point(0,1,0),point(1,1,0)
    r,t=point(1,0,0),point(0,0,0)
    P,Q=[(x,y+D/c,h) for x in [-W/2,W/2]]
    R,T=point(1,0,-D),point(0,0,-D)

    poly([Q,P,T,R],('bar',.016,.032,.942,.891))
    # Heights at the hand-painted kerb crowns, the ruts and the grass.
    # The backing is a single plane. The front is triangulated as a relief.
    samples=[(0,1,0),(1,1,0),(1,0,0),(0,0,0)]
    if n==1:
        left=[(.407,0,17),(.209,.187,26),(.224,.27,14),(.35,.41,24),
              (.424,.5,16),(.414,.57,25),(.294,.642,13),(.233,.724,25),(.145,.893,23)]
        right=[(.677,0,18),(.54,.206,26),(.57,.27,14),(.731,.392,26),
               (.807,.46,15),(.822,.554,24),(.784,.65,17),(.737,.735,25),(.626,.925,23)]
        bed=[(.514,.106,-3),(.364,.208,-4),(.442,.324,0),(.668,.543,-4),(.52,.69,-4),(.362,.859,-3)]
        field=[(.106,.516,0),(.865,.215,0),(.909,.846,0)]
    elif n==2:
        left=[(.404,0,21),(.201,.229,22),(.415,.492,23),(.275,.68,21),(.128,.895,20)]
        right=[(.672,0,21),(.554,.19,24),(.803,.5,24),(.611,.905,19)]
        bed=[(.383,.197,-2),(.64,.574,-2)]
        field=[]
    else:
        left=right=field=[]
        bed=[(.58,0,-16),(.284,.22,-28),(.341,.349,-29),(.64,.562,-28),
             (.572,.708,-24),(.347,.88,-19),(.28,.434,1)]
    samples+= [(u,v,mm*.00109) for u,v,mm in left+right+bed+field]
    edge=sorted(point(*v) for v in samples[4:] if v[1]==0)
    xy=[Vector((u*W,v*H)) for u,v,d in samples]
    xy0,e,faces,ids,_,_=delaunay_2d_cdt(xy,[],[],0,1e-7)
    for f in faces:
        a=[samples[ids[j][0]] for j in f]
        poly([point(*v) for v in a],uv=tex(path_paint(n),[(u,v) for u,v,d in a]))
    cap([t]+edge+[r,R,T],('bar',.008,.018,.99,.327),ax=(0,1))
    plinth(n,[0,.81,.81,.735][n],.594 if n!=3 else .55,[[p,q,Q,P]])
    # Coordinates across the sawn sides are in the plane of the slab.
    for j,strip0 in enumerate(([p,t,T,P],[q,r,R,Q])):
        uv=[(1+((v-y)*-c+(z-h)*s)/D,1-(z-h)/(H*c)) for x,v,z in strip0]
        poly(strip0,uv=tex(tile('ingot',2+j,.462,.028,.947),uv))
def six(n,far=False):
    for j,x in enumerate(centres):
        shift(x)
        if far:proxy(n,j)
        elif n<=2:[window,dog,kettle,umbrella,chair,lane][j](n)
        elif n==3:middle(j)
        elif n==4:remnant(j)
        else:bar()
def bar():
    B=plinth(5,.532,.432)
    C=rect(.25,.2,HEIGHT+.35)
    join(B,C,lambda j:'bar' if j%2==0 else tile('lead',j,.179,.02,.84))
    cap(C,('bar',0,.02,1,.49))
def middle(j):
    h=HEIGHT
    if j==1:
        dog(3)
        return
    if j==0:
        A=rect(.295,.094,h);B=rect(.281,.106,.577);C=rect(.236,.066,.673,-.014)
        plinth(3,.69,.55,[A])
        join(A,B,side,[0,2])
        for t in [0,2]:
            P=strip(pairs(A)[t],pairs(B)[t])
            L=[(x,(-1 if t==0 else 1)*(.094+.012*(z-h)/(.577-h)),z) for x,z in [(-.235,.18),(.235,.18),(.223,.549),(-.225,.549)]]
            R=[(x*.864,y*.496,z+.034 if z<.2 else z-.031) for x,y,z in L]
            cap(P,'rail',[L],(0,2))
            join(L,R,lambda e:tile('lead',e,.14,.05,.57))
            cap(R,'window',ax=(0,2))
        join(B,C,lambda t:tile('lead',t,.16,.08,.54))
        cap(C,('bar',0,.02,.85,.62))
    elif j==2:
        def row(w,z):return hring(.027,0,z,w,w,6,pi-pi/6)
        A=row(.207,h);B=row(.237,.364);C=row(.157,.492)
        plinth(3,.63,.557,[A])
        join(A,B,side)
        join(B,C,lambda t:tile('lead',t,.12,.01,.68),[0])
        sweep([[B[0],B[1],C[1],C[0]],[(-.296,.065,.409),(-.296,-.065,.409),(-.302,-.065,.517),(-.302,.065,.517)]],'rail',end=True)
        Q=rect(.11,.073,.492,.027)
        cap(C,('bar',.04,.04,.69,.59),[Q])
        R=rect(.083,.045,.638,.027)
        join(Q,R,lambda t:'loop' if t%2==0 else side(t))
        cap(R,('bar',0,0,1,.4))
    elif j==3:
        A=rect(.093,.093,h,-.065)
        B=rect(.147,.129,.47,.004)
        C=rect(.09,.067,.584,.024)
        D=rect(.076,.058,.699,.089)
        plinth(3,.56,.53,[A])
        stack([A,B,C,D],['fold',side,'ghost'],('bar',.16,.03,.8,.6))
    elif j==4:
        A=rect(.219,.194,h)
        B=rect(.228,.211,.386)
        C=rect(.203,.193,.452)
        D=rect(.173,.08,.452,0,.097)
        E=rect(.154,.065,.692,0,.145)
        plinth(3,.62,.56,[A])
        stack([A,B,C],[lambda t:'loop' if t%2==0 else 'ghost',side])
        cap(C,('bar',0,0,1,.65),[D])
        join(D,E,lambda t:'back' if t%2==0 else side(t))
        cap(E,('bar',.14,.03,.86,.5))
    else:
        lane(3)
def remnant(j):
    h=HEIGHT
    plinthWidth=[.559,.608,.549,.512,.548,.56][j]
    A=rect([.252,.276,.243,.215,.245,.246][j],.192,h)
    plinth(4,plinthWidth,.44,[A])
    z=[.547,.449,.493,.576,.471,.47][j]
    B=rect([.252,.271,.236,.207,.239,.247][j],.193,z-.073,[0,0,-.022,.024,0,0][j])
    C=rect(.212,.159,z)
    if j==1:C=[(x-.031,y,v-.05*(x>0)) for x,y,v in C]
    if j==2:C=[(x-.136 if x<0 and y<0 else x,y,v+.031 if x<0 and y<0 else v) for x,y,v in C]
    if j==3:C=rect(.151,.133,z,.065)
    if j==4:C=[(x,y,v+.094 if y>0 else v) for x,y,v in C]
    if j==5:C=[(x,y,v-.065 if x<0 and y<0 else v) for x,y,v in C]
    join(A,B,lambda t:'score' if t==0 and j==0 else ('ghost' if t==0 and j==1 else 'bar' if t%2==0 else side(t)))
    join(B,C,lambda t:tile('lead',t,.17,.03,.51))
    cap(C,('bar',.04,.04,.86,.61) if j!=5 else ('lane',.18,.3,.84,.96))
def distant_chair(n):
    a=math.radians(25)
    w=.186 if n==1 else .192
    h=.759 if n==1 else .728
    def section(r,d,z):
        return [(x*cos(a)-d*sin(a),x*sin(a)+d*cos(a)-.012,z) for x in [-r,r]]
    front=[(-.297,-.259,0),(.298,-.264,0)]
    rear=(-.206,.287,0)
    seat=section(w+.008,-.16,.442 if n==1 else .432)
    sill=section(w,.112,.442 if n==1 else .432)
    rail=section(w,.204,h)
    poly(strip(front,seat),('groove',419/504,3/36,1,35/36))
    poly(strip(seat,sill),('bar',.001,.086,.962,.598))
    # Turn the very same small leg and apron swatch through 90 degrees
    # to read as the stiles and two rails from across the well.
    upright=('groove',419/504,3/36,1,26/36)
    poly(strip(sill,rail),uv=tex(upright,[(0,0),(0,1),(1,1),(1,0)]))
    poly(front+[rear],('bar',.02,.57,.987,.99))
    poly(rail+[rear],('rail',.03,.97,.98,.03))
    for j in (0,1):
        poly([front[j],rear,sill[j],seat[j]],('ghost',.04,.283,.95,.952))
        poly([rear,sill[j],rail[j]],tile('ingot',j,.78))
def distant_lane(n):
    W,H,D,y,angle=map_dims(n)
    s,c=sin(math.radians(angle)),cos(math.radians(angle))
    def pair(w,d,z):return [(-w,d,z),(w,d,z)]
    if n==3:
        # The bevel is nearly gone by this pour. Keep the full rectangular
        # bottom and spend the remaining three vertices on the sloping top.
        a=pair(.301,-.253,0)
        b=pair(.344,.268,0)
        f=pair(W*.498,y+s*H-.014,HEIGHT+c*H)
        v=(.009,y+s*H+c*D,HEIGHT+c*H-D*s)
        poly(strip(a,b),('bar',0,.4,.95,.972))
        poly(strip(a,f),path_paint(n))
        poly(f+[v],('bar',.015,.016,.98,.357))
        poly(b+[v],('bar',.008,.022,.945,.94))
        for j in (0,1):
            poly([a[j],b[j],v,f[j]],tile('ingot',j,.708))
        return
    a=pair(.403,-.291,0)
    b=(.176,.295,0)
    p=pair(W*.536,y-.028,HEIGHT)
    f=pair(W*.510,y+s*H+.025,HEIGHT+c*H+.004)
    poly(a+[b],('bar',0,.4,.95,.972))
    poly(strip(a,p),'p'+str(n))
    poly(strip(p,f),path_paint(n))
    poly(f+[b],('bar',.011,.924,.97,.153))
    for j in (0,1):
        poly([a[j],b,f[j],p[j]],tile('ingot',j,.692))
def distant_umbrella(n):
    # The two high vertices span the crook. One punched hollow gives its
    # return a dark inside edge against the wall at the change of detail.
    a=(-.146,-.254,.14)
    b=(.28,-.26,0)
    c=(.279,.26,.144)
    d=(-.28,.26,0)
    q=(-.053,-.221,.82)
    r=(.008 if n==1 else .028,-.194,.156)
    t=(-.067,-.073,.153)
    h=(.066 if n==1 else .08,-.27,.789)
    for f in [[a,b,d],[a,b,r],[b,t,r],[b,c,t]]:
        cap(f,'p'+str(n),ax=(0,2),box=[(-.28,.28),(0,.156)])
    for f in [[b,c,d],[d,c,t],[a,t,d]]:
        poly(f,('bar',.045,.049,.824,.762))
    for f in [[r,a,q],[t,a,q],[r,t,h]]:
        poly(f,uv=tex('fold',[(.926,.713),(.113,.717),(.18,.043)]))
    for v in [r,t]:
        poly([q,h,v],uv=tex('p1',[(.413,.042),(.443,.627),(.989,.027)]))
def proxy(n,j,dust=False):
    if n<=2 and j==3:return distant_umbrella(n)
    if n<=3 and j==5:return distant_lane(n)
    if n<=2 and j==4:return distant_chair(n)
    # Coarse mould silhouettes. Share exact lead swatches with close casts.
    if n<3:
        w=[.34,.425,.302,.257][j]
        d=[.238,.26,.26,.241][j]
        z=[.758,.482,.721,.768][j]
        r=[.259,.36,.13,.055][j]
        u=[.104,.151,.121,.064][j]
        x=[-.019,0,.012,.055][j]
        y=0
        A=rect(w,d,0)
        B=rect(r,u,z,x,y)
        if j==1:B=[(x,y,z-.068*(x>0)) for x,y,z in B]
        cap(A,('bar',.05,.41,.98,.99))
        cap(B,('bar',.06,.03,.92,.54))
        join(A,B,lambda t:['window',('dog',.031,.176,.964,.981) if n==1 else 'bar','pot','fold'][j] if t%2==0 else side(t))
    else:
        w,d,h=[[(.31,.179,.66),(.417,.213,.399),(.262,.22,.535),(.17,.155,.684),(.261,.223,.594),(.315,.215,.371)],[(.27,.214,.526),(.295,.226,.436),(.269,.214,.483),(.252,.212,.561),(.267,.217,.482),(.28,.221,.459)],[(.258,.207,.494)]*6][n-3][j]
        # Seven vertices leave a single diagonal on the rear.
        # Distribute that diagonal across the row to reduce popping.
        # Corner choice from a sweep of oblique sight lines through each row.
        corner={3:(2,3,2,2,2,3),4:(3,3,0,2,1,2),5:(3,1,3,2,0,2)}[n][j]
        angle=3 if corner%2 else 0
        high=corner>=2 or dust
        if n==3:
            rw=[.343,.437,.309,.273,.302,.36][j]
            A=rect(rw,.274,0)
            B=rect([.26,.342,.154,.098,.178,.226][j],[.102,.175,.134,.096,.133,.177][j],h)
            if j==4:B=[(x,y+.068,z) for x,y,z in B]
        elif n==4:
            A=rect([.278,.30,.273,.252,.272,.278][j],.219,0)
            B=rect([.231,.245,.24,.175,.226,.233][j],.182,[.54,.444,.492,.567,.463,.465][j],[-.001,-.015,-.021,.053,0,0][j])
            if j==4:B=[(x,y,z+.082*(y>0)) for x,y,z in B]
            if j==1:B=[(x,y,z-.031*(x>0)) for x,y,z in B]
        else:
            A=rect(.344 if dust else .266,.251 if dust else .216,0)
            B=rect(.25,.20,h)
        A=A[angle:]+A[:angle]
        B=B[angle:]+B[:angle]
        if high:
            A,B=B,A
        poly(A[:3],('bar',0,.04,1,.53) if high else ('lead',.1,.46,.32,.94))
        cap(B,('bar',0,.47,.92,.99) if high else ('bar',0,.01,.92,.54))
        for t,Q in enumerate([strip(A[:2],B[:2]),strip(A[1:3],B[1:3]),[A[2],B[2],B[3]],[A[0],B[0],B[3]]]):
            idx=(angle+t)%4
            k='bar' if idx%2==0 else side(1)
            if idx==0:
                if n==5:k='barfar'
                if n==3 and j==0:k='window'
                cap(Q,k,ax=(0,2))
            elif high:
                cap(Q,k,ax=(1 if idx%2 else 0,2))
            else:poly(Q,k)
        poly([A[0],A[2],B[3]],('bar',0,.8,1,.038) if high else ('bar',0,.04,1,.81))
def gap(far):
    for j,x in enumerate([-2.25,-1.35,-.45,.45,1.35,2.25]):
        if j==3:continue
        shift(x)
        if far:proxy(5,j,True);continue
        bar()
        # Flat wear decal, front and both flanks. Deliberately open across the back.
        q=[(-.299,.268),(-.266,-.216),(.266,-.216),(.301,.249)]
        t=sin(2.9*j+.75)*.026
        p=[(-.355+t,.259-t),(-.395-t,-.267+t),(.407+t,-.271-t),(.349-t,.245+t)]
        for i in range(3):
            poly([(a,b,.015) for a,b in [p[i],p[i+1],q[i+1],q[i]]],('dust',.18,.348,.83,1))
for n,limit in enumerate([660,540,340,220,120],1):
    specs['six-'+str(n)]=(lambda far,n=n:six(n,far),limit,72 if n<3 else 60,False)
specs['six-gap']=(gap,130,50,True)
