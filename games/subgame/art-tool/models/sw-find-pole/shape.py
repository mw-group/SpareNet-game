"""Metric construction. UV placement is in pixels on the original (top-down) painting."""
import math
import numpy as np
from numpy.linalg import norm
from math import sqrt, sin, cos
X,Y,Z = np.eye(3)
A = np.array
def unit(d):return d/norm(d)
def cross(a,b):return np.cross(a,b)
def along(*args):return np.array(args,float)

TIP=A([1.05,0,.5])
theta=math.atan2(.5,2.1)-math.asin(.026/math.hypot(2.1,.5))
T=A([cos(theta),0,sin(theta)])
H=cross(T,Y)
L=np.dot(T,TIP-A([-1.05,0,0]))
# bottom point of the butt ring at (-1.05,0,0)
P=TIP-T*L
def pole(s,y=0,h=0):return P+T*s+Y*y+H*h
def station(x):return (x-P[0])/T[0]
def radius(s):
    return .035-(s-.875)*(.010/(L-.30-.875))
def bottom(x):
    s=station(x)
    for _ in range(8):
        s=station(x+H[0]*radius(s))
    return pole(s,0,-radius(s))[2]
def low(s):
    return .035+.006*(s-.883)/(L-.216-.883)
def seat(x):
    s=station(x)
    for _ in range(8):s=station(x+H[0]*low(s))
    return pole(s,0,-low(s))[2]
def make(far=False):
    obj=Shape(far)
    shaft(obj,far)
    rest(obj,far)
    pendant(obj,far)
    return obj

class Shape:
    def __init__(self,far):
        self.xyz=[]; self.faces=[]; self.uv=[]; self.parts=[]; self.part=''
        self.far=far
    def pt(self,p):
        self.xyz.append(A(p,float))
        return len(self.xyz)-1
    def tri(self,face,uv):
        self.faces.append(tuple(face));self.uv.append(A(uv));self.parts.append(self.part)
    def face(self,f,at,d=240,u=X,v=-Z,*,stretch=1):
        # Use an orthonormal frame in the actual plane, even for a steep bevel.
        # Choose the diagonal that keeps the two triangles closest to coplanar.
        vs=A([self.xyz[i] for i in f])
        n=len(vs)
        if n==3:tt=[[0,1,2]]
        elif n==4:
            def score(i):
                a,b,c,e=np.roll(vs,-i,axis=0)
                return np.dot(unit(cross(b-a,c-a)),unit(cross(c-a,e-a)))
            tt=([[0,1,2],[0,2,3]] if score(0)>score(1) else [[1,2,3],[1,3,0]])
        else: tt=[[0,i,i+1] for i in range(1,n-1)]
        N=unit(sum(cross(vs[i-1]-vs.mean(0),vs[i]-vs.mean(0)) for i in range(n)))
        a=u-N*(N@u)
        if norm(a)<1e-5:a=cross(v,N)
        if norm(a)<1e-5:a=vs[1]-vs[0]
        a=unit(a);b=cross(N,a)
        if b@v<0:b=-b
        tex=vs@A([a*stretch,b]).T*d
        tex+=at-(tex.max(0)+tex.min(0))/2
        for t in tt:
            self.tri([f[i] for i in t],tex[t])
    def transfer(self,first,mapper):
        for j in range(first,len(self.faces)):
            self.uv[j]=A([mapper(i) for i in self.faces[j]])
    def strip(self,p,q,i,*args,**kwargs):
        j=(i+1)%len(p)
        self.face([p[i],p[j],q[j],q[i]],*args,**kwargs)

