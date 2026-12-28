"""Parametric cage for Pim. Distances are metres. UV measurements in texels."""
from math import *
from collections import Counter
import numpy as np
V=[]; W=[]; F=[]; T=[]; A=[]
def vert(p,wt=0):
    V.append(np.asarray(p,dtype=float))
    W.append({wt:1.} if type(wt)==int else {i:v for i,v in wt.items() if v>0})
    return len(V)-1
def face(t,ids,uv,aux=None):
    T.append(t);F.append(list(ids))
    A.append(list(zip(uv,aux if aux is not None else [(0,0)]*len(ids))))
def polar(i,n):
    return sin(tau*i/n),-cos(tau*i/n)
def strip(t,a,b,ua,ub,va,vb,pa=0,pb=1,skip=(),start=0):
    # Unequal loops share a sparse transition band
    i=j=0;n=len(a);m=len(b)
    while i<n or j<m:
        h=(i+1)/n;k=(j+1)/m
        r=[(a[(i+start)%n],i/n,va,pa)]
        l=i
        if h<=k:
            i+=1;r.append((a[(i+start)%n],i/n,va,pa))
        if k<=h:
            r.append((b[(j+1+start)%m],(j+1)/m,vb,pb))
        r.append((b[(j+start)%m],j/m,vb,pb))
        if k<=h:j+=1
        if l not in skip:face(t,[x[0] for x in r],[(ua+f*(ub-ua),v) for _,f,v,p in r],[(f,p) for _,f,v,p in r])
def cap(t,a,cx,cy,s,phase=0):
    n=len(a)
    uv=[(cx+s*sin(tau*i/n+phase),cy-s*cos(tau*i/n+phase)) for i in range(n)]
    for i in range(1,n-1):
        ix=[0,i,i+1]
        face(t,[a[k] for k in ix],[uv[k] for k in ix])
def annulus(t,a,b,cx,cy,s,r):
    n=len(a);m=len(b)
    i=j=0
    while i<n or j<m:
        h=(i+1)/n;k=(j+1)/m
        x=[(a[i%n],s,i/n)]
        if h<=k:
            i+=1;x.append((a[i%n],s,i/n))
        if k<=h:x.append((b[(j+1)%m],r,(j+1)/m))
        x.append((b[j%m],r,j/m))
        if k<=h:j+=1
        face(t,[p[0] for p in x],[(cx+r*sin(f*tau),cy-r*cos(f*tau)) for _,r,f in x],[(f,r) for _,r,f in x])
def fingers(arm,side):
    # Fold the front of each glove around three separate knuckles, scalloped at the tips.
    for k in range(10,15):
        for i in [1,2]:
            a,b=arm[k][i:i+2]
            p=(V[a]+V[b])*.5
            p[0]+=side*[-.001,-.002,0,.006,.010][k-10]
            p[1]+=.005
            p[2]+=.003
            j=vert(p,4 if side==1 else 3)
            for f in range(len(F)):
                ids=F[f]
                if a in ids and b in ids:
                    ai=ids.index(a);bi=ids.index(b)
                    loc=bi if (ai+1)%len(ids)==bi else ai
                    ca,cb=np.array(A[f][ai]),np.array(A[f][bi])
                    ids.insert(loc,j);A[f].insert(loc,tuple((ca+cb)*.5))
