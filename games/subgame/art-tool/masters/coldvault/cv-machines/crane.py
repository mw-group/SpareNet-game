def cutface(p):
    ids={M.pts[point(v)] for v in p}
    k=next(i for i,v in enumerate(M.polys) if set(v)==ids)
    M.polys.pop(k);M.tc.pop(k)
def planar_mount(p,r,n=24):
    c,A,T,N=frame(p)
    B=N.cross(A)
    return post(c,B,A,N,n,[(0,r),(.034,r,trim('iron',2)),(.034,r*.68,trim('bolt',2)),(.048,r*.62,'iron'),(.073,r*.57,'steel'),(.084,r*.44,'bolt')],'iron')
def inset_web(p,tex,dep=.032):
    c,A,B,N=frame(p)
    q=[V(x).lerp(c,.083) for x in p]
    u=[v.lerp(c,.06)-N*dep for v in q]
    walls(p,q,region('gold',.35,.27,.65,.61));walls(q,u,region('iron',.17,.29,.63,.61))
    paintquad(u,tex)
    return u
def step_rung(c,X,N):
    # Forged ladder bar, with captive standoffs
    path=[c-X*.214,c-X*.214+N*.094,c-X*.205+N*.12,c-X*.18+N*.141,
          c-X*.148+N*.15,c+X*.148+N*.15,c+X*.18+N*.141,c+X*.205+N*.12,
          c+X*.214+N*.094,c+X*.214]
    r=swept(path,.021,8,['iron','iron','steel','steel','bolt','steel','steel','iron','iron'],normal=X.cross(N))
    return [r[0],r[-1]]
