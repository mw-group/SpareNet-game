"""Control cages. Dimensions in mm. Each band has an explicit layout in the atlas.
Patches replace the parent quads, sharing their complete perimeter."""
import math,numpy as np
from math import sin,cos,pi,sqrt,exp
V=[]; W=[]; F=[]; UV=[]; group=[]; attr=[]
def vert(p,w,t=0):
    V.append(np.array(p,dtype=float)); W.append({w:1} if type(w)==str else w);attr.append(t)
    return len(V)-1
def face(f,u,g):
    F.append(f);UV.append(u);group.append(g)
def mix(a,b,t):
    t=min(1,max(0,t))
    a={a:1} if type(a)==str else a
    b={b:1} if type(b)==str else b
    return {k:v for k in a.keys()|b.keys() if (v:=a.get(k,0)*(1-t)+b.get(k,0)*t)>0.00001}
def circle(n):
    for i in range(n):
        a=2*pi*i/n
        yield i,sin(a),cos(a)
def band(rings,box,g,shift=0,holes=(),dist=None,cap=None,flip=False):
    x,y,w,h=box
    if dist is None:
        dist=list(range(len(rings)+(cap is not None)))
    def uv(i,j): 
        u=i/len(rings[j]); v=dist[j]/dist[-1]
        return (x+w*(v if flip else u),y+h*(u if flip else v))
    for j,b in enumerate(rings[1:]):
        a=rings[j]
        n=len(b)
        assert len(a)==n
        for i in range(n):
            k=(i+shift)%n
            if any((k-l)%n<r-l and d<=j<t for l,r,d,t in holes): continue
            face([a[k],a[(k+1)%n],b[(k+1)%n],b[k]],[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)],g)
    if cap is not None:
        n=len(rings[-1]);j=len(rings)-1
        for i in range(n):
            k=(i+shift)%n
            p,q=uv(i,j),uv(i+1,j)
            face([rings[-1][k],rings[-1][(k+1)%n],cap],[p,q,(x+w,(p[1]+q[1])/2) if flip else ((p[0]+q[0])/2,y+h)],g)
def boundary(rings,l,r,d,t):
    ids=([(i,d) for i in range(l,r)]+[(r,j) for j in range(d,t)]+[(i,t) for i in range(r,l,-1)]+[(l,j) for j in range(t,d,-1)])
    return [rings[j][i%len(rings[j])] for i,j in ids]
def swap(r,n):return r[n:]+r[:n]
def pair(s):return 'R' if s==1 else 'L'
def powr(a,n):return math.copysign(abs(a)**n,a)
def count():
    return sum(len(f)-2 for f in F)
def torso():
    # Hem rises over the tail. Extra loops roll the fabric at the collar and hip.
    T=[]
    profile=[(433,227,155,0),(474,239,173,-2),(509,238,181,-6),(521,237,186,-8),
       (529,248,196,-10),(552,256,205,-12),(575,252,208,-13),(607,247,213,-11),
       (674,231,215,-9),(748,211,196,-5),(809,209,181,0),(871,207,162,3),(923,192,140,4),(949,160,122,1),
       (954,148,116,0),(966,148,114,0),(975,126,104,0)]
    for j,(z,w,d,y) in enumerate(profile):
        ring=[]
        for i,u,c in circle(24):
            a=i*pi/12
            side=abs(u)**4
            rear=max(0,-c)
            hem=-22*max(0,c)**4 + 32*rear**12-6*sin(a*5+.4)
            Z=z+hem*min(1,max(0,1-abs(z-528)/120))
            if j==0: Z-=36*abs(c)**4
            if j>=12:Z-=max(0,c)**6*(j-12)*6
            if j in (9,13):Z+=(1 if j==9 else -1)*max(0,abs(u)-.84)*135
            rw=(sin(a*4+j*1.65)+.6*sin(7*a-j*.56))*side*(4 if j in (5,6,7) else 1)
            X=(w+rw)*powr(u,.93)
            if j in (9,10,11,12,13) and abs(u)>.82: X*= (.96,.935,.94,.97,1)[j-9]
            Y=y-(d+rw)*powr(c,.95)
            wt=mix('hips','chest',(z-479)/232)
            if 13>=j>=9 and abs(u)>.84:
                wt=mix(wt,'arm'+pair(1 if u>0 else -1),(.06,.11,.17,.16,.08)[j-9]*((abs(u)-.80)/.2))
            if j>=11:wt=mix(wt,'head',[.026,.151,.275,.34,.423,.49][j-11])
            if j<=2 and i not in (0,12):wt=mix(wt,'leg'+pair(1 if X>0 else -1),[.25,.13,.04][j]*min(1,abs(X)/100))
            ring.append(vert((X,Y,Z),wt,j))
        T.append(ring)
    holes=[(4,8,9,13),(-8,-4,9,13),(11,13,0,4)]
    band(T,(6,328,664,244),'shirt',-6,holes,[0,25,43,51,59,71,83,99,130,162,188,214,237,253,261,269,282])
    return T