def shaft(o,far):
    # Counter-clockwise in the section plane Y,H. S is measured along the tool.
    def section(s,r,lean=0,rot=0,wy=1):
        ans=[]
        for y,h in [(0,1),(-.925,.51),(-.925,-.49),(0,-1),(.925,-.49),(.925,.51)]:
            y,h=(y*cos(rot)-h*sin(rot))*wy,y*sin(rot)+h*cos(rot)
            ans.append(o.pt(pole(s+lean*y,y*r,h*r)))
        return ans
    o.part='shaft'
    if far:
        def ridge(s,r,h,t,b=0):
            return [o.pt(pole(s+b,-r,h)),o.pt(pole(s-b,0,-t)),o.pt(pole(s+b,r,h))]
        heel=o.pt(pole(0,0,-.026))
        arris=o.pt(pole(0,0,.029))
        b=ridge(.564,.053,.049,.064,.012)
        c=ridge(.875,.048,.047,.035,-.008)
        e=ridge(L-.216,.032,.044,.041)
        j=o.pt(TIP)
        for k in range(3):
            side=[arris,heel,b[1],b[0]] if k==0 else [heel,arris,b[2],b[1]]
            if k==2:side=[arris,b[0],b[2]]
            if k==2:
                o.face(side,(469,435),178,T,-H)
            else:
                start=len(o.faces)
                t=b[0] if k==0 else b[2]
                o.tri([arris,heel,t] if k==0 else [heel,arris,t],[])
                o.tri([t,heel,b[1]] if k==0 else [heel,t,b[1]],[])
                o.transfer(start,lambda i:A([394,718 if k==0 else 680])+178*A([(o.xyz[i]-P)@T-.28,-(o.xyz[i]-P)@H]))
            o.part='wrap'
            cloth(o,b,c,k,True)
            o.part='shaft'
            o.strip(c,e,k,[(557,715),(557,680),(632,435)][k],181,T,-H)
            o.part='blade'
            o.face([e[k],e[(k+1)%3],j],[(698,678),(695,717),(672,519)][k],232,T,-H)
            o.part='shaft'
        return
    a=section(0,.026)
    b=section(.566,.035,.006)
    c=section(.611,.054,.011,-.025,1.02)
    d=section(.821,.052,-.011,.09,1.02)
    e=section(.875,.035)
    f=section(L-.3,.025)
    o.face(a[::-1],(339,641),260,Y,-H)
    for k in range(6):
        o.part='shaft'
        iron(o,a,b,k,True)
        iron(o,e,f,k,False)
        o.part='binding'
        # One short turn of cinnabar rope
        o.strip(b,c,k,(0,0))
        def bind(i):
            l=(b if i in b else c).index(i)
            t=(l if k<3 or l==0 else l-6)
            return [607+t*9.58,842+((o.xyz[i]-P)@T-.589)*238]
        o.transfer(len(o.faces)-2,bind)
        o.part='wrap'
        cloth(o,c,d,k,far)
        if k!=2:
            o.strip(d,e,k,[(798,762),(876,828),None,(875,786),(872,761),(780,860)][k],207,T,-H)
    # Turn the last fold out of the lower seam, then pitch and twist it away.
    o.part='tail'
    p=[d[2],d[3],e[3],e[2]]
    q=[o.pt(pole(*w)) for w in [(.811,-.090,-.062),(.822,-.064,-.084),(.893,-.055,-.072),(.894,-.080,-.052)]]
    r=[o.pt(pole(*w)) for w in [(.729,-.128,-.124),(.747,-.099,-.150),(.851,-.095,-.151),(.835,-.120,-.126)]]
    for i in range(4):
        o.strip(p,q,i,[(852,594),(798,624),(875,587),(833,550)][i],212,T,-H)
        o.strip(q,r,i,[(829,620),(867,558),(777,600),(796,570)][i],223,T,-H)
    o.face(r,(869,621),235,T,Y)
    # A single forged leaf. Two longer edge runs bow back from its widest section.
    o.part='blade'
    v=unit(H*.99+Y*.16)
    n=unit(Y*.99-H*.16)
    def at(s,a,b):return o.pt(pole(L-s)+a*v+b*n)
    a0=at(.224,.055,0)
    a1=at(.205,-.001,-.017)
    a2=at(.224,-.055,0)
    a3=at(.205,0,.017)
    j0=at(.155,.049,0)
    j2=at(.155,-.047,0)
    k= o.pt(TIP)
    fs=[ [f[0],f[1],a1,a0],[f[1],f[2],a1],[f[2],f[3],a2,a1],
         [f[3],f[4],a3,a2],[f[4],f[5],a3],[f[5],f[0],a0,a3] ]
    # Continuous grinding strokes across the shoulders and along the blade.
    for root,base,plane,edge,uv,sign in [
            (0,f[1],[a0,a1,k,j0],a0,(668,486),-1),
            (2,f[2],[a1,a2,j2,k],a2,(384,686),1),
            (3,f[4],[a2,a3,k,j2],a2,(481,686),1),
            (5,f[5],[a3,a0,j0,k],a0,(651,570),-1)]:
        st=len(o.faces)
        o.face(fs[root],uv)
        o.face(plane,uv)
        # At either end the thick centre ridge rolls down into the neck.
        o.transfer(st,lambda i:uv+A([(o.xyz[i]-TIP)@T+.15,(-.001 if i==base else sign*(o.xyz[i]-TIP)@v)-.027])*272)
    o.face(fs[1],(704,677),236,T,-H)
    o.face(fs[4],(741,679),236,T,-H)

