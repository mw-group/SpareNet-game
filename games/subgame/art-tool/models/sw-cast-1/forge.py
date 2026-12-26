# The ladle profile is drawn from the low view in paint/concept.png.
def ladle(far):
    if far:
        def octagon(r,z):
            return [(r*x,r*y,z) for x,y in [(-.43,-1),(.43,-1),(1,-.42),(1,.42),(.43,1),(-.43,1),(-1,.42),(-1,-.42)]]
        bottom=octagon(.91,0)
        top=octagon(1.36,1.79)
        top=[(x,-1.47 if y<-1.3 else y,z) for x,y,z in top]
        join(bottom,top,lambda j:tile('iron',j,.31,0,.904))
        cap(bottom,('bar',0,.036,1,1))
        # a narrow raised ridge forms the bow
        A=[(x,y,z) for x,y,z in [(-1.3,-.09,1.79),(1.3,-.09,1.79),(1.3,.09,1.79),(-1.3,.09,1.79)]]
        B=rect(.14,.065,2.17)
        cap(top,'milk',[A])
        join(A,B,lambda j:tile('iron',j,.54,.09,.56))
        cap(B,'iron')
        return
    def row(r,z,beak=None):
        V=hring(0,0,z,r/cos(pi/12),r/cos(pi/12),12,-pi*7/12)
        if beak:
            a,b,c=beak
            V= [(-a,-b,c),(a,-b,c)]+V[1:]+V[:1]
            for j in [-1,2]:
                X,Y,Z=V[j]
                V[j]=(X*1.22,Y+.135,Z)
        return V
    A=row(.775,0);B=row(1.028,.255);C=row(1.236,1.535)
    D=row(1.4,1.844,(.223,1.5,1.79))
    E=row(1.211,1.844,(.17,1.41,1.79))
    F=row(1.17,1.75,(.142,1.37,1.75))
    cap(A,('bar',0,.27,1,1))
    band=[(j*.163,(j+1)*.163) if j<6 else ((12-j)*.163,(11-j)*.163) for j in range(12)]
    for j,((a,b),(d,e)) in enumerate(zip(pairs(A),pairs(B))):
        u,v=band[j]
        poly([a,b,e,d],('iron',u,.77,v,.991))
    for j,((a,b),(d,e)) in enumerate(zip(pairs(B),pairs(C))):
        u,v=band[j]
        poly([a,b,e,d],('iron',u,.045,v,.82))
    for j,(a,b) in enumerate(pairs(C)):
        if j==0:
            poly([a,b,D[1],D[0]],tile('iron',1,.19,.35,.913))
            poly([a,D[0],D[-1]],tile('iron',4,.08,0,.45))
            poly([b,D[2],D[1]],tile('iron',5,.08,0,.45))
        else:
            poly([a,b,D[(j+2)%14 if j!=11 else 13],D[j+1]],tile('iron',j,.164,0,.32))
    holes=[]
    for x in [-1,1]:
        holes.append([(x*t,y,1.844) for t,y in [(1.235,-.071),(1.365,-.071),(1.365,.071),(1.235,.071)]])
    for j,(p,q) in enumerate(zip(pairs(D),pairs(E))):
        if j in [4,10]:cap(strip(p,q),tile('rim',j,.19),[holes[0 if j==10 else 1]])
        else:poly(strip(p,q),tile('lead',j,.21,.57,.97) if j in (13,0,1) else tile('rim',j,.18,.36,1))
    join(F,E,lambda j:tile('iron',j,.16,.05,.33))
    cap(F,'milk')
    # Eye and bow cut from a single forged strap
    outline=[(-1.365,1.844),(-1.235,1.844),(0,1.92),(1.235,1.844),(1.365,1.844),(1.282,1.948),(.09,2.011),(.112,2.135),(0,2.2),(-.112,2.135),(-.09,2.011),(-1.282,1.948)]
    inside=[(.060*cos(j*tau/5),2.093+.056*sin(j*tau/5)) for j in range(5)]
    front,back=profile(outline,.071)
    fj,bj=profile(inside,.071)
    for a,b in [(front,fj),(back,bj)]:
        cap(a,('iron',0,.09,1,.96),[b],(0,2))
    join(front,back,lambda j:tile('iron',j,.17,.64 if j<3 else .01,.99 if j<3 else .27),[0,3])
    join(fj,bj,lambda j:tile('iron',j,.07,.16,.52))