def legs(T):
    # A shared saddle of edges connects the two inseams
    crotch=[vert((0,y,z),'hips') for y,z in [(-87,384),(-4,371),(78,384)]]
    for q,s in enumerate((1,-1)):
        leg='leg'+pair(s); shin='shin'+pair(s)
        start=[T[0][s*i] for i in range(13)]+crotch[::-1]
        L=[swap(start,2)]
        # top to ankle
        for j,(z,x,w,d,y,t) in enumerate([
            (377,117,111,129,0,.65),(322,125,100,108,1,1),(278,128,91,93,0,.86),
            (249,128,89,92,-4,.51),(215,129,87,88,1,.14),(171,130,83,85,3,0),
            (158,130,82,85,3,0),(151,130,91,90,3,0),(126,130,91,90,3,0),(118,130,85,84,3,0),(114,130,61,65,4,0)]):
            wt=mix(mix('hips',leg,[.45,.84,.98,1][min(j,3)]),shin,[.02,.15,.34,.51,.71,.94,1][min(j,6)])
            R=[]
            for i,a,c in circle(16):
                Z=z-(20*max(-a,0)**2 if j==0 else 0)+(5*c*a if j>=5 else 0)
                cre= (5*sin(5*pi*i/8+j*2.35)+2*sin(3*i+j))*[.3,.5,.75,.8,1,.63,.35,0,0,0,0][j]
                R.append(vert((s*(x+a*(w+cre)),y-(d+cre)*c,Z),wt,j))
            L.append(R)
        L.pop(6)
        band(L,(420+q*251,584,240,194),'pants',12)
        R=[L[-1]]
        for j,(z,ww,y,dd) in enumerate([(99,64,-12,93),(88,74,-40,137),(66,82,-52,149),(40,83,-53,151),(28,81,-53,148),(21,86,-53,153),(6,86,-53,153),(0,80,-53,146)]):
            r=[]
            for i,a,c in circle(16):
                f=max(0,c)
                X=powr(a,.8)*ww*(1+.1*c-.085*a*a*(1-c*c))+130+11*f
                Y=y-dd*powr(c,.83)
                Z=z+f**2*[2,5,7,6,4,4,3,0][j]
                Z+=max(0,1-abs(Y-4)/52)*min(1,max(0,(51-z)/30))*5
                if j in (0,1):Z+=max(0,-c)*5
                r.append(vert((s*X,Y,Z),shin,j))
            R.append(r)
        R.pop(3)
        band(R,(6+q*304,820,293,127),'shoe',12,dist=[0,15,40,78,87,93,105,114,145],cap=vert((s*130,-40,0),shin,8))