def iron(o,p,q,k,heel):
    # Keep both webs almost black. Register the matched front and reverse
    # on identical steel so no mip level has to resolve a paint seam.
    x=(467 if heel else 630) if k in (0,5) else (385 if heel else 545)
    row=[435,712,731,731,712,514][k]
    o.strip(p,q,k,(x,row),186,T,-H)
    if k in (3,4):
        known={}
        for f,w in zip(o.faces,o.uv):
            ids=[p[5-k],p[6-k],q[5-k],q[6-k]]
            if all(i in ids for i in f):
                for i,uv in zip(f,w):known[i]=uv
        def match(i):
            loop=p if i in p else q
            return known[loop[6-loop.index(i)]]
        o.transfer(len(o.faces)-2,match)

def cloth(o,p,q,k,far):
    start=len(o.faces)
    o.strip(p,q,k,(0,0))
    # A single continuous bias cut. Put its only join along the bottom fold.
    def unroll(i):
        t = p if i in p else q
        j = t.index(i)
        if far:
            arc=([.048,.16,0][j] if k==0 else [0,-.16,-.048][j] if k==1 else [.048,0,-.048][j])
        else:
            arc=(j if k<3 or j==0 else j-6)*.054
        a = (o.xyz[i]@T-P@T-.717)
        return A([811,811])+(186 if far else 222)*A([.95*a-.312*arc,-.95*arc-.312*a])
    o.transfer(start,unroll)

def rest(o,far):
    o.part='stone'
    if far:
        a=[o.pt((x,y,0)) for x,y in [(.070,-.15),(.43,-.145),(.415,.15),(.071,.146)]]
        b=[o.pt((x,y,seat(x))) for x,y in [(.104,-.107),(.379,-.119),(.379,.112),(.104,.12)]]
        for i in range(4):
            o.strip(a,b,i,[(488,139),(656,230),(414,230),(475,312)][i],204,X if i%2==0 else Y,-Z)
        o.face(b,(564,315),188,X,Y)
        o.face(a[::-1],(521,367),132,X,Y)
        return
    a=[o.pt((x,y,0)) for x,y in [(.112,-.145),(.371,-.15),(.430,-.098),(.420,.110),(.381,.147),(.128,.15),(.070,.105),(.075,-.089)]]
    b=[o.pt(w) for w in [(.147,-.119,.255),(.344,-.121,.296),(.391,-.076,.34),(.391,.072,.34),
                         (.346,.115,.272),(.144,.129,.298),(.093,.080,.34),(.093,-.072,.34)]]
    # Trough floor is exactly tangent along the lower arris.
    c=[o.pt([x,y,bottom(x)]) for x,y in [(.093,-.037),(.391,-.037),(.391,.037),(.093,.037)]]
    for i,col in enumerate([(489,142),(681,137),None,(563,231),(419,235),(351,230),None,(706,139)]):
        if col:
            o.strip(a,b,i,col,198 if i%4 else 220,X if i%4==0 else o.xyz[a[(i+1)%8]]-o.xyz[a[i]],-Z)
            if not i%4:
                o.transfer(len(o.faces)-2,lambda w:(col[0]+(o.xyz[w][0]-.25)*226,(180.5 if i==0 else 275)-o.xyz[w][2]*236))
    for i,cc in [(2,(696,231)),(6,(580,136))]:
        j=i+1
        l,m=(1,2) if i==2 else (3,0)
        # The end faces are concave. Split from the feet to the cut.
        for face in [[a[i],a[j],c[m],c[l]],[a[i],c[l],b[i]],[a[j],b[j],c[m]]]:
            # project the entire end with one stone pattern
            uv=[cc+205*A([o.xyz[w][1],.17-o.xyz[w][2]]) for w in face]
            o.tri(face[:3],uv[:3])
            if len(face)==4:o.tri([face[0],face[2],face[3]],[uv[0],uv[2],uv[3]])
    for f,col,sc in [([b[0],b[1],b[2],b[7]],(562,317),258),
                     ([b[7],b[2],c[1],c[0]],(473,386),200),
                     (c,(570,385),213),
                     ([c[3],c[2],b[3],b[6]],(470,357),198),
                     ([b[6],b[3],b[4],b[5]],(463,318),230)]:
        o.face(f,col,sc,X,Y)

