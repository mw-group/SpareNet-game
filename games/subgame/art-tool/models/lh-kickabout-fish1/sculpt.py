from math import sin,cos,pi,exp,sqrt,radians
V=[]; W=[]; F=[]; T=[]; parts={}
def mix(t,*names):
    t=min(1,max(0,t))
    return {k:w for k,w in zip(names,[1-t,t]) if w>0}
def vert(p,w='head'):
    i=len(V)
    V.append(tuple(float(q) for q in p))
    W.append({w:1} if type(w)==str else w)
    return i
def face(q,key,t):
    F.append(list(q))
    T.append((key,t))
    parts[key]=parts.get(key,0)+len(q)-2
def strip(A,B,key,j,skip=(),start=0):
    n=len(A)
    assert n==len(B)
    for k in range(n):
        i=(start+k)%n
        if i in skip:continue
        l=(i+1)%n
        face([A[i],A[l],B[l],B[i]],key,[(k,j),(k+1,j),(k+1,j+1),(k,j+1)])
def cap(A,key,j,d=1,start=0,p=None,w='head'):
    n=len(A)
    if p is None: p=[sum(V[i][k] for i in A)/n for k in range(3)]
    h=vert(p,w)
    for i in range(n):
        face([A[(start+i)%n],A[(start+i+1)%n],h],key,[(i,j),(i+1,j),(i+.5,j+d)])
def hole(R,i,j,n,m):
    return [R[j][(i+k)%len(R[j])] for k in range(n)]+[R[j+k][(i+n)%len(R[j+k])] for k in range(m)]+[R[j+m][(i+n-k)%len(R[j+m])] for k in range(n)]+[R[j+m-k][i%len(R[j+k])] for k in range(m)]
def sign(x):return 1 if x>=0 else -1
def power(x,k):return sign(x)*abs(x)**k
def local(s):return 'R' if s==1 else 'L'
def bell(t):return exp(-t*t)
# Torso runs from the fork of the trousers to the throat.
trunk=[]
for j,(z,rx,ry,cy) in enumerate([
(621,151,108,2),(683,139,102,0),(694,132,97,0),(733,132,99,0),
(744,125,96,0),(764,140,104,0),(840,132,104,0),(926,149,117,-2),
(993,161,108,0),(1068,151,94,0),(1093,98,79,0),(1104,83,73,0),
(1136,62,59,-3),(1144,49,48,-4),(1170,50,49,-7)]):
    R=[]
    for i in range(20):
        a=i*pi/10
        f=min(i,20-i)
        s=1 if i<=10 else -1
        x=rx*power(sin(a),.94)
        y=cy-ry*power(cos(a),.96)
        h=z
        if j==0:
            x=[0,36,78,115,140,151,146,129,99,55,0][f]
            y=[-88,-98,-97,-86,-61,-10,39,77,99,108,108][f]
            h=[632,630,624,620,612,606,600,594,589,578,574][f]
        if j==1:h-=9*max(cos(a),0)
        if j in (2,3):h-=5*max(cos(a),0)+2*sin(2*a)
        if j==5:h+=8*sin(a*3+.7);y+=3*sin(a*4)
        if j in (5,6,7,8) and f<3:y-=[11,12,10,6][j-5]
        if j in (6,7,8,9) and f in (4,5,6):
            x=([121,142,147,125][j-6] if f==5 else [120,120,123,116][j-6])
            y=0 if f==5 else (-1 if f==4 else 1)*[52,73,71,53][j-6]
            h+=[35,2,1,20][j-6] if f==5 else [48,-6,2,10][j-6]
        if j in (6,7,8,9) and f in (3,7):x=100 if j!=6 else 103;y=(1 if f==7 else -1)*[73,90,91,75][j-6]
        if j in (7,8,9) and f in (2,8):x=85
        if j==6 and f==2:x=78
        if j in (4,5,6) and f==5:x-=15
        if j in (4,5,6) and f in (4,6):x-=6
        if j==9 and f==5:h+=8
        if j==9:
            h-=55*max(0,cos(a))**2
            if f<=2:y-=10
            if f==5:x=156
        if j==10:
            h-=max(0,cos(a))**3*50
            if f<4:y-=[9,6,6,6][f]
        if j==11:
            h-=[31,61,45,21,6,4,2,0,0,0,0][f]
            if f<4:y-=[30,39,33,24][f]
        if j==12:h-=23*max(cos(a),0)**4
        if j==13:h-=17*max(cos(a),0)**4
        w=mix((h-648)/140,'hips','spine') if h<787 else mix((h-786)/160,'spine','chest')
        if j==0 and f not in (0,10):w=mix([0,.20,.28,.31,.39,.49,.55,.54,.52,.39,0][f],'hips','leg'+local(s))
        if j==1 and f not in (0,10):w=mix(.04,'hips','leg'+local(s))
        if j in (6,7,8,9) and f in (4,5,6):w=mix(.22 if f==5 else .12,'chest','arm'+local(s))
        if j>11:w=mix((h-1096)/64,'chest','neck')
        if j==14:w=mix(.35,'neck','head')
        R.append(vert((s*abs(x),y,h),w))
    trunk.append(R)
    if j:strip(trunk[-2],R,'shirt',j-1,[4,5,14,15] if 6<j<=9 else [],10)