def tail(T):
    h=swap(boundary(T,11,13,0,4),1)
    R=[h]
    for j,(y,z,w,d) in enumerate([(204,486,55,57),(244,493,66,66),(293,493,65,67),(350,482,56,57),(393,471,37,39),(412,466,16,17)]):
        R.append([vert((-a*w,y-c*min(j*3,11),z-c*d),mix('hips','tail',[.42,.86,1,1,1,1][j])) for i,a,c in circle(12)])
    R.pop(3)
    band(R,(682,504,187,65),'tail',cap=vert((0,418,465),'tail'))
def arm(T,s,q):
    arm='arm'+pair(s);fore='fore'+pair(s);hand='hand'+pair(s)
    h=boundary(T,*((4,8) if s==1 else (-8,-4)),9,13)
    if s==-1:h=h[4::-1]+h[:4:-1]
    # perimeter from lower mid, towards back then top
    h=swap(h,2)
    R=[h]
    for j,(x,z,w,d,tilt,blend) in enumerate([
       (221,858,105,103,68,.38),(248,841,104,102,44,.72),(268,800,100,99,26,.95),
       (279,761,94,95,21,1),(286,724,99,99,20,1),(290,710,94,96,20,.90),(301,706,66,68,20,.85),
       (304,676,64,65,16,.52),(318,633,61,62,15,.08),(329,578,54,53,13,0),
       (333,524,42,44,10,0),(339,486,40,43,8,.78),(344,459,44,54,6,.44)]):
        r=[]
        for i,a,c in circle(16):
            b=tilt*pi/180
            X=x-w*c*cos(b)
            Y=d*a
            Z=z-w*c*sin(b)
            if j<3:
                X+=max(0,c)**2*(17,36,50)[j]
            if j in (3,4,5): X+=max(0,c)**2*(40,39,32)[j-3]; Z+=max(0,c)**2*(8,16,17)[j-3]
            if j in (6,7):X+=max(0,c)**2*8
            if j==3: X+=sin(i*2.3)*2.8
            if j==0: Z+=max(c,0)*26
            if j==1: Z+=max(c,0)*12
            if j in (0,1,2):Z-=max(-c,0)**2*(21,10,0)[j]
            wt=mix(mix('chest',arm,[.37,.67,.89,.985,1][min(4,j)]),fore,[0,0,.025,.104,.245,.335,.411,.54,.74,.955,1][min(j,10)]) if j<11 else mix(hand,fore,[.66,.39][j-11])
            r.append(vert((s*X,Y,Z),wt,j))
        R.append(r)
    R.pop(11)
    band(R,(6+q*207,584,196,223),'sleeve',0,dist=[0,25,51,82,106,127,136,149,164,190,216,261,279])
    fingers(R[-1],s,q,hand,fore)