def pendant(o,far):
    o.part='poise'
    s=station(-.064)
    p=pole(s)
    x=p[0]
    def tier(z,r,h,off=0):return [o.pt([x+i+off,j,p[2]+z]) for i,j in [(-r,-h),(r,-h),(r,h),(-r,h)]]
    if far:
        left,right=[o.pt(pole(t,0,-low(t))) for t in (s-.028,s+.028)]
        f=tier(-.229,.065,.057,.012)
        for side,c0 in [([f[0],f[1],right,left],(710,856)),([f[1],f[2],right],(413,782)),
                 ([f[2],f[3],left,right],(710,856)),([f[3],f[0],left],(576,782))]:
            o.face(side,c0,245,X if len(side)==4 else Y,-Z)
            if len(side)==4:
                o.transfer(len(o.faces)-2,lambda v:(710+(o.xyz[v][0]-x-.012)*288,855-(o.xyz[v][2]-p[2]+.137)*259))
        o.face(f[::-1],(349,788),216,X,Y)
        return
    o.part='bail'
    # Pent roof, triangular section, broadening below into the shoulders of the poise.
    inn=[(-.029,radius(s)),(-.053,-.003),(-.035,-.049),(.035,-.049),(.053,-.003),(.029,radius(s))]
    out=[(-.049,.069),(-.09,-.004),(-.054,-.077),(.054,-.077),(.09,-.004),(.049,.069)]
    a=[o.pt(pole(s+u+.47*y,y,h+(radius(s+u+.47*y)-radius(s))*(h>0))) for u in [-.022] for y,h in inn]
    b=[o.pt(pole(s+u+.47*y,y,h+(radius(s+u+.47*y)-radius(s))*(h>0))) for u in [.022] for y,h in inn]
    c=[o.pt(pole(s+.47*y,y,h)) for y,h in out]
    for i in range(6):
        j=(i+1)%6
        o.face([a[i],b[i],b[j],a[j]],(396+i*21,643),171,T,-H)
        if i!=2:
            o.strip(a,c,i,[(553,640),(552,685),None,(680,712),(625,685),(450,477)][i],238,o.xyz[a[j]]-o.xyz[a[i]],T)
            o.strip(c,b,i,[(470,558),(585,642),None,(588,681),(615,638),(495,478)][i],228,o.xyz[b[j]]-o.xyz[b[i]],T)
    o.part='poise'
    d=tier(-.107,.052,.051,.013)
    e=tier(-.230,.063,.056,.013)
    for face,cc in [([d[0],d[1],c[2]],(656,642)),([d[1],b[2],c[2]],(619,600)),([d[1],d[2],b[3],b[2]],(573,554)),
                    ([d[2],c[3],b[3]],(475,600)),([d[2],d[3],c[3]],(696,642)),([d[3],a[3],c[3]],(667,678)),
                    ([d[3],d[0],a[2],a[3]],(527,597)),([d[0],c[2],a[2]],(730,717))]:
        o.face(face,cc,236,X if abs(o.xyz[face[0]][1]-o.xyz[face[1]][1])<.04 else Y,-Z)
    for i in range(4):
        j=(i+1)%4
        o.face([e[i],e[j],d[j],d[i]],[(710,855),(460,784),(710,855),(616,784)][i],291,X if i%2==0 else Y,-Z)
    o.face(e[::-1],(351,782),214,X,Y)
