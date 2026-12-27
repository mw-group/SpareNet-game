from mesh import *
def leaf(far):
    m=Model('high-leaf',far)
    # Across the thickness. Rebated back boards share all boundaries with the door.
    path=[(-.04,.03),(-.04,2.53)]
    if not far:path.extend([(-.017,2.53),(.029,2.514)])
    else:path.append((.037,2.53))
    if not far:
        for z in [2.05,.45]:
            path.extend([(.029,z+.105),(.04,z+.079),(.04,z-.079),(.029,z-.105)])
        path.extend([(.029,.046),(-.017,.03)])
    else:path.append((.037,.03))
    n=len(path)
    L=[(0,y,z) for y,z in path];R=[(1.6,y,z) for y,z in path]
    for i in range(n):
        p=strip(L,R,i)
        if i==0 or abs(p[0][2]-p[1][2])>.25:
            if far and i!=0:m.f(p,'rear',lambda x,y,z:(x/1.6,(2.53-z)/2.5))
            else:m.f(p,'leaf' if i==0 else 'plain',lambda x,y,z:(x/1.6,(2.53-z)/2.5))
        elif not far and i in (4,8):
            m.f(p,'oak',[(0,0),(0,1),(1,1),(1,0)])
        else:
            m.f(p,'shade' if i in (5,9,n-1) else 'beam',axis=(1,0,0),offset=(.5,.08),scale=170)
    for p in [L,R]:
        m.f(p,'plain',lambda x,y,z:(.504+(y+.04)*.63,(2.53-z)/2.5))
    return m

def frame(far):
    m=Model('high-door',far)
    if far:
        outline=[(-1.1,0),(-.8,0),(-.8,2.577),(.8,2.577),(.8,0),(1.1,0),(1.1,2.72), (1.1,3),(-1.1,3),(-1.1,2.72)]
        a,b=[[(x,y,z) for x,z in outline] for y in (-.15,.15)]
        for r in (a,b):
            for ids,u in [([0,1,2,9],.25),([3,4,5,6],.5)]:
                m.f([r[i] for i in ids],'plain',lambda x,y,z:(u+(abs(x)-.8)*.76,1-z/2.72))
            m.f([r[i] for i in (2,3,6,9)],'sill',lambda x,y,z:((x+1.1)/2.2,(2.72-z)/.19))
            m.f([r[i] for i in (6,7,8,9)],'cap',lambda x,y,z:((x+1.1)/2.2,(3-z)/.28))
        for i in range(len(a)):
            q=strip(a,b,i)
            if i in (1,4,5,9):m.f(q,'plain',lambda x,y,z:(.51+(y+.15)*.6,1-z/2.72))
            elif i == 2:m.f(q,'sill',lambda x,y,z:((x+1.1)/2.2,.5+y*3.2))
            else:m.f(q,'cap' if i in (6,7,8) else 'shade')
        return m
    # The jamb stops and the worn board share a ring at each shoulder.
    def post(side,z,w=.035):
        return [(side*x,y,z) for x,y in [(.8,-.15+w),(.8+w,-.15),(1.1-w,-.15),(1.1,-.15+w),(1.1,.15-w),(1.1-w,.15),(.8+w,.15),(.8,.15-w)]]
    tips=[]
    for s in (-1,1):
        r=post(s,0);p=post(s,2.55)
        m.f(r,'shade')
        for i in range(8):
            base=[.252,.008,.493,.55,.008,.50,.253,.345][i]
            q=strip(r,p,i)
            origin=Vector(q[0])
            d=(Vector(q[1])-origin).normalized()
            def jamb(x,y,z):
                return (base+.665*(Vector((x,y,z))-origin).dot(d),.998-z/2.56 if (i+s)%3 else .002+z/2.56)
            m.f(q,'plain',jamb)
        t=post(s,2.72)
        k=post(s,2.947)
        for i in (1,2,3,4,5):
            m.f(strip(p,t,i),'oak')
            m.f(strip(t,k,i),'cap')
        tips.append((p,t,k))
    # sweep hollow, bevel under the leading edges
    P,T,K=zip(*tips)
    cuts=[(-.8,2.55),(-.29,2.61),(.04,2.634),(.34,2.617),(.59,2.564),(.8,2.55)]
    def span(x,z):
        return [(x,-.15,z+.035),(x,-.115,z),(x,.115,z),(x,.15,z+.035)]
    spans=[span(x,z) for x,z in cuts]
    for a,b in zip(spans,spans[1:]):
        for i in range(3):
            m.f(strip(a,b,i),'sill',lambda x,y,z:((x+1.1)/2.2,.5+y*3.28))
    for j in (0,1):
        a,b=(1,0) if not j else (6,7)
        r=spans[0][3*j];l=spans[-1][3*j]
        for side,idx,end in [(0,0,r),(1,-1,l)]:
            m.f([P[side][a],P[side][b],end],'oak')
        m.f([P[0][a]]+[q[3*j] for q in spans]+[P[1][a],T[1][a],T[0][a]],'sill',lambda x,y,z:((x+1.1)/2.2,(2.72-z)/.17))
        m.f([T[0][a],T[1][a],K[1][a],K[0][a]],'cap',lambda x,y,z:((x+1.1)/2.2,(2.947-z)/.227))
    lo=[K[0][i] for i in (6,5,4,3,2,1)]+[K[1][i] for i in (1,2,3,4,5,6)]
    hi=rect(-1.048,-.106,1.048,.106,3)
    for i,seg in enumerate(([4,5,6,7],[7,8,9,10],[10,11,0,1],[1,2,3,4])):
        m.f([lo[k] for k in seg]+[hi[(i+1)%4],hi[i]],'cap',offset=(.5,.01))
    m.f(hi,'cap')
    return m