# split below the belt along a saddle
saddle=vert((0,-12,553),'hips')
for s in [-1,1]:
    side=local(s); thigh='leg'+side; calf='shin'+side; shoe='foot'+side
    r=[trunk[0][s*i] for i in range(11)]+[saddle]
    # fore apron flares and turns under above the knee
    for j in range(1,23):
        q=[]
        for i in range(12):
            a=(i-2)*pi/6
            if j<6:
                X=[[15,48,86,126,158,168,163,137,91,44,28,16],
                   [13,53,95,139,172,164,154,125,86,48,17,10],
                   [15,54,96,140,173,161,151,124,88,50,22,14],
                   [27,55,94,130,155,160,151,125,90,54,25,18],
                   [28,57,93,128,153,160,151,125,90,55,28,19]]
                Y=[[-92,-106,-111,-102,-74,-19,36,68,86,78,47,-13],
                   [-116,-123,-121,-110,-91,-12,29,54,62,55,26,-19],
                   [-121,-128,-126,-116,-96,-15,25,51,57,48,21,-21],
                   [-80,-92,-98,-90,-72,-16,23,49,55,47,20,-23],
                   [-57,-81,-90,-80,-56,-14,24,48,56,47,19,-19]]
                x=X[j-1][i];y=Y[j-1][i]
                z=[0,545,425,404,412,368][j]
                if i<5 and j>=2 and j<=4:z+=[3,-1,0,5,12][i]
                if j==1:z+= [-26,-25,-26,-30,-25,-22,-14,-18,-22,-22,-26,-34][i]
                if i>=5 and j in (2,3,4):z+=[28,17,-18][j-2]
            else:
                z,rx,fr,bk,center,ex=[
                (334,69,-77,54,89,.96),(303,76,-78,69,90,.97),(265,71,-68,70,91,.96),
                (242,55,-54,56,92,.95),(238,71,-72,69,92,.91),(224,75,-76,72,92,.91),
                (178,72,-72,69,93,.89),(166,68,-68,65,93,.89),(164,55,-56,54,93,.91),
                (120,56,-61,56,93,.94),(98,61,-96,61,94,.90),
                (89,67,-158,63,95,.82),(65,73,-174,69,96,.80),
                (43,74,-181,70,96,.79),(34,77,-182,72,96,.77),
                (14,77,-182,72,96,.77),(1,72,-176,68,96,.77)][j-6]
                x=center+rx*power(sin(a),ex)
                y=(fr+bk)/2-(bk-fr)/2*power(cos(a),ex)
                if j in (6,7,8):z+=sin(a*2+1.5*j+s)*9
                if j in (9,10,11):z+=4*sin(a-.6)
                if j>=16:
                    u=max(0,cos(a))
                    z+={16:14,17:9,18:5,19:5,20:5,21:5,22:4}[j]*u
                    x+=u*7
                    if i in (5,11):x-=(x-center)*.16
                if j==22:z=0 if i not in (5,11,2) else (6 if i==2 else 5)
            w=mix((435-z)/125,thigh,calf) if z>175 else mix((151-z)/74,calf,shoe)
            if j<=4 and i<5:w=mix([0,0,.1,.16,.20][j],thigh,calf)
            if i>=5 and 1<=j<=9:
                behind=max(0,-cos(a))
                y-=behind*([0,0,7,11,14,13,13,13,9,7][j])
                w=mix((445-z)/155,thigh,calf)
                if j<=8 and j>=2:w=mix((1-behind)*max(0,min(1,(430-z)/134))+behind*[0,0,.04,.2,.34,.51,.68,.84,.92][j],thigh,calf)
            if j==1:w=mix([.76,.88,.90,.91,.93,.96,.98,1,1,.94,.76,.83][i],'hips',thigh)
            q.append(vert((s*x,y,z),w))
        strip(r,q,'leg'+side,j-1,start=11)
        r=q
    cap(r,'leg'+side,22,start=11,p=(s*96,-52,6),w=shoe)
