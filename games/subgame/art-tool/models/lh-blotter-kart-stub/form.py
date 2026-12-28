"""Authored control loops in metres. Charts use pixels, bottom to top."""
import numpy as np
from math import sin,cos,pi,sqrt,atan2
A=np.array
verts=[];faces=[];uv=[];parts=[];weights=[]
def point(p,w=None):
    verts.append(A(p,dtype=float))
    weights.append(w if w else {0:1})
    return len(verts)-1
def poly(ids,co,name):
    faces.append(tuple(ids));uv.append(A(co,float));parts.append(name)
def quad(ids,co,name):
    # split on short diagonal
    if np.linalg.norm(verts[ids[0]]-verts[ids[2]])>np.linalg.norm(verts[ids[1]]-verts[ids[3]]):
        ids=ids[1:]+ids[:1];co=co[1:]+co[:1]
    for i in (1,2):poly([ids[0],ids[i],ids[i+1]],[co[0],co[i],co[i+1]],name)
def connect(r1,r2,x,y1,y2,name,skip=()):
    for i in range(len(r1)):
        if i in skip:continue
        k=(i+1)%len(r1)
        quad([r1[i],r1[k],r2[k],r2[i]],[(x[i],y1),(x[i+1],y1),(x[i+1],y2),(x[i],y2)],name)
def fan(r,p,xy,cen,name,w=None):
    m=point(p,w)
    for i in range(len(r)):poly([r[i-1],r[i],m],[xy[i-1],xy[i],cen],name)
def end(r,p,x,y,y1,name,w=None):
    m=point(p,w)
    for i in range(len(r)):poly([r[i],r[(i+1)%len(r)],m],[(x[i],y),(x[i+1],y),((x[i]+x[i+1])/2,y1)],name)