def basin(far):
    if far:
        A,B,C,D=rect(1.91,1.42,0),rect(2,1.5,.8),rect(1.7,1.2,.8),rect(1.69,1.19,.62)
        stack([A,B,C,D],[lambda j:tile('rock',j,.84,0,.9),'rim',('rock',0,.02,.85,.31)],'milk',('rock',0,.001,1,.999))
        return
    def edge(x,y,z,dip=0,corner=.125):
        return [(-x+corner,-y,z)]+[(v,-y+depth*dip*.19,z-depth*dip) for v,depth in [(-.62,0),(-.49,.79),(-.31,1),(-.193,.28),(-.12,0),(.155,0),(.262,.92),(.433,1),(.57,.17),(.65,0)]]+[(x-corner,-y,z),(x,-y+corner,z),(x,y-corner,z),(x-corner,y,z),(-x+corner,y,z),(-x,y-corner,z),(-x,-y+corner,z)]
    A=[(-1.76,-1.403,0),(1.79,-1.403,0),(1.905,-1.26,0),(1.91,1.27,0),(1.78,1.425,0),(-1.782,1.425,0),(-1.896,1.262,0),(-1.896,-1.264,0)]
    B=edge(2,1.5,.8,.119)
    C=edge(1.7,1.2,.8,.093,.087)
    D=[(-1.57,-1.162,.62),(1.57,-1.162,.62),(1.655,-1.08,.62),(1.655,1.08,.62),(1.57,1.162,.62),(-1.57,1.162,.62),(-1.655,1.08,.62),(-1.655,-1.08,.62)]
    cap(A,('rock',0,.255,1,1))
    cap(D,'milk')
    for a,b,t in [(A,B,'rock'),(D,C,'iron')]:
        q=[a[0],a[1]]+b[:12][::-1]
        cap(q,('rock',.04,.03,.89,.94) if t=='rock' else ('rock',.08,.04,.81,.29),ax=(0,2))
        for j in range(1,8):
            poly([a[j],a[(j+1)%8],b[(j+11)%18],b[j+10]],tile('rock',j,.82 if j==4 else .64 if j%2==0 else .12,0,.92 if t=='rock' else .24))
    for j,(a,b) in enumerate(zip(pairs(B),pairs(C))):
        w=math.dist(*a)
        k=tile('rim',j,max(.05,w*.221),0,1)
        if j in [2,3,7,8]:k=tile('lead',j,.105,.32,.93)
        poly(strip(a,b),k)
def block(far):
    if far:
        A=rect(.6,.6,0);B=rect(.543,.543,.62)
        join(A,B,lambda j:tile('wood',j,.44))
        cap(A,('wood',0,.2,.89,1))
        L,R=(-.274,-.184,.9),(.274,.184,.9)
        for P in [[B[0],B[1],R,L],[B[1],B[2],R],[B[2],B[3],L,R],[B[3],B[0],L]]:poly(P,('bar',.06,.01,.93,.52))
        return
    def ring(r,z):
        return [(r*x,r*y,z) for x,y in [(-.76,-1),(.74,-1),(1,-.73),(.976,.7),(.8,1),(-.98,.98),(-1,-.65)]]
    A,B,C,D,E=ring(.6,0),ring(.563,.133),ring(.533,.459),ring(.541,.565),ring(.495,.62)
    P,Q=rect(.275,.275,.62),rect(.275,.275,.9)
    stack([A,B,C,D,E],[lambda j:tile('binding',j,.36 if j in (0,2,4,5) else .12),lambda j:tile('wood',j,.32 if j in (0,2,4,5) else .13),lambda j:tile('binding',j,.42 if j in (0,2,4,5) else .12),lambda j:tile('wood',j,.23,.56,1)],None,('wood',.02,.1,.89,1))
    cap(E,('wood',0,.06,.42,.96),[P])
    join(P,Q,lambda j: 'bar' if j%2==0 else tile('lead',j,.24,.03,.8))
    cap(Q,'beat')