def broom(far):
    m=Model('broom',far)
    if far:
        # Triangular ridge extrusion; the socket is let into the bristles.
        a=[(-.55,-.073,0),(-.55,.073,0),(-.49,-.045,.216)]
        b=[(.55,-.073,.025),(.55,.073,.025),(.49,.045,.216)]
        f=(-.015,-.03,.215);g=(.0305,-.041,.215);h=(-.01,.0325,.215)
        top=[(-.006,.330,1.6),(.006,.3765,1.6)]
        for t in a,b:m.f(t,'brush')
        m.f([a[0],a[1],b[1],b[0]],'shade')
        for j,p in enumerate([[a[0],b[0],b[2],g,f,a[2]],[a[1],b[1],b[2],h,a[2]]]):
            m.f(p,'brush',lambda x,y,z:((x+.55)/1.1,1-z/.22))
        m.f([a[2],h,f],'beam');m.f([b[2],h,g],'beam')
        m.f([f,g,top[1],top[0]],'oak')
        m.f([h,top[0],top[1]],'shade')
        m.f([g,h,top[1]],'beam');m.f([f,h,top[0]],'beam')
        return m
    def head(w,h,z,t):
        return [(-w,-h+t,z),(-w+t,-h,z),(w-t,-h,z),(w,-h+t,z),(w,h-t,z),(w-t,h,z),(-w+t,h,z),(-w,h-t,z)]
    l=head(.55,.08,0,.031)
    l=[(x,y,.035 if x>.54 else .019 if x>.2 else 0) for x,y,z in l]
    c=head(.498,.059,.131,.026)
    d=head(.473,.048,.22,.032)
    m.f(l,'shade')
    for i in range(8):
        if i in (1,5):
            m.f(strip(l,c,i),'brush',[(0,1),(1,1),(1,0),(0,0)])
            m.f(strip(c,d,i),'beam',[(0,1),(1,1),(1,0),(0,0)])
        else:
            m.f(strip(l,c,i),'brush',axis=(1,0,0) if i!=3 and i!=7 else (0,1,0),scale=352)
            m.f(strip(c,d,i),'shade')
    def handle(z,r):
        return [(r*cos(tau*i/5),.35*(z-.22)/1.38+r*sin(tau*i/5),z) for i in range(5)]
    foot=rect(-.046,-.045,.046,.045,.22)
    for i in (0,1):
        a,b,k,l=(0,1,2,3) if not i else (4,5,6,7)
        m.f([d[b],d[k],foot[1+2*i],foot[2*i]],'beam')
        m.f([d[k],d[l],d[(l+1)%8],d[(l+2)%8],foot[(2+2*i)%4],foot[1+i*2]],'oak')
    p=handle(.302,.029);q=handle(1.576,.019);r=handle(1.6,.013)
    for i in range(4):
        j=(i+3)%5
        m.f([foot[i],foot[(i+1)%4],p[(j+1)%5],p[j]],'iron')
    m.f([p[2],p[3],foot[0]],'iron')
    for i in range(5):
        m.f(strip(p,q,i),['beam','shade','oak','beam','oak'][i],scale=205,offset=(.5,.1 if i==3 else .53))
    m.band(q,r,'beam')
    m.f(r,'bare')
    return m