# Dress sleeves, rolled cuffs, forearms and palms
for s in [-1,1]:
    side=local(s)
    arm,fore,hand=['arm'+side,'fore'+side,'hand'+side]
    a=hole(trunk,4 if s==1 else 14,6,2,3)
    # perimeter from lowest front through lowest back then across the shoulder
    if s<0:a=[a[(2-i)%10] for i in range(10)]
    r=[a[(k+1)%10] for k in range(10)]
    # axis t down and out from upper arm, b up/out, local D backward
    def pt(t,b,d):
        return (s*(171.5+.557*t+.831*b-max(0,t-421)*.19),d-min(1,max(0,(t-210)/190))*15- max(t-411,0)*.17,1040.4-.831*t+.557*b)
    R=[r]
    for j,(t,rb,rd,off) in enumerate([(34,77,76,3),(121,65,63,0),(156,72,69,1),(177,60,56,-2),(179,75,71,0),(195,79,75,0),(237,74,67,0),(246,59,54,0),(243,46,44,0),(292,44,42,-2),(389,28,30,0),(410,27,34,0),(450,26,48,0),(473,22,48,0)]):
        q=[]
        for i in range(10):
            u=i*pi/5
            b=off-rb*cos(u);d=rd*sin(u);t0=t
            if j==0:t0=54+32*cos(u);b*=.94;d*=.97
            if j in (1,2,3): t0+=sin(2*u+j)*6;b+=4*sin(3*u+j)
            if j==1:t0+=9
            if 4<=j<=7 and i in (9,0,1):b*=(.81 if j!=7 else .92)
            if j in (4,5,6,7,8):t0+=4*sin(u+.5)
            if j==3:t0-=7*max(0,cos(u))**3;b*=.936
            if j==7:t0+=7*max(0,cos(u))**1.4
            if j>=11:
                b=-rb*power(cos(u),.84)
                d=rd*power(sin(u),.85)
                if j>=12:
                    d=rd*[0,.56,1,1,.56,0,-.56,-1,-1,-.56][i];b=rb*[-1,-.92,-.58,.58,.92,1,.92,.58,-.58,-.92][i]
                    if j==13:t0-=max(0,d)*.23
            if j in (1,2,3,4,5,6,7,8,9):
                t0-=[0,6,16,19,20,20,19,19,19,8][j]
            w=mix((t0-150)/160,arm,fore) if j<10 else mix((t0-366)/69,fore,hand)
            if j==0:w=mix(.64 if i not in (0,1,9) else (.5195 if i==0 else .5076),'chest',arm)
            x,y,z=pt(t0,b,d)
            if j in (0,1) and i==0:x+=s*[5.1,5.0][j]
            if j==0 and i in (1,9):z+=4.4
            if j==1 and i in (0,1,9):w=mix(.961,'chest',arm)
            q.append(vert((x,y,z),w))
        strip(r,q,'arm'+side,j,[7] if j in (12,13) else [],start=0)
        r=q;R.append(q)
    # radial thumb branch
    a=hole(R,7,12,1,2)
    # The thumb rotates from the palm into a rounded pad
    for j,(t,b,d,cx,cy,sx,sy,sz) in enumerate([(447,-14,-60,15,7,3,15,6),(466,-26,-68,10,10,5,13,5),(481,-34,-70,6,10,6,9,4)]):
        q=[]
        for i in range(6):
            u=(i-.5)*pi/3
            q.append(vert(pt(t-cx*cos(u)-sx*sin(u),b-sy*sin(u),d-cy*cos(u)+sz*sin(u)),hand))
        strip(a,q,'thumb'+side,j);a=q
    cap(a,'thumb'+side,3,p=pt(489,-38,-70),w=hand)
    # four individual curled fingers. Common web edges, no floating digits.
    for f in range(4):
        a=[r[(8+f)%10],r[(9+f)%10],r[6-f],r[7-f]]
        # i=8->9 front to back along inside, 7->6 same outside
        t=473-[0,0,4,10][f]
        d=[-37,-12,13,37][f]
        length=[51,57,52,42][f]
        for j,(l,b0,width) in enumerate([(.46,-2,9.35),(.89,-11,8.9)]):
            q=[]
            for i in range(4):
                b=b0+(-1 if i<2 else 1)*[13,10][j]
                dd=d+(-1 if i in (0,3) else 1)*width+(f-1.5)*l*5
                q.append(vert(pt(t+length*l+(b-b0)*[.24,.54][j],b,dd),hand))
            strip(a,q,'f'+str(f)+side,j)
            a=q
        cap(a,'f'+str(f)+side,2,p=pt(t+length,-17,d+(f-1.5)*5),w=hand)
