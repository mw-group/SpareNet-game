"""Hand drawn lofts, cutouts and patch topology. Design coordinates are
millimetres right, forward and up. Only the final mesh goes into Blender."""
import numpy as np, math
from math import sin,cos,pi,sqrt,acos
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
V=[]; W=[]; F=[]; UV=[]; regions=[]; aux=[]
def point(p,w):
    V.append(np.array(p,float))
    W.append({k:t for k,t in w.items() if t>0})
    return len(V)-1
def face(tag,ids,uv,data=None):
    if data is None:data=[(0,0)]*len(ids)
    def add(*ks):
        F.append(tuple(ids[k] for k in ks)); UV.append([uv[k] for k in ks]); regions.append(tag);aux.append([data[k] for k in ks])
    if len(ids)==3:add(0,1,2)
    elif np.linalg.norm(V[ids[0]]-V[ids[2]])<np.linalg.norm(V[ids[1]]-V[ids[3]]):
        add(0,1,2);add(2,3,0)
    else:add(0,1,3);add(1,2,3)
def mix(a,b,t):return a*(1-t)+b*t
def soften(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def vec(*x):return np.array(x,float)
def unit(v):return v/np.linalg.norm(v)
def armname(side):return 'oarR' if side>0 else 'oarL'
def connect(A,B,draw,skip=()):
    # Zipper unequal loops, keeping the meridians aligned.
    n=len(A);m=len(B)
    if n==1:
        for i in range(m):draw([A[0],B[i],B[(i+1)%m]],i/m,(i+1)/m)
        return
    if m==1:
        for i in range(n):draw([A[i],A[(i+1)%n],B[0]],i/n,(i+1)/n)
        return
    i=j=0
    while i<n or j<m:
        a=(i+1)/n;b=(j+1)/m
        ids=[A[i%n]];t=min(i/n,j/m);u=max(i/n,j/m)
        omit=i in skip
        if a<=b: i+=1;ids.append(A[i%n]);u=max(u,a)
        if b<=a: ids.append(B[(j+1)%m]);j+=1;u=max(u,b)
        ids.append(B[(j-(b<=a))%m])
        if not omit:draw(ids,t,u)
def disk(x,y):
    r=math.hypot(x,y)
    if r==0:return 0,0
    f=(r/max(abs(x),abs(y)))**.64
    return x*f,y*f

# Shell and head share the narrow loop 13. Outside shoulders support
# the sleeve openings. The high seam rolls in towards the centre line.
# depth, elevation, horizontal & vertical radius, rake, UV latitude, head weight
profile=[
(80,394,0,0,0,0,0),
(88,395,72,66,0,.255,0),
(107,395,123,110,0,.46,0),
(143,396,175,158,-1,.695,0),
(191,396,220,197,-3,.93,0),
(251,398,252,227,-4,1.164,0),
(321,399,271,244,-6,1.419,0),
(391,400,274,246,-8,1.68,0.019),
(445,401,265,241,-11,1.88,0.063),
(497,404,246,228,-17,2.09,0.121),
(538,411,222,207,-28,2.28,0.185),
(565,421,195,183,-39,2.44,0.231),
(576,431,174,161,-43,2.56,0.253),
(584,439,163,148,-43,2.66,0.272),
(608,444,172,155,-36,0,0.34),
(645,448,186,164,-9,0,0.458),
(696,452,181,159,0,0,0.647),
(742,456,158,139,0,0,0.865)]
rings=[];shelluv={};heduv={};shellvalues={}
for k,(d,z,rx,rz,tilt,lat,head_base) in enumerate(profile):
    ring=[]
    angles=[0,5.7,17,32,47,61,75,89,105,123,142,161,180]
    for j in range(13):
        angles[j]=mix(angles[j],j*15,soften((k-10)/5))
    if k in (15,16):angles[1:4]=[8,23,40]
    angles+= [-q for q in angles[11:0:-1]]
    if k==1:angles=angles[::2]
    if not k:angles=[0]
    for deg in angles:
        a=math.radians(deg);side=1 if a>=0 else -1
        X=rx*sin(a); D=d+tilt*cos(a);Z=z+rz*cos(a)
        if k<13:
            crease=soften((lat+.24)/.76)*soften((2.65-lat)/.53)*max(0,cos(a))**2
            dent=crease*(11 if deg==0 else (1.8 if abs(deg)<10 else 0))
            D+=cos(lat)*dent;Z-=sin(lat)*dent
            # fuller forewings above the belly
            X*=1+.025*max(0,cos(a))
            Z+=4*max(0,cos(a))*sin(lat)
        else:X*=1-.074*cos(a)
        # Support gradients around shoulder sockets and lower carapace.
        wing=.12*soften((Z-429)/144)*soften((abs(X)-12)/105)*soften((555-D)/165)
        sh=.24*soften((425-Z)/175)*soften((580-D)/150)
        if k>=13:wing=sh=0
        hd=head_base
        if k>=12:hd+=.136*soften((Z-514)/96)*soften((k-11)/4)*soften((17-k)/1.5)
        if k<13:hd*=.81+.19*soften((270-abs(X))/115)
        low=.58*math.exp(-((D-449)/150)**2-((Z-459)/139)**2)*soften((abs(X)-137)/110)
        wrist=.425*math.exp(-((D-449)/107)**2-((Z-459)/101)**2)*soften((abs(X)-128)/118)
        if k>=9:
            wrist*=.79
            low*=.89
        if k>=10:
            low*=soften((13-k)/3.5)
            wrist*=soften((13-k)/3.5)
        w={'head':hd, 'body':1-hd-wing-sh-low-wrist,'shell':sh,'low':low,armname(side):wrist,'wingR' if side>0 else 'wingL':wing}
        w=dict(sorted(w.items(),key=lambda x:-x[1])[:4])
        w={key:v/sum(w.values()) for key,v in w.items()}
        vi=point((X,D,Z),w);ring.append(vi)
        if k<=13:
            # Radial side charts with a gently squared perimeter
            t=acos(max(0,min(1,abs(sin(a))*sin(lat))))/(pi/2)
            l=-cos(lat);h=cos(a)*sin(lat)
            r=max(1e-8,math.hypot(l,h))
            u,v=disk(l/r*t,h/r*t)
            shelluv[vi]=(u,v);shellvalues[vi]=lat
        if k>=13:
            rad=[1,.91,.804,.69,.566][k-13]
            u,v=disk(sin(a)*rad,cos(a)*rad)
            heduv[vi]=(268+260*u,741+274*v)
    rings.append(ring)
def shell(ids,t,u):
    side=1 if sum(V[i][0] for i in ids)>0 else -1
    uv=[((256 if side==1 else 768)+248*shelluv[i][0],229+221*shelluv[i][1]) for i in ids]
    face('shell',ids,uv,[(shellvalues[i],0) for i in ids])
def head(ids,*args):
    face('head',ids,[heduv[i] for i in ids])
for k in range(17):
    skip=[5,6,17,18] if k in (7,8) else [1,22] if k==15 else []
    connect(rings[k],rings[k+1],shell if k<13 else head,skip)

# Model eyelid rims and corneal domes as concentric loops within the
# face itself. A recessed smiling mouth, cheek pads and a short muzzle.
def depth(x,h):
    return 636+179*sqrt(max(.12,1-(x/(188-.072*h))**2-((h+3)/168)**2))
def facevertex(x,h,relief=0):
    hd=.865+.135*soften((depth(x,h)-742)/33)
    vi=point((x,depth(x,h)+relief,456+h),{'head':hd,'body':1-hd})
    u,v=disk(.566*x/(158-.084*h),.566*h/139)
    heduv[vi]=(268+260*u,741+274*v)
    return vi
def patch(points,loops):
    tri=delaunay_2d_cdt([Vector((V[i][0],V[i][2])) for i in points],
        [(points.index(l[n-1]),points.index(v)) for l in loops for n,v in enumerate(l)],[],0,.0001)
    for f in tri[2]:
        ids=[points[tri[3][i][0]] for i in f]
        x,y,_=np.mean([V[i][[0,2,1]] for i in ids],axis=0)
        def isin(loop):
            inside=False
            for j,b in enumerate(loop):
                x1,_,y1=V[loop[j-1]];x2,_,y2=V[b]
                if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:inside=not inside
            return inside
        if not any(isin(l) for l in loops[1:]):head(ids)
loops=[rings[17]]
for side in (-1,1):
    prev=None
    for rad,rise in [(1.118,-2),(.94,3),(.672,16),(.365,23),(0,25)]:
        loop=[]
        n=14 if rad>.4 else 8 if rad else 1
        for j in range(n):
            a=2*pi*j/n
            x=side*(85+rad*(48*sin(a)-4*cos(a)))
            h=26+rad*55*cos(a)
            loop.append(facevertex(x,h,rise))
        if prev:connect(prev,loop,head)
        else:loops.append(loop)
        prev=loop
lip=[(0,-34),(24,-31),(47,-21),(46,-43),(37,-68),(22,-85),(0,-91)]
lip+= [(-x,h) for x,h in lip[-2:0:-1]]
outer=[facevertex(x,h,2 if h<-40 else 6) for x,h in lip]
inner=[facevertex(x*.76,(h+54)*.74-54,-6) for x,h in lip]
connect(outer,inner,head);connect(inner,[facevertex(0,-54,-11)],head)
loops.append(outer)
feature=[facevertex(0,h,rise) for h,rise in [(104,1),(63,1),(27,1),(-3,7),(-20,9),(-117,0)]]
for side in [-1,1]:
    feature.extend(facevertex(x*side,h,p) for x,h,p in [(47,92,3),(95,92,2),(22,7,3),(64,-45,3),(105,-46,5),(136,-25,3),(72,-83,2),(36,-107,0)])
patch([v for l in loops for v in l]+feature,loops)

def sleeve(A,B,phase,paint):
    def draw(ids,t,u):
        params=[]
        for i in ids:
            a=phase[i]
            if a==0 and t>.5:a=1
            params.append(a)
        paint(ids,params)
    connect(A,B,draw)
def feeler(side):
    def idx(k,i):return rings[k][side*i]
    prev=[idx(15,2),idx(16,2),idx(16,1),idx(15,1)]
    coords={i:0 for i in prev}
    angle={v:k/4 for k,v in enumerate(prev)}
    # x, forward, up, thickness, cross-section tangent angle
    shape=[(48,665,614,14,15),(51,669,635,10,9),(59,675,675,9,17),
           (75,684,713,9,27),(96,697,744,10,40),(120,710,765,12,60),
           (144,720,776,18,75),(169,726,777,26,96),(191,728,770,28,115),
           (209,729,758,24,129),(221,729,746,15,132),(226,729,740,0,132)]
    def paint(ids,ph):
        uv=[((542 if side>0 else 786)+230*coords[i],970+46*a) for i,a in zip(ids,ph)]
        face('feeler',ids,uv,[(coords[i],a) for i,a in zip(ids,ph)])
    for k,(x,d,z,r,ang) in enumerate(shape):
        loop=[];n=(10 if k>=7 else (8 if k>=5 else 6)) if r else 1
        for j in range(n):
            a=2*pi*j/n-pi/4;b=math.radians(ang)
            hd=.68+.32*soften((z-600)/157)
            vi=point((side*(x+r*cos(a)*cos(b)),d+r*sin(a),z-r*cos(a)*sin(b)),{'head':hd,'body':1-hd})
            loop.append(vi)
            coords[vi]=[.04,.105,.226,.35,.46,.55,.64,.73,.81,.89,.95,1][k]
            angle[vi]=j/n if n>1 else .5
        sleeve(prev,loop,angle,paint);prev=loop
    return coords
for side in (-1,1):
    ant=feeler(side)
    top=max(V[i][2] for i in ant)
    for i in ant:
        if V[i][2]>687:V[i][2]=687+(V[i][2]-687)*(805.6640625-687)/(top-687)
def scull(side):
    def idx(k,i):return rings[k][side*i]
    # Start over the top of the shoulder, proceed around the front.
    prev=[idx(k,i) for k,i in [(8,5),(9,5),(9,6),(9,7),(8,7),(7,7),(7,6),(7,5)]]
    phase={i:j/8 for j,i in enumerate(prev)}
    length={i:0 for i in prev}
    bone=armname(side)
    root=vec(300,460,460)
    e=unit(vec(1,-.0336,-.53333));up=unit(vec(.53333,0,1))
    fwd=np.cross(up,e)
    def paint(ids,ph):
        uv=[(543+473*length[i],(710 if side>0 else 841)+117*a) for i,a in zip(ids,ph)]
        face('arm',ids,uv,[(length[i],a) for i,a in zip(ids,ph)])
    def tube(x,d,z,r,ry,tilt,n,t,weight,knuckle=0):
        nonlocal prev
        loop=[]
        for j in range(n):
            a=2*pi*j/n
            b=math.radians(tilt)
            roll=knuckle*math.exp(-((a-1.18)/.98)**2)
            if .145<t<.35 and 0<j<6:
                # Broad knuckle lobes on the silhouette of the gripping hand
                roll+=[0,.056,.007,.06,.015,.04][j]*math.exp(-((t-.245)/.11)**2)
            q=r*cos(a)*(1+roll)
            x1=x+q*sin(b)+.0296*ry*sin(a)
            z1=z+q*cos(b)-.0158*ry*sin(a)
            low=(1-weight)*np.interp(t,[.05,.095,.211,.33],[.64,.8,1,1])
            vi=point((side*x1,d+ry*sin(a)*(1+.73*roll),z1),{'body':1-weight-low,bone:weight,'low':low})
            loop.append(vi);phase[vi]=j/n;length[vi]=t
        sleeve(prev,loop,phase,paint)
        prev=loop
    tube(262,446,458,47,46,6,10,.05,.34)
    tube(273,451,461,43,45,9,10,.095,.4)
    tube(285,457,463,49,51,13,12,.151,.485,.05)
    tube(300,460,464,55,56,17,12,.211,.58,.09)
    tube(315,460,456,53,56,23,12,.275,.7,.07)
    tube(328,459,446,43,48,28,12,.331,.84,.05)
    tube(339,459,440,29,30,28,10,.383,.97)
    for t,r,l in [(55,22,.407),(91,22,.489),(512,19,.825),(638,22,.944),(686,22,1)]:
        tube(*(root+e*t),r,r,28.07,8,l,1)
    # Blade. A gently cupped pair of surfaces joined along a rolled leaf margin.
    data={i:(0,math.sin(phase[i]*2*pi)) for i in prev}
    def blade(ids,t,u):
        top=(t+u)/2<.25 or (t+u)/2>.75
        uv=[((543 if side>0 else 788)+228*data[i][0],(520 if top else 639)+54*data[i][1]) for i in ids]
        face('upper' if top else 'under',ids,uv,[data[i] for i in ids])
    for t,width,thick,bend in [(712,36,20,1),(758,74,18,2),(826,106,16,4),(898,120,16,6),(966,114,15,8),(1032,89,14,9),(1088,57,13,9),(1128,28,12,9),(1140,15,12,7),(1150,0,0,6)]:
        loop=[]
        n=8 if width else 1
        for j in range(n):
            a=2*pi*j/n;v=sin(a) if width else 0
            p=root+e*t+fwd*(v*width+max(0,t-1010)*.13)+up*(bend+thick*cos(a)*(width>0)+9*v*v*min(1,width/60))
            p[0]*=side
            vi=point(p,{bone:1});loop.append(vi)
            data[vi]=((t-686)/464,v*min(1,width/42))
        connect(prev,loop,blade)
        prev=loop
    # Match the waterline of the supplied paddles down to the millimetre.
    delta=-73.2421875-min(V[i][2] for i in data)
    dx=(1313.4765625 if side==1 else 1317.3828125)-max(abs(V[i][0]) for i in data)
    for i,(t,_) in data.items():
        V[i][2]+=delta*soften(t/.87)
        V[i][0]+=side*dx*soften(t/.87)
for s in [-1,1]:scull(s)
print('surface',len(V),'verts',len(F),'triangles')