def ring(far):
    m=Model('ring',far)
    def plate(x,y,z):return ((x+.30)/.6,(y+.3)/.6)
    if far:
        # Closed plate with a ridged underside, and a hollow triangular-section link.
        b=rect(-.3,-.3,.3,.3,.089)
        m.f(b,'plate',plate)
        l=(-.30,-.299,0);r=(.30,.299,0)
        m.f([b[0],b[1],r,l],'plate');m.f([b[2],b[3],l,r],'plate')
        m.f([b[1],b[2],r],'iron');m.f([b[3],b[0],l],'iron')
        # Stagger the front and rear edges of the link. Six outer points,
        # four along the inner glint, no opaque centre at game distance.
        v=[(0,-.067,.09),(.153,.022,.223),(.148,-.022,.433),(0,.024,.50),
           (-.148,-.022,.433),(-.153,.022,.223),(0,0,.219),(.14,0,.329),(0,0,.449),(-.14,0,.329)]
        for i in range(6):m.f([v[i],v[(i+1)%6],v[(i+2)%6]],'iron')
        faces=[[0,6,7],[0,7,2],[2,7,8],[2,8,4],[4,8,9],[4,9,0],[0,9,6],
               [1,6,7],[1,7,3],[3,7,8],[3,8,9],[3,9,5],[5,9,6],[5,6,1]]
        for f in faces:m.f([v[i] for i in f],'silver' if 8 in f else 'round',scale=223)
        return m
    a=rect(-.30,-.30,.3,.3,0);b=rect(-.296,-.296,.296,.296,.056)
    c=rect(-.269,-.269,.269,.269,.086)
    m.f(a,'round')
    m.band(a,b,'iron',offset=(.5,.84));m.band(b,c,'silver',offset=(.5,.06))
    def eye(x):
        return [(x,y,z) for y,z in [(-.108,.086),(-.071,.254),(.071,.254),(.108,.086),(.044,.086),(.035,.213),(-.035,.213),(-.044,.086)]]
    L,R=eye(-.036),eye(.036)
    for end in [L,R]:
        for j in (0,1,2):
            m.f([end[j],end[j+1],end[6-j],end[7-j]],'iron',scale=385)
    for i in (0,1,2,4,5,6):m.f(strip(L,R,i),'silver' if i==1 else 'iron',scale=325,offset=(.41,.63))
    m.f([c[0],c[1],R[0],L[0]],'plate',plate);m.f([c[2],c[3],L[3],R[3]],'plate',plate)
    m.f([c[0],c[3],L[3],L[4],L[7],L[0]],'plate',plate);m.f([c[1],c[2],R[3],R[4],R[7],R[0]],'plate',plate)
    m.f([L[4],L[7],R[7],R[4]],'plate',plate)
    rings=[]
    for i in range(10):
        t=tau*i/10
        rings.append([(r*sin(t)*1.045,y,.33+r*cos(t)) for r,y in [(.17,0),(.15,-.024),(.13,0),(.15,.024)]])
    for i,a in enumerate(rings):
        for j in range(4):
            key='silver' if i in (8,9,0,1) and j in (1,2) else 'iron' if j in (1,2) else 'round'
            m.f(strip(a,rings[(i+1)%10],j),key,offset=(.5,.5 if key=='silver' else .27+.11*j),scale=560)
    return m