def shoulder(s,R):
    # Loop leaves a two by two opening in the chest.
    q=4*s
    a=[R[k][(q+s*i)%16] for i,k in [(0,2),(1,2),(1,3),(1,4),(0,4),(-1,4),(-1,3),(-1,2)]]
    for i in a:W[i]={1:.81,4 if s>0 else 3:.19}
    X=625 if s==1 else 828
    arm=[a]
    # x, y, z, tangent, breadth, depth, bone fraction, uv
    rows=[
    (.237,.198,.890,-12,.06,.052,.62,16),
    (.284,.167,.884,-43,.047,.048,.94,32),
    (.326,.069,.855,-76,.043,.044,1,58),
    (.332,.011,.839,-100,.049,.05,1,73),
    (.310,-.046,.828,-128,.046,.043,1,88),
    (.247,-.113,.826,-138,.041,.042,1,110),
    (.237,-.122,.827,-141,.060,.062,1,116),
    (.225,-.132,.831,-146,.062,.059,1,125),
    (.215,-.137,.832,-148,.049,.051,1,130),
    (.187,-.163,.835,-151,.077,.078,1,140),
    (.152,-.184,.836,-158,.083,.082,1,151),(.151,-.185,.837,-160,.080,.08,1,161),
    (.124,-.192,.836,-163,.073,.074,1,170),
    (.105,-.194,.836,-166,.045,.053,1,181)]
    u=0
    for k,(x,y,z,phi,w,h,blend,v) in enumerate(rows,1):
        b=[]
        for i in range(8):
            dx,dz=polar(i,8)
            e=w*dx
            d=h*dz
            f=radians(phi)
            pt=[s*(x-e*sin(f)),y+e*cos(f),z+d]
            if k>=10:
                r,c1,c2,d1,d2=[(.209,-.006,.000,.064,.079),(.187,.011,.009,.066,.082),(.176,.051,.007,.033,.079),(.145,.055,.004,.022,.074),(.116,.047,.006,.019,.056)][k-10]
                t=c1+dx*d1
                g=c2+dz*d2
                pt=(s*(r+(dx*.009 if k==10 else 0)-g*g*1.65),-.2-.819*t-.574*g,.8215-.574*t+.819*g)
            b.append(vert(pt,{1:1-blend,4 if s==1 else 3:blend}))
        strip('arm',arm[-1],b,704,855,X+u,X+v,k-1,k,skip=[5,6] if k==11 else [])
        arm.append(b)
        u=v
    # Finger tips curl around the inside of the grip
    pole=vert((s*.104,-.231,.802),4 if s==1 else 3)
    for i in range(8):
        face('arm',[b[i],b[(i+1)%8],pole],[(704+151*i/8,X+181),(704+151*(i+1)/8,X+181),(704+151*(i+.5)/8,X+191)],[(i/8,14),((i+1)/8,14),((i+.5)/8,15)])
    fingers(arm,s)
    a=[arm[k][i] for k,i in [(10,5),(10,6),(10,7),(11,7),(11,6),(11,5)]]
    for k,(x,y,z,w,d) in enumerate([(.158,-.066,.011,.026,.042),(.115,-.054,.018,.018,.028)]):
        b=[]
        for i in range(6):
            aa=(i+.5)*tau/6
            m=y-w*sin(aa);v1=z+d*cos(aa)
            b.append(vert((s*(x+.006*sin(aa)), -.2-.819*m-.574*v1,.8215-.574*m+.819*v1),4 if s==1 else 3))
        strip('thumb',a,b,650+95*(s<0),729+95*(s<0),270+14*k,284+14*k,k,k+1)
        a=b
    cap('thumb',b,846+34*(s<0),285,11)