def joinpatch(r,a,b):
    return [r[b+j][(a+i)%len(r[0])] for i,j in [(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]]
def unit(q):return q/np.linalg.norm(q)
def label(n):
    print(n,len(verts),len(faces))
# Pencil. The two flattened front facets carry the expression.
xy=A([(0,-250),(96,-240),(171,-209),(201,-188),(220,-151),(225,-106),(226,-50),(225,6),(225,100),(219,144),(185,177),(101,220),(0,248)])*.001
xx=np.r_[xy,xy[-2:0:-1]*[-1,1]]
# chart break on left flank behind shoulder
split=16
du=A([0,55,103,126,148,168,190,212,250,271,294,332,375])
dist=np.r_[du,750-du[-2::-1]]
us=(np.roll(dist[:-1],-split)-dist[split])%750
us=np.r_[us,750]*(700/750)+6
bar=[]
# z, radius, head influence, atlas V
profiles=[(.508,.93,0,7),(.541,1.02,0,13),(.567,1.04,0,22),(.661,1.04,0,61),(.676,1.015,0,68),(.686,.985,0,73),(.838,1,.0,132),(.900,1,.04,161),(.962,1,.29,193),(1.025,1,.68,231),(1.095,1,.955,273),(1.225,1,1,351),(1.24,.987,1,359),(1.563,.404,1,454),(1.58,.376,1,459),(1.779,.077,1,486)]
for j,(z,r,h,v) in enumerate(profiles):
    ring=[]
    for i,(x,y) in enumerate(xx):
        if j==15 and (i-split)%3: ring.append(None);continue
        if j==7 and i in [6,18]:
            ring.append(None);continue
        # taper the wood towards a circular graphite point
        f=[.0,.0,.0,.0,.0,.0,.0,.0,.0,.0,.0,.0,.08,.7,.88,1][j]
        pt=A([x,y])*r*(1+f*(.255/np.hypot(x,y)-1))
        wz=0
        if j==0:
            # The ferrule just touches the seat under the centre of the pencil.
            wz=.005*(abs(x)/.225)**2
        if j in (11,12):
            wz=.009*cos(6*atan2(x,-y))+.004*sin(11*atan2(x,-y))
        if j in (6,8) and i in (5,7,17,19):
            pt[1]=-.05+(y+.05)*.81;wz=.012*(7-j)
        w={1:1-h,2:h}
        if j<4:
            anchor=[.994,.845,.685,.1][j]
            w={0:anchor,1:1-anchor}
        if j in (6,7,8) and (5<=i<=7 or 17<=i<=19):
            w={1:(1-h)*.935,2:h*.935,4 if i<12 else 3:.065}
        ring.append(point((pt[0],pt[1]+.25,z+wz),w))
    bar.append(ring)
    shift=lambda q:q[split:]+q[:split]
    if j==15:
        # Eight segments are enough at the rounded graphite tip.
        prev=shift(bar[-2]); tip=shift(ring)[::3]
        for k in range(8):
            i=k*3
            a,b=tip[k],tip[(k+1)%8]
            r=[prev[(i+t)%24] for t in range(4)]
            for f in [(0,1,4),(1,2,4),(2,5,4),(2,3,5)]:
                pos=r+[a,b]
                chart=[(u,459) for u in us[i:i+4]]+[(us[i],486),(us[i+3],486)]
                poly([pos[t] for t in f],[chart[t] for t in f],'pencil')
    elif j:
        connect(shift(bar[-2]),shift(ring),us,profiles[j-1][-1],v,'pencil',[(i-split)%24 for i in [5,6,17,18]] if j in (7,8) else [])
# continuous UV fan to a point
end(tip,(0,.25,1.7998046875),us[::3],486,491,'pencil',{2:1})
fan(bar[0],(0,.25,.4951),xy=xx*153+[964,961],cen=(964,961),name='pencil',w={0:1})
label('barrel')
for side in [1,-1]:
    R=A([side,1,1])
    arm=4 if side==1 else 3
    w={arm:1}
    def handshape(q):
        diff=(q-grip)*.91
        p=grip+diff
        N=unit(A([0,.82,.57]))
        h=p-[0,-.2,.8215]
        n=h@N
        p+=N*max(0,.028-n)*.84
        d=.266+.52*p[1]-p[0]-.005*np.exp(-((p[1]+.19)/.024)**2-((p[2]-.845)/.013)**2)
        if d>-.015:p[0]+=(d+sqrt(d*d+.00028))*.49
        return R*p
    def handpt(q):return point(handshape(q),w)
    # clenched, three rolled fingers, opening at cuff, thumb comes out of palm
    grip=A([.212,-.166,.867])
    U=unit(A([.595,.8,-.08]))
    T=unit(A([-.36,-.57,.77]))
    V=unit(np.cross(T,U));T=np.cross(U,V)
    angle=.62
    V,T=V*cos(angle)+T*sin(angle),-V*sin(angle)+T*cos(angle)
    gr=[]
    gx=641+(side<0)*194
    gu=np.linspace(gx,gx+181,13)
    gv=[659,669,682,696,709,722,737,751,764]
    for j,(t,rad) in enumerate([(-.079,.037),(-.068,.057),(-.052,.067),(-.029,.07),(-.003,.076),(.024,.074),(.047,.071),(.065,.06),(.077,.04)]):
        sec=[]
        for i in range(12):
            if (i,j) in [(0,4),(4,6)]:sec.append(None);continue
            a=i*pi/6
            # finger clefts across the front and knuckles
            r=rad+(.005 if j in [2,4,6] else -.005 if j in [3,5] else 0)*max(0,-sin(a)+.32)
            u=r*cos(a);v=r*sin(a)
            if i in [11,0,1] and j in [3,4,5]:
                u=.063 if i==0 else .051;v=.049*sin(a)*1.66
            sec.append(handpt(grip+U*u+V*v+T*(t+.007*cos(a))))
        if j==0:
            verts[sec[6]]+=A([-.001,0,.001])*R
            verts[sec[7]]+=A([.001,0,-.0006])*R
        gr.append(sec)
        if j:
            connect(gr[-2],sec,gu,gv[j-1],gv[j],'glove', [11,0] if j in (4,5) else [3,4] if j in (6,7) else [])
    end(gr[0],handshape(grip-.086*T),gu,gv[0],650,'glove',w)
    end(gr[-1],handshape(grip+.085*T),gu,gv[-1],774,'glove',w)
    # thumb tapers and hooks round the inside of the wheel
    r=joinpatch(gr,4,6)
    tx=640+(side<0)*133
    tu=np.linspace(tx,tx+121,9);tv=915
    for j,(x,y,z,rad,k) in enumerate([(.173,-.196,.944,.028,.38),(.149,-.222,.949,.029,.75),(.121,-.236,.943,.022,.92)]):
        loc=A([x,y,z])
        sec=[]
        d1=unit(A([.04+.56*k,-.95+.18*k,-.48+.39*k]))
        d2=unit(A([.61-.86*k,-.14-.09*k,.7+.29*k]))
        for i in range(8):
            a=(i-3)*pi/4
            q=loc+rad*(cos(a)*d1+sin(a)*d2)
            sec.append(point(R*q,w))
        connect(r,sec,tu,tv,tv+26,'thumb')
        r=sec;tv+=26
    end(r,A([.105,-.24,.934])*R,tu,tv,tv+13,'thumb',w)
    # shoulder has a continuous eight-sided opening
    r=joinpatch(bar,6 if side>0 else 18,7)
    if side<0:r=[r[i] for i in [2,1,0,7,6,5,4,3]]
    au=np.linspace(641+(side<0)*194,822+(side<0)*194,9)
    av=787
    # x,y,z, radius, arm weight, chart
    path=A([(.226,.2,.9,.052,.13,0),(.258,.20,.900,.042,.25,9),(.292,.193,.896,.041,.53,18),(.325,.151,.864,.04,.875,35),(.345,.091,.825,.042,1,47),(.352,.041,.808,.043,1,57),(.342,.004,.823,.044,1,70),(.322,-.027,.842,.044,1,81),(.305,-.082,.824,.047,1,88),(.279,-.088,.875,.059,1,94),(.261,-.101,.886,.063,1,103),(.246,-.114,.891,.055,1,110)])
    for j,(x,y,z,rad,aw,dv) in enumerate(path[1:],1):
        tang=unit((path[j+1,:3] if j<len(path)-1 else grip)-path[j-1,:3])
        H=unit(np.cross([0,0,1],tang));B=np.cross(tang,H)
        angle=min(1,j/8)**2*.27
        sec=[]
        for i in range(8):
            a=(i-3)*pi/4+angle
            if j>=8:
                a=(i-3)*pi/4
                H=-V;B=T
                q=grip+U*[.144,.134,.115,.095][j-8]+rad*(cos(a)*H+sin(a)*B)
            else:q=[x,y,z]+rad*(cos(a)*H+sin(a)*B)
            sec.append(point(q*R,{arm:aw,1:1-aw}))
        connect(r,sec,au,av,787+dv,'arm')
        av=787+dv;r=sec
    q=joinpatch(gr,0,4)
    connect(r,[q[i] for i in [2,1,0,7,6,5,4,3]],au,av,903,'arm')
label('driver')
# The tub, chassis, rolled sills, sloping sharpener bed and seat are one loft.
# station y, overall width/2, crown Z, seat depression, UV
stations=[
(-.756,.393,.522,0,6),(-.748,.421,.541,0,13),(-.715,.445,.566,0,20),
(-.673,.455,.591,0,33),(-.373,.455,.754,0,139),(-.295,.448,.795,0,171),
(-.266,.445,.794,0,183),(-.225,.444,.771,.012,199),(-.16,.441,.687,.026,238),
(-.091,.438,.59,.036,277),(-.022,.437,.558,.045,301),(.088,.44,.558,.063,337),
(.329,.451,.568,.074,407),(.403,.456,.585,.066,432),(.446,.458,.63,.069,454),
(.502,.46,.76,.046,498),(.541,.46,.794,.017,518),(.598,.46,.808,0,540),(.66,.455,.8,0,565),
(.699,.444,.779,0,587),(.718,.422,.747,0,606),(.722,.394,.717,0,626)]
sections=[]
cv=[504,518,525,542,547,552,558,634,650,666,761,856,872,888,964,970,975,980,997,1004,1018]
for j,(y,w,z,d,u) in enumerate(stations):
    drop=min(.085,(z-.355)*.37)
    k=1 if j in [0,len(stations)-1] else .3 if j in [1,len(stations)-2] else 0
    # front crown follows blade, flare and lip through seating area
    half=[(0,.230+.022*k),(w-.066,.230+.022*k),(w-.035,.251+.015*k),(w-.031,.334),(w-.045,.35),(w-.013,.366),(w,.391),(w,z-drop-.004),(w-.017,z-.027),(w-.06,z-.005),(0,z-d)]
    if d>0:
        half[9]=(w-.093,z-d*.55)
        half[8]=(w-.034,z)
    sec=[]
    for i,(x,h) in enumerate(half+ [(-x,h) for x,h in half[-2:0:-1]]):
        yy=y
        if d and 9<=i<=11 and y>-.1:
            if y>=.403:
                yy,h={.403:(.475,.497),.446:(.529,.519),.502:(.55,.685),.541:(.565,.767)}[y]
            elif i!=10:h=z-d+.014
        sec.append(point((x,yy,h)))
    sections.append(sec)
    if j>0:
        connect(sections[-2],sec,cv,stations[j-1][-1],u,'kart',[9,10] if j in (6,7) else [])
# Planar end panels each have a separate chart for the lamp paint.
def cap(r,start,zlo,zhi,height):
    def xy(i):
        x,_,z=verts[i]
        return (868+320*x,start+(z-zlo)/(zhi-zlo)*height)
    # triangulate in strips, retaining slightly concave foot
    for a,b in [(1,2),(2,-2),(-2,-1)]:
        p=[r[0],r[a],r[b]]
        poly(p,[xy(i) for i in p],'kart')
    for i in range(2,9):
        p=[r[i],r[i+1],r[-i-1],r[-i]]
        quad(p,[xy(k) for k in p],'kart')
    p=[r[9],r[10],r[-9]]
    poly(p,[xy(i) for i in p],'kart')
cap_start=len(faces)
cap(sections[-1],6,.252,.717,147)
cap(sections[0],166,.252,.522,103)
cap_end=len(faces)
label('chassis')
# chrome bumper ends and fluting
for side in [-1,1]:
    ux=np.linspace(283+(side>0)*83,354+(side>0)*83,9)
    by=.798 if side<0 else .781
    r=None
    for x,rad,d in [(-.51,.034,725),(-.493,.058,736),(-.458,.068,751),(-.424,.062,764),(-.407,.056,774),(.407,.056,961),(.424,.062,971),(.458,.068,984),(.493,.058,999),(.51,.034,1010)]:
        sec=[]
        for i in range(8):
            a=(i-4)*pi/4
            sec.append(point((x,side*max((.757 if side<0 else .723)-max(abs(x)-.405,0)*.49,by+.015*cos(x*pi)+rad*cos(a)),.302+rad*sin(a))))
        if r:connect(r,sec,ux,bv,d,'bumper')
        else:end(sec,(-.51,side*(by+.015*cos(x*pi)),.302),ux,d,719,'bumper')
        r=sec;bv=d
    end(r,(.51,side*(by+.015*cos(x*pi)),.302),ux,bv,1017,'bumper')
label('bumper')
# wheel and stem
C=A([0,-.2,.8215]);T=unit(A([0,-.57,.82]));N=unit(A([0,.82,.57]));X=A([1,0,0])
rim=[];hub=[]
angles=[5,10,15]
for j in range(20):
    d=sin(pi*j/10)*X+cos(pi*j/10)*T
    sec=[point(C+d*(.149+.025*cos(i*pi/3))+N*(.025*sin(i*pi/3))) if not(j in angles and i==3) else None for i in range(6)]
    rim.append(sec)
for j in range(20):
    connect(rim[j],rim[(j+1)%20],np.linspace(450,491,7),719+298*j/20,719+298*(j+1)/20,'wheel',[2,3] if j in (4,5,9,10,14,15) else [])
for j,(t,rad) in enumerate([(-.068,.033),(-.022,.043),(0,.048),(.022,.043),(.034,.03)]):
    row=[]
    for i in range(12):
        off=rad*(sin(pi*i/6)*X+cos(pi*i/6)*T)
        if j==0:
            a=pi*i/6
            x=.033*sin(a)
            y=-.260-.0175*cos(a)
            z=np.interp(y,[-.295,-.266,-.225],[.795,.794,.759])
            row.append(point((x,y,z+.003)))
            continue
        else:u=t
        row.append(point(C+off+u*N) if not(j==2 and i in (3,6,9)) else None)
    hub.append(row)
    if j:connect(hub[-2],row,np.linspace(641,712,13),504+26*(j-1),504+26*j,'stem',[2,3,5,6,8,9] if j in (2,3) else [])
end(row,C+.035*N,np.linspace(641,712,13),608,635,'stem')
for j,ang in enumerate(angles):
    a=ang*pi/10
    D=X*sin(a)+T*cos(a);K=X*cos(a)-T*sin(a)
    r=joinpatch(hub,(j+1)*3,2)
    x=np.linspace(915+36*j,941+36*j,9)
    for i,(t,r1,r2) in enumerate([(.064,.02,.015),(.109,.017,.013)]):
        sec=[point(C+D*t+K*(r1*cos((k-3)*pi/4))+N*(r2*sin((k-3)*pi/4))) for k in range(8)]
        connect(r,sec,x,504+29*i,533+29*i,'stem');r=sec
    q=joinpatch(rim,3,ang)
    connect(r,[q[k] for k in [2,3,4,5,6,7,0,1]],x,562,591,'stem')
# Flow the rim of the column into the dash, including a fillet around the socket.
outer=[sections[j][i] for j,i in [(5,10),(5,9),(6,9),(7,9),(7,10),(7,11),(6,11),(5,11)]]
base=[]
for i in range(12):
    x=.058*sin(pi*i/6)
    y=-.260-.026*cos(pi*i/6)
    z=np.interp(y,[-.295,-.266,-.225],[.795,.794,.759])
    if i==0:
        base.append(sections[6][10])
        verts[base[-1]]=A([x,y,z])
    else:base.append(point((x,y,z)))
loop=[(0,0),(0,1),(1,1),(1,2),(2,2),(2,3),(2,4),(3,4),(3,5),(4,5)]
loop=loop+[(i+4,j+6) for i,j in loop]+[(8,12)]
def dash(k):
    x,y,z=verts[k]
    return (761-x*95/np.interp(y,[-.295,-.266,-.225],[.388,.385,.351]),np.interp(y,[-.295,-.266,-.225],[171,183,199]))
for (i,j),(q,t) in zip(loop,loop[1:]):
    if q!=i:p=[outer[i%8],outer[q%8],base[j%12]]
    else:p=[base[j%12],base[t%12],outer[i%8]]
    poly(p,[dash(k) for k in p],'kart')
for i in range(12):
    p=[base[i-1],base[i],hub[0][i],hub[0][i-1]]
    quad(p,[dash(k) for k in p],'kart')
label('wheel')
# A curled wood shaving, wider and wavier at the free end. Opposed faces have distinct UVs
shave=[(.295,.724,.655,.045),(.313,.76,.624,.051),(.342,.814,.604,.059),(.38,.865,.61,.068),(.409,.908,.634,.078),(.429,.937,.686,.087),(.425,.948,.74,.097),(.406,.94,.785,.107),(.365,.933,.823,.115),(.314,.922,.847,.125),(.262,.894,.853,.135),(.218,.856,.844,.139),(.19,.816,.815,.143)]
shave=A(shave)
r=None
for j,(*q,width) in enumerate(shave):
    t=j/(len(shave)-1)
    q[1]-=.045*t
    q[2]+=.012*t
    tang=unit(shave[min(len(shave)-1,j+1),:3]-shave[max(0,j-1),:3])
    # parallel transport
    if not j:H=unit(A([.84,0,-.54]))
    H=unit(H-tang*np.dot(H,tang)) if j else H
    B=np.cross(H,tang)
    def curl(k,i):
        a=k*pi/2
        pt=q+width*H*(k/2)+B*(.012*i+.002*sin(t*pi)*cos(a*2+t*pi)+.009*t*(k/2)**2)+t**4*tang*(.011*sin(k*2))
        if j==0:pt[1]=.723
        return point(pt)
    sec=[curl(k,1) for k in [-2,-1,0,1,2]]+[curl(2,-1),curl(0,-1),curl(-2,-1)]
    # segmented outer and inner curves
    vv=733+t*161
    if r:
        connect(r,sec,[505,512,528,545,561,569,595,621,628],vv-161/(len(shave)-1),vv,'curl')
    else:
        end(sec,(.295,.723,.655),[505,512,528,545,561,569,595,621,628],vv,723,'curl')
    r=sec
end(r,q,[505,512,528,545,561,569,595,621,628],vv,902,'curl')
# transpose UV charts that run horizontally
for i,m in enumerate(parts):
    if m in ('kart','bumper','wheel','curl'):
        if cap_start<=i<cap_end:continue
        uv[i]=uv[i][:,::-1]
label('shaving')
# Equalise tight spacing at the inside of the knuckle folds.
pairs={tuple(sorted((a,b))) for f,n in zip(faces,parts) if n=='glove' for a,b in zip(f,f[1:]+f[:1])}
for _ in range(5):
    for a,b in sorted(pairs):
        d=verts[b]-verts[a]
        m=np.linalg.norm(d)
        if m<.0085:
            q=(.0085-m)*.5*d/m
            verts[b]+=q
            verts[a]-=q