def trim(far):
    V=[(-.866,.714),(-.9,1),(.9,1),(.866,.714)]
    A,B=profile(V,1,0)
    for j,(p,q) in enumerate(zip(pairs(A),pairs(B))):
        if j==len(V)-1 and not far:continue
        if j==len(V)-1:k=('wood',.07,.06,.785,.98)
        elif j==1:k='cut'
        elif j==0:k='fascia'
        else:k=tile('wood',j,.64,.14,.93)
        poly([p[0],q[0],q[1],p[1]],k)
    if far:
        for sign in [-1,1]:
            E=[(-.169,sign*.475,0),(.169,sign*.78,0),(.149,sign*.373,.714),(-.149,sign*.654,.714)]
            for i in range(4):poly([E[i],E[(i+1)%4],E[(i+2)%4]],tile('wood',i,.36))
        return
    H=[]
    for d in [-1,1]:
        a,b,c,h=rect(.176,.152,0,0,d*.631),rect(.163,.153,.115,0,d*.612),rect(.129,.141,.568,0,d*.533),rect(.191,.161,.714,0,d*.515)
        H.append(h)
        stack([a,b,c,h],[lambda j:tile('binding',j,.149),None,lambda j:tile('wood',j,.17,.24,.97)],None,'wood')
        for j,(p,q) in enumerate(zip(pairs(b),pairs(c))):
            if j==(2 if d==-1 else 0):continue
            poly([p[0],q[0],q[1],p[1]],tile('wood',j,.27))
        def mid(z):
            t=(z-.115)/(.568-.115)
            return (1-t)*(.612-.153)+t*(.533-.141)
        P=[(x,d*mid(z),z) for x,z in [(-.079,.215),(.079,.215),(.079,.277),(-.079,.277)]]
        cap(strip(pairs(b)[2 if d==-1 else 0],pairs(c)[2 if d==-1 else 0]),tile('wood',3,.21),[P],(0,2))
        if d<0:front=P
        else:sweep([front,P],lambda i,j:tile('wood',i,.29))
    cap([A[0],B[0],B[-1],A[-1]],('wood',.06,.09,.86,.99),H)
def groove(far):
    for j,x in enumerate([-.8,.8]):
        A=[(x-.17,0,.02),(x-.17+[-.033,.042][j],2,.02),(x-.17,4,.02)]
        B=[(x+.17,0,.02),(x+.17+[-.033,.042][j],2,.02),(x+.17,4,.02)]
        for n in range(2):
            poly([B[n],B[n+1],A[n+1],A[n]],('groove',.07,.00,.57,.955) if not n else ('groove',.57,.00,.07,.955))