def fingers(base,s,q,hand,fore):
    R=[base]
    for j,(x,y,z,w,d) in enumerate([(348,4,434,46,61),(349,6,414,43,64),(349,7,393,38,61)]):
        r=[]
        for i,a,c in circle(16):
            X=x-w*powr(c,.84)
            Y=y+d*powr(a,.9)
            Z=z+(6*max(0,a)-3*max(0,c) if j>0 else 0)
            r.append(vert((s*X,Y,Z),mix(hand,fore,[.19,.07,0][j])))
        R.append(r)
    band(R,(934,584+q*107,80,96),'hand',0,[(11,14,0,2)],flip=True)
    # Thumb sweeps around the front of the palm
    h=swap(boundary(R,11,14,0,2),1)
    A=[h]
    for j,(x,y,z,w,d) in enumerate([(316,-66,432,21,21),(304,-74,413,21,20),(297,-71,397,16,16)]):
        A.append([vert((s*(x-a*w),y-c*d*.75,z+c*d*.66),hand) for i,a,c in circle(10)])
    band(A,(620+q*186,821,66,46),'hand',cap=vert((s*293,-66,385),hand))
    # Three separate curled digits with webs, branching off one unbroken palm
    a=R[-1]
    # from outside at front to outside at back. opposites are 15,14,...,9
    for i in range(16):
        k=i%8
        p=V[a[i]]
        p[1]=[7,27,47,62,69,62,47,27,7,-14,-34,-49,-55,-49,-34,-14][i]
        p[0]=s*(349+[-34,-34,-29,-20,0,20,29,34,34,34,29,20,0,-20,-29,-34][i])
    links=[[vert((s*349,y,398),hand)] for y in [-14,27]]
    sets=[[a[i] for i in [15,14,13,12,11,10,9]]+links[0],
        [a[1],a[0],a[15],*links[0],a[9],a[8],a[7],*links[1]],
        [a[i] for i in [7,6,5,4,3,2,1]]+links[1]]
    for k,loop in enumerate(sets):
        # rings begin at inner face, then run around to fingertip
        loop=swap(loop,[1,1,5][k])
        y=[-35,6,47][k]
        A=[loop]
        for j,(x,z,w,d) in enumerate([(349,377,29,19),(339,360,24,18),(322,352,17,15)]):
            r=[]
            for i,a,c in circle(8):
                u=-a
                X=x-w*c*[1,.78,.35][j]
                Y=y+d*u+(k-1)*j*2
                Z=z+max(k-1,0)*9-(4 if k==1 else 0)+c*w*[.18,.6,.94][j]
                r.append(vert((s*X,Y,Z),hand))
            A.append(r)
        band(A,(620+q*186+k*61,882,49,59),'hand',cap=vert((s*309,y+(k-1)*4,[354,350,363][k]),hand))
def transition(a,b,box,g):
    # merge every other pair for a lower density band
    x,y,w,h=box
    for i in range(len(b)):
        p,q,r=a[2*i],a[2*i+1],a[(2*i+2)%len(a)]
        m,n=b[i],b[(i+1)%len(b)]
        u=x+w*i/len(b);l=w/len(b)
        for f,uv in [([p,q,m],[(u,y),(u+l/2,y),(u,y+h)]),([q,n,m],[(u+l/2,y),(u+l,y+h),(u,y+h)]),([q,r,n],[(u+l/2,y),(u+l,y),(u+l,y+h)])]:
            face(f,uv,g)