# The crane is dimensioned about the slewing pin at (0,0).
# Both the hook object and the upper assembly use that common local frame.
def crane():
    cx=5.57
    Body('hook')
    # Swivelling travelling block with forged, tapered open crook
    R=block(cx,0,.046,[(3.655,.24,.235),(3.702,.24,.235,dark),
        (3.735,.284,.284,side('band')),(3.842,.48,.305,side('gold',umber)),
        (3.931,.522,.32,side('warning',sun)),(4.105,.522,.32,side('ochre',umber)),
        (4.185,.382,.32,side('bed'))],dark)
    for k in [0,4]:
        p=rimloop(R,4,5,k,k+1)
        # Planar face slopes at block ends only
        A=planar_mount(p,.077,16);c,X,Y,N=frame(p)
        pierce(p,[A[0]]+[screw(c+X*i*.158+Y*j*.044,N,.019) for i in [-1,1] for j in [-1,1]])
    path=[(.0,3.655),(.0,3.569),(-.036,3.510),(-.111,3.449),(-.151,3.38),
          (-.151,3.315),(-.12,3.256),(-.053,3.215),(.024,3.207),(.101,3.236),
          (.15,3.298),(.15,3.354),(.135,3.413)]
    radii=[.062,.061,.067,.075,.078,.08,.079,.076,.068,.058,.046,.031,.015]
    # Cubic interpolated hook with a rounded tapered throat.
    points=[V((cx+x,0,z)) for x,z in path]
    smooth=[];rad=[]
    for idx,(a,b) in enumerate(zip(points,points[1:])):
        smooth.append(a);rad.append(radii[idx])
        if idx>1 and idx<11:
            smooth.append((a+b)*.5625-(points[idx-1]+points[idx+2])*.0625)
            rad.append((radii[idx]+radii[idx+1])*.5)
    smooth.append(points[-1]);rad.append(.021)
    rr=swept(smooth,0,12,ramp('steel',.21,.47,2,.13,.96),radii=rad,ends=(None,light))
    collar=ring((cx,0,3.655),.083,8,(0,1,0),(-1,0,0))
    socket(R[0],collar,'steel')
    reduce_rings(collar,rr[0],'iron')
    sheaves=[]
    for k in [-1,1]:
        K=lathe('z',(cx+k*.134,0),10,[(4.185,.047),(4.217,.047,'steel'),(4.235,.034,'iron'),(4.235,.02,'bolt')])
        sheaves.append(K[0])
    pierce(R[-1],sheaves)
    hook=M.finish()

    Body('crane')
    def tower(p):
        c,X,Y,N=frame(p)
        Y=N.cross(X)
        u=inset_web(p,'ochre',.019)
        c=avg(u)
        holes=[]
        if N.y>.9:
            for f in [-.143,.143]:holes.extend(step_rung(c+Y*f,X,N))
        if N.y<-.9 and 1<c.z<1.6:
            q=[c+i*.193*X+j*.206*Y for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            last=extrude(q,N,[(.024,1,'iron'),(.04,.93,'bolt')],'panel')
            studs(last,[(a*.147,b*.155) for a in [-1,1] for b in [-1,1]],.016,N)
            holes.append(q)
        for i in [-1,1]:
            for j in [-1,1]:
                h=V(u[[0,3,1,2][(i+1)+(j+1)//2]]).lerp(c,.147)
                holes.append(screw(h,N,.021,.024))
        pierce(u,holes)
    # Deep footing, rolled column and collar plates
    base=[(0,1.81,1.81),(.109,1.81,1.81,black),(.187,1.78,1.78,side('bed',dark)),
          (.482,1.61,1.61,side('panel',dark)),(.51,1.57,1.57,light),
          (.555,1.36,1.36,'bed'),(.653,1.36,1.36,side('band',dark)),
          (.674,1.18,1.18,light),(.804,1.18,1.18,side('warning',umber)),
          (1.08,1.018,1.018,side('ochre',umber))]
    for k in range(6):
        a=1.08+.701*k
        v=1.018-.041*k
        base.extend([(a+.61,v-.041,v-.041,side(tower,umber)),
                     (a+.632,v+.014,v+.014,shade),
                     (a+.683,v+.014,v+.014,side('band',dark)),
                     (a+.701,v-.041,v-.041,sun)])
    base.extend([(5.56,.784,.784,side('ochre',umber)),(5.595,.906,.906,light),
                 (5.7,.906,.906,side('bed')),(5.73,.868,.868,dark)])
    B=block(0,0,.064,base)
    for k in [0,2,4,6]:
        p=rimloop(B,4,5,k,k+1)
        c,A,T,N=frame(p)
        pierce(p,[screw(c+A*i,N,.049,.069,2) for i in [-.53,0,.53]])
    P=lathe('z',(0,0),40,[(5.77,.45),(5.795,.49,'iron'),(5.81,.568,trim('steel',2,.45,.18)),
        (5.90,.568,trim('band',4)),(5.917,.55,'bolt'),(5.917,.444,trim('iron',3)),(5.945,.437,'steel'),(5.967,.437,'steel'),(5.98,.49,trim('steel',2,.65,.89)),
        (6.082,.49,trim('lip',4)),(6.12,.525,trim('steel',2,.48,.17))])
    bolts(P,4,20,.026,.029)
    # Join octagonal pedestal and shoe to the circular thrust bearing
    def reducer(V0,V1):
        vs=sorted(V0,key=lambda x:atan2(x[1],x[0])%tau)
        vs=[vs[-1]]+vs[:-1]
        for j in range(8):
            a,b=vs[j],vs[(j+1)%8]
            c=j*5
            for k in range(-2,3):
                M.face([a if k<0 else b,V1[c+k],V1[c+k+1]],'iron',[(.3,.8),(.1,.44),(.5,.44)])
            M.face([a,b,V1[c]],'iron',[(0,.21),(.8,.21),(.45,.83)])
    reducer(B[-1],P[0])
    # Pin shoe and long tapered web meet the bottom flange of the 7m jib
    shoe=plan(0,0,6.145,1.102,1.102,.183)
    reducer(shoe,P[-1])
    top=plan(0,0,6.29,1.102,1.102,.183)
    walls(shoe,top,side('bed',dark))
    def station(x,low,h=7.41,d=.428):
        # Box girder in section, inset web, hazard rail, top and lower chords
        return [(x,y,z) for y,z in [(-d+.06,low),(-d,low+.054),(-d,low+.129),
            (-d+.044,low+.157),(-d+.044,low+.293),(-d+.044,h-.121),
            (-d,h-.089),(-d,h-.04),(-d+.046,h),(d-.046,h),
            (d,h-.04),(d,h-.089),(d-.044,h-.121),(d-.044,low+.293),
            (d-.044,low+.157),(d,low+.129),(d,low+.054),(d-.06,low)]]
    rails=[(-1.19,6.545,7.32),(-1.087,6.48,7.5),(-.551,6.29,7.5),(.551,6.29,7.5),
           (1.494,6.596,7.41),(2.204,6.596,7.41),(2.914,6.596,7.41),
           (3.624,6.596,7.41),(4.334,6.596,7.41),(5.044,6.596,7.41),
           (6.096,6.596,7.41),(6.794,6.596,7.41),(7,6.596,7.309)]
    rail=[station(*q) for q in rails]
    flat(rail[0],'panel');flat(rail[-1],'ochre')
    for i,(a,b) in enumerate(zip(rail,rail[1:])):
        for j in range(len(a)):
            k=(j+1)%len(a)
            if j==17 and i in (2,9):continue
            p=[a[j],b[j],b[k],a[k]]
            t=[dark,'bed',light,'warning','ochre' if i!=9 else 'panel',dark,'bed',light,'ochre',
               light,'bed',dark,'ochre' if i!=9 else 'panel','warning',light,'bed',dark,dark][j]
            if j in (4,12) and i in (1,2):t='vent' if i==1 else 'ochre'
            if i in [0,11] and j in [4,12]:t='steel'
            if j==17:t='iron'
            if j==17 or (j==8 and i in [2,3,9]):
                a0,b0,c0,d0=p
                x=M.split(a0,b0);y=M.split(d0,c0)
                paintquad([a0,x,y,d0],t)
                paintquad([x,b0,c0,y],t)
            elif j in [4,12] and i in range(1,11) and not(j==4 and i in (2,5,9)):
                # Back web develops in the opposite direction.
                q=inset_web(p,t,.027)
                c,A,T,N=frame(q)
                pierce(q,[screw(V(v).lerp(c,.203),N,.021,.027) for v in q])
            elif j in [1,15] and i in range(1,11):
                paintquad(p,'iron')
                c,A,T,N=frame(p)
                pierce(p,[screw(c.lerp(V(a0).lerp(V(a1),.5),.74),N,.019,.021) for a0,a1 in [(p[0],p[3]),(p[1],p[2])]])
            else:paintquad(p,t)
    # Trim top plate around the beam shoe. Front and rear patches meet at side returns.
    for side0 in [-1,1]:
        a,b=rail[2],rail[3]
        j=0 if side0<0 else 17
        edge=[p for p in top if p[1]*side0>0]
        edge.sort(key=lambda p:p[0])
        flat(edge,light)
    # Underslung trolley shares the bottom opening of the rail section
    trolley=block(cx,0,0,[(6.03,.573,.56),(6.103,.802,.74,side('band',dark)),
              (6.20,.961,.79,side('warning',umber)),(6.436,1.172,.88,side('panel',dark)),
              (6.497,1.172,.88,side('bed',light)),(6.539,1.052,.736,shade),(6.596,1.052,.736,dark)],bottom=dark)
    for j in [0,2]:
        p=rimloop(trolley,2,3,j,j+1)
        c,A,T,N=frame(p)
        mounts=[]
        for i in [-1,1]:
            H=post(c+A*i*.31,N.cross(A),A,N,18,[(0,.114),(.036,.114,'steel'),(.036,.066,trim('iron',2)),
                                     (.074,.066,'gold'),(.085,.052,'bolt')],'iron')
            bolts(H,1,6,.012,.014,0)
            mounts.append(H[0])
        pierce(p,mounts)
    # Twin running ropes
    cables=[]
    for k in [-1,1]:
        wire=lathe('z',(cx+k*.134,0),10,[(4.235,.020),(5.765,.020,trim('iron',2,.26,.88)),(5.785,.041,'bolt'),(5.95,.041,'iron'),(5.99,.066,'gold'),(6.03,.066,'iron')])
        cables.append(wire[-1])
    pierce(trolley[0],cables)
    # Slack of the power feed is suspended in two catenaries
    ends={}
    for a,b,startbay,endbay in [(-.28,2.36,2,5),(2.56,5.57,5,9)]:
        path=[]
        for j in range(31):
            t=j/30
            path.append((lerp(a,b,t),-.506-.128*sin(pi*t),7.103-.80*(1-((t-.5)*2)**2)))
        wire=swept(path,.027,12,ramp('iron',0,1,1,.55,.98))
        for edge,x,bay in [(wire[0],a,startbay),(wire[-1],b,endbay)]:
            q=lathe('y',(x,7.103),12,[(-.384,.084),(-.411,.084,'iron'),(-.424,.074,'bolt'),(-.443,.074,'steel'),(-.47,.047,'gold')])
            socket(edge,q[-1],'steel')
            ends.setdefault(bay,[]).append(q[0])
    for i,rims in ends.items():
        p=rimloop(rail,i,i+1,4,5)
        if i!=2:
            pierce(p,rims)
            continue
        cutface(p)
        a,d,c,b=p
        x=M.split(a,b);y=M.split(d,c)
        p1=[a,x,y,d];p2=[x,b,c,y]
        paintquad(p1,'ochre');paintquad(p2,'ochre')
        pierce(p1,rims)
    finish(hook)