specs.update(ladle=(ladle,230,44,False),basin=(basin,120,28,False),block=(block,90,16,False),trim=(trim,110,16,True),groove=(groove,24,8,True))
def rack(far):
    if far:
        # Two tapered courses and the shadow of the central corbel
        for z,a in [(.91,-.4),(1.86,-.18)]:
            U,V=profile([(a,z),(a,z+.14),(.4,z+.107)],4,0)
            join(U,V,lambda j:'lip' if j==0 else ('rock',0,.36,1,.895))
            poly(U,'lip')
            poly(V,'lip')
        E=[(-.264,.4,0),(.264,-.4,0),(.464,.4,1.017),(-.464,-.4,.91)]
        for i in range(4):poly([E[i],E[(i+1)%4],E[(i+2)%4]],tile('rock',i,.295))
        return
    q=[(-4,.91)]
    for x in [-3.49,0,3.49]:
        q.extend([(x-.446,.91),(x-.253,0),(x+.25,0),(x+.455,.91)])
    q.extend([(4,.91),(4,1.05),(-4,1.05)])
    A,B=profile(q,.4)
    # Carve supports out of the same monolith, no hidden back or top
    for V in (A,B):
        cap([V[0],V[1],V[4],V[5],V[8],V[9],V[12],V[13],V[14],V[15]],'lip',ax=(0,2))
        for j in [1,5,9]:cap(V[j:j+4],tile('rock',j,.28),ax=(0,2))
    for j,(p,r) in enumerate(zip(pairs(A),pairs(B))):
        if j in [14,15,13]:continue
        if j in [0,4,8,12,2,6,10]:poly(strip(p,r),tile('rock',j,max(.19,math.dist(*p)*.25),.52,.99))
        else:poly([p[0],r[0],r[1],p[1]],tile('rock',j,.25,0,.94) if j%4==3 else tile('rock',j,.25,.94,0))
    profile2=[(-4,1.05),(-3.8,1.05),(-3.8,1.86),(3.8,1.86),(3.8,1.05),(4,1.05),(4,2),(-4,2)]
    U,V=[[(x,y,z) for x,z in profile2] for y in [-.18,.4]]
    for R in [U,V]:
        for ix in [(0,1,2,7),(3,4,5,6)]:
            cap([R[j] for j in ix],tile('rock',ix[0],.111,.06,.94),ax=(0,2))
        cap([R[2],R[3],R[6],R[7]],'lip',ax=(0,2))
    for j in [1,2,3,6]:
        if j in [1,3]:poly([U[j],V[j],V[j+1],U[j+1]],tile('rock',j,.153,0,.91) if j==1 else tile('rock',j,.15,.91,0))
        else:poly([U[j],U[j+1],V[j+1],V[j]],('rock',0,.604,1,1) if j==2 else ('rock',0,.1,1,.42))
    for j,h in [(0,15),(5,14)]:
        c=7 if j==0 else 6
        cap([A[h],U[j],U[c],V[c],V[j],B[0 if j==0 else 13],A[0 if j==0 else 13]],tile('rock',h,.24),ax=(1,2))
    left,right=(0,-.4,1.05),(0,.4,1.05)
    cap([A[15],left,right,V[1],U[1],U[0]],'shelf')
    cap([left,A[14],U[5],U[4],V[4],right],('shelf',1,0,0,1))
    pts=geo[0][0][:-1]+[left,A[15]]
    geo[0]=(pts,project(pts,'lip',(0,2)))
    # split the shared rear edge wherever a post starts
    geo[4]=([B[j] for j in [0,1,4,5,8,9,12,13,14]]+[V[4],right,V[1],B[15]],[])
    geo[4]=([tuple(round(t,6) for t in p) for p in geo[4][0]],project(geo[4][0],'lip',(0,2)))
