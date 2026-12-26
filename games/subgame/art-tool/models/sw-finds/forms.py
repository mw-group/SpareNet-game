"""Picked up by the tide. Metres, Blender world axes. All paint coordinates
below are in pixels from the upper left of the owner's parts.jpg."""
import math, itertools
import numpy as np
from math import cos,sin,pi,radians
from collections import defaultdict
def v(*p):return np.array(p,dtype=float)
def norm(p):return np.linalg.norm(p)
def unit(p):return p/norm(p)
def mix(a,b,f):return a+(b-a)*f
def turn(p,a):
    x,y,z=p
    return v(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
def circum(n,offset=0):return [(cos((i+offset)*2*pi/n),sin((i+offset)*2*pi/n)) for i in range(n)]
def cyc(seq):return zip(seq,seq[1:]+seq[:1])
def xt(p):return v(*p)
# Limits belong to *one* continuous trim, including its painted lip.
bounds={
 'weave':(765,749,891,906),'purse':(767,508,903,656),
 'slip':(912,921,967,965),'letter':(908,513,1022,622),'tied':(895,749,1022,838),
 'cord':(324,869,670,886),'twine':(325,892,760,910),'red':(543,825,673,863),
 'iron':(329,754,753,814),'rim':(40,116,315,148),
 'panel':(733,5,991,258),'timber':(5,648,317,888),'oak':(325,915,756,1014),
 'granite':(332,193,533,272),'steel':(116,203,256,215),
 'shade':(326,703,754,741),'char':(327,661,755,699),'bark':(325,620,754,658),
 'grey':(326,579,753,617),'fog':(326,538,754,576),'hone':(326,497,754,535),
 'shine':(326,415,754,453),'grain':(326,456,754,494),
 'plait':(868,689,922,745),'eye':(677,828,740,886),
}
# The same small brush marks are deliberately registered to different planes.
spots={
 'pitch':('iron',482,784,232),'blue':('iron',592,779,240),
 'tin':('iron',442,786,241),'worn':('iron',662,782,241),
 'light':('iron',445,760,248),'lip':('iron',667,758,260),
 'base':('iron',425,808,196),'steel':('rim',160,131,230),
 'chalk':('rim',165,119,217),'satin':('steel',184,207,184),
 'dark':('shade',528,729,227),'arc':('shade',648,712,234),
 'lead':('char',413,689,224),'ash':('bark',620,638,245),
 'edge':('shine',607,420,241),'silver':('shine',693,433,244),
 'silk':('weave',845,783,224),'rag':('weave',795,781,230),
 'wood':('timber',169,738,238),'end':('timber',85,775,210),
 'rough':('oak',501,966,240),'split':('oak',648,964,204),
 'rock':('granite',428,254,243),'stone':('granite',396,221,230),
 'rope':('cord',411,877.5,245),'line':('twine',573,900,256),'knot':('red',608,845,282),
}
def planar(pts):
    a=unit(pts[1]-pts[0])
    n=unit(np.cross(a,pts[2]-pts[0]))
    return (pts-pts[0]) @ np.array([a,np.cross(n,a)]).T
def fit(pts,uv,kind):
    # Enforce the texel density in BOTH principal directions, including
    # oblique triangles on the crumpled corners. Keep continuous maps intact.
    xy=planar(pts)
    J=np.linalg.solve(xy[1:],uv[1:]-uv[0])
    u,s,w=np.linalg.svd(J)
    if s[0]>299 or s[1]<101 or s[0]>1.487*s[1]:
        s=np.clip(s,102,298)
        if s[0]>1.48*s[1]:
            s[1]=max(102,min(298/1.48,(s[0]/1.48+s[1])*.5))
            s[0]=s[1]*1.48
        uv=uv.mean(0)+(xy-xy.mean(0))@(u@np.diag(s)@w)
    lo,hi=np.array(bounds[kind]).reshape(2,2)
    size=np.ptp(uv,axis=0)
    if np.any(size>hi-lo+1e-6):
        f=min((hi-lo)/np.maximum(size,.00001))
        uv=uv.mean(0)+(uv-uv.mean(0))*f
    uv+=np.maximum(0,lo-uv.min(0))-np.maximum(0,uv.max(0)-hi)
    return uv
def paint(pts,key):
    spec=spots[key] if type(key)==str else key
    kind,cx,cy,d,*extra=spec
    q=planar(pts)
    if extra:
        a=radians(extra[0])
        q=q@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
    return kind,(q-(q.min(0)+q.max(0))*.5)*d+v(cx,cy)
class Model:
    def __init__(self,name):
        self.name=name
        self.faces=[]
        self.trans=lambda p:p
    def add(self,p,key,coords=None,split=None):
        pts=np.array([self.trans(xt(q)) for q in p])
        if coords is not None:kind,uv=key,np.array(coords,float)
        else:kind,uv=paint(pts,key)
        if split is None:
            split=[(0,i,i+1) for i in range(1,len(p)-1)]
            if len(p)==4 and norm(pts[0]-pts[2])>norm(pts[1]-pts[3])*1.01:split=[(0,1,3),(1,2,3)]
        for t in split:
            a,b=pts[list(t)],uv[list(t)]
            assert norm(np.cross(a[1]-a[0],a[2]-a[0]))>0.0000005,(self.name,p)
            self.faces.append((a,fit(a,b,kind),kind))
    def band(self,p,key,x0,y0,x1,y1):
        self.add(p,key,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    def join(self,a,b,keys,axis=0,skip=()):
        for i in range(len(a)):
            if i in skip:continue
            j=(i+1)%len(a)
            q=[a[i],a[j],b[j],b[i]]
            self.add(q[axis:]+q[:axis],keys[i%len(keys)] if type(keys)==list else keys)
    def finish(self):
        pts,ind,tri=[],{},[]
        for p,uv,k in self.faces:
            ids=[]
            for a in p:
                key=tuple(a.round(7))
                if key not in ind:ind[key]=len(pts);pts.append(a)
                ids.append(ind[key])
            tri.append(ids)
        pts=np.array(pts)
        self.size=np.ptp(pts,axis=0)
        pts-=v(*(pts.min(0)+self.size*.5)[:2],pts[:,2].min())
        e=defaultdict(list)
        for i,t in enumerate(tri):
            for a,b in cyc(t):e[tuple(sorted((a,b)))].append((i,a<b))
        assert all(len(f)<3 for f in e.values()),[k for k,f in e.items() if len(f)>2]
        self.open=sum(len(f)==1 for f in e.values())
        assert not self.name.endswith('-far') or not self.open,(self.name,self.open)
        flips={};shells=[]
        for i in range(len(tri)):
            if i in flips:continue
            group=[i];flips[i]=False
            for j in group:
                for a,b in cyc(tri[j]):
                    for h,fw in e[tuple(sorted((a,b)))]:
                        if h==j:continue
                        flip=flips[j]^(fw==(a<b))
                        if h in flips:assert flips[h]==flip
                        else:flips[h]=flip;group.append(h)
            vol=0
            for j in group:
                a,b,c=pts[tri[j]]
                vol+=np.dot(a,np.cross(b,c))*(-1 if flips[j] else 1)
            # A folded single sheet has no inside. Orient the exposed side up.
            if (self.name=='sw-find-scrap' and i==0) or (self.name=='sw-find-paper' and i<18):
                vol=1.
            if vol<0:
                for j in group:flips[j]=not flips[j]
            shells.append(group)
        self.shells=len(shells)
        self.pts=pts
        self.tri=[];self.uv=[];sv=[]
        for j,(p,uv,kind) in enumerate(self.faces):
            a=tri[j]
            if flips[j]:a=a[::-1];uv=uv[::-1]
            self.tri.append(a);self.uv.append(uv)
            q=planar(pts[a])
            s=np.linalg.svd(np.linalg.solve(q[1:],uv[1:]-uv[0]),compute_uv=False)
            sv.append(s)
            if s[-1]<100 or s[0]>300 or s[0]/s[-1]>1.5:print('UV!',self.name,j,kind,s)
        self.sv=np.array(sv)
        self.uv=np.array(self.uv)
        print(self.name,len(tri),'tri',self.shells,'parts',self.size.round(4),self.open,'open')
        return self

def package(m,far):
    m.trans=lambda p:turn(p*v(1.04,1.035 if far else .927,1.09 if far else 1),radians(-4))
    if far:
        a=[v(x,y,.015 if i%2 else 0) for i,(x,y) in enumerate([(-.247,-.16),(.173,-.207),(.258,-.116),(.237,.17),(-.19,.196),(-.261,.11)])]
        b=[v(x,y,z) for x,y,z in [(-.195,-.19,.294),(.18,-.183,.312),(.256,-.108,.269),(.24,.123,.286),(.162,.204,.316),(-.183,.191,.322),(-.252,.116,.269),(-.255,-.099,.251)]]
        m.add(a,('purse',833,600,201))
        m.add(b,'tied',[(961+x*231,794-y*215) for x,y,z in b],[(0,1,4),(0,4,5),(1,2,3),(3,4,1),(0,5,6),(0,6,7)])
        for i,j,k,l in [(0,1,0,1),(1,2,1,2),(2,3,2,3),(3,4,4,5),(4,5,5,6),(5,0,6,7)]:
            p=[a[i],a[j],b[l],b[k]]
            m.add(p,'purse',[(835+u,648-h*295) for u,h in zip([-53,53,53,-53] if i%3==0 else [-36,36,36,-36],[t[2] for t in p])])
        m.add([a[3],b[3],b[4]],('weave',840,806,220))
        m.add([a[0],b[7],b[0]],('weave',789,814,216))
        return
    # Corners twist against the tension on the two continuous bindings.
    path=[(-.186,-.208),(-.038,-.19),(.014,-.193),(.178,-.21),
          (.26,-.14),(.245,-.02),(.244,.03),(.249,.148),
          (.176,.206),(.021,.197),(-.03,.196),(-.185,.211),
          (-.262,.142),(-.254,.028),(-.254,-.023),(-.257,-.137)]
    A=[]
    for i,(sx,sy,z) in enumerate([(.848,.835,.004),(1,1,.104),(.975,.973,.244),(.799,.787,.312)]):
        row=[]
        for j,(x,y) in enumerate(path):
            tied=j%4 in (1,2)
            d=[-.009,.006,.012,-.003,.008,.003,-.006,.005,-.009,.004,.004,.009,.002,-.003,.006,.001][j]
            h=z+(d if i>0 else max(0,d))
            if i==3:h+=(-.014 if tied else .009)-.038*x
            if i==2:h+=(-.009 if tied else .002)
            row.append(v(x*sx+.009*(i-2)+d*.45,y*sy+.003*(1-i),h))
        A.append(row)
    for i,(a,b) in enumerate(zip(A,A[1:])):
        for j in range(16):
            k=(j+1)%16
            q=[a[j],a[k],b[k],b[j]]
            if j%4==1:
                d=[0,24,58,82]
                m.band([a[j],b[j],b[k],a[k]],'cord',350+d[i],870,350+d[i+1],883)
            else:
                # Unfolded cloth runs under the cord from shoulder to foot.
                offset=[764,804,838,876][j%4]
                w=[38,0,38,21][j%4]
                if j%4==0:offset=769
                y=[649,620,588,565]
                m.band(q,'purse',offset,y[i],offset+w,y[i+1])
    a=A[3]
    C=[v(-.034,-.024,.32),v(.014,-.019,.32),v(.017,.03,.323),v(-.032,.028,.321)]
    for i in range(4):
        j=i*4;k=(i+1)%4
        q=[a[j+1],C[i],C[k],a[j+2]]
        m.band(q,'cord',435,869,435+norm(q[1]-q[0])*284,885)
        q=[C[i],a[j+1],a[j],a[j-1],a[j-2]]
        m.add(q,'weave',[(830,750),(829,780),(795,784),(780,777),(780,750)])

    # Compressed wrapping knot, lobes tapered at the shoulders.
    a=C
    b=[v(-.017+x*.054,.004+y*.049,.346+x*.008) for x,y in circum(4,-1.5)]
    m.join(a,b,['rope','line','rope','line'],1)
    c=[v(-.015+x*.035,.004+y*.034,.36+x*.006) for x,y in circum(4,-1.5)]
    m.join(b,c,['line','rope','line','rope'])
    m.add(c,'rope')
    # Paper check hanging on a short red lashing, tipped and dog-eared.
    tag=[(-.072,.06),(-.089,.032),(-.088,-.046),(.061,-.057),(.091,-.037),(.088,.053),(-.019,.061)]
    def tt(x,y):
        return v(.051+.956*x+.28*y,-.245+.27*y-.07*x,.186-.28*x+.925*y)
    m.add([tt(x,y) for x,y in tag],'letter',[(936+280*x,535-280*y) for x,y in tag])
    p=[v(-.012,-.031,.35),v(.014,-.157,.316),v(.012,-.232,.279),tt(-.047,.041)+v(0,-.012,.002)]
    l=[a-v(.016,0,0) for a in p];r=[a+v(.016,0,0) for a in p]
    for j in range(3):m.band([l[j],l[j+1],r[j+1],r[j]],'red',556+j*37,839,556+j*37+norm(p[j]-p[j+1])*270,848)

def sword(m,far):
    # Local x down the blade, y to the cutting edges, z through the ridge.
    a=radians(42)
    m.trans=lambda p:turn(v(p[0],cos(a)*p[1]-sin(a)*p[2],.16-.13*(p[0]+.294)/.869+sin(a)*p[1]+cos(a)*p[2]),0)
    tip=v(.575,0,0)
    def diam(x,r,h,s=0):
        return [v(x+s*y,y*r,z*h) for y,z in [(0,-1),(1,0),(0,1),(-1,0)]]
    def rect(x,r,h):
        return [v(x,y*r,z*h) for y,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    if far:
        def tr(x,r,t):return [v(x,-r,-t),v(x,r,-t),v(x,0,t)]
        h=tr(-.574,.043,.034);g=tr(-.334,.036,.034)
        b=tr(-.255,.056,.031)
        m.add(h,'pitch')
        m.join(h,g,['rope','line','rope'],1)
        m.add([g[0],g[1],b[1],b[0]],'tin')
        for k in (0,1):
            t=v(-.296,(-1 if k==0 else 1)*.232,0)
            for i,(aa,bb) in enumerate(cyc([g[k],b[k],b[2],g[2]])):
                m.add([aa,t,bb],['worn','blue','light','pitch'][i])
        e=[v(.431,-.045,-.019),v(.431,.045,-.019)]
        m.add([b[0],e[0],e[1],b[1]],('iron',461,780,147))
        m.add([e[0],tip,e[1]],'tin')
        for i in range(2):
            q=[b[i],e[i],tip,b[2]]
            if i==0:
                m.add(q,'steel',[(123,203),(227,203),(249,209),(123,214)],split=[(0,1,3),(3,1,2)])
            else:
                m.add(q,'iron',[(410,773),(495,773),(513,779),(410,785)],split=[(0,1,3),(3,1,2)])
        return
    # Socket, tang, guard and blade share the same edge loops.
    F=rect(-.267,.067,.042);G=rect(-.321,.067,.042)
    B=diam(-.267,.053,.029);H=rect(-.321,.027,.026)
    for outer,inner in [(F,B),(G,H)]:
        m.join(outer,inner,['pitch','base','tin','blue'])
    m.join(F,G,['pitch','lip','worn','blue'],skip=(1,3))
    for i,d in [(1,1),(3,-1)]:
        j=(i+1)%4
        R=[F[i],F[j],G[j],G[i]]
        S=[v(-.294+(x+.294)*.70,.18*d,z*.51) for x,y,z in R]
        T=[v(-.294+(x+.294)*1.06,.200*d,z*.69) for x,y,z in R]
        m.join(R,S,['blue','worn' if d==1 else 'pitch','tin','light' if d==-1 else 'pitch'],1)
        m.join(S,T,['steel','tin','base','lip'])
        m.add(T,'light')
    # Buffed cutting bevel, blued fuller, oblique linen bindings.
    L=diam(-.185,.059,.037,-.02)
    K=diam(-.118,.055,.031,.009)
    E=diam(.452,.041,.023)
    m.join(B,L,['silk','rag','silk','rag'],1)
    m.join(L,K,['rag','silk','rag','silk'],1)
    for i,(y0,y1,k,x,d) in enumerate([(213,203,'steel',122,101),(778,788,'iron',563,94),(203,213,'steel',122,101),(782,773,'iron',406,91)]):
        j=(i+1)%4
        # Sharpened edges use the long silver scale arm. The flats fit
        # between, and never over, the painted rivets of the iron strip.
        m.add([K[i],E[i],E[j],K[j]],k,[(x,y0),(x+d,y0),(x+d,y1*.8+y0*.2),(x,y1)])
        m.add([E[i],tip,E[j]],k,[(x+d,y0),(x+d+d*.21,(y1+y0)*.5),(x+d,y1*.8+y0*.2)])
    h=rect(-.506,.022,.022)
    for i in range(4):
        j=(i+1)%4
        m.band([H[i],h[i],h[j],H[j]],'cord',378,869,431,883)
    P=rect(-.536,.043,.039);Q=rect(-.57,.029,.025)
    m.join(h,P,['blue','steel','lip','pitch'])
    m.join(P,Q,['worn','pitch','tin','blue'])
    m.add(Q,('iron',543,785,298))
    m.trans=lambda p:p
    # A slate chip supporting the very end.
    rock=[(.459,-.066),(.589,-.034),(.588,.066),(.453,.047)]
    a=[v(x,y,0) for x,y in rock]
    b=[v(.539+(x-.53)*.82,.003+y*.75,h) for (x,y),h in zip(rock,[.006,.026,.039,.021])]
    m.join(a,b,[('granite',432,269,236),('granite',350,255,267),'rock','rock','stone'])
    m.add(b,'granite',[(407+242*(x-.51),245-242*y) for x,y,z in b])

def lid(m,far):
    a=radians(55)
    c,s=cos(a),sin(a)
    def lean(p):
        x,y,h=p
        return v(x,c*h+s*y,s*h-c*(y-.035))
    m.trans=lean
    if far:
        def side(x):
            return [v(x,y,z) for y,z in [(-.043,0),(-.036,.16),(-.036,.64),(-.043,.8),(.035,.8),(.035,0)]]
        l=side(-.4);r=side(.4)
        for i,k in enumerate(['iron','panel','iron','blue','panel','pitch']):
            j=(i+1)%6
            p=[l[i],r[i],r[j],l[j]]
            if k=='panel':m.add(p,k,[(768+180*z,68+154*x) for x,y,z in p])
            elif k=='iron':m.band(p,k,345,807,580,761)
            else:m.add(p,k)
        for p in [l,r]:m.add(p,'ash',split=[(0,1,5),(1,2,5),(2,4,5),(2,3,4)])
        m.trans=lambda p:p
        a=[v(.08,.56,0),v(.36,.545,0),v(.29,.21,0)]
        t=lean(v(.25,.035,.47))
        m.add(a,'rough')
        for i,(l,r) in enumerate(cyc(a)):m.add([l,t,r],['wood','rough','end'][i])
        return
    # A single rebated panel. The board seams are in the paint.
    def profile(x,side):
        return [v(x+dx*side,y,h) for dx,y,h in
        [(-.027,-.021,0),(0,-.046,.026),(0,-.044,.165),(-.01,-.031,.181),
         (-.01,-.031,.619),(0,-.044,.635),(0,-.044,.774),(-.026,-.02,.80),
         (-.026,.035,.796),(0,.038,.771),(0,.038,.632),(-.01,.03,.616),
         (-.01,.03,.183),(0,.038,.167),(0,.038,.028),(-.027,.035,0)]]
    L=profile(-.404,-1);R=profile(.404,1)
    for i in range(16):
        j=(i+1)%16
        p=[L[i],R[i],R[j],L[j]]
        if i in (3,11):
            m.add(p,'panel',[(782+166*z,(68 if i==3 else 195)+160*x) for x,y,z in p])
        elif i in (1,5,9,13):
            m.band(p,'iron',346,806 if i<8 else 765,582,765 if i<8 else 806)
        else:
            if i in (2,6,8,12):
                m.band(p,'iron',346,761,582,754)
            elif i==7:m.band(p,'iron',348,754,580,767)
            else:m.band(p,'iron',346,806,582,813)
    for p in (L,R):
        for j in range(7):
            m.add([p[j],p[j+1],p[14-j],p[15-j]],['pitch','tin','blue','rough','pitch','blue','tin'][j])
    # Four-sided broken support with a forked crown.
    m.trans=lambda p:p
    B=[v(x,y,0) for x,y in [(.107,.269),(.32,.282),(.339,.552),(.127,.562)]]
    T=[v(x,y,z) for x,y,z in [(.134,.265,.346),(.323,.26,.339),(.311,.493,.272),(.137,.424,.31)]]
    f=v(.218,.34,.242);g=v(.245,.51,.174)
    for i in [1,3]:
        j=(i+1)%4
        m.add([B[i],T[i],T[j],B[j]],('timber',194 if i==1 else 41,750,238,90))
    for i,h in [(0,f),(2,g)]:
        j=i+1
        m.add([B[i],T[i],h,T[j],B[j]],('timber',115 if i==0 else 246,757,282,90),split=[(0,1,2),(0,2,4),(2,3,4)])
    m.add([T[0],f,g,T[3]],'rough')
    m.add([f,T[1],T[2],g],'split')
    # The rope passes through the rear face beside the broken prop.
    m.trans=lean
    path=[(-.195,.03),(-.192,.137),(-.079,.175),(.051,.133),(.051,.03)]
    loops=[]
    for i,(x,y) in enumerate(path):
        dx,dy=np.subtract(path[min(i+1,4)],path[max(i-1,0)])
        t=unit(v(-dy,0 if i in (0,4) else dx,0))
        loops.append([v(x,y,.427)+t*u*.031+v(0,0,w*.034) for u,w in circum(3,.18)])
    for i,(a,b) in enumerate(zip(loops,loops[1:])):
        m.join(a,b,['rope','line','rope'],1)

def scrap(m,far):
    if far:
        # Envelope of the rag and the clustered metal, with one high tooth.
        a=[v(x,y,z) for x,y,z in [(-.285,-.212,.031),(.157,-.249,.013),(.3,-.128,.019),(.255,.222,.028),(-.161,.244,.017),(-.3,.144,.021)]]
        b=[v(x,y,z) for x,y,z in [(-.183,-.12,.032),(.143,-.14,.038),(.2,.085,.037),(-.102,.151,.04)]]
        t=v(-.052,.051,.174);u=v(.053,.077,.171)
        b[0][2]=.067;b[1][2]=.079;b[2][2]=.059;b[3][2]=.081
        m.add(a,'weave',[(829+x*204,810-y*217) for x,y,z in a])
        for i,j,k,l in [(0,1,0,1),(2,3,1,2),(3,4,2,3),(5,0,3,0)]:
            p=[a[i],a[j],b[l],b[k]]
            m.add(p,'weave',[(829+x*204,810-y*217) for x,y,z in p])
        m.add([a[1],a[2],b[1]],'silk')
        m.add([a[4],a[5],b[3]],'silk')
        m.add([b[0],b[1],u,t],'pitch')
        m.add([b[2],b[3],t,u],'tin')
        m.add([b[1],b[2],u],'blue')
        m.add([b[3],b[0],t],'worn')
        return
    # Wavy selvage and two long tears, flat through the load-bearing area.
    cloth=[(-.29,-.176,.037),(-.226,-.215,.018),(-.14,-.21,.01),(-.088,-.181,.012),
           (-.098,-.22,.016),(.034,-.248,.031),(.119,-.222,.012),(.243,-.24,.009),
           (.193,-.193,.005),(.292,-.164,.011),(.264,-.05,.028),(.279,.012,.016),
           (.228,.04,.014),(.302,.063,.007),(.275,.188,.03),(.221,.235,.04),
           (.095,.209,.022),(.025,.236,.036),(-.037,.186,.024),(-.098,.246,.015),
           (-.219,.21,.004),(-.283,.226,.002),(-.264,.105,.02),(-.308,.053,.011),(-.281,-.045,.026)]
    o=v(-.013,.005,0)
    ears={0:.036,2:.023,5:.036,7:.026,9:.018,11:.032,13:.02,15:.04,17:.031,19:.024,21:.029,23:.04}
    cloth=[(x,y,ears.get(i,0)) for i,(x,y,z) in enumerate(cloth)]
    def fold(x,y,z):
        m.add([x,y,z],'weave',[(828+201*a,811-232*b) for a,b,h in (x,y,z)])
    flat=[p for i,p in enumerate(cloth) if i not in ears]
    for i in ears:fold(cloth[i-1],cloth[i],cloth[i+1])
    for x,y in cyc(flat):fold(x,y,o)
    def ingot(x,y,rot,shape,h,light):
        def local(a,b,z):return turn(v(a,b,z),radians(rot))+v(x,y,0)
        A=[local(a,b,0) for a,b in shape]
        B=[local(a*.95+.004,b*.93,h-.018+.15*b) for a,b in shape]
        C=[local(a*.73-.003,b*.69,h+.105*a+.138*b) for a,b in shape]
        if h<=.052:
            m.join(A,C,['pitch','blue','tin','dark'])
            m.add(C,'light' if not light else 'worn')
            return
        m.join(A,B,['pitch','blue','dark','tin','pitch'])
        m.join(B,C,['lip','tin','light','base','worn'] if light else ['base','worn','lip','tin'])
        m.add(C,('iron',442 if light else 470,778,279))
    ingot(-.127,-.09,-17,[(-.079,-.026),(.031,-.044),(.08,-.013),(.062,.044),(-.058,.048)],.081,True)
    ingot(.133,-.071,22,[(-.065,-.051),(.045,-.035),(.069,.035),(-.056,.053)],.067,False)
    ingot(.158,.122,-32,[(-.055,-.035),(.011,-.044),(.05,0),(.045,.032),(-.032,.04)],.086,True)
    ingot(-.176,.085,16,[(-.051,-.045),(.047,-.032),(.06,.034),(-.056,.038)],.05,False)
    ingot(.009,-.139,5,[(-.033,-.027),(.039,-.021),(.022,.027),(-.04,.023)],.052,True)
    # A folded length of sheet lead. Both sheared ends are visible.
    path=[(-.08,0,-.065,.042),(.042,0,.017,.043),(.108,.126,.072,.115),(.028,.162,.015,.132)]
    loops=[]
    for i,(ya,za,yb,zb) in enumerate(path):
        loops.append([turn(v(x+.003*i,y,z),-.65)+v(-.023,.051,0) for x,y,z in [(-.047,ya,za),(.042,ya,za),(.038,yb,zb),(-.044,yb,zb)]])
    for i,(a,b) in enumerate(zip(loops,loops[1:])):
        m.join(a,b,['pitch','light','blue' if i==0 else 'dark','worn'],skip=[0] if i==0 else [])
    m.add(loops[0],'blue')
    m.add(loops[-1],'steel')

def paper(m,far):
    if far:
        a=[v(x,y,z) for x,y,z in [(-.262,-.125,.014),(.205,-.204,0),(.246,.207,.042),(-.211,.16,.015)]]
        b=[v(-.073,-.06,.053),v(.074,-.06,.061),v(.015,.083,.05)]
        t=v(-.023,.012,.226);u=v(.059,.022,.208)
        for p in [a,[a[0],a[1],b[1],b[0]],[a[1],a[2],b[2],b[1]],[a[2],a[3],b[2]],[a[3],a[0],b[0],b[2]]]:
            m.add(p,'letter',[(965+212*x,569-220*y) for x,y,z in p])
        m.add([b[0],b[1],u,t],'pitch')
        m.add([b[1],b[2],u],'blue')
        m.add([b[0],b[2],t],'tin')
        m.add([t,u,b[2]],'base')
        return
    # Developable pages. Only the outer corners lift away from the stack.
    for i,(x,y,a) in enumerate([(-.021,.008,-20),(.019,.017,18),(.007,-.027,3)]):
        outline=[(-.21,-.132),(-.132,-.149),(.148,-.149),(.207,-.128),(.208,.072),(.192,.15),(-.143,.149),(-.212,.122)]
        lifts=[[.004,0,0,.011,.002,.006,0,.004],[.007,0,0,.004,.001,.021,0,.008],[.049,0,0,.044,0,.047,0,.037]][i]
        q=[turn(v(u,w,.001+i*.014+h),radians(a))+v(x,y,0) for (u,w),h in zip(outline,lifts)]
        # Two outer fold lines, and uninterrupted paper across the middle.
        tex='slip' if i<2 else 'letter'
        coords=[(939.5+u*(128 if i==0 else -128),946-w*118) if i<2 else (965+u*258,571-w*246) for u,w in outline]
        m.add(q,tex,coords,
              split=[(7,0,1),(1,2,6),(1,6,7),(2,3,4),(2,4,6),(6,4,5)])
    # Hexagonal deadweight, hollow bail bent from a single bar.
    m.trans=lambda p:turn(p,.16)+v(.025,.01,.029)
    def ring(r,h):return [v(r*x,r*y,h) for x,y in circum(6)]
    a=ring(.058,0);b=ring(.055,.092);c=ring(.049,.114)
    m.join(a,b,['pitch','tin','dark','blue','pitch','blue'])
    m.join(b,c,['tin','base','lip','worn','light','blue'])
    m.add(c,'tin')
    loops=[]
    for j in range(5):
        t=pi*j/4
        loops.append([v(cos(t)*((.03 if j in (0,4) else .055)+.019*x),.021*y,.114+sin(t)*(.066+.022*x)) for x,y in circum(3)])
    for j,(a,b) in enumerate(zip(loops,loops[1:])):
        m.join(a,b,['worn','pitch','tin'],1)

def stud(m,far):
    if far:
        # Joined crown and stem, with an angular cut on the end of the beam.
        a=[v(-.215,-.091,0),v(.224,-.087,0),v(.192,.09,0),v(-.21,.091,0)]
        b=[v(-.223,-.078,.153),v(.193,-.081,.127),v(.144,.102,.136),v(-.186,.071,.162)]
        for pt in b:pt[2]=.143-.054*pt[0]-.01*pt[1]
        a=[a[0],a[1],v(-.112,.092,0)]
        m.add(a,'end')
        m.add([*a[:2],b[1],b[0]],('timber',123,772,260,90))
        m.add([a[1],a[2],b[2]],'wood')
        m.add([a[1],b[2],b[1]],'end')
        m.add([a[2],b[2],b[3]],'wood')
        m.add([a[2],a[0],b[0],b[3]],'split')
        # The upper beam face and the concealed socket meet at the shaft.
        m.add(b,('panel',874,151,212))
        lo=[v(-.038+.041*x,.044*y,.15) for x,y in circum(3)]
        hi=[v(.016+.045*x,.05*y,.331) for x,y in circum(3)]
        for pt in lo:pt[2]=.143-.054*pt[0]-.01*pt[1]+.0003
        m.add(lo,'dark')
        m.join(lo,hi,['pitch','base','tin'],1)
        edge=[v(.039+.128*x,.115*y,.404-.032*x) for x,y in circum(3)]
        m.join(hi,edge,['worn','blue','light'])
        m.add(edge,('iron',543,785,183))
        return
    # Tapered grain, with differently broken top and bottom fibres at both ends.
    section=[(-.074,0),(.072,0),(.095,.035),(.096,.125),(.064,.156),(-.068,.158),(-.102,.123),(-.097,.027)]
    X=[[-.18,-.223,-.216,-.189,-.21,-.178,-.209,-.17],[.207,.19,.215,.162,.204,.166,.223,.202]]
    L,R=[[v(xx[i],y*(1.0 if j==0 else .96),z*(1 if j==0 else .933)) for i,(y,z) in enumerate(section)] for j,xx in enumerate(X)]
    for i in [1,2,3,5,6,7]:
        j=(i+1)%8
        p=[L[i],R[i],R[j],L[j]]
        m.add(p,[None,'dark',('timber',238,751,280,90),'silver',None,'edge',('timber',123,772,291,90),'ash'][i])
    for i,row in enumerate([L,R]):
        t=v([-.19,.174][i],.001,.093)
        for j,(p,q) in enumerate(cyc(row)):
            m.add([p,q,t],['ash','split','end','rough','split','ash','wood','rough'][j])
    # Aperture in the wood follows the actual shaft profile.
    def nail(x,y,t):
        a=radians(15)
        return v(-.031+t*sin(a)+x*cos(a),y,.152+t*cos(a)-x*sin(a))
    loops=[]
    for i,(r,z) in enumerate([(.035,0),(.042,.156),(.06,.181),(.101,.2),(.099,.231),(.071,.268)]):
        row=[]
        for x,y in circum(8,.5):
            p=nail(r*x,r*y,z)
            if i==0:p[2]=.152-.027*p[0]-.015*p[1]
            row.append(p)
        loops.append(row)
    C=loops[0]
    for i,(q,r) in enumerate([(R[4],L[4]),(L[4],L[5]),(L[5],R[5]),(R[5],R[4])]):
        j=i*2
        p=[q,r,C[(j+2)%8],C[j+1],C[j]]
        m.add(p,'panel',[(896+257*x,19+201*y) for x,y,z in p],split=[(0,1,3),(1,2,3),(3,4,0)])
    for i,(a,b) in enumerate(zip(loops,loops[1:])):
        m.join(a,b,[
            ['worn','pitch','dark','blue','pitch','blue','tin','base'],
            ['blue','tin','base','blue','pitch','tin','worn','blue'],
            ['pitch','dark','pitch','blue'],
            ['light','lip','steel','lip','light','chalk','steel','lip'],
            ['tin','pitch','blue','worn','blue','tin','pitch','worn']
        ][i],int(i==0))
    t=nail(0,0,.287)
    for i,(p,q) in enumerate(cyc(loops[-1])):
        m.add([p,q,t],'iron',[(543+(x-.041)*249,785-y*249) for x,y,z in (p,q,t)])

families=[('',package,150,24),('-sword',sword,120,24),('-lid',lid,110,24),('-scrap',scrap,140,20),('-paper',paper,70,14),('-stud',stud,130,24)]
def build():
    out=[]
    for far in (False,True):
        for key,fun,nearcap,farcap in families:
            m=Model('sw-find'+key+('-far' if far else ''))
            m.cap=farcap if far else nearcap
            fun(m,far)
            m.finish()
            out.append(m)
    return out
if __name__=='__main__':build()