def driver():
    # One continuous sweep. Scarf welts, collar and torso are formed in the same topology.
    R=[];v=0
    for k,(z,w,d,y,head,u) in enumerate([
      (.570,.206,.181,.233,0,558),(.686,.222,.186,.235,0,575),
      (.829,.189,.172,.233,0,603),(.893,.187,.171,.233,0,618),
      (.940,.176,.158,.242,.02,634),(.963,.168,.164,.248,.08,640),
      (.978,.180,.177,.248,.24,649),(1.000,.166,.160,.248,.44,659),
      (1.027,.177,.170,.248,.64,670),(1.047,.157,.152,.25,.78,680),
      (1.056,.119,.118,.25,.90,692)]):
        a=[]
        for i in range(16):
            x,b=polar(i,16)
            zz=z
            if k>4 and k<10:zz+=.010*x+.005*sin(tau*i/8+(k-5)*.6)
            a.append(vert((x*w,y+b*d,zz),{1:1-head,2:head}))
        if R:
            strip('body',R[-1],a,625,1019,v,u,k-1,k,skip=([3,4,11,12] if k in (3,4) else [5,6] if k in (7,8) else []))
        else:cap('body',a,934,291,21)
        R.append(a);v=u
    for s in [1,-1]:shoulder(s,R)
    for j,t in enumerate(T):
        if t=="arm":A[j]=[((v,u),a) for (u,v),a in A[j]]
    a=[R[k][i] for i,k in [(6,6),(5,6),(5,7),(5,8),(6,8),(7,8),(7,7),(7,6)]]
    # Silk scarf. Lower edge curls down, then streams back above the spool.
    for k,(x,y,z,w,d,tilt,u) in enumerate([
       (.181,.425,1.057,.038,.028,-.22,874),(.244,.490,1.129,.057,.025,-.29,896),
       (.319,.519,1.159,.066,.025,.21,922),(.38,.562,1.157,.065,.024,.25,943),(.440,.609,1.140,.063,.021,.17,964),
       (.489,.655,1.129,.063,.019,-.16,987),(.558,.734,1.160,.063,.016,-.19,1019)]):
        b=[]
        for i in range(8):
            B,H=polar(i,8)
            b1=copysign(abs(B)**.65,B);h1=copysign(abs(H)**.69,H)
            indent=(1-abs(h1))*.021*max(k-5,0)
            p= (x+.61*b1*d-tilt*H*w-.8*indent,y-.79*b1*d+tilt*H*w-.6*indent,z+w*h1+.009*B)
            anchor=[.16,.44,.48,.43,.40,.38,.37][k]
            b.append(vert(p,{0:anchor,1:.74-anchor,2:.26}))
        strip('silk',a,b,5,119,855 if k==0 else up,u,k,k+1)
        a=b;up=u
    for j,t in enumerate(T):
        if t=="silk":A[j]=[((v,u),a) for (u,v),a in A[j]]
    cap('silk',a,987,291,19)
    # Lower face expands in front to shape cheeks, with a pinched nape.
    a=R[-1]
    a=a[-4:]+a[:-4];v=327
    for k,(z,w,d,u) in enumerate([
       (1.075,.187,.183,350),(1.115,.222,.239,374),
       (1.186,.239,.288,399),(1.286,.268,.318,437),
       (1.339,.333,.336,463),(1.385,.355,.341,478),
       (1.425,.338,.323,497),(1.457,.286,.282,519),(1.477,.219,.219,546)]):
        b=[]
        for i in range(24):
            x,y=polar(i-6,24)
            c=max(0,-y)
            cheek=exp(-((abs(x)-.56)/.35)**2)*c**3
            eyefold=exp(-((abs(x)-.40)/.25)**2)*c**4
            front=([.027,.049,.034,.011,.002,0,0,0,0][k])*c*c
            dy=front+(.023 if k==2 else .011 if k==1 else 0)*cheek-(.021 if k==3 else 0)*eyefold
            zz=z+(.019 if k in [4,5] else .011 if k in [3,6] else 0)*c**4
            if y>0 and k<=4:
                d=d*(1-.11*y**.5)
            b.append(vert((w*x,.25+d*y-dy,zz),2))
        strip('red',a,b,5,1019,v,u,k,k+1)
        a=b;v=u
    a=a[6:]+a[:6]
    b=[vert((x*.058,.25+y*.058,1.484),2) for x,y in [polar(i,10) for i in range(10)]]
    annulus('crown',a,b,746,102,97,24)
    a=b;v=131
    for k,(w,z,u) in enumerate([(.055,1.504,143),(.032,1.68,205),(.008,1.759765625,239)]):
        n=5 if k==2 else 10
        b=[vert((w*x,.25+w*y,z),2) for x,y in [polar(i,n) for i in range(n)]]
        strip('pin',a,b,855,942,v,u,k,k+1)
        v=u;a=b
    cap('pin',a,972,223,9)