def chain(far):
    if far:
        A,B=rect(.158,.151,0),rect(.158,.151,2)
        join(A,B,lambda j:'chainfar' if j%2==0 else tile('iron',j,.142,.12,.679))
        return
    # Each strand is a forged triangular bar. The two outer corners
    # catch different strokes. The third corner turns round the eye.
    # One repeat has three intact links and two halves of the fourth.
    for i in range(5):
        def point(x,y,z):
            return (-y,x,z+.5*i) if i%2 else (x,y,z+.5*i)
        # The narrower crowns of the transverse links fit the ladle eye.
        r=.077 if not i%2 else .079
        t=.254
        def neck(s,a):
            if i==2:
                rim=[(-.16,.288),(-.087,.346),(.087,.346),(.16,.288)]
                return [point(x,.046*a,s*z) for x,z in rim]
            tip=point(0,a*(.030 if i%2 else .039),s*(.325 if i%2 else .352))
            return [point(-.16,.046*a,s*.288),tip,point(.16,.046*a,s*.288)]
        def eye(s):
            L=[point(-r,0,s*t),point(r,0,s*t)]
            return L
        def straight(x,y):
            z0=0 if i==0 else -(.288 if y else t)
            z1=0 if i==4 else (.288 if y else t)
            return [point(x,y,z) for z in (z0,z1)]
        for s in (-1,1):
            # Side lengths. Run the brush along the bar, with a narrow dry arris.
            outer=[straight(s*.16,a*.046) for a in (-1,1)]
            centre=straight(s*r,0)
            for j,(q,p) in enumerate([(outer[0],outer[1]),(outer[1],centre),(centre,outer[0])]):
                u=.11+(.44 if s>0 else 0)+i%4*.038
                w=.29
                top,btm=[(.18,.709),(.272,.846),(.79,.222)][j]
                a=u+w*(.5 if i==4 else 0)
                b=u+w*(.5 if i==0 else 1)
                poly(strip(q,p),('iron',a,top,b,btm))
        for s in (-1,1):
            if (i==0 and s==-1) or (i==4 and s==1):continue
            front=neck(s,-1)
            back=neck(s,1)
            mid=eye(s)
            for j in range(len(front)-1):
                k=tile('iron',3*i+2*j,.171,.025 if s==1 else .649,.433 if s==1 else .997)
                poly(strip(front[j:j+2],back[j:j+2]),k)
            for j,F in enumerate([front,back]):
                # The inner surface of a high arch faces the pale lead.
                for u in (0,1):
                    l,h=F[:2] if not u else F[-2:]
                    key=tile('iron',7*i+3*u+2*j,.112,.356 if s==1 else .141,.825 if s==1 else .522)
                    poly([l,h,mid[u]],key)
                k=tile('iron',i+j,.148,.871 if s==1 else .345,.48 if s==1 else .12)
                poly(mid+F[-2:0:-1],k)
def molds(far):
    if far:
        A=rect(1.927,1.941,0)
        B=rect(2,2,.95)
        C=rect(1.635,1.25,1.16)
        cap(A,('rock',0,.001,1,.999))
        join(A,B,lambda j:tile('rock',j,.964,.01,.974))
        P=[(x,y,1.148) for x,y in [(-1.63,-1.014),(1.63,-1.014),(1.63,1.02),(-1.63,1.02)]]
        for j in [0,2]:
            poly(strip(pairs(B)[j],pairs(C)[j]),('rock',0,.26,1,.916))
            poly(strip(pairs(C)[j],pairs(P)[j]),'ceramic' if j==0 else 'moulding')
        for j in [1,3]:
            r=(j+1)%4
            cap([B[j],B[r],C[r],P[r],P[j],C[j]],('rim',0,0,1,1),ax=(1,2))
        cap(P,('rock',0,.216,1,.898))
        return
    def base(w,z,c):
        return [(-w+c,-w,z),(w-c,-w,z),(w,-w+c,z),(w,w-c,z),(w-c,w,z),(-w,w,z),(-w,-w+c,z)]
    A,B,C,D=base(1.92,0,.14),base(1.83,.64,.14),base(2,.78,.12),base(1.923,.95,.104)
    stack([A,B,C,D],[lambda j:tile('rock',j,.86 if j in (0,2,4,5) else .1,0,.935),lambda j:tile('rim',j,.94 if j in (0,2,4,5) else .124,.19,.92),lambda j:tile('rock',j,.98 if j in (0,2,4,5) else .12,.61,.98)],None,('rock',0,.03,1,1))
    H=[]
    for j,y in enumerate([-1.11,0,1.11]):
        n=14 if not j else 7
        w=1.68 if not j else 1.517
        z=1.148 if not j else 1.20
        a=rect(w,.147,.95,0,y);H.append(a)
        b=rect(w,.147,z,0,y)
        c=rect(w-.04,.107,z,0,y);d=rect(w-.043,.104,1.003,0,y)
        k='ceramic' if j==0 else 'moulding'
        join(a,b,lambda t:k if t%2==0 else tile('lead' if not j else 'iron',j,.11))
        join(b,c,lambda t:k+'rim' if t%2==0 else tile('lead',t,.077))
        join(c,d,lambda t:k+'in' if t%2==0 else tile('iron',t,.11,.02,.41))
        cap(d,k+'bed')
    cap(D,('rock',0,.001,1,.999),H)
specs.update(rack=(rack,96,20,False),chain=(chain,150,8,True),molds=(molds,150,28,False))
