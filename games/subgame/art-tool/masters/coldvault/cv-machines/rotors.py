# The two power trains follow a common section plan, with independently
# proportioned scroll, bearing pedestal, tail cover and support station positions.
def bore_end(q):
    c=avg(q)
    for a,b in zip(q,q[1:]+q[:1]):
        M.face([c,a,b],'shadow',[(.07,.98),(.17,.37),(.92,.37)])
def dialbody(x,y,z,r,n=32):
    return lathe('y',(x,z),n,[(y+r*.42,r*.72),(y+r*.34,r*.92,'iron'),
             (y+r*.21,r,'steel'),(y-r*.26,r,'iron'),(y-r*.37,r*.96,'bolt'),
             (y-r*.37,r*.835,trim('cord',2)),(y-r*.278,r*.82,'iron')],dark,'gauge')
def saddles(R,feet,z,w,d,big):
    # Bed is open at ground. Top plates have holes for the flared saddle feet.
    cut=.061 if big else .023
    inset=.103 if big else .048
    W=w-inset*2;D=d-inset*2
    rings=block(0,0,cut,[(0,w,d),(z*.18,w,d,'shadow'),(z*.25,w-.024,d-.024,'iron'),
           (z*.37,w-.024,d-.024,light),(z*.81,W,D,side('bed','iron')),
           (z*.9,W+.024,D+.024,'iron'),(z,W,D,'bolt')])
    top=rings[-1]
    for j in (2,6):
        a,b,c,d=rimloop(rings,3,4,j,j+1)
        cutface([a,b,c,d])
        x=M.split(a,b);y=M.split(d,c)
        paintquad([a,x,y,d],'bed')
        paintquad([x,b,c,y],'bed')
    halves=[]
    for i,k,f in feet:
        n=len(R[i]);p=rimloop(R,i,k,n//2-f,n//2+f)
        a=R[i][0].x;b=R[k][0].x
        x=(a+b)*.5
        wid=(b-a)+(.132 if big else .056)
        r=D*(.422 if big else .43)
        def sole(h,t,scale):
            span=wid*scale
            side=2*f
            return [(x-span/2,lerp(-t,t,j/side),h) for j in range(side)]+[(lerp(x-span/2,x+span/2,j/(k-i)),t,h) for j in range(k-i)]+[(x+span/2,lerp(t,-t,j/side),h) for j in range(side)]+[(lerp(x+span/2,x-span/2,j/(k-i)),-t,h) for j in range(k-i)]
        A=sole(z,r,1);B=sole(z+z*.287,r,1)
        C=sole(z+z*.405,r*.97,.98)
        E=sole(z+z*.405,r*(.746 if big else .73),.824)
        F=sole(z+z*.529,r*.702,.77)
        last=match(F,p)
        for a1,a2,t in [(A,B,'iron'),(B,C,'bolt'),(C,E,'teal'),(E,F,'teal')]:
            for j in range(len(A)):
                l=(j+1)%len(A)
                p0=[a1[j],a1[l],a2[l],a2[j]]
                if a1==C and j not in range(2*f,2*f+k-i) and j<4*f+k-i:
                    paintquad(p0,shade)
                else:
                    paintquad(p0,t)
                    if a1==C:
                        rad=(.049 if big else .023) if k-i==1 else (.031 if big else .016)
                        studs(p0,[(0,0)],rad,(0,0,1),1)
        # Scalloped cast feet blend into each side of the cylinder
        mid=[V(v).lerp(V(u),.35) for u,v in zip(last,F)]
        for j,v in enumerate(mid):
            v.x=lerp(v.x,x,.09)
        walls(F,mid,region('teal',.1,.66,.53,.81))
        walls(mid,last,region('teal',.28,.85,.59,.66))
        halves.append((x-wid/2,x+wid/2,A))
    xcut=[-W/2+cut]+sorted([v for l,r,a in halves for v in [l,r]])+[W/2-cut]
    x0=xcut[:]
    for a,b in zip(x0,x0[1:]):
        if b-a>.56:
            n=ceil((b-a)/.56)
            xcut.extend([lerp(a,b,i/n) for i in range(1,n)])
    xcut.sort()
    Y=D/2
    # Side returns use identical points on the top chamfer
    for idx in range(len(rings)-1):
        for j in (0,4):
            A,B,C,D0=rimloop(rings,idx,idx+1,j,j+1)
            cutface([A,B,C,D0])
            def edge(a,b,u):
                return (u*abs(b[0]-a[0])/(W-2*cut),a[1],a[2])
            for u,v in zip(xcut,xcut[1:]):
                p=[edge(A,B,u),edge(A,B,v),edge(D0,C,v),edge(D0,C,u)]
                paintquad(p,['shadow','iron',light,'bed','iron','bolt'][idx])
    for v in [-1,1]:
        i=0 if v<0 else 1
        p=[top[0],top[7],top[6],top[5]] if v<0 else [top[1],top[2],top[3],top[4]]
        paintquad(p,dark)
    for a,b in zip(xcut,xcut[1:]):
        found=next((p for l,r,p in halves if abs(l-a)<1e-5),None)
        if found:
            for sign in [1,-1]:
                pts=sorted([p for p in found if abs(p[1]-sign*max(q[1] for q in found))<1e-5],key=lambda q:q[0])
                flat([(a,sign*Y,z)]+pts+[(b,sign*Y,z)],dark)
        else:
            L=[p for l,r0,A in halves if abs(r0-a)<1e-5 for p in A if abs(p[0]-a)<1e-5]
            Q=[p for l,r0,A in halves if abs(l-b)<1e-5 for p in A if abs(p[0]-b)<1e-5]
            rows=2*feet[0][2]
            ys=[-Y]+[lerp(-r,r,t/rows) for t in range(rows+1)]+[Y]
            if not L:
                for y in ys[1:-1]:M.split((a,-Y,z),(a,Y,z),(y+Y)/(2*Y))
            if not Q:
                for y in ys[1:-1]:M.split((b,-Y,z),(b,Y,z),(y+Y)/(2*Y))
            for y0,y1 in zip(ys,ys[1:]):
                P=[(a,y0,z),(b,y0,z),(b,y1,z),(a,y1,z)]
                row0=ys.index(y0)
                paintquad(P,region('iron',.01,.02+row0%2*.47,.99,.49+row0%2*.47))
                if (y0==-Y or y1==Y) and b-a>(.18 if big else .105):
                    pierce(P,[screw(avg(P),(0,0,1),.054 if big else .023)])

def machine(spec,feet,n,windows,ports,z,big):
    holes=defaultdict(set)
    for i,k,f in feet:
        for m in range(i,k):holes[m].update(range(n//2-f,n//2+f))
    for i,k,j,l in ports+windows:
        for m in range(i,k):holes[m].update(a%n for a in range(j,l))
    # Continuous casting grain follows axial station distance
    dist=0
    for i in range(1,len(spec)):
        x,r,*_=spec[i];a,b=spec[i-1][:2]
        h=hypot(x-a,r-b)
        if spec[i][2]=='teal':
            span=min(.985,h*(max(r,b)*4.26 if big else 1.86))
            if dist+span>.998:dist=.005
            # The rapid changes of radius at the shoulders call for a 
            # continuous angular gradient across each whole UV shell.
            spec[i]=(x,r,ramp('teal',dist,dist+span))
            dist+=span
    R=lathe('x',(0,z),n,spec,None,region('teal',.27,.24,.69,.65),holes)
    bore_end(R[0])
    saddles(R,feet,.207 if big else .09,4.932 if big else 1.79,2.6 if big else .9,big)
    # Cooling louvres are folded into the barrel. Each fin has a deep
    # shadow return. A central upright divides each pair of banks.
    for i,k,j,l in windows:
        p=rimloop(R,i,k,j,l)
        def inset(x0,x1,r,j0,j1):
            def v(a,b):
                t=lerp(j0,j1,b)/n*tau
                return V((lerp(x0,x1,a),-sin(t)*r,z+cos(t)*r))
            return ([v(0,a/(l-j)) for a in range(l-j)]+[v(a/(k-i),1) for a in range(k-i)]+
                    [v(1,1-a/(l-j)) for a in range(l-j)]+[v(1-a/(k-i),0) for a in range(k-i)])
        a=spec[i][0];b=spec[k][0]
        r=spec[i][1]
        w=.025 if big else .014
        Q=inset(a+w,b-w,r+.01,j+.24,l-.24)
        U=inset(a+w*1.63,b-w*1.63,r-.002,j+.37,l-.37)
        walls(p,Q,region('teal',.14,.25,.57,.53));walls(Q,U,'iron')
        m=l-j
        for v in range(m):
            X0=U[v];X1=U[v+1];X2=U[2*m+1-v-1];X3=U[2*m+1-v]
            c=avg([X0,X1,X2,X3]);N=V((0,c.y,c.z-z)).normalized()
            def row(t,d):
                return [X0.lerp(X1,t)-N*d,X3.lerp(X2,t)-N*d]
            d=.061 if big else .022
            pts=[row(0,0),row(.18,d),row(.77,d),row(.86,.009),row(1,0)]
            for idx,(p0,p1) in enumerate(zip(pts,pts[1:])):
                poly=[p0[0],p0[1],p1[1],p1[0]]
                paintquad(poly,[dark,'shadow','iron','bolt'][idx])
            # Close the sides of the bent fins
            for side in [0,1]:
                loop=[a0[side] for a0 in pts]
                flat(loop,'iron')
    # Junction box, front terminal access, cable return
    j=11 if big else 7
    m=62 if big else 40
    p=rimloop(R,m,m+1,j,j+1)
    c,A,B,N=frame(p)
    # Width along barrel, height parallel to chord
    H=(p[1]-p[0]).length
    W=(p[3]-p[0]).length
    x=(p[3]-p[0]).normalized()
    y=(p[1]-p[0]).normalized()
    N=V((0,c.y,c.z-z)).normalized()
    assert abs(x.cross(y).dot(N))>.9
    w=W*.58
    Q=[c+x*w*u*.50+y*H*v*.47 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    pierce(p,[Q])
    top=extrude(Q,N,[(.055,.93,'iron'),(.073,1,'bolt'),(.111,1,'teal'),(.127,.91,bright)] if big else [(.034,.94,'iron'),(.051,1,'teal'),(.063,.87,bright)],'teal')
    studs(top,[(w*.35*i,H*(.19 if big else 0)*j) for i in [-1,1] for j in ([-1,1] if big else [1])],.0115 if big else .011,N)
    return R

def lifting(R,index,r,height):
    # Bent lifting bale, both legs terminate in cut-outs on the crown
    p=rimloop(R,index,index+1,0,1);c,X,Y,N=frame(p)
    if N.z<0:N=-N
    steps=10 if r>.04 else 5
    path=[c-Y*r]+[c+N*(height+r*sin(a))-Y*r*cos(a) for a in [i*pi/steps for i in range(steps+1)]]+[c+Y*r]
    rr=swept(path,max(r*.31,.011),8 if r>.04 else 6,'iron',normal=X)
    pierce(p,[rr[0],rr[-1]])
def turbine():
    Body('turbine')
    n=48
    s=[(-2.10,.424),(-2.46,.436,trim('shadow',6,.99,.12)),(-2.50,.465,'iron'),(-2.50,.61,trim('seat',16)),
       (-2.483,.636,'bolt'),(-2.39,.636,trim('lip',4)),(-2.374,.62,'iron'),(-2.374,.506,trim('iron',4)),(-2.34,.48,'teal'),
       (-2.24,.491,'teal'),(-2.16,.533,'teal'),(-2.126,.662,'teal'),(-2.112,.758,'teal'),
       (-2.112,.831,trim('teal',6)),(-2.057,.831,trim('band',4)),(-2.035,.806,'teal'),
       (-1.985,.875,'teal'),(-1.9,.956,'teal'),(-1.783,1.015,'teal'),(-1.677,1.035,'teal'),
       (-1.56,1.04,'teal'),(-1.43,1.04,'teal'),(-1.30,1.04,'teal'),(-1.17,1.035,'teal'),
       (-1.054,.998,'teal'),(-.953,.935,'teal'),(-.884,.85,'teal'),(-.857,.804,'teal'),
       (-.846,.837,'teal'),(-.785,.837,trim('band',4)),(-.77,.815,'bolt'),(-.77,.694,trim('teal',6,.2,.53)),
       (-.739,.631,'teal'),(-.706,.487,'teal'),(-.706,.324,trim('teal',6)),(-.674,.283,'teal'),
       (-.61,.283,'iron'),(-.61,.318,'iron'),(-.572,.318,'gold'),(-.562,.337,'gold'),(-.48,.337,'gold'),
       (-.468,.319,'gold'),(-.468,.168,trim('gold',4)),(-.436,.147,'bolt'),(-.181,.147,'steel'),(-.149,.168,'bolt'),
       (-.149,.319,trim('gold',4)),(-.134,.337,'gold'),(-.05,.337,'gold'),(-.041,.318,'gold'),(-.006,.318,'gold'),
       (-.006,.274,'iron'),(.078,.274,'teal'),(.078,.472,trim('teal',4)),(.13,.509,'teal'),
       (.13,.72,trim('teal',6)),(.165,.802,'teal'),(.241,.887,'teal'),(.338,.926,'teal'),
       (.515,.937,'teal'),(.534,.96,'bolt'),(.592,.96,trim('band',4)),(.611,.936,'teal'),
       (1.215,.936,'teal'),(1.267,.936,'teal'),(1.854,.936,'teal'),(1.872,.96,'bolt'),
       (1.93,.96,trim('band',4)),(1.95,.937,'teal'),(2.113,.925,'teal'),(2.208,.89,'teal'),
       (2.269,.817,'teal'),(2.307,.726,'teal'),(2.328,.538,'teal'),(2.328,.514,'iron'),(2.351,.514,'teal'),
       (2.351,.401,trim('teal',4)),(2.377,.378,'teal'),(2.448,.37,'teal'),(2.478,.315,'teal'),(2.50,.253,'iron')]
    ports=[(17,25,3,15)]
    windows=[(i,i+1,j,j+6) for i in [62,64] for j in (5,13,29,37)]
    feet=[(17,18,5),(24,25,5),(58,59,5),(68,69,5)]
    R=machine(s,feet,n,windows,ports,1.36,True)
    # Volute cutout follows a compound sweep down and out from the shoulder
    mouth=rimloop(R,*ports[0])
    def side(y,z,r):return axring('y',(-1.43,z),y,r,40)
    prev=None
    for i,(y,z,r,t) in enumerate([(-1.014,1.735,.414,'teal'),(-1.05,1.714,.389,'teal'),(-1.108,1.701,.37,'teal'),
             (-1.166,1.7,.378,'teal'),(-1.188,1.7,.391,'teal'),(-1.188,1.7,.483,trim('iron',4)),(-1.206,1.7,.5,'bolt'),
             (-1.28,1.7,.5,trim('lip',4)),(-1.30,1.7,.482,'iron'),(-1.30,1.7,.338,trim('seat',10,1,0)),
             (-1.271,1.7,.314,'steel'),(-.839,1.7,.314,trim('shadow',5,0,1))]):
        q=side(y,z,r)
        if not i:
            # Roll the return into the casting, with local bulk over the shoulder
            base=match(q,mouth)
            a0=[v.lerp(end,.36)+V((0,-.043,.011)) for v,end in zip(base,q)]
            b0=[v.lerp(end,.69)+V((0,-.028,.021)) for v,end in zip(base,q)]
            for t,(start,stop) in enumerate(zip([base,a0,b0],[a0,b0,q])):
                def mblend(p,j,n):
                    X0=.18+.118*t
                    def v(k,t=t):
                        return lerp(max(0,min(1,(2.42-base[k%n].z)/2.1)),.12+.66*mirror(k*2/n),t/3)
                    if abs(v(j)-v(j+1))<.00001:t0=.014
                    else:t0=0
                    M.face(p,'teal',[(X0,v(j)),(X0,v(j+1)+t0),(X0+.118,v(j+1,t+1)),(X0+.118,v(j,t+1))])
                bridge(start,stop,mblend)
        else:bridge(prev,q,ramp('teal',.57+(i-1)*.048,.57+i*.048,0,.12,.78) if t=='teal' else t)
        if i==9:
            for k in range(1,40,4):
                p=[prev[k],prev[k+1],q[k+1],q[k]]
                pierce(p,[screw(avg(p),(0,-1,0),.026,.026)])
        prev=q
    bore_end(q)
    for j,c,r in [(2,16,.03),(12,12,.024),(30,16,.038),(41,8,.013),(45,8,.013),(52,12,.019),(54,12,.032),(75,12,.024)]:
        bolts(R,j,c,r,r*.84,1,1)
    for j in [58,68]:lifting(R,j,.05,.044)
    # Two halves of the split volute meet behind the discharge.
    # Raised flange tapers back to the crown and to the belly at either end.
    seam_band(R,20,22,16,45,1.36)
    # Copper equalizer on the service side of the scroll
    a=rimloop(R,18,19,33,34)
    b=rimloop(R,23,24,33,34)
    # Both ends terminate in shaped bosses.
    for p in [a,b]:
        cutface(p)
    def tap(p):
        c=avg(p);N=V((0,c.y,c.z-1.36)).normalized()
        r=post(c,V((1,0,0)),N.cross(V((1,0,0))),N,10,[(.044,.053),(.079,.053,'iron'),(.095,.037,'bolt'),(.121,.036,'cord')])
        # A four-sided foot flows into the machined hex seat.
        A=ring(c+N*.014,.062,4,(1,0,0),N.cross(V((1,0,0))),.5)
        socket(p,A,'teal')
        reduce_rings(A,r[0],'iron')
        return N,r[-1]
    N,S1=tap(a);N,S2=tap(b)
    c1=avg(S1);c2=avg(S2);x=V((1,0,0))
    rr=swept([c1,c1+N*.044,c1+N*.073+x*.013,c1+N*.088+x*.044,c2+N*.088-x*.044,c2+N*.073-x*.013,c2+N*.044,c2],.024,10,'cord',normal=N.cross(x))
    socket(S1,rr[0],'iron');socket(S2,rr[-1],'iron')
    # Cast cooling ribs taper into the end cap, replacing the shell quads
    ribbed_tail(R,69,73,4,.026)
    # Oil return, T-piece and dial
    P=rimloop(R,33,34,0,1);Q=rimloop(R,52,53,0,1)
    c=avg(P);d=avg(Q)
    path=[c,c+V((.091,0,0)),V((-.58,c.y,1.789)),V((-.552,c.y,1.843)),
         V((-.552,c.y,1.91)),V((-.524,c.y,1.95)),V((-.49,c.y,1.964)),V((-.376,c.y,1.964)),
         V((-.261,c.y,1.964)),V((-.15,c.y,1.964)),V((-.094,c.y,1.934)),V((-.081,c.y,1.88)),
         V((-.081,d.y,1.794)),V((-.05,d.y,d.z+.017)),V((-.023,d.y,d.z)),d]
    rr=swept(path,.018,8,'cord')
    pierce(P,[rr[0]]);pierce(Q,[rr[-1]])
    P=rimloop(rr,7,8,5,7)
    c=avg(P)
    dial=dialbody(c.x,c.y,2.19,.157,32)
    # Branch attached to the upper side of the oil pipe
    k=16
    Q=rimloop(dial,2,3,k-1,k+1)
    stem=swept([c+V((0,0,.012)),avg(Q)-V((0,0,.014))],0,6,['gold'],radii=[.021,.021])
    for f in [rimloop(rr,7,8,j,j+1) for j in [5,6]]+[rimloop(dial,2,3,j,j+1) for j in [15,16]]:
        ix=M.polys.index([M.pts[point(v)] for v in f]);M.polys.pop(ix);M.tc.pop(ix)
    socket(P,stem[0],'iron');socket(Q,stem[-1],'iron')
    finish()
def seam_band(R,i,k,start,stop,cz):
    tracks=[]
    for j in range(start,stop+1):
        a=R[i][j];b=R[k][j]
        d=V((0,a.y,a.z-cz)).normalized()
        mid=R[i+1][j]
        v=[a,mid-V((.081,0,0))+d*.008,mid-V((.067,0,0))+d*.033,mid-V((.054,0,0))+d*.046,mid-V((.012,0,0))+d*.046,
           mid+d*.033,mid+V((.012,0,0))+d*.046,mid+V((.054,0,0))+d*.046,mid+V((.067,0,0))+d*.033,mid+V((.081,0,0))+d*.008,b]
        tracks.append(v)
    for j in range(start,stop):
        for q in [i,i+1]:cutface(rimloop(R,q,q+1,j,j+1))
        a=tracks[j-start];b=tracks[j-start+1]
        for idx,t in enumerate([aqua,shade,'iron','teal','iron','iron','teal','bolt',shade,aqua]):
            p=[a[idx],a[idx+1],b[idx+1],b[idx]]
            if t=='teal' or idx in (0,9):
                low=mirror(2*(j+.5)/48)
                paintquad(p,region('teal',.1,max(.01,low-.075),.38,min(.99,low+.075)))
            else:paintquad(p,t)
            if idx in (3,6) and j%3==2 and j<44:
                c=avg(p)
                studs(p,[(0,0)],.0155,V((0,c.y,c.z-cz)).normalized(),0,.026)
    for j,v in [(start,tracks[0]),(stop,tracks[-1])]:
        # Triangulate each side of the joint separately
        for poly in [v[:6]+[R[i+1][j]],v[5:]+[R[i+1][j]]]:
            flat(poly,'iron')
def ribbed_tail(R,start,end,stride,h):
    for j in range(0,len(R[0]),stride):
        if abs(j-len(R[0])//2)<(6 if len(R[0])==48 else 4):continue
        p=rimloop(R,start,end,j,j+1)
        for i in range(start,end):
            key={M.pts[point(v)] for v in rimloop(R,i,i+1,j,j+1)}
            ix=next(k for k,l in enumerate(M.polys) if set(l)==key)
            M.polys.pop(ix);M.tc.pop(ix)
        tracks=[]
        for i in range(start,end+1):
            a,b=R[i][j:j+2];center=avg(R[i])
            v=(a+b)*.5
            D=(v-center).normalized()
            N=(D+V((min(2,(i-start)*.65),0,0))).normalized()
            tracks.append([a,a.lerp(b,.34)+N*h,a.lerp(b,.66)+N*h,b])
        for a,b in zip(tracks,tracks[1:]):
            for k in range(3):paintquad([a[k],a[k+1],b[k+1],b[k]],[shade,bright,shade][k])
        for v in [tracks[0],tracks[-1]]:paintquad(v,aqua)
def pump():
    Body('pump')
    s=[(-.695,.133),(-.876,.136,trim('shadow',3,.97,.04)),(-.9,.153,'steel'),(-.9,.227,trim('seat',8)),(-.883,.242,'bolt'),
       (-.836,.242,trim('lip',2)),(-.836,.176,'iron'),(-.815,.168,'teal'),(-.768,.188,'teal'),
       (-.751,.246,'teal'),(-.751,.319,trim('teal',4)),(-.711,.319,trim('band',2)),
       (-.693,.365,'teal'),(-.658,.394,'teal'),(-.572,.413,'teal'),(-.487,.419,'teal'),
       (-.401,.409,'teal'),(-.345,.39,'teal'),(-.298,.345,'teal'),(-.276,.299,'teal'),
       (-.257,.292,'teal'),(-.257,.205,trim('teal',4)),(-.23,.151,'teal'),(-.2,.138,'iron'),
       (-.2,.09,'steel'),(-.173,.09,'steel'),(-.173,.124,'gold'),(-.157,.136,'gold'),
       (-.082,.136,'gold'),(-.064,.118,'gold'),(-.064,.082,'steel'),(.007,.082,'steel'),
       (.007,.155,'teal'),(.036,.171,'teal'),(.036,.244,trim('teal',4)),(.078,.297,'teal'),
       (.136,.339,'teal'),(.218,.345,'teal'),(.232,.362,'bolt'),(.255,.362,trim('band',2)),
       (.266,.343,'teal'),(.628,.343,'teal'),(.644,.362,'bolt'),(.674,.362,trim('band',2)),
       (.687,.343,'teal'),(.767,.337,'teal'),(.82,.303,'teal'),(.853,.256,'teal'),
       (.864,.204,'teal'),(.877,.194,'teal'),(.877,.131,trim('teal',4)),(.9,.115,'iron')]
    ports=[(13,17,-4,4)]
    windows=[(40,41,j,j+4) for j in [3,9,19,25]]
    feet=[(13,14,3),(36,37,3),(44,45,3)]
    R=machine(s,feet,32,windows,ports,.58,False)
    Q=lathe('z',(-.50,0),24,[(.985,.151),(1.006,.143,'teal'),(1.03,.132,'teal'),
            (1.03,.177,'iron'),(1.043,.189,'bolt'),(1.084,.189,trim('lip',2)),(1.1,.171,'steel'),
            (1.1,.109,trim('seat',8,1,0)),(1.077,.097,'iron'),(.851,.097,trim('shadow',2))],None,black)
    socket(rimloop(R,*ports[0]),Q[0],trim('teal',2,.23,.08))
    for j,c,r in [(2,8,.015),(9,8,.024),(20,8,.018),(33,8,.015),(49,8,.012)]:
        bolts(R,j,c,r,r*.86,1,1)
    bolts(Q,6,8,.017,.014,1,1)
    ribbed_tail(R,45,48,4,.018)
    lifting(R,36,.027,.031)
    finish()