# Face contours. Each row controls jaw, brow, cheeks and nape independently.
H=[]
for j,(zf,zs,zb,rx,front,cy,back) in enumerate([
(1150,1168,1178,73,-107,-18,68),
(1164,1192,1197,109,-139,-19,100),
(1202,1225,1222,142,-160,-16,136),
(1227,1248,1244,152,-171,-13,150),
(1250,1267,1260,157,-174,-11,159),
(1274,1292,1279,159,-176,-10,167),
(1304,1313,1290,158,-174,-10,175),
(1336,1338,1300,159,-174,-9,180),
(1378,1363,1313,168,-171,-7,185),
(1413,1385,1324,175,-176,-5,187),
(1454,1416,1339,180,-183,-4,188),
(1461,1425,1349,190,-195,-3,201),
(1498,1463,1390,191,-193,-2,203),
(1504,1469,1398,180,-179,-1,190),
(1541,1519,1474,168,-151,0,172),
(1577,1562,1539,127,-108,3,137),
(1598,1595,1589,78,-64,5,85)]):
    a=[]
    for i in range(24):
        k=min(i,24-i);s=1 if i<12 else -1
        th=k*pi/12
        c=cos(th);sn=sin(th)
        x=rx*power(sn,.94 if j<10 else 1)*s
        y=cy+(front-cy)*power(c,.82 if 1<j<9 else .98) if k<=6 else cy+(back-cy)*(-c)
        z=zs+((zf-zs)*c if k<6 else (zs-zb)*c)
        if j>=9:z+=3*sin(2*i*pi/12)
        if j<=4 and k<=4:
            z+=[0,1,3,4,2][j]*bell((k-2)/1.1)
        if j in (4,5,6):y-=bell((k-2.4)/1.5)*[6,9,5][j-4]
        if j in (6,7,8):y+=bell((k-1.83)/1.1)*[3,-2,4][j-6]
        if j in (9,10,11,12,13,14) and k>=4:
            x+=s*([5,3,1,1,4,4][j-9])*sin(i*1.6+j*.9)
        if k>=7 and j<=6:
            y+=4*cos(i*2.6+j*.52)
        if j==0 and k<3:z-=2*c
        if 2<=j<=6 and k in (5,6,7):
            y=[-47,-21,5][k-5]
            x=s*(rx-6 if k==5 else rx)
            if j in (2,6) and k!=6:z+=7 if j==2 else -7
            if j in (3,5) and k!=6:y+=-3 if k==5 else 3
            if j==2 and k!=6:z+=7
            if j==6 and k!=6:z-=4
        a.append(vert((x,y,z),mix(.84,'neck','head') if j==0 else 'head'))
    if j:
        sk=[]
        if 4<j<=7:sk+=[23,0]
        if 2<j<=6:sk+=[5,6,17,18]
        if 10<j<=12:sk+=[11,12,4,5]
        if 13<j<=15:sk+=[22,23,0]
        strip(H[-1],a,'head',j-1,sk,12)
    H.append(a)
cap(H[-1],'head',16,start=12,p=(-12,0,1608))
# 20 to 24 between throat and jaw
i=k=0
while i<20 or k<24:
    p=[trunk[-1][(i+10)%20]];uv=[(i,14)]
    if (i+1)/20<=(k+1)/24+.021 and i<20:
        i+=1
        p.append(trunk[-1][(i+10)%20]);uv.append((i,14))
    if (k+1)/24<=i/20+.029 and k<24 or i==20:
        k+=1
        p.append(H[0][(k+12)%24]);uv.append((k*20/24,15))
    p.append(H[0][(k-1+12)%24] if uv[-1][1]==15 else H[0][(k+12)%24])
    uv.append(((k-int(uv[-1][1]==15))*20/24,15))
    face(p,'shirt',uv)
# little upturned nose
a=hole(H,23,4,2,3)
for j,q in enumerate([
[(23,-184,1254),(0,-188,1251),(23,-184,1254),(36,-186,1266),(28,-186,1286),(13,-177,1313),(0,-179,1322)],
[(16,-195,1258),(0,-204,1256),(16,-195,1258),(29,-199,1269),(22,-201,1282),(11,-192,1296),(0,-194,1301)]]):
    r=[vert((x*(-1 if i in (0,7,8,9) else 1),y,z)) for i,(x,y,z) in enumerate(q+q[5:2:-1])]
    strip(a,r,'nose',j)
    a=r
