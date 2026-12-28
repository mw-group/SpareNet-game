"""Low cage construction. Dimensions in millimetres in game coordinates.
Strip parameters run along the object, then round its cross-section.
Sockets replace spans of the parent skin. Only their boundary is kept.
"""
import numpy as np, math
from math import sin,cos,pi
from collections import defaultdict,Counter
T=2*pi
Y=np.array((0.,1.,0.))
X=np.array((1.,0.,0.))
Z=np.array((0.,0.,1.))
def unit(a):return a/np.linalg.norm(a)
def rnd(a):return tuple(np.round(a,5))
def curve(t,p=1):return math.copysign(abs(t)**p,t)
def hoop(d,r,h=0,n=16,axis='z',w=None,p=1,x=0,tweak=None,tilt=0,phase=0):
    a=[]
    for i in range(n):
        t=T*(i+phase)/n
        f=curve(sin(t),p);g=curve(-cos(t),p)
        v=[x+f*r,h+g*(r if w==None else w),d+g*tilt]
        if axis=='y': v=[v[0],v[2],v[1]]
        if tweak:v=tweak(i,t,*v)
        a.append(v)
    return np.array(a)
def around(center,d,r,n,up=Y):
    v=unit(np.array(d,dtype=float))
    if abs(up@v)>.98:up=Z
    right=unit(np.cross(up,v)); other=np.cross(v,right)
    return np.array([center+r*(sin(i*T/n)*right-cos(i*T/n)*other) for i in range(n)])
def roll(a,j):return np.roll(a,j,axis=0)
def align(prev,next):
    # match cyclic order and clocking across a socket
    return min((roll(r,i) for r in (next,next[::-1]) for i in range(len(next))),key=lambda b:np.sum((b-prev)**2))
def shell():
    global faces,light
    faces=[]
    light=0
def tri(a,b,c,uv,tex):
    if np.linalg.norm(np.cross(b-a,c-a))<1e-5:raise Exception(('degenerate',tex,a,b,c))
    faces.append(([rnd(x) for x in [a,b,c]],uv,tex,light))
def quad(a,b,c,d,uv,tex,force=False):
    if np.sum((a-c)**2)<np.sum((b-d)**2) or force:
        tri(a,b,c,uv[:3],tex);tri(c,d,a,[uv[2],uv[3],uv[0]],tex)
    else:
        tri(a,b,d,[uv[0],uv[1],uv[3]],tex);tri(b,c,d,uv[1:],tex)
def strip(rings,tex,u=None,mirror=True,holes=(),v=None):
    if u is None:u=np.linspace(0,1,len(rings))
    n=len(rings[0])
    def coords(i,j):
        f=j/n
        if v is not None:f=v[j] if not callable(v) else v(i,j)
        elif mirror:f=1-abs(2*f-1)
        return [u[i],f]
    discard=set()
    loops=[]
    for l,r,a,b in holes:
        discard.update((i,j%n) for i in range(l,r) for j in range(a,b))
        loops.append(np.array([rings[l][j%n] for j in range(a,b)]+[rings[i][b%n] for i in range(l,r)]+[rings[r][j%n] for j in range(b,a,-1)]+[rings[i][a%n] for i in range(r,l,-1)]))
    for i,(A,B) in enumerate(zip(rings,rings[1:])):
        assert len(A)==len(B)
        for j in range(n):
            k=(j+1)%n
            if (i,j) in discard:continue
            quad(A[j],A[k],B[k],B[j],[coords(i,j),coords(i,j+1),coords(i+1,j+1),coords(i+1,j)],tex)
    return loops
def cap(a,tex='dark',ctr=None,r=.49,offset=0,flip=False):
    if ctr is None:ctr=np.mean(a,axis=0)
    n=len(a)
    def uv(j):
        t=T*(j+offset)/n
        return [.5+(-1 if flip else 1)*r*sin(t),.5-r*cos(t)]
    for i in range(n):tri(a[i],a[(i+1)%n],ctr,[uv(i),uv(i+1),[.5,.5]],tex)
def band(a,b,tex='trim',auto=False):
    strip([a,align(a,b) if auto else b],tex)