def railing(far,gap):
    m=Model('rimgap' if gap else 'rimrail',far)
    def end(x):
        return [(x,-.13,0),(x,-.15,1.1),(x,.15,1.1),(x,.13,0)]
    def surf(q):
        m.f(q,'rail',lambda x,y,z:((x+1)/2,1-z/1.1))
    def top(q):
        m.f(q,'cap',lambda x,y,z:((x+1)/2,.5+y/.30))
    def section(x,scale=1,dz=0):
        return [(x,y*scale,z-(dz if z>1 else 0)) for y,z in [
            (-.13,0),(-.122,.868),(-.15,.913),(-.15,1.047),(-.094,1.10),
            (.094,1.10),(.15,1.047),(.15,.913),(.122,.868),(.13,0)]]
    def band(a,b):
        for i in range(10):
            q=strip(a,b,i)
            if i==4:top(q)
            elif i==9:m.f(q,'rail',scale=135,offset=(.15,.96))
            elif i in (1,7):m.f(q,'rail',lambda x,y,z:((x+1)/2,.203+(z-.868)))
            else:surf(q)
    def transition(a,b):
        for i,j in [(0,0),(2,6)]:
            e,f=(a[0],a[1]) if i==0 else (a[3],a[2])
            p=b[:4] if i==0 else b[9:5:-1]
            surf([e,p[0],p[1],f])
            surf([f,p[1],p[2]]);surf([f,p[2],p[3]])
        surf([a[1],b[3],b[4]])
        surf([a[2],b[6],b[5]])
        top([a[1],b[4],b[5],a[2]])
        m.f([a[0],a[3],b[9],b[0]],'rail')
    if not gap:
        if far:
            a,b=end(-1),end(1)
            c=[(0,-.124,0),(0,-.115,1.063),(0,.115,1.063),(0,.124,0)]
            for d in a,b:
                for i in (0,2):surf(strip(d,c,i))
                top(strip(d,c,1));m.f(strip(d,c,3),'rail')
        else:
            c=section(0,.954,.014)
            for j in (2,3,6,7):
                c[j]=xyz(c[j],1,math.copysign(.119,c[j][1]))
            for s in (-1,1):
                b=section(s*.91)
                transition(end(s),b)
                band(b,c)
    else:
        for s in (-1,1):
            a=end(s)
            if far:
                u,v,w=(s*.502,0,0),(s*.526,-.14,1.088),(s*.526,.14,1.088)
                surf([a[0],a[1],v,u]);surf([a[3],a[2],w,u])
                top([a[1],a[2],w,v])
                m.f([u,v,w],'rail',lambda x,y,z:(.225+y/2,1-z/1.1))
                m.f([a[0],a[3],u],'rail')
            else:
                b=section(s*.579)
                transition(a,b)
                c=b
                # end radius
                d=[(s*.5005,y*.62,z*.943) for x,y,z in c]
                band(c,d)
                # UVs at the exposed ends follow the height of the coping.
                m.f(d,'rail',lambda x,y,z:(.22+y/2,1-z/1.0373))
        def walk(x,y,z):return (x+.5,(.15-y)/1.15)
        if far:
            q=rect(-.50,-1,.50,.15,.026)
            m.f(q,'track',walk)
            for i in range(4):
                m.f([q[i],q[(i+1)%4],(0,-.38,0)],'track',walk)
        else:
            a=rect(-.5,-1,.5,.15,0)
            b=rect(-.5,-1,.5,.15,.03)
            m.f(a,'track',walk);m.band(a,b,'rail')
            mid=rect(-.09,-.918,.09,.077,.010)
            for i in range(4):m.f(strip(b,mid,i),'track',walk)
            m.f(mid,'track',walk)
    return m
def rail(far):return railing(far,False)
def gap(far):return railing(far,True)