def kart():
    # Roll of cotton. Omit a wedge of the sweep and build the cockpit from its perimeter.
    grid=[]
    for k in range(15):
        a=[]
        for i in range(20):
            y=-.55+k*1.10/14
            t=(i-10)*tau/20
            r=.405 if k%2 else .382
            x=r*sin(t);z=.55+r*cos(t)
            if abs(i-10)<=3:
                f=abs(i-10)/3
                r=.40
                if k==2:
                    x=f*.238*copysign(1,t)
                    z=.849-.079*f*f
                if k==13:
                    x=f*.247*copysign(1,t)
                    z=.890-.108*f*f
                if i in (7,13) and 2<k<13:
                    x=(.332-.05*(k in [3,12])-.018*(k in [4,11]))*copysign(1,t)
                    z=.723+.00165*(k-6)**2
            if i in (7,13) and k in (1,14):z=.797
            if k==2 and abs(i-10)<3:y-=.036*(1-f*f)
            if k==13 and abs(i-10)<=3:y=.509
            if k==1 and abs(i-10)<3:z-=.058+.004*abs(i-10)
            a.append(vert((x,y,z)))
        if k:
            strip('cotton',grid[-1],a,5,613,558+(k-1)*286/14,558+k*286/14,k-1,k,skip=range(7,13) if 3<=k<=13 else [])
        grid.append(a)
    # Carved hardwood flanges. UV seams sit on the outer radius.
    for H in [-1,1]:
        a=grid[0 if H<0 else -1]
        cx=160 if H<0 else 482
        v=v0=856 if H<0 else 943
        for k,(y,r,d) in enumerate([(.555,.456,16),(.595,.50,27),(.715,.50,62),(.749,.484,75)]):
            b=[vert((r*sin(tau*(i/24-.5)),y*H,.580078125+r*cos(tau*(i/24-.5)))) for i in range(24)]
            strip('wood',a,b,5,613,v,v0+d,k,k+1)
            a=b;v=v0+d
        b=[vert((.443*sin(tau*(i/24-.5)),H*.765,.58+.443*cos(tau*(i/24-.5)))) for i in range(24)]
        annulus('end',a,b,cx,160,155,139)
        cap('end',b,cx,160,139)
    # Elliptical cockpit with rolled leather trim and a raised red seat back
    order=[(i,2) for i in range(7,13)]+[(13,k) for k in range(2,13)]+[(i,13) for i in range(13,7,-1)]+[(7,k) for k in range(13,2,-1)]
    a=[grid[k][i] for i,k in order]
    global order0,well
    order0=order; well=[a]
    def chart(i,k,u):
        return (309+(i-10)*(26-u*3.15),711+(k-7.5)*(17.6-u*2.8))
    for l in [1,2,3,4]:
        b=[]
        for i,k in order:
            x,y,z=V[grid[k][i]]
            seat=k==13
            if l==1:x,y,z=x*.946,y*.938,z+(.080-.036*abs((i-10)/3)**2 if seat else (.006 if k==2 else .020))
            if l==2:x,y,z=x*.886,y*.875,z+(.066-.048*abs((i-10)/3)**2 if seat else -.008)
            if l==3:x,y,z=x*.865,y*.86,.66+(.09 if seat else 0)
            if l==4:x,y,z=x*.76,y*.77,.478
            if seat:y=[0,.496,.442,.433,.437][l]-.026*((i-10)/3)**2
            seatwt=(.32 if l==1 else .57 if l==2 else .32 if l==3 else .04)*(1-.6*abs((i-10)/3)) if seat else 0
            b.append(vert((x,y,z),{0:1-seatwt,1:seatwt}))
        for h,(i,k) in enumerate(order):
            j,m=order[h-1]
            if l==3 and k==m==2 and i in (10,11):continue
            face('seat',[a[h-1],a[h],b[h],b[h-1]],[chart(j,m,l-1),chart(i,k,l-1),chart(i,k,l),chart(j,m,l)],[(m,l-1),(k,l-1),(k,l),(m,l)])
        a=b;well.append(b)
    center=vert((0,.04,.471))
    for h,(i,k) in enumerate(order):
        j,m=order[h-1]
        face('seat',[a[h-1],a[h],center],[chart(j,m,4),chart(i,k,4),(309,711)],[(m,4),(k,4),(7.5,5)])
def frame():
    # One return sweep. Corner radii are eased around the timber cheeks.
    rings=[]
    for s in [-1,1]:
        for x,y,ph in [(-.36,-.816,-90),(.36,-.816,-90),(.414,-.813,-89),(.453,-.787,-43),(.468,-.746,0),(.468,-.572,0),(.402,-.475,0),(.402,.475,0),(.468,.572,0),(.468,.746,0),(.453,.787,43),(.414,.813,89)]:
            a=[]
            for i,(u,v) in enumerate([(1,-.55),(1,.55),(.61,1),(-.61,1),(-1,.55),(-1,-.55),(-.61,-1),(.61,-1)]):
                w=(.039 if x==.468 else .044) if x!=.402 else .037
                a.append(vert((-s*(x+u*w*cos(radians(ph))),-s*(y+u*w*sin(radians(ph))),.272+v*(.058 if abs(y)>.741 else .038))))
            rings.append(a)
    for i in range(24):
        a=rings[i];b=rings[(i+1)%24]
        v=867 if i<12 else 949
        t=[0,113,126,136,147,184,202,315,331,365,375,385,394]
        # Use the straightaway seam
        for j in range(8):
            uv=[(625+t[k%12 if k%12 or k==i else 12],v+70*m/8) for k,m in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]]
            face('frame',[a[j],a[(j+1)%8],b[(j+1)%8],b[j]],uv,[(j,i),(j+1,i),(j+1,i+1),(j,i+1)])