def head(T):
    H=[]
    # Z, breadth, forward, rear. Cheeks taper around the muzzle, with a shallow socket and a lifted brow.
    prof=[(984,142,131,126),(1009,180,166,158),(1043,214,191,185),
     (1070,234,202,200),(1091,244,214,209),(1113,250,219,215),
     (1134,247,222,217),(1155,237,221,218),(1178,226,218,216),
     (1200,219,210,213),(1222,213,202,207),(1245,207,194,197),
     (1271,198,179,181),(1300,181,161,164),(1318,159,139,148),
     (1331,128,114,118),(1337,99,97,93)]
    for j,(z,w,f,d) in enumerate(prof):
        r=[]
        for i,u,c in circle(32):
            X=w*u
            Y=-(f if c>0 else d)*c
            Z=z
            if c>.4:
                E=lambda cx,cz,a,b:exp(-((abs(X)-cx)/a)**2-((z-cz)/b)**2)
                Y+=14*E(82,1188,67,51)-22*E(85,1181,36,29)-15*E(89,1243,57,24)-13*E(150,1121,53,41)-22*E(0,1150,42,72)
                Y-=17*E(73,1104,60,45)
                if j==2 and abs(i if i<=16 else 32-i)<=2:Z-=13*c**8
                if j==7:Z+=11*c**20
            if j in (3,5,7) and abs(u)>.79:
                X*=1+.012*abs(u)**9
                Z+=6*abs(u)**9
            if j==0:Z-=12*c**6
            if j in (14,15,16):
                Z-=(4,8,11)[j-14]*abs(c)**3-2*abs(u)
            if j==16:
                Y-=11*max(c,0)
            r.append(vert((X,Y,Z),mix('chest','head',(.56,.69,.84,.93,.985,1)[min(j,5)])))
        H.append(r)
    # bridge the 24 point neckline to 32 points
    for i in range(8):
        p=T[-1];r=H[0];x=6+i*74
        for a,b,c,d in [(0,1,0,1),(1,1,1,2),(1,2,2,3),(2,3,3,4)]:
            A=p[(i*3+a)%24];B=p[(i*3+b)%24];C=r[(i*4+c)%32];D=r[(i*4+d)%32]
            face(([A,B,D,C] if A!=B else [A,D,C]),[(x+a*24.666666666666668,956)]+([(x+b*24.666666666666668,956)] if A!=B else [])+[(x+d*18.5,976),(x+c*18.5,976)],'neck')
    holes=[(-2,2,2,7), (6,10,12,15),(-10,-6,12,15)]
    for s in (-1,1):
        for z in [3,5]: holes.append((s*8-2,s*8+2,z,z+2))
    d=[0,23,48,68,85,104,123,142,161,180,200,220,242,266,290,316,334]
    band(H,(6,6,514,307),'head',-8,holes+[(8,24,0,16)],d)
    # normalise horizontal range for half bands
    for j in range(len(F)):
        if group[j]=='head': UV[j]=[(6+(u-6)*2,v) for u,v in UV[j]]
    start=len(F)
    band(H,(531,6,300,209),'head',8,holes+[(-8,8,0,16)],d)
    for j in range(start,len(F)):UV[j]=[(531+(u-531)*2,v) for u,v in UV[j]]
    # sculpt a long smiling muzzle from the opening
    A=[swap(boundary(H,-2,2,2,7),2)]
    for j,(y,z,w,b,t) in enumerate([
        (-221,1091,88,61,64),(-246,1090,80,52,52),(-284,1085,68,41,43),
        (-317,1086,55,32,34),(-342,1094,39,25,23),(-352,1101,38,25,26),
        (-364,1102,41,28,29),(-378,1103,33,21,21)]):
        r=[]
        for i,a,c in circle(18):
            X=w*a
            Z=z-(b if c>0 else t)*c
            Y=y
            if j<4:
                Y-=c*(13-j*2)
                if j==0:
                    Y+=9*abs(a)**4
                    Y-=22*max(-c,0)**2
                Z+=max(0,c)*abs(a)*6
            else:
                X*=1-c*.30
                Y+=4*c
            r.append(vert((X,Y,Z),'head',j))
        A.append(r)
    A.pop(6)
    band(A,(682,328,336,164),'muzzle',0,dist=[0,18,42,75,106,126,146,159,171],cap=vert((0,-385,1105),'head',8))
    for q,s in enumerate((1,-1)):
        ear='ear'+pair(s)
        h=boundary(H,s*8-2,s*8+2,12,15)
        if s==-1:h=h[4::-1]+h[:4:-1]
        A=[swap(h,2)]
        for j,(x,y,z,w,d) in enumerate([(181,-2,1317,54,54),(196,-5,1335,63,56),(212,-6,1354,56,47),(224,-5,1374,36,32)]):
            r=[]
            for i,a,c in circle(14):
                X=x+w*c*.77
                Y=y+d*a
                Z=z-w*c*.638
                wt=mix('head',ear,[.18,.62,.89,1][j])
                r.append(vert((s*X,Y,Z),wt))
            A.append(r)
        band(A,(842+q*93,136,81,77),'ear',0,cap=vert((s*229,-1,1390),ear))
        for k in (0,1):
            lo=3+2*k
            h=boundary(H,s*8-2,s*8+2,lo,lo+2)
            if s==-1:h=h[4::-1]+h[:4:-1]
            h=swap(h,2)
            A=[h]
            for j in (0,1):
                r=[]
                for i,a,c in circle(12):
                    X=(262 if j==0 else 273)-k*4-(17 if j==0 else 7)*a*a
                    Y=(71 if j==0 else 39)*a-7
                    Z=1094+44*k+(1 if j==0 else 11)-c*(19 if j==0 else 11)
                    X+=c*(1 if j==0 else 2)
                    r.append(vert((s*X,Y,Z),'head'))
                A.append(r)
            band(A,(613+(q*2+k)*100,953,88,35),'tuft',cap=vert((s*(286-6*k),-15,1126+44*k),'head'))
    A=[[H[-1][i*2] for i in range(16)]]
    # reserve alternate crown row instead of duplicating points
    A[0]=[vert((a*83+8,-84*c-24,1347-11*c+6*a),'head') for i,a,c in circle(16)]
    transition(H[-1],A[0],(6,990,395,25),'tuft')
    for j,(x,y,z,w,d,theta) in enumerate([(12,-48,1357,81,74,8),(9,-62,1376,73,61,14),(-9,-69,1386,55,45,18),(-46,-72,1393,31,27,8)]):
        th=theta*pi/180
        A.append([vert((x+w*a*cos(th),y-d*c,z+w*a*sin(th)-c*[10,6,3,0][j]),'head') for i,a,c in circle(16)])
    band(A,(842,6,175,118),'tuft',8,cap=vert((-93,-77,1403),'head'))