def basket(far):
    m=Model('basket',far)
    n=8 if far else 12
    def row(r,z,tilt=0,shift=0):
        vs=[]
        for j in range(n):
            a=(j-.5)*tau/n
            x,y=r*sin(a),-r*cos(a)
            vs.append((x+(shift if not far else 0),y+.008*int(z>.60),z+tilt*(.62*x-y)))
        return vs
    if far:
        rows=[row(.385,0),row(.47,.555),row(.465,.754,.098)]
    else:
        rows=[row(.319,0),row(.361,.061),row(.436,.507),row(.445,.573),
              row(.383,.593),row(.438,.653,.114,.011),row(.445,.728,.10,.011),row(.378,.76,.09,.011)]
    m.f(rows[0],'lid',lambda x,y,z:(.5+x,.5+y))
    m.f(rows[-1],'lid',lambda x,y,z:(.5+x/ .91,.5+y/ .91))
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            q=strip(a,b,i)
            if k==(0 if far else 1):
                count=n//4
                u=(i%count)/count
                m.f(q,'weave',[(u,1),(u+1/count,1),(u+1/count,.282),(u,.282)])
            elif far:
                u=(i%2)*.5
                m.f(q,'weave',[(u,.282),(u+.5,.282),(u+.5,0),(u,0)])
            elif not far and k==4:
                if i:m.f(q,'iron',scale=107,offset=(.78,.975))
            elif not far and k in (3,6):
                m.f(q,'bare' if k==6 else 'shade',scale=275)
            else:
                u=(i%(n//4))/(n//4)
                m.f(q,'rope',[(u,1),(u+4/n,1),(u+4/n,0),(u,0)])
    if not far:
        q=strip(rows[4],rows[5],0)
        # A short laid tail, turned along the rim. The lid has pinched it in the gap.
        def tail(x,y,z,angle,w):
            return [(x+cos(angle)*w*i,y+sin(angle)*w*i,z+j*w) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        t=[tail(-.004,-.398,.646,0,.036),tail(.058,-.446,.643,1.23,.027),tail(.161,-.438,.64,1.81,.030),tail(.216,-.404,.651,2.05,.030)]
        m.band(q,t[0],'iron',offset=(.8,.81))
        for j,(a,b) in enumerate(zip(t,t[1:])):
            for i in range(4):
                m.f(strip(a,b,i),'rope',[(j*.16,1),(j*.16,0),((j+1)*.16,0),((j+1)*.16,1)])
        m.f(t[-1],'bare')
    return m
def trestle(m,s):
    # A continuous pierced silhouette. Each of the two legs has its own grain
    # direction. The straps turn the corner at the same height as their rivets.
    def side(x):
        def pt(y,z):return (s*x,y,z)
        foot=[pt(-1,0),pt(1,0),pt(1,.153),pt(.944,.215),pt(.887,.215),pt(.458,.215),pt(-.458,.215),pt(-.887,.215),pt(-1,.153)]
        a=[foot[7],foot[6],foot[5],foot[4]]
        b=[pt(y,.353) for y in (-.821,-.408,.408,.821)]
        c=[pt(y,.898) for y in (-.605,-.228,.228,.605)]
        d=[pt(y,1.049) for y in (-.551,-.17,.17,.551)]
        e=[pt(y,z) for y,z in [(-.287,1.674),(-.193,1.744),(.193,1.744),(.287,1.674)]]
        m.f(foot,'oak',lambda x,y,z:((1+y)/2,1-z/.215))
        for j in [0,2]:
            for k,(l,h) in enumerate(zip([a,b,c],[b,c,d])):
                vs=[l[j],l[j+1],h[j+1],h[j]]
                if k==1:m.f(vs,'plain',[(.252,1),(.478,1),(.478,.636),(.252,.636)])
                else:m.f(vs,'stud',boxuv(.179,.01,.604,.99))
        # square bearing let into the shoulders
        pad=[pt(y,z) for y,z in [(-.222,1.104),(.222,1.104),(.222,1.54),(-.222,1.54)]]
        m.f(pad,'plate',[(0,1),(1,1),(1,0),(0,0)])
        m.f([*d,pad[1],pad[0]],'shade')
        m.f([d[0],e[0],pad[3],pad[0]],'plain',axis=(0,1,0),offset=(.42,.35))
        m.f([d[3],e[3],pad[2],pad[1]],'plain',axis=(0,1,0),offset=(.42,.35))
        m.f([pad[2],pad[3],*e],'oak')
        return foot,[a,b,c,d],e
    F,L,E=side(1.2);G,R,H=side(1.60 if s<0 else 1.561)
    for i in (0,1,2,3,5,7,8):
        q=strip(F,G,i)
        m.f(q,'shade' if i==0 else 'beam',scale=132)
    for a in range(3):
        for i in range(4):
            q=[L[a][i],R[a][i],R[a+1][i],L[a+1][i]]
            if a==1:
                j=.001 if i==0 else .50 if i==3 else .25
                m.f(q,'plain',[(j,.85),(j+.236,.85),(j+.236,.485),(j,.485)])
            else:m.f(q,'stud' if i in (0,3) else 'iron',boxuv(.398,1,.82,0))
    m.f(strip(L[3],R[3],1),'shade')
    for i in [0,3]:
        m.f([L[3][i],R[3][i],H[i],E[i]],'plain',[(.005,.43),(.245,.43),(.245,.012),(.005,.012)])
    for i in (0,1,2):m.f(strip(E,H,i),'beam' if i==1 else 'oak')
def drum(m):
    count=12
    def row(x,r):
        return [(x,-sin(j*tau/count)*r,1.3-cos(j*tau/count)*r) for j in range(count)]
    a=[row(x,r) for x,r in [(-.965,.623),(-.526,.649),(0,.673),(.526,.65),(.965,.623)]]
    for j,(l,h) in enumerate(zip(a,a[1:])):
        for i in range(count):
            p=strip(l,h,i)
            v=(l[0][0]+.965)/1.93;V=(h[0][0]+.965)/1.93
            m.f(p,'drum',boxuv(i/count,v,(i+1)/count,V))
    for s,base in [(-1,a[0]),(1,a[-1])]:
        r=[base]+[row(s*x,y) for x,y in [(.965,.779),(1.064,.782),(1.102,.743),(1.102,.173),(1.199,.16)]]
        r[-1]=r[-1][::2]
        for j,(l,h) in enumerate(zip(r,r[1:])):
            for i in range(count):
                if j==4:
                    if i%2==0:
                        m.f([l[i],l[i+1],l[(i+2)%count],h[(i//2+1)%6],h[i//2]],'iron')
                    continue
                q=strip(l,h,i)
                if j in (0,3):m.f(q,'flange',lambda x,y,z:(.5+y/1.564,.5+(1.3-z)/1.564))
                elif j==4:m.f(q,'iron')
                else:
                    u=i%4*.25
                    m.f(q,'oak' if j==1 else 'beam',boxuv(u,0,u+.25,1 if j==1 else .20))
        m.f(r[-1],'iron')
def crank(m):
    def pt(x,y,z):return (x,y-.328*(z-1.30),z)
    p=[pt(1.562,y,z) for y,z in [(-.132,1.207),(-.113,1.394),(-.052,1.466),(-.055,2.258),(.055,2.258),(.056,1.448),(.128,1.371),(.12,1.20),(0,1.155)]]
    q=[xyz(v,0,1.651) for v in p]
    p[3]=(1.562,-.3755,2.327-.079*sin(pi/3));p[4]=(1.562,-.2965,2.327-.079*sin(pi/3))
    q[3]=xyz(p[3],0,1.651);q[4]=xyz(p[4],0,1.651)
    m.f(p,'iron',axis=(0,-.328,1),scale=140)
    for i in range(9):
        if i!=3:m.f(strip(p,q,i),'iron',axis=(0,-.328,1) if i in (2,4) else None,offset=(.5,.2))
    m.f([q[0],q[1],q[2],q[5],q[6],q[7],q[8]],'stud',axis=(0,1,0),offset=(.5,.5),scale=116)
    m.f([q[2],q[3],q[4],q[5]],'iron',[(0,0),(.41,0),(.41,1),(0,1)])
    y=-.336
    def grip(x,r):
        return [(x,y+cos(i*tau/6)*r,2.327+sin(i*tau/6)*r) for i in range(6)]
    a=grip(1.562,.079);b=grip(1.289,.067);c=grip(1.26,.052)
    back=[xyz(v,0,1.651) for v in a]
    # elbow from the arm to the six-sided grip
    for i in [0,1,2,3,5]:m.f(strip(a,back,i),'iron')
    m.f(back,'stud',axis=(0,1,0),scale=244)
    for i in range(6):
        m.f(strip(a,b,i),'silver' if i in (0,1,2,3) else 'oak',[(.28,.08),(.28,.94),(.72,.94),(.72,.08)])
        m.f(strip(b,c,i),'silver',scale=435)
    m.f(c,'oak')
def knot(m):
    # Tucked stopper on a single course, formed by a bent length of braid.
    path=np.array([[.884,-.655,1.326],[.845,-.746,1.337],[.68,-.739,1.314],[.631,-.72,1.193],[.783,-.746,1.165],[.791,-.866,1.244],[.762,-.863,1.449],[.721,-.628,1.515]])
    rows=[]
    for j,v in enumerate(path):
        d=Vector(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
        x=d.cross(Vector((1,0,0) if abs(d.x)<.81 else (0,0,1))).normalized()
        if rows:
            x=d.cross(last.cross(d)).normalized()
        last=x;y=d.cross(x)
        rows.append([tuple(Vector(v)+(x*cos((i+.5)*tau/4)+y*sin((i+.5)*tau/4))*.054) for i in range(4)])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(4):
            m.f(strip(a,b,i),'rope',[(j*.13,.96),(j*.13,.01),((j+1)*.13,.01),((j+1)*.13,.96)])
    for a in (rows[0],rows[-1]):m.f(a,'rope')
def distant_winch(m):
    def drumend(x):
        # Keep the apparent diameter in side view without widening the whole winding.
        left=[(-.31,.642),(-.653,.931),(-.798,1.547),(-.373,2.001),(.373,1.996),(.718,1.572),(.678,.891),(.31,.642)]
        right=[(-.31,.642),(-.678,.891),(-.723,1.547),(-.348,2.021),(.373,2.021),(.773,1.547),(.653,.931),(.31,.642)]
        return [(x,y,z) for y,z in (left if x<0 else right)]
    l=drumend(-1.061);r=drumend(1.061)
    for i in range(8):
        m.f(strip(l,r,i),'drum',boxuv(i/8,0,(i+1)/8,1))
    for side,d in [(-1,l),(1,r)]:
        x=side*1.60
        a,b,c,e=[(x,y,z) for y,z in [(-1,0),(-.254,1.708),(.254,1.708),(1,0)]]
        f=(side*1.191,-.986,0);g=(side*1.191,.986,0)
        m.f([f,a,e,g],'shade')
        m.f([d[0],d[7],g,f],'plain',axis=(0,1,0))
        m.f([d[0],d[1],f],'oak');m.f([d[6],d[7],g],'oak')
        for q in [[a,f,d[1],b],[e,g,d[6],c]]:
            m.f(q,'plain',[(.002,.962),(.218,.962),(.24,.326),(.002,.04)])
        m.f([d[1],d[2],d[3],b],'flange',lambda x,y,z:(.5+y/1.60,.5+(1.3-z)/1.60))
        m.f([d[4],d[5],d[6],c],'flange',lambda x,y,z:(.5+y/1.60,.5+(1.3-z)/1.60))
        m.f([a,b,c,e],'plain',lambda x,y,z:(.5+y/2,1-z/1.75))
        if side==1:
            p=(1.494,-.245,1.775);q=(1.552,-.167,1.757)
            u=(1.64,-.37,2.396);v=(1.36,-.287,2.352)
            m.f([b,c,q],'beam')
            m.f([d[3],b,p],'beam')
            m.f([d[3],d[4],c,q,p],'beam')
            m.f([p,q,v],'iron')
            m.f([p,b,u,v],'round');m.f([b,q,u],'iron')
            m.f([q,u,v],'silver')
        else:m.f([d[3],d[4],c,b],'beam')
def winch(far):
    m=Model('winch',far)
    if far:distant_winch(m)
    else:
        for s in (-1,1):trestle(m,s)
        drum(m);crank(m);knot(m)
    return m