def pipe(start,steps,end=None,tex='trim',n=None,up=Y,u=None,mirror=True):
    # path made with parallel transported sections
    if n==None:n=len(start)
    centers=[np.array(x[:3]) for x in steps]
    centers.insert(0,np.mean(start,0));centers.append(np.mean(end,0) if end is not None else 2*centers[-1]-centers[-2])
    rings=[]
    for i,(_,_,_,r) in enumerate(steps,1):
        d=unit(centers[i]-centers[i-1])+unit(centers[i+1]-centers[i])
        a=around(centers[i],d,r,n,up)
        up=unit(a[n//2]-centers[i])
        rings.append(a)
    strip([align(rings[0],start)]+rings+([align(rings[-1],end)] if end is not None else []),tex,u,mirror)
    if end is None:cap(rings[-1],tex)
    return rings
def check(name,verbose=True):
    E=defaultdict(list)
    for i,(v,uv,t,l) in enumerate(faces):
        for a,b in zip(v,v[1:]+v[:1]):E[tuple(sorted((a,b)))].append((i,a<b))
    adj=defaultdict(list);bad=[]
    for e,pairs in E.items():
        if len(pairs)!=2:bad.append(e);continue
        (a,i),(b,j)=pairs
        adj[a].append((b,i==j));adj[b].append((a,i==j))
    if bad:print('boundary!',len(bad),np.array(bad[:2]))
    reverse={};components=[]
    for idx in range(len(faces)):
        if idx in reverse:continue
        todo=[idx];reverse[idx]=False
        group=[]
        while todo:
            a=todo.pop();group.append(a)
            for b,inv in adj[a]:
                r=reverse[a]^inv
                if b not in reverse:reverse[b]=r;todo.append(b)
                elif reverse[b]!=r:raise Exception(('twist',name,faces[a][2],faces[b][2]))
        A=np.array([faces[i][0] for i in group])
        vol=(np.linalg.det(A)*[(-1 if reverse[i] else 1) for i in group]).sum()
        for i in group:
            if reverse[i]^(vol<0):faces[i][0].reverse();faces[i][1].reverse()
        components.append(len(group))
    verts=np.array([v for f in faces for v in f[0]])
    if verbose:print(name,len(faces),components,np.round(verts.min(0),2),np.round(verts.max(0),2),Counter(f[2] for f in faces))
    assert not bad
    return faces

def grip(socket,pistol=False):
    # flared palm swell and turned heel
    p=pistol
    def g(y,x,z,w,k=0):
        return hoop(y,x,z,12,'y',w,.78,tilt=k)
    if p:
        R=[g(*a) for a in [(-160,17,-42,33,4),(-155,23,-42,36,4),(-147,22,-41,36,4),(-141,20,-40,34,4),(-127,20,-39,33,3),(-104,21,-33,31,2),(-81,21,-23,29),(-59,19,-17,27),(-43,18,-15,25),(-29,19,-15,28),(-20,22,-15,31),(-13,21,-16,33)]]
    else:
        R=[g(*a) for a in [(-151,20,-34,40,5),(-145,27,-34,48,5),(-135,26,-34,46,5),(-129,24,-32,42,4),(-114,24,-29,38,3),(-98,24,-24,36),(-76,24,-14,35),(-59,23,-8,33),(-47,22,-7,33),(-35,24,-9,36),(-26,26,-10,39),(-19,27,-10,40)]]
    cap(R[0],'butt')
    socket=align(R[-1],socket)
    throat,=strip(R+[socket],'grip',[0,.036,.096,.14,.22,.36,.51,.64,.73,.805,.87,.927,1],holes=[(7,8,5,7)])
    return throat
def guard(back,front,catch,p=False,coach=False):
    if coach:
        pts=[(0,-53,-3,7),(0,-61,13,6),(0,-63,38,6),(0,-58,62,6),(0,-43,76,6),(0,-32,77,7)]
        trig=[(0,-36,36,6),(0,-45,35,6),(0,-51,42,5.6)]
    elif p:
        pts=[(0,-50,20,7),(0,-51,29,6),(0,-52,44,6),(0,-51,57,6),(0,-47,70,6),(0,-40,80,6),(0,-31,85,6),(0,-20,86,6),(0,-10,80,8)]
        trig=[(0,-10,49,7),(0,-17,45,6.5),(0,-25,45,5.7),(0,-31,50,5.7),(0,-34,57,5.5)]
    else:
        pts=[(0,-48,40,7),(0,-49,60,6),(0,-44,83,6),(0,-30,98,6),(0,-10,101,6),(0,5,96,7)]
        trig=[(0,-14,51,7),(0,-24,49,6),(0,-30,57,5.8)]
    pipe(back,pts,front,'guard',up=X)
    pipe(catch,[(x,y,z,max(6.1,r)) for x,y,z,r in trig],tex='iron',up=X)

def arc():
    global light
    shell()
    def B(z,r):return hoop(z,r,65,24)
    g=B(-85,45)
    light=1
    cap(g,'gauge',(0,65,-87),flip=True)
    light=0
    R=[g]+[B(*v) for v in [(-83,51),(-76,56),(-67,56),(-65,67),(-57,74),(-51,75),(-20,76),(0,77),(21,77),(31,76),(40,76),(56,75),(66,75),(74,70),(78,65)]]
    bottom,h1,h2,tr=strip(R,'body',[0,.034,.067,.109,.157,.205,.246,.414,.51,.62,.67,.72,.805,.873,.928,1], holes=[(6,10,-1,1),(7,9,9,11),(7,9,13,15),(11,12,-1,1)])
    back=grip(bottom)
    # turned faceplates and shared longitudinal stays
    inds=[3,8,15,20]
    plate=[R[-1],B(80,51),B(82,43),B(83,27),B(90,23)]
    far=[B(246,66),B(242,51),B(242,43),B(241,27),B(235,23)]
    holes=[(0,1,j,j+1) for j in inds]+[(2,3,11,13)]
    a=strip(plate,'plate',holes=holes+[(1,2,-1,1)])
    b=strip(far,'plate',holes=holes)
    guard(back,a[-1],tr)
    for q,r in zip(a,b):
        if len(q)>4:break
        x,y,z=np.mean(q,0)
        pipe(q,[(x,y,91,8),(x,y,99,7.3),(x,y,222,7.3),(x,y,231,8)],r,'rail',up=X)
    light=1
    strip([plate[-1],far[-1]],'core')
    light=0
    points=[]
    for j in range(1,36):
        f=j/36
        t=T*3*f
        points.append((35*sin(t),65+35*cos(t),92+140*f,6.1))
    pipe(a[-2],points,b[-1],"coil",up=Z)
    # hollow curved bell
    H=[far[0]]+[B(*v) for v in [(255,69),(267,58),(290,52),(311,51),(335,53),(358,60),(383,73),(402,90),(406,95),(416,96),(420,92),(415,82),(407,80),(402,78)]]
    b1,b2=strip(H,'bell',[0,.047,.121,.227,.314,.413,.508,.61,.694,.73,.774,.81,.86,.953,1],holes=[(2,4,8,10),(2,4,14,16)])
    light=1
    d=B(410,71)
    e=B(425,48)
    strip([H[-1],d,e],'lensrim',[0,.48,1])
    cap(e,'lens',(0,65,431))
    light=0
    for side,sock,conn in [(1,h1,b1),(-1,h2,b2)]:
        x=side*37
        def pod(y,r):return hoop(y,r,1,8,'y',x=x)
        P=[pod(*v) for v in [(146,25),(153,19),(161,19),(207,18),(211,21),(216,22),(223,17),(232,8),(238,6)]]
        strip([align(P[0],sock)]+P[:3],'foot',[0,.44,.78,1])
        light=1
        strip(P[2:4],'vial')
        light=0
        hole,=strip(P[3:],'cap',[0,.18,.4,.64,.86,1],holes=[(1,3,3,5)])
        cap(P[-1],'pin',(x,242,1))
        path=[(x,218,33,9),(x,220,45,7),(x,232,64,7),(x,241,86,7),(x,243,105,7),(x,239,127,7),(x,212,178,7),(x,193,218,7),(x,181,246,7),(x,167,266,7),(x,147,278,8),(x,135,282,12),(x,122,286,15)]
        pipe(hole,path,conn,'braid',up=X)
    return check('gun-arc')

def hammer(hole,x,y,z,sc=1):
    # curved thumb spur
    path=[(x,y+a*sc,z+b*sc,r*sc) for a,b,r in [(11,-3,12),(18,-6,10),(24,-13,8.5),(28,-22,10),(37,-30,10)]]
    pipe(hole,path,tex='hammer',up=X)
def sight(hole,top,z):
    global light
    bottom=np.mean(hole,axis=0)
    y=bottom[1]
    k=len(hole)
    f=hoop(y+5,7,z,k,'y',8)
    g=hoop(top-3,6,z,k,'y',7)
    strip([align(f,hole),f],'iron')
    light=1
    strip([f,g],'bead')
    cap(g,'bead',(0,top,z))
    light=0
def bore(ring,center,r,depth):
    x,y,z=center
    R=[hoop(z,r+3,y,len(ring),x=x),hoop(z-3,r,y,len(ring),x=x),hoop(z-depth,r,y,len(ring),x=x)]
    strip([align(R[0],ring)]+R,'bore',[0,.27,.46,1])
    cap(R[-1])
def pistol():
    shell()
    def s(z,x,b,t,p=.6,tilt=0):return hoop(z,x,(b+t)/2,16,w=(t-b)/2,p=p,tilt=tilt)
    R=[s(*a) for a in [(-56,13,6,55,.78,5),(-52,18,-3,65,.65,3),(-40,21,-6,76),(-19,21,-6,88),(-3,22,-4,95),(13,23,-1,98)]]
    cap(R[0],'butt')
    bottom,h=strip(R,'heel',[0,.126,.31,.592,.815,1],holes=[(1,5,-1,1),(1,3,7,9)])
    hammer(h,0,75,-40,.85)
    back=grip(bottom,True)
    def drum(z,r):
        A=hoop(z,r,59,16)
        for i,(x,y,d) in enumerate(A):
            j=min(i,16-i)
            if j<=1:A[i]=[j*(12 if 27<=z<=91 else 16)*np.sign(x),3*sin(pi*z/110)+j*3,z]
            if j==2:A[i]=[np.sign(x)*(15 if z<95 else 19),24,z]
            if j==7:A[i]=[np.sign(x)*13,99,z]
            if j==8:A[i]=[0,101,z]
        return A
    D=[R[-1]]+[drum(*a) for a in [(16,27),(21,34),(27,36),(37,34),(55,34),(66,34),(85,34),(96,36),(100,36),(106,33),(110,23)]]
    front,catch=strip(D,'drum',[0,.06,.105,.18,.255,.455,.55,.724,.838,.872,.927,1],holes=[(6,7,-1,1),(4,5,-1,1)])
    guard(back,front,catch,True)
    R=[D[-1],s(114,24,0,97),s(129,26,3,93),s(142,24,13,92,.74),s(148,23,23,90,.85)]
    strip(R,'bridge',[0,.12,.51,.84,1])
    def b(z,r,elev=0):
        A=hoop(z,r,62,16)
        for i,(x,y,d) in enumerate(A):
            j=min(i,16-i)
            if j==0:A[i,1]-=elev
            if j==1:A[i,1]-=.86*elev
            if j==8:A[i,1]+=8 if z<340 else 0
            if j==7 and z<340:A[i,0]*=.68
        return A
    barrel=[R[-1]]+[b(*v) for v in [(154,26,15),(168,26,14),(186,23,16),(254,22,17),(278,21,17),(306,21,19),(317,21,21),(323,21,15),(329,21,3),(339,21),(365,21),(372,23),(380,26),(399,28),(407,28),(412,25)]]
    hole,=strip(barrel,'long',[0,.032,.083,.15,.40,.495,.59,.63,.65,.68,.71,.81,.837,.87,.938,.975,1],holes=[(13,14,7,9)])
    sight(hole,112,390)
    bore(barrel[-1],(0,62,412),14,36)
    return check('gun-pistol')
def coach():
    shell()
    def st(z,x,b,t,p=.65,tilt=0):return hoop(z,x,(b+t)/2,20,w=(t-b)/2,p=p,tilt=tilt)
    R=[st(*a) for a in [(-305,22,-181,-68,.52,8.59),(-299,27,-188,-61,.58,9),(-284,27,-186,-57,.55,9),(-275,25,-180,-58,.60,8),(-233,26,-168,-41,.62,6),(-134,24,-109,3,.72),(-102,23,-83,4,.72),(-76,22,-55,22,.82),(-53,26,-36,53,.74),(-41,32,-30,69,.66)]]
    cap(R[0],'butt')
    strip(R,'stock',[0,.032,.083,.11,.255,.62,.74,.825,.934,1])
    def twin(z,r=32,b=None,w=0):
        a=np.array([[0,45],[16,42],[33,38],[52,44],[63,57],[66,70],[62,86],[51,98],[33,103],[16,98],[0,99]],float)
        a=(a-[33,70])*r/33+[33,70]
        a[0,0]=a[10,0]=0
        if b is not None:
            a[:4]=[[0,b],[w*.62,b+3],[w,b+14],[w+1,39]]
        return np.array([(x,y,z) for x,y in [*a,*[(-x,y) for x,y in a[-2:0:-1]]]])
    A=[R[-1],st(-25,38,-26,82),st(-4,44,-25,96),st(7,46,-27,98),st(23,47,-27,101),st(45,48,-25,101),st(65,49,-23,99),st(91,48,-19,98),st(123,45,-12,96),twin(148,33,-12,43)]
    h1,h2,back,catch,front=strip(A,'case',[0,.105,.216,.27,.345,.46,.55,.69,.84,1],holes=[(0,2,7,9),(0,2,11,13),(1,2,-1,1),(4,5,-1,1),(6,7,-1,1)])
    for k,h in [(1,h1),(-1,h2)]:hammer(h,31*k,85,-20,.89)
    guard(back,front,catch,coach=True)
    B=[A[-1]]+[twin(*v) for v in [(159,33,-13,43),(188,31,-12,42),(195,33,-15,45),(207,33,-15,45),(213,31,-7,40),(336,29,3,36),(421,29,5,36),(444,30,9,39),(450,33,12,42),(464,33,17,42),(471,29),(492,29),(621,30),(644,30),(665,31),(673,33),(680,33)]]
    hole,=strip(B,'twin',[0,.024,.074,.087,.11,.123,.342,.50,.541,.553,.579,.602,.64,.884,.93,.965,.98,1],holes=[(14,15,9,11)])
    sight(hole,115,655)
    A=B[-1]
    for j in [1,-1]:
        end=np.array([A[j*i] for i in range(11)]+[[0,70,680]])
        bore(end,(j*33,70,680),21,38)
    return check('gun-coach')

def lantern():
    global light
    shell()
    def L(y,r,k=0):
        return hoop(y,r,0,16,'y',tweak=lambda i,t,x,h,z:(x*(1+k*cos(t*8)),h,z*(1+k*cos(t*8))))
    F=[L(*a) for a in [(0,119),(12,136),(30,138),(60,129),(78,113),(90,91)]]
    cap(F[0],'pin')
    holes=[(3,4,j,j+1) for j in [2,5,10,13]]
    feet=strip(F,'base',[0,.16,.32,.64,.83,1],holes=holes)
    D=[L(*a) for a in [(310,87),(320,106),(331,126),(351,130),(363,113),(390,72,.16),(422,41),(435,34)]]
    top=strip(D,'dome',[0,.128,.26,.40,.49,.735,.923,1],holes=[(1,2,j,k) for a,b,j,k in holes]+[(6,7,3,5),(6,7,11,13)])
    cap(D[-1],'pin')
    for b,t in zip(feet,top):
        x,y,z=np.mean(b,axis=0)
        pipe(b,[(x,106,z,10),(x,293,z,10)],t,'rail')
    path=[]
    for i in range(1,10):
        a=-.66+i*(pi+1.32)/10
        path.append((54*cos(a),464+54*sin(a),0,12))
    pipe(top[-2],path,top[-1],tex='guard',up=Z)
    light=1
    strip([F[-1],L(182,96),D[0]],'globe',[0,.48,1],v=lambda i,j:1-abs((j+2)%8-4)/4)
    light=0
    return check('p-ammo-arc')
def box(p=False):
    shell()
    w,h,d,cells=(170,200,119,3) if p else (210,175,127.5,4)
    def ring(hei,k):
        a=w-k;b=d-k
        return np.array([(x,hei,z+(2.5 if not p else 0)) for x,z in [(-a+14,-b),(a-14,-b),(a,-b+14),(a,b-14),(a-14,b),(-a+14,b),(-a,b-14),(-a,-b+14)]],float)
    R=[ring(*a) for a in [(0 if p else 5,10),(11 if p else 16,0),(h-38,1),(h-30,0),(h-10,0),(h,8)]]
    # long front/back panels and corners
    for j in range(8):
        if p and j==0:skip=[2,3]
        else:skip=[]
        u=[0,.063,.81,.85,.947,1]
        name=('red' if p else 'green')+('label' if j==4 else 'side')
        for i,(a,b) in enumerate(zip(R,R[1:])):
            if i in skip:continue
            k=(j+1)%8
            l,r=(0,1) if j%2==0 else (.003,.032)
            quad(a[j],a[k],b[k],b[j],[[l,u[i]],[r,u[i]],[r,u[i+1]],[l,u[i+1]]],name)
    baseTex='redside' if p else 'greenside'
    for a,b in zip(R[0],roll(R[0],-1)):
        tri(a,b,np.mean(R[0],axis=0),[[.5+v[0]/(2*w),.5+v[2]/(2*d)] for v in (a,b)]+[[.5,.5]],baseTex)
    if p:
        # folded back lid, hinge is part of rear panel
        base=np.array([R[2][0],R[2][1],R[3][1],R[4][1],R[4][0],R[3][0]])
        def hinge(y,z,a,dy,dz):
            return np.array([(x,y+i*dy,z+i*dz) for x,i in [(-a,-1),(a,-1),(a,0),(a,1),(-a,1),(-a,0)]])
        L=[base,hinge(201,-133,161,4,9),hinge(252,-145,166,25,2),hinge(223,-160,168,4,-9),hinge(152,-199,169,4,-9),hinge(142,-202,162,3,-6)]
        strip(L,'lid',[0,.14,.35,.43,.94,1],v=[.01,.99,1,.99,.01,0,0.01])
        cap(L[-1],'redside',r=.061)
    # the top panel has a shared grid of boundaries between sockets
    dx=(w-19)*2/cells
    dz=d-20
    def point(i,j):
        return np.array([(i-cells)*dx/2,h,(j-2)*dz/2],float)
    outer=[(0,0),(cells*2,0),(cells*2,4),(0,4)]
    H=R[-1]
    for i,(x,z) in enumerate(outer):
        a,b=H[(2*i-1)%8],H[2*i]
        end=outer[(i+1)%4]
        m=max(abs(x-end[0]),abs(z-end[1]))
        # fan along outer edge, point corners trimmed just inside diagonal
        edge=[point(round(x+(end[0]-x)*j/m),round(z+(end[1]-z)*j/m)) for j in range(m+1)]
        uv=lambda v:[.5+v[0]/2/w,.5+v[2]/2/(d+5)]
        def rim(r,s,t):tri(r,s,t,list(map(uv,[r,s,t])),'felt')
        rim(a,b,edge[0])
        for j in range(m):
            rim(b if j<m//2 else H[2*i+1],edge[j],edge[j+1])
        rim(b,edge[m//2],H[2*i+1])
    for i in range(cells):
        for j in range(2):
            x,_,z=point(i*2+1,1+j*2)
            base=[point(i*2+1+a,j*2+1+b) for a,b in [(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1)]]
            dh=-(i*7+j*13)%15-14
            if i==1 and j==1:dh=0
            def shellring(y,r,t=1):return hoop(y+t*dh,r,z,8,'y',x=x)
            if p:
                S=[base,shellring(202,35,0),shellring(269,33),shellring(277,27),shellring(303,24)]
                strip(S,'round',[0,.085,.56,.625,.813],v=[.5,.75,1,.75,.5,.25,0,.25,.5])
                for k in range(8):
                    a,b=[.5,.75,1,.75,.5,.25,0,.25,.5][k:k+2]
                    tri(S[-1][k],S[-1][(k+1)%8],np.array([x,340+dh,z]),[[.813,a],[.813,b],[1,.5]],'round')
            else:
                S=[base,shellring(177,40,0),shellring(185,40,0),shellring(193,36,0),shellring(289,35),shellring(303,34),shellring(310,29),shellring(306,25)]
                strip(S,'shell',[0,.085,.15,.209,.845,.932,.976,1],v=[.5,.75,1,.75,.5,.25,0,.25,.5])
                cap(S[-1],'crimp')
    return check('p-ammo-pistol' if p else 'p-ammo-coach')
def models():return dict(zip(['gun-arc','gun-coach','gun-pistol','p-ammo-arc','p-ammo-coach','p-ammo-pistol'],[arc(),coach(),pistol(),lantern(),box(),box(True)]))
if __name__=='__main__':models()
