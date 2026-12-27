from meadow import *
def lamp(far):
    m=Body('lampfoot',far,(.6,.6,.4),(140,28))
    if far:
        low=[m.add(.59*cos(a),.59*sin(a),0) for a in arc(5,.2)]
        top=[m.add(.489*cos(a),.489*sin(a),.4 if j==0 else .222) for j,a in enumerate(arc(5,.22))]
        eye=[m.add(.22*cos(a),.22*sin(a),.12) for a in arc(4,.17)]
        m.holes=[(eye,.15,.15)]
        ziprings(m,low,eye,m.plan(low,(775,704),207),m.plan(eye,(775,704),207))
        ziprings(m,top,eye,m.plan(top,(775,704),207),m.plan(eye,(775,704),207))
        m.bridge(low,top,[(551+i*90,510) for i in range(6)],[(551+i*90,441) for i in range(6)])
        return m
    rr=[]
    n=11
    for k,(r,z) in enumerate([(.159,0),(.159,.248),(.426,.257),(.52,.192),(.59,0)]):
        ring=[]
        for j,a in enumerate(arc(n)):
            R=r*(1+(.055*sin(4*a-.27)+.045*cos(7*a+k))*(k>=2))
            t=a+(.096*sin(a*4+.3*k) if k>=2 else 0)
            Z=z*(1+.116*cos(a+.9)+.082*sin(a*3-.17*k)+.039*sin(6*a+1.1*k))
            ring.append(m.add(R*cos(t),R*sin(t),Z))
        rr.append(ring)
    m.holes=[(rr[0],.15,.15),(rr[1],.15,.15)]
    m.bridge(rr[4],rr[0],m.plan(rr[4],(782,688),200),m.plan(rr[0],(782,688),200))
    m.bridge(rr[0],rr[1],[(552+j*25,538) for j in range(n+1)],[(552+j*25,496) for j in range(n+1)])
    m.bridge(rr[1],rr[2],m.plan(rr[1],(771,701),300),m.plan(rr[2],(771,701),300))
    m.bridge(rr[2],rr[3],[(550+j*41,321) for j in range(n+1)],[(550+j*41,348) for j in range(n+1)],skip=(0,2,9))
    m.bridge(rr[3],rr[4],[(551+j*41,434) for j in range(n+1)],[(551+j*41,505) for j in range(n+1)])
    for i,k in enumerate([0,2,9]):
        a=(k+.48)*tau/n
        b=(k+1)%n
        root=[rr[2][k],rr[2][b],rr[3][b],rr[3][k]]
        center=m.center(root)
        blade=[]
        for u in root:
            v=m.p[u]
            p=center+(v-center)*.225+V((.048*cos(a)-.024*sin(a),.048*sin(a)+.024*cos(a),.072))
            blade.append(m.add(p))
        tip=m.add(center+V((.106*cos(a)-.124*sin(a),.106*sin(a)+.124*cos(a),[.186,.147,.153][i])))
        q=[(590+j*34,937) for j in range(5)]
        m.bridge(root,blade,[(590+j*34,1006) for j in range(5)],q)
        m.cap(blade,q,tip,(646,900))
    return m

def bar(far):
    m=Body('sunklead-a',far,(.3,.15,(-.05,.16)),(60,12))
    # The wet lip draws in to meet the exact footprint of the ingot.
    records=[(.302,.155,-.05,0),(.239,.087,.034,.094),(.23,.078,.109,.222),(.206,.059,.116,.215)]
    rr=[]
    for k,(x,y,z,slope) in enumerate(records):
        if far and k in (1,3):continue
        outline=[(-.82,-.92),(.79,-1),(1,-.58),(.97,.65),(.84,.98),(-.86,.97),(-1,.58),(-1,-.69)]
        if far:outline=[(-1,-1),(1,-1),(1,1),(-1,1)]
        r=[]
        for j,(a,b) in enumerate(outline):
            d=1+(.082*sin(5*j+.6) if k<=1 else 0)
            Z=z+slope*x*a+.009*sin(j*2+.7)*(k==1)+.01*b*(k!=0)
            r.append(m.add(x*a*d,y*b*d,Z))
        if rr:
            if k==1:m.bridge(rr[-1],r,m.plan(rr[-1],(88,826),223),m.plan(r,(88,826),223))
            elif k==2:
                for i,(p,q) in enumerate(cycle(rr[-1])):
                    j=(i+1)%len(r)
                    w=(m.p[q]-m.p[p]).length*300
                    u=354+(i%3)*8
                    m.quad([p,q,r[j],r[i]],[(u,998 if far else 1002),(u+w,998 if far else 1002),(u+w,921),(u,921)])
            else:m.bridge(rr[-1],r,m.plan(rr[-1],(437,913),340),m.plan(r,(437,913),340))
        else:m.cap(r,m.plan(r,(170,920),432))
        rr.append(r)
    m.cap(r,m.plan(r,(435,833),360))
    return m