def steering():
    # The anchor is the lip of a real opening in the front bulkhead
    base=[well[l][order0.index((i,2))] for l,i in [(2,9),(2,10),(2,11),(3,11),(3,10),(3,9)]]
    w=np.array([0,-.81915,-.57358]);v=np.array([0,-.57358,.81915]);u=np.array([1.,0.,0.])
    ctr=np.array([0,-.2,.8215])
    def radial(k,n):
        return sin(tau*k/n)*u-cos(tau*k/n)*v
    tor=[]
    for k in range(18):
        a=[vert(ctr+(.144+.027*cos(j*tau/6))*radial(k,18)+.027*sin(j*tau/6)*w) for j in range(6)]
        tor.append(a)
    for k in range(18):
        a,b=tor[k],tor[(k+1)%18]
        for j in range(6):
            if k%6 in (0,5) and j in (2,3):continue
            face('grip',[a[j],a[(j+1)%6],b[(j+1)%6],b[j]],[(649+194*m/18,211+46*n/6) for m,n in [(k,j),(k,j+1),(k+1,j+1),(k+1,j)]])
    hub=[]
    for l,(h,r) in enumerate([(-.032,.043),(-.018,.051),(0,.052),(.018,.047),(.029,.028)]):
        a=[vert(ctr+r*radial(k,12)+h*w) for k in range(12)]
        if l:
            strip('hub',hub[-1],a,954,1019,131+7*(l-1),131+7*l,skip=[11,0,3,4,7,8] if l in [2,3] else [])
        else:cap('hub',a,1006,223,12)
        hub.append(a)
    for m in range(3):
        a=[hub[l][(m*4+i)%12] for l,i in [(1,-1),(1,0),(1,1),(2,1),(3,1),(3,0),(3,-1),(2,-1)]]
        b=[tor[(m*6+i)%18][l] for l,i in [(4,-1),(4,0),(4,1),(3,1),(2,1),(2,0),(2,-1),(3,-1)]]
        x=8+322*(m%2);y=7+277*(m//2)
        strip('spoke',a,b,x,x+45,y,y+26)
    a=[vert(ctr+.13*w+.029*radial(k,6)) for k in range(6)]
    strip('post',hub[-1],a,954,1019,159,187)
    # Identify the nearest order on the lower aperture.
    base=min([b[i:]+b[:i] for b in (base,base[::-1]) for i in range(6)],key=lambda b:sum(np.linalg.norm(V[j]-V[k]) for j,k in zip(b,a)))
    strip('post',a,base,954,1019,187,202)
def create():
    driver();kart();frame();steering()
    for j,w in enumerate(W):
        x,y,z=V[j]
        if 3 in w or 4 in w:
            a=3 if 3 in w else 4
            k=max(0,min(1,(.173-y)/.24))
            k=k*k*(3-2*k)
            w[0]=k*.066
            w[a]-=w[0]
            V[j][0]+=copysign(.024*k,x)
        if w.get(1) and 0 not in w and not (3 in w or 4 in w) and z<.832:
            f=min(1,max(0,(.845-z)/.233))*.96
            w[0]=f;w[1]-=f
    used=sorted(set(i for f in F for i in f))
    index={i:j for j,i in enumerate(used)}
    V[:]=[V[i] for i in used];W[:]=[W[i] for i in used]
    F[:]=[[index[i] for i in f] for f in F]
    count=Counter(t for t,f in zip(T,F) for _ in f[2:])
    print('Triangle counts:',sum(count.values()),count)
    assert sum(count.values())<=3500
    print('Edge multiplicity',Counter(Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])).values()))