cap(a,'nose',2,p=(0,-209,1275))
# pinnae
for s in [-1,1]:
    a=hole(H,5 if s>0 else 17,2,2,4)
    if s<0:a=[a[(2-i)%12] for i in range(12)]
    for j in range(2):
        q=[]
        for i in range(12):
            th=(i-1)*pi/6
            f=sin(th)
            z=1274-(50 if not j else 44)*cos(th)
            x=183+(22 if not j else 20)*f+(z-1273)*.14
            y=-22+(22 if not j else 15)*f-24*j
            q.append(vert((s*x,y,z)))
        strip(a,q,'ear'+local(s),j)
        a=q
    cap(q,'ear'+local(s),2,p=(s*181,-39,1273))
# Ponytail. Section rotates from the nape through the arc of the fall.
a=hole(H,11,10,2,2)
for j,(x,y,z,rr,rd,th) in enumerate([
(0,212,1374,40,37,6),(3,227,1375,40,39,4),(9,244,1372,58,52,-15),
(16,267,1348,77,57,-51),(17,278,1303,74,56,-87),
(6,268,1258,59,48,-106),(5,267,1219,44,31,-81),
(14,282,1191,33,21,-48),(29,310,1186,23,13,5),(41,327,1195,14,11,34)]):
    q=[]
    for i in range(8):
        u=(i-1)*pi/4
        b=-rd*cos(u);t=radians(th)
        q.append(vert((x-rr*sin(u),y-b*sin(t),z+b*cos(t))))
    strip(a,q,'tail',j);a=q
cap(a,'tail',10,p=(49,335,1210))
# white headscarf knot and tied tails. Cross sections use axes Y and Z.
a=hole(H,4,10,2,2)
for j in range(2):
    q=[]
    for i in range(8):
        u=(i-1)*pi/4
        b=sin(u)*(32-j*6)
        q.append(vert((197+16*j+.24*b,-52-5*j+.97*b,1435-(33-6*j)*cos(u)-.37*b)))
    strip(a,q,'knot',j);a=q
for s in [-1,1]:
    r=[a[(3+s*k)%8] for k in range(5)]
    for j,(dx,dy,dz,rb,rd) in enumerate([(22,1,23,22,19),(40,4,34,26,24),(55,6,45,18,17)]):
        q=[]
        for i in range(5):
            u=i*pi*.4+.32
            b=rd*sin(u)
            q.append(vert((213+dx-.60*b,-57+dy+rb*cos(u),1435+s*(dz+.8*b)-3)))
        strip(r,q,'knot'+local(s),j)
        r=q
    cap(r,'knot'+local(s),3,p=(277,-51,1435+s*52))
# Swept curl rises above the brow, tucks across the band and flips at the tip
a=hole(H,22,13,3,2)
for j,(x,y,z,r1,r2,theta) in enumerate([
(-22,-190,1563.3,66,48,-6),(-51,-218,1557,57,45,-23),(-94,-224,1514,46,44,-46),
(-128,-202,1471,51,40,-38),(-165,-178,1446,47,34,-10),(-197,-148,1447,38,24,28),
(-222,-139,1469,22,15,62),(-227,-142,1492,14,13,90)]):
    q=[]
    for i in range(10):
        u=(i-1.5)*pi/5;t=radians(theta)
        # start rightward axis X, turns into Y with curl
        yaw=[.34,.82,1.21,1.35,1.37,1.53,1.79,1.9][j]
        b=r1*sin(u);h=-r2*cos(u)
        # horizontal running tangent (-sin(yaw),-cos(yaw)), vertical vector if negative pitch faces toward travel
        q.append(vert((x+cos(yaw)*b+sin(yaw)*sin(t)*h,y-sin(yaw)*b+cos(yaw)*sin(t)*h,z+cos(t)*h)))
    strip(a,q,'curl',j);a=q
cap(a,'curl',8,p=(-222,-136,1509))
# remove control cage points replaced by sculpted patches
used=sorted(set(v for p in F for v in p));new={v:i for i,v in enumerate(used)}
V=[V[i] for i in used];W=[W[i] for i in used]
F=[[new[i] for i in f] for f in F]
print(len(V),len(F),sum(parts.values()),parts)
# Ground the soles at z = 0. The source extends 5.49 mm below the pitch.
# Preserve its full height by adding that amount to the crown sweep.
height=1614.19186
gain=(height-1510)/(max(v[2] for v in V)-1510)
V=[(x,y,z+max(0,z-1510)*(gain-1)) for x,y,z in V]