def weight(far):
    m=Body('sunklead-b',far,(.2,.2,(-.05,.22)),(60,12))
    if far:
        r=[m.add(.19*cos(a),.19*sin(a),-.05) for a in arc(5)]
        c=[m.add(.099*cos(a)-.018,.098*sin(a),.22 if j==1 else .111) for j,a in enumerate(arc(3))]
        m.cap(r,m.plan(r,(165,904),425))
        ziprings(m,r,c,m.plan(r,(434,936),399),m.plan(c,(434,936),399))
        m.cap(c,m.plan(c,(433,836),532))
        return m
    rr=[]
    for k,(rad,z) in enumerate([(.212,-.05),(.154,.022),(.114,.094)]):
        ring=[]
        for i,a in enumerate(arc(6,.024)):
            r=rad*(1+.079*sin(4*a+.9))
            ring.append(m.add(r*cos(a)-.008*k,r*sin(a),z+(.014*cos(a-.6)+.004*sin(4*a))*int(k>0)))
        if k==0:m.cap(ring,m.plan(ring,(178,905),384))
        if k==1:m.bridge(rr[-1],ring,m.plan(rr[-1],(245,839),272),m.plan(ring,(245,839),272))
        if k==2:m.bridge(rr[-1],ring,[(349+j*28,1006) for j in range(7)],[(349+j*28,948) for j in range(7)])
        rr.append(ring)
    # Coved shoulder cut with two triangular seats for the single cast loop.
    def pt(x,y,z):return m.add(x-.168*z,y+.123*(z-.1),z+.146*x)
    L=[pt(-.078,-.022,.101),pt(-.078,.021,.101),pt(-.028,0,.116)]
    R=[pt(.078,-.022,.101),pt(.078,.021,.101),pt(.028,0,.116)]
    t=rr[-1]
    def tri(a,b,c):m.tri(a,b,c,m.plan([a,b,c],(435,841),608))
    for h,j,side in [(L,3,-1),(R,0,1)]:
        f=t[(j-side)%6];b=t[(j+side)%6]
        tri(t[j],h[0],f);tri(t[j],h[1],h[0]);tri(t[j],b,h[1])
        tri(f,h[0],h[2]);tri(b,h[2],h[1])
    for a,b in [(1,2),(5,4)]:tri(t[a],R[2],t[b]);tri(t[b],R[2],L[2])
    loop=[L]+[[pt(s*.052,-.024,.208),pt(s*.052,.024,.208),pt(s*.018,0,.169)] for s in [-1,1]]+[R]
    for k in range(3):
        m.bridge(loop[k],loop[k+1],[(371+33*j,936-35*k) for j in range(4)],[(371+33*j,901-35*k) for j in range(4)])
    return m

def stone(far):
    m=Body('footstone',far,(2,1.25,(-.4,1.5)),(200,30))
    # Stations follow four broken arrises. The corners have individually
    # sheared shoulders and the heel is washed deeper on one long side.
    corners=[(-1.98,-.84),(-1.55,-1.23),(-.91,-1.205),(-.12,-1.235),(.62,-1.202),(1.41,-1.22),(1.82,-1.11),(1.955,-.82),(1.98,-.14),(1.93,.87),(1.66,1.22),(.99,1.21),(.31,1.23),(-.26,1.188),(-.85,1.25),(-1.68,1.22),(-1.98,.89),(-1.94,.36),(-1.98,-.29)]
    rr=[]
    for k,(z,s) in enumerate([(-.4,.987),(.11,1),(.98,.984),(1.292,.966),(1.47,.898)]):
        if far and k not in (0,4):continue
        r=[]
        for i,(X,Y) in enumerate(corners):
            if far and i not in (0,1,6,7,9,10,15,16):continue
            a=i*2.08+k*1.1
            chip=[.18,.084,.02,.06,.035,.124,.231,.362,.073,.142,.205,.04,.03,.05,.031,.084,.201,.06,.09][i]
            x=X*s+.044*cos(a);y=Y*s+.038*sin(a+.42)
            if k in (3,4):
                x-=chip*(X*.25+.16*sin(a))
                y-=chip*(Y*.4+.18*cos(a))
            Z=z+(.082*cos(a+.29)+.087*sin(i*1.45))*(k not in [0,4])
            if k==3:Z-=1.1*chip
            if k==4:Z+=.043*cos(a+.39)-.56*chip-.011*x
            r.append(m.add(x,y,Z))
        if rr:
            groups=[(0,2),(2,4),(4,6),(6,8)] if far else [(0,7),(7,10),(10,16),(16,19)]
            for j,(i0,i1) in enumerate(groups):
                seq=list(range(i0,i1+1))
                seq[-1]%=len(r)
                X=[0]
                for a,b in zip(seq,seq[1:]):X.append(X[-1]+(m.p[rr[0][b]]-m.p[rr[0][a]]).length)
                def strip(ring):
                    res=[]
                    for x,i in zip(X,seq):
                        u=550+(0 if j in (0,2) else 9)+x*min(127,456/X[-1])
                        if j in (2,3):u=1560-u
                        v=538-220*(m.p[ring[i]].z+.40)/1.905
                        res.append((u,v))
                    return res
                aa=strip(rr[-1]);bb=strip(r)
                for l,(a,b) in enumerate(zip(seq,seq[1:])):
                    m.quad([rr[-1][a],rr[-1][b],r[b],r[a]],[aa[l],aa[l+1],bb[l+1],bb[l]],a%2)
        else:
            uv=m.plan(r,(780,716),115)
            if far:m.cap(r,uv)
            else:m.cap(r,uv,m.add(.05,-.04,-.4),(786,721))
        rr.append(r)
    m.cap(r,m.plan(r,(780,716),124),m.add(-.27,.22,1.52),(746,689))
    return m