def glasses():
    # spectacle rims with integral joints for the bridge and end pieces
    A=[]
    for q,s in enumerate((1,-1)):
        rings=[]
        for i,a,c in circle(24):
            r=[]
            for j,u,v in circle(6):
                X=84+(52+6*v)*c
                Y=-241+(X-84)*.314-6*u
                Z=1181+(51+6*v)*a
                r.append(vert((s*X,Y,Z),'head'))
            rings.append(r)
        A.append(rings)
        band(rings+[rings[0]],(531+q*249,228,236,36),'gold',0,[(-1,1,11,13),(5,7,0,2)])
    # bridge runs left to right, from lower inside to upper inside
    L=[swap(boundary(A[1], -1,1,11,13),1)]
    for x in [-21,0,21]:
        L.append([vert((x,-258+x*x*.007-5.7*a,1192-x*x*.011+5.7*c),'head') for i,a,c in circle(8)])
    L.append(swap(boundary(A[0], -1,1,11,13),1))
    band(L,(883,503,122,29),'gold')
    for q,s in enumerate((1,-1)):
        L=[swap(boundary(A[q],5,7,0,2),1)]
        for x,y,z in [(153,-217,1194),(176,-199,1196),(201,-162,1194),(217,-91,1185)]:
            L.append([vert((s*(x+6*a*.74),y-6*a*.68,z-6*c),'head') for i,a,c in circle(8)])
        band(L,(531+q*248,277,230,36),'gold',cap=vert((s*214,-83,1182),'head'))
def build():
    T=torso()
    legs(T);tail(T)
    for q,s in enumerate((1,-1)):arm(T,s,q)
    print('body',count())
    head(T)
    print('plus head',count())
    glasses()
    print('total',count())
    around=[set() for _ in V];zones=[set() for _ in V]
    for f,g in zip(F,group):
        for j,i in enumerate(f):
            around[i].update((f[j-1],f[(j+1)%len(f)]))
            zones[i].add(g)
    for iteration in range(2):
        P=np.array(V)
        for i,zone in enumerate(zones):
            if not zone or 'gold' in zone:continue
            x,y,z=P[i]
            w=0
            if 'sleeve' in zone and z>754:w=.52
            if 'shirt' in zone and z>780:w=.31
            if 'shirt' in zone and 535<z<635:w=.11
            if 'head' in zone and z>1270:w=.21
            if 'pants' in zone and z>300:w=.28
            if 'ear' in zone:w=.24
            if 'tuft' in zone and abs(x)>180 and abs(x)<270:w=.25
            if 'head' in zone and z<1156:w=.36
            if 'tail' in zone and y<205:w=.34
            if 'hand' in zone:w=.15
            if w:V[i]=P[i]+w*(P[list(around[i])].mean(0)-P[i])
