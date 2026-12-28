# All sculpt coordinates here are millimetres. Patches share their boundary vertices.
from math import pi,sin,cos,sqrt,atan2,exp
from collections import Counter, defaultdict
V=[]; W=[]; F=[]; patches={}
def side(s):return '.L' if s>0 else '.R'
def mix(a,b,k):
    k=max(0,min(1,k))
    d=defaultdict(float)
    for n,x in [(a,1-k),(b,k)]:
        for nm,wt in ({n:1} if type(n)==str else n).items():
            d[nm]+=x*wt
    return dict(d)
def point(p,w='head'):
    V.append(tuple(float(k) for k in p))
    if isinstance(w,str): w={w:1}
    w={n:k for n,k in sorted(w.items(),key=lambda a:-a[1])[:4] if k>1.e-5}
    W.append({n:k/sum(w.values()) for n,k in w.items()})
    return len(V)-1
def ring(n,fun):return [fun(i,i*(2*pi/n)) for i in range(n)]
def patch(name,w,h,kind=None,team=False):
    global tag
    tag=name; patches[name]=(w,h,kind or name,team)
def tri(a,b,c):
    if len({a[0],b[0],c[0]})<3:return
    F.append((tag,tuple(t[0] for t in (a,b,c)),tuple(t[1:] for t in (a,b,c))))
def bridge(r,t,j,k,closed=True,cut=None,flip=False):
    n=len(r) if closed else len(r)-1
    m=len(t) if closed else len(t)-1
    def uv(row,i,y,l):return (row[i%len(row)],i/l if l else .5,y)
    a=b=0
    while a<n or b<m:
        A=uv(r,a,j,n);B=uv(t,b,k,m)
        d=(a+1)*m-(b+1)*n
        if d<=0:
            C=uv(r,a+1,j,n)
            if d==0:
                D=uv(t,b+1,k,m)
                if not cut or not cut(a):
                    if (Vector(V[A[0]])-Vector(V[D[0]])).length_squared<(Vector(V[B[0]])-Vector(V[C[0]])).length_squared:
                        tri(A,C,D);tri(A,D,B)
                    else:tri(A,C,B);tri(C,D,B)
                b+=1
            else:tri(A,C,B)
            a+=1
        else:
            D=uv(t,b+1,k,m)
            tri(A,D,B);b+=1
def grid(rs,ys=None,closed=True,cut=None):
    if ys is None:ys=np.linspace(0,1,len(rs))
    for j in range(len(rs)-1):
        bridge(rs[j],rs[j+1],ys[j],ys[j+1],closed,(lambda i:cut(i,j)) if cut else None)
def turn(r,k):return r[k:]+r[:k]
def circ(n,x,y,z,rx,ry,w,start=0):
    return ring(n,lambda i,a:point((x+rx*sin(a+start),y-ry*cos(a+start),z),w))
def polar(a,b,x):return a+(b-a)*x
# trunk, with tailoring around the shoulders
tr=[]
for j,(z,x,y,dy) in enumerate([(193,178,118,-6),(255,183,151,-8),(328,189,168,-11),(406,181,155,-7),(458,191,148,-7),(514,203,139,0),(552,193,133,2),(571,157,126,2)]):
    r=[]
    for i in range(20):
        a=pi*i/10; s=1 if i<=10 else -1
        u,v=sin(a),cos(a)
        arm=max(0,(abs(u)-.53)/.47); l=side(s)
        Z=z
        if j==0:Z-=26*v*v
        if j==3:Z+=6*arm
        if j==6:Z+=11*arm
        if j in (3,4,5,6):
            # shape axilla and deltoid
            X=x*u+([0,0,0,-28,-24,-13,-3][j])*arm*s
        else:X=x*u
        Y=dy-y*v
        if i in (9,11) and j in (1,2,3): Y+=7
        w=mix('hips','spine',(Z-254)/135)
        w=mix(w,'chest',(Z-345)/119)
        if j>2:w=mix(w,'shoulder'+l,arm*[0,0,0,.35,.65,.85,.86,.4][j])
        if j in (3,4,5,6):w=mix(w,'arm1'+l,arm*.21)
        if j==7:w=mix('chest','neck',.37)
        if j==6:w=mix(w,'neck',.24)
        if j in (1,2):
            w=mix(w,mix("leg1"+l,"leg2"+l,.15),[0,.19,.048][j]*min(1,abs(u)*2))
        r.append(point((X,Y,Z),w))
    tr.append(r)
def thole(i,j):
    i=(i+10)%20
    return (3<=j<6 and 3<=min(i,19-i)<7) or (1<=j<3 and i in [9,10])
patch('coat',475,181)
grid([turn(r,10) for r in tr],[0,.17,.34,.51,.65,.79,.93,1],cut=thole)
middle=[point((0,y,147),'hips') for y in (43,-47)]
for s in [1,-1]:
    L=side(s)
    leg=[tr[0][s*i] for i in range(11)]+middle
    rs=[]
    for j,(cx,cy,z,rx,ry) in enumerate([(131,-52,0,88,107),(131,-52,16,99,119),(130,-50,48,100,115),(128,-42,72,93,105),(126,-33,84,102,106),(121,-22,114,92,96),(115,-12,142,82,86),(107,-6,169,73,74)]):
        r=[]
        for i in range(13):
            a=(i-1.78)*2*pi/13
            dx=sin(a); dy=-cos(a)
            X=cx+rx*dx;Y=cy+ry*dy;Z=z
            if j<5:X-=.12*(Y-cy)
            if j in (3,4): Z+=9*dy+4*sin(5*a)
            if j==7:Z+=dx*14-6
            w=mix('foot'+L,'toe'+L,(-Y-72)/104)
            w=mix(w,'leg2'+L,[0,0,0,.055,.27,.61,.92,1][j])
            w=mix(w,'leg1'+L,[0,0,0,.01,.09,.24,.51,.77][j])
            w=mix(w,'hips',[0,0,0,0,0,.04,.12,.275][j])
            r.append(point((s*X,Y,Z),w))
        rs.append(r)
    # lower trunk ring runs wider over the outside hip
    for i,idx in enumerate(leg):
        x,y,z=V[idx]; k=abs(x)/178
        if abs(x)>0:
            W[idx]=mix('hips','leg1'+L,.26+.22*k)
            V[idx]=(x,y,z+28*k)
        q=rs[-1][i];p=V[q]
        V[q]=(p[0],p[1],min(p[2],V[idx][2]-14))
    patch('hoof'+L,220,126,'hoof')
    grid([[point((s*133,-64,0),'foot'+L)]*13]+[turn(r,9) for r in rs+[leg]],[0,.12,.2,.32,.415,.49,.61,.74,.865,1])
    # outstretched arm ring from shoulder opening
    R=lambda j,i:tr[j][(s*i)%20]
    start=([R(3,i) for i in range(3,8)]+[R(j,7) for j in (4,5)]+[R(6,i) for i in range(7,2,-1)]+[R(j,3) for j in (5,4)])
    ar=[start]
    # axis, round wrist, widen along hand
    for j,(cx,cy,cz,ry,rh,a) in enumerate([(220,-1,495,86,80,.44),(249,-5,473,75,74,.64),(274,-9,449,67,68,.72),(298,-12,428,65,62,.76),(325,-22,397,62,60,.8),(350,-30,368,50,49,.816),(372,-36,344,56,49,.82),(391,-39,319,62,46,.84),(403,-42,305,60,38,.85)]):
        r=[]
        for i in range(14):
            ang=(i-2)*2*pi/14
            y=sin(ang);h=-cos(ang)
            if j==8:
                y,h=[(-.89,-.55),(-.56,-.84),(-.27,-.91),(.27,-.91),(.56,-.84),(.89,-.55),(1,0),(.89,.55),(.56,.84),(.27,.91),(-.27,.91),(-.56,.84),(-.89,.55),(-1,0)][i]
            X=cx+rh*h*sin(a);Y=cy+ry*y;Z=cz+rh*h*cos(a)
            w=mix('shoulder'+L,'arm1'+L,[.80,.92,1][min(j,2)])
            w=mix(w,'arm2'+L,[0,.04,.21,.73,.91,.99][min(j,5)])
            w=mix(w,'hand'+L,[0,0,0,0,.14,.48,.78,.93,1][j])
            if j==8:w=mix(w,'fingers'+L,.36)
            r.append(point((s*X,Y,Z),w))
        ar.append(r)
    patch('arm'+L,202,175,'arm')
    grid(ar,[0,.2,.32,.43,.53,.64,.74,.83,.92,1],cut=lambda i,j: (i in (12,13,0) and 6<=j<8))
    # thumb
    th=[ar[6][i] for i in (12,13,0,1)]+[ar[7][1]]+[ar[8][i] for i in (1,0,13,12)]+[ar[7][12]]
    trs=[th]
    for j,(x,y,z,r) in enumerate([(347,-107,323,26),(351,-120,304,27),(355,-131,291,22),(357,-137,283,14)]):
        def thumb(i,a):
            a=-a-pi*.90
            return point((s*(x-r*sin(a)),y+.62*r*cos(a),z-.8*r*cos(a)),mix('hand'+L,'thumb'+L,[.38,.78,.95,1][j]))
        trs.append(ring(8,thumb))
    trs.append([point((s*358,-140,277),'thumb'+L)]*8)
    patch('thumb'+L,84,56,'digit');grid(trs)
    def mid(i,j):
        p=(Vector(V[ar[9][i]])+Vector(V[ar[9][j]]))*.5
        return point(p,mix('hand'+L,'fingers'+L,.5))
    m1,m2=mid(2,10),mid(3,9)
    e=ar[9]
    # three connected, softly tapered lobes sharing the palm
    for h,rr in enumerate([[e[13],e[0],e[1],e[2],m1,e[10],e[11],e[12]],[m1,e[2],e[3],m2,e[9],e[10]],[m2,e[3],e[4],e[5],e[6],e[7],e[8],e[9]]]):
        fs=[rr]
        for j,(dx,dz,ry,rh) in enumerate([(12,15,17,32),(19,29,17,25),(22,39,12,15),(22,44,0,0)]):
            a0=[-pi/2,-pi/2,-pi/2][h]
            cy=-43+(h-1)*(41+1.2*j)
            cx=403+dx-(h!=1)*j*1.4
            cz=305-dz+(h!=1)*j*2
            row=ring(len(rr),lambda i,a:point((s*(cx-.87*rh*cos(a+a0)),cy+ry*sin(a+a0),cz-.49*rh*cos(a+a0)),mix('hand'+L,'fingers'+L,.78+.12*j)))
            fs.append(row if j!=3 else [row[0]]*len(rr))
        patch('digit'+L+str(h),65,39,'digit');grid(fs)
# ribbed scarf replaces the neck
sr=[tr[-1]]
for j,(z,x,y) in enumerate([(590,164,146),(605,178,165),(623,187,175),(641,176,163),(658,185,174),(679,178,165),(689,158,144),(700,141,128)]):
    def scarf(i,a):
        sl=sin(a+.35)*sin(pi*j/7)*8-12*cos(a)
        return point((x*sin(a),-y*cos(a)+4,z+sl-4),mix(mix('chest','neck',min(.89,.42+j*.14)),'head',min(.9,.18+j*.105)))
    sr.append(ring(20,scarf))
patch('scarf',396,95,team=True)
grid([turn(r,10) for r in sr],[0,.10,.23,.385,.50,.6,.76,.89,1])
# Cheek and muzzle contours. Separate rows for lower lip, smile and nostrils.
profiles=[
[(0,215,690),(50,209,692),(94,190,695),(134,163,704),(166,138,713),(186,116,719),(202,98,714),(211,82,720),(217,68,724),(223,50,729),(226,30,732)],
[(0,309,667),(53,300,670),(99,276,682),(138,238,697),(168,201,718),(184,173,734),(201,152,744),(215,124,755),(229,96,762),(237,64,768),(241,30,773)],
[(0,350,685),(42,346,688),(80,331,698),(115,304,716),(146,276,745),(165,240,764),(187,211,777),(211,177,790),(232,135,798),(245,89,803),(250,37,806)],
[(0,365,708),(38,359,712),(76,347,723),(108,330,741),(133,306,773),(152,279,792),(175,247,808),(207,214,824),(234,173,832),(251,112,837),(259,49,840)],
[(0,361,725),(37,358,727),(73,348,737),(103,333,758),(124,315,783),(137,298,816),(162,268,833),(200,229,848),(232,185,854),(256,121,860),(266,53,864)],
[(0,389,788),(38,386,789),(78,376,794),(105,356,803),(126,329,809),(137,298,816),(164,276,861),(197,236,872),(238,186,881),(261,122,885),(270,56,889)],
[(0,412,805),(45,408,806),(91,395,812),(125,370,819),(143,339,836),(150,308,858),(165,276,882),(200,234,891),(238,186,900),(259,120,905),(270,55,910)],
[(0,424,847),(46,421,848),(83,415,850),(120,395,850),(148,359,857),(155,314,875),(169,273,898),(198,238,908),(232,188,920),(257,126,927),(269,54,933)],
[(0,412,893),(48,409,894),(85,403,893),(118,385,888),(146,353,876),(150,303,889),(166,274,917),(193,245,928),(228,194,944),(256,127,952),(267,52,956)],
[(0,381,916),(45,381,916),(80,374,914),(109,356,909),(128,330,901),(137,292,911),(157,282,933),(185,255,943),(221,200,960),(248,132,973),(264,60,982)],
[(0,336,937),(43,336,934),(69,322,929),(84,302,927),(103,290,927),(129,295,938),(156,288,952),(181,253,960),(215,198,980),(243,130,993),(261,58,1001)],
[(0,299,968),(41,298,965),(67,284,957),(84,282,953),(103,292,958),(128,299,963),(154,285,969),(179,247,976),(207,196,1001),(239,133,1013),(256,60,1023)],
[(0,277,996),(44,275,994),(65,268,987),(83,273,983),(105,281,988),(127,282,996),(150,268,1002),(175,238,1004),(201,192,1020),(229,134,1034),(248,60,1043)],
[(0,261,1022),(41,258,1022),(65,254,1015),(84,255,1010),(104,260,1012),(125,259,1017),(148,249,1020),(174,227,1024),(199,187,1039),(224,130,1056),(242,59,1065)],
[(0,247,1065),(40,245,1065),(65,241,1064),(85,238,1059),(105,236,1054),(127,232,1051),(150,221,1050),(174,202,1050),(194,172,1059),(218,122,1070),(233,58,1082)],
[(0,218,1116),(35,216,1116),(59,213,1115),(84,207,1112),(106,201,1108),(128,195,1103),(150,182,1099),(173,164,1094),(195,139,1088),(211,106,1085),(225,52,1086)],
]
# shape mouth / lid loops around expressive controls
fr=[]
for j,profile in enumerate(profiles):
    r=[]
    for h in range(-10,11):
        i=abs(h); s=1 if h>=0 else -1
        L=side(s)
        x,d,z=profile[i]
        if j==5 and i==5:
            r.append(fr[4][10+h]);continue
        w='head'
        if j==0:w=mix('neck','head',.96)
        if j<=4:
            w=mix(w,'jaw',[.30,.67,.91,.98,1][j]*max(0,min(1,(7.1-i)/4.1)))
        if 1<=j<=9:
            m=[0,.05,.20,.62,.99,.99,.57,.21,.105,.05][j]*max(0,min(1,(i-1)/4,(8-i)/3))
            w=mix(w,'mouth'+L,m)
        if 10<=j<=13 and 2<=i<=8:
            x=[64,79,104,133,162,189,213][i-2]
            d=[[304,292,285,281,266,238,203],[289,286,293,288,272,245,201],[273,276,284,279,265,237,199],[254,256,261,256,244,221,186]][j-10][i-2]
            z=[936,965,995,1022][j-10]+.047*(x-130)
        if j==14 and s>0 and i<=5:
            z+=max(0,(i-1))*5
        if j==9 and 3<=i<=7:
            x=[97,118,140,163,190][i-3]
            d=[345,312,285,262,238][i-3]
            z=[913,909,906,910,918][i-3]
        if j in [7,8,9,10,11,12,13] and i>=8:
            z=([910,923,935,947,969,997,1027][j-7] if i==8 else
               [917,932,948,963,984,1008,1036][j-7] if i==9 else [923,940,956,974,997,1024,1049][j-7])
        if j>=9:
            q=min(1,max(0,(x-56)/24),max(0,(218-x)/30))
            w=mix(w,'lid'+L,q*[0,0,.50,1,.69,.14,0][j-9])
            w=mix(w,'brow'+L,q*[0,0,0,0,.07,.62,.23][j-9])
        r.append(point((x*s,-d,z),w))
    fr.append(r)
patch('face',425,390)
fy=[0,.101,.162,.203,.232,.308,.346,.399,.455,.518,.581,.636,.691,.737,.81,.90]
fy=np.array(fy)/.90
grid(fr,fy,False,lambda i,j:(j==4 and 5<=i<15) or (j==14 and 9<=i<15))
# oral cavity: roll under upper muzzle into teeth, throat and lower jaw
oral=[fr[5][5:16]]
for j,(d,z,curve,ww) in enumerate([(378,783,1,0),(375,756,1,.05),(367,741,1,.10),(349,741,1,.29),(319,744,1,.53),(317,725,1,.79),(340,724,1,.95)]):
    r=[]
    for i in range(-5,6):
        k=abs(i);s=1 if i>=0 else -1
        if k==5:r.append(fr[4][10+i]);continue
        t=k/5
        x=[0,36,72,101,123][k]
        D=polar(d,298,[0,.045,.17,.39,.69][k])
        H=polar(z,816,[0,.035,.14,.36,.68][k])
        if j in (4,5):D-=8*(1-t)
        if k==4:
            x=[122,117,112,108,105,110,117][j]
            D=[320,317,313,305,292,294,304][j]
            H=[803,797,790,787,789,779,778][j]
        if k==3:
            D=[347,344,340,330,308,312,322][j]
            H=[794,777,768,766,767,753,753][j]
        w=mix('head','jaw',ww)
        if j in (5,6):
            w=mix(w,'tongue',[.24,.37][j-5]*max(0,1-k*.31))
        w=mix(w,'mouth'+side(s),[0,.045,.17,.42,.73][k])
        r.append(point((s*x,-D,H),w))
    oral.append(r)
oral.append(fr[4][5:16])
patch('smile',222,115)
grid(oral,[0,.095,.28,.398,.49,.615,.74,.865,1],False)
# Mane is a fluted mantle spanning the entire nape.
back=[]
for j in range(16):
    r=[]
    for i in range(25):
        t=i/24
        a=pi*t
        l=(.52+.48*sin(a))
        wave=(.133*sin(j*.79+1.84*cos(a))+.057*sin(j*.36)) *sin(a)**.37
        th=a+wave
        lob=(1-cos(2*pi*(t*8)))/2
        if i==0 or i==24:r.append(fr[j][20 if not i else 0]);continue
        rx=[207,221,260,286,300,275,258,286,306,287,265,274,280,260,237,226][j]
        ry=[200,218,240,266,280,284,282,275,286,292,288,279,262,244,219,202][j]
        z=[746,732,725,739,762,789,803,825,867,918,962,990,1013,1034,1028,1038][j]
        dn=lob*[1,9,28,37,29,15,13,31,39,32,21,34,30,17,7,1][j]
        fil=1-exp(-min(i,24-i)*.90)
        tip=cos(8*pi*t+j*.3)
        y=-(V[fr[j][-1]][1]*-1)*(1-sin(a))**4+(ry+dn)*sin(th)
        x=(rx+dn)*cos(th)
        z+=(-lob*40+tip*20)*max(0,1-j*.15)-lob*9*exp(-((j-7)/2)**2)
        z=polar(V[fr[j][-1]][2],z,fil)
        y-=min(1,max(0,(rx-210)/58))*104*exp(-min(i-1,23-i)*1.1)
        x+=math.copysign((16+13*sin(j*1.47+.14))*exp(-min(i-1,23-i)),x)
        x=polar(math.copysign(V[fr[j][-1]][0],x),x,fil)
        r.append(point((x,y,z),mix('neck','head',.91) if j==0 else 'head'))
    back.append(r)
patch('mane',421,234)
grid(back,closed=False)
lower=fr[0]+back[0][1:-1]
patch('under',364,48)
bridge(turn(sr[-1],10),turn(lower,32),0,1)
# Knitted band and crown
top=turn(fr[-1]+back[-1][1:-1],10)
cap=[top]
for j,(z,x,y,up) in enumerate([(1089,249,235,41),(1107,254,241,41),(1155,232,220,33),(1166,208,203,28),(1201,141,153,13),(1219,72,84,3)]):
    def hat(i,a):return point((x*sin(a),-y*cos(a),z+up*cos(a)))
    cap.append(ring(24,hat))
patch('band',505,116)
grid([turn(r,len(r)//2) for r in cap],[0,.13,.245,.53,.65,.84,1],cut=lambda i,j: j>=4 and i in [5,6,7,16,17,18])
for s in [1,-1]:
    L=side(s)
    # attach ear cups directly to openings in knit
    R=lambda j,i:cap[j][s*i]
    # positive angles 4..7, negative 4..7
    er=[[R(4,i) for i in [4,5,6,7]]+[R(5,7),R(6,7),R(6,6),R(6,5),R(6,4),R(5,4)]]
    for j,(x,y,z,rx,ry) in enumerate([(166,-6,1222,63,53),(168,-5,1255,61,50),(171,0,1294,52,42),(167,9,1331,32,29),(160,17,1350,17,17)]):
        def ear(i,a):
            a-=.09*pi
            u=cos(a);v=sin(a)
            w=mix('head',mix('ear1'+L,'ear2'+L,[.17,.30,.45,.68,.75][j]),[.035,.12,.27,.43,.56][j])
            return point((s*(x+rx*u),y+ry*v-.28*u*ry+(24 if i==8 and 0<j<4 else 0),z-10*u),w)
        er.append(ring(10,ear))
    er.append([point((s*155,18,1359),mix('head',mix('ear1'+L,'ear2'+L,.63),.60))]*10)
    patch('ear'+L,149,97,'ear')
    grid([turn(r,3) for r in er],[0,.19,.39,.61,.81,.93,1])
# fluffy team pom
pom=[cap[-1]]
for j,(z,w) in enumerate([(1236,66),(1269,81),(1315,76),(1344,52),(1357,27)]):
    pom.append(ring(14,lambda i,a:point(((w+4*cos(i*pi))*sin(a),-(w+4*cos(i*pi))*cos(a),z+4*sin(5*a+j)))))
pom.append([point((0,0,1362))]*14)
patch('puff',189,82,team=True)
grid([turn(r,len(r)//2) for r in pom])
# fluted tail
tail=[[tr[1][9],tr[1][10],tr[1][11],tr[2][11],tr[3][11],tr[3][10],tr[3][9],tr[2][9]]]
def sweep(path,n,first,vertical,amp,wfn):
    result=[]
    for j,row in enumerate(path):
        p=Vector(row[:3])
        t=(Vector(path[min(j+1,len(path)-1)][:3])-Vector(path[max(j-1,0)][:3])).normalized()
        a=t.cross(Vector(vertical)).normalized()
        b=a.cross(t).normalized()
        def f(i,u):
            u+=first
            dr=(.5+.5*cos(u*5)) *amp
            q=p+a*(row[3]*sin(u)*(1+dr))+b*(row[4]*cos(u)*(1+dr))
            return point(q,wfn(j,i))
        result.append(ring(n,f) if row[3] else [point(p,wfn(j,0))]*n)
    return result
tailpath=[
(-8,218,331,52,55),(-50,263,318,68,72),(-94,309,278,79,87),(-151,346,237,90,95),
(-212,374,209,98,105),(-271,394,196,99,105),(-325,405,203,87,97),
(-371,406,227,73,80),(-405,399,268,58,65),(-419,391,314,41,48),
(-413,379,352,25,30),(-392,367,373,0,0)]
def tw(j,i):
    return mix(mix('hips','tail1',.14+.097*j),'tail2',(j-5)*.061)
tail+=sweep(tailpath,15,pi*.73,(0,0,1),.10,tw)
patch('tail',261,277)
grid(tail)
# sculpted brush of hair
bangpath=[(57,-253,1105,33,30),(40,-294,1107,61,48),(-4,-314,1088,79,56),(-45,-331,1058,85,55),(-85,-343,1017,84,56),(-132,-346,988,78,54),(-177,-333,964,72,49),(-206,-314,935,63,46),(-216,-297,904,47,39),(-208,-288,873,30,29),(-181,-284,862,0,0)]
bang=sweep(bangpath,14,pi,(0,-1,0),.095,lambda j,i:'head')
from mathutils.bvhtree import BVHTree
hull=BVHTree.FromPolygons(V,[f for n,f,uv in F if n in ('face','band')],all_triangles=True)
for j,r in enumerate(bang):
    for id in r:
        x,y,z=V[id]
        hit=hull.ray_cast((x,-600,z),(0,1,0))[0]
        if hit:V[id]=(x,min(y,hit.y-21),z)
patch('bang',230,251)
grid([fr[14][9:16]+fr[15][9:16][::-1]]+bang)
print('TRIS',len(F),Counter(patches[n][2] for n,_,_ in F))
# Relax transitions across the crease lines without splitting UV seams.
def fair(strength,passes):
    adj=defaultdict(set)
    for n,f,uv in F:
        for i,p in enumerate(f):
            adj[p].update({f[i-1],f[(i+1)%3]})
    for k in range(passes):
        new=V[:]
        for i,others in adj.items():
            amt=strength.get(i,0)
            if not amt:continue
            avg=sum((Vector(V[j]) for j in others),Vector())/len(others)
            new[i]=tuple(Vector(V[i]).lerp(avg,amt))
        V[:]=new
def strengths():
    st={}
    for n,f,uv in F:
        kind=patches[n][2]
        for i,(u,v) in zip(f,uv):
            x,y,z=V[i]
            if kind=='mane':st[i]=.225 if u<.155 or u>.845 else .095
            elif kind=='bang':st[i]=.33 if v<.35 else .245 if v<.98 else .14
            elif kind=='coat':st[i]=.23
            elif kind=='arm':st[i]=.24 if v<.28 else .12
            elif kind=='thumb':st[i]=.38 if v<.46 else .16
            elif kind=='hoof' and z>118:st[i]=.25
            elif kind=='tail':st[i]=.235 if v<.21 else .155
            elif kind=='ear':st[i]=.215 if v<.45 else .10
            elif kind=='under':st[i]=.125
    return st
fair(strengths(),2)
def refine():
    kinds=defaultdict(set)
    uvv={}
    for n,f,tex in F:
        for i,(_,v) in zip(f,tex):
            kinds[i].add(patches[n][2])
            uvv[i,patches[n][2]]=v
    for i,ks in kinds.items():
        x,y,z=V[i];s=1 if x>=0 else -1
        if 'coat' in ks and 162<z<420:
            x*=1+.062*math.exp(-((z-312)/77)**2)
            y*=1+.079*math.exp(-((z-317)/97)**2)
        if ks & {'face','band','ear','mane','puff','bang','smile'}:
            y+=61+max(0,(-y-282)*.03)
            z+=12*max(0,min(1,(854-z)/80))
            if 'mane' in ks or 'face' in ks:
                x*=1-.12*max(0,min(1,(939-z)/151))*min(1,max(0,(y+242)/115))
                y-=max(0,y)*.115
            elif 'ear' in ks: x*=1.005
        if 'scarf' in ks:
            v=uvv[i,'scarf']
            y+=49*v**1.5
            z+=14*v
            x*=1.01
        if 'arm' in ks or 'digit' in ks or 'thumb' in ks:
            v=uvv.get((i,'arm'),.92)
            x+=s*min(32,max(0,v*51))
            y+=16*v
            z+=14*sin(pi*v)-12*sin(2*pi*v)*max(0,1-2*v)
            if 'thumb' in ks:x+=s*6*uvv[i,'thumb']
        if "arm" in ks and 252<abs(x)<388:
            strength=sin((abs(x)-252)*pi/136)
            y+=.08*(y+12)*strength
            x+=s*strength*.073*(z-440)*.5
            z+=strength*.09*(z-440)
        if "hoof" in ks and z<116:
            x=(x-s*128)*.925+s*124
            y=y*.94
        if 'tail' in ks:
            v=uvv[i,'tail']
            x+=95*sin(pi*v)**1.13
            y+=98*min(1,v*3.1)
            z-=32*sin(pi*v)
        V[i]=(x,y,z)
paintP=np.array(V)
refine()
# The central fall of mane covers the nape between the two ends of the cowl.
for j,r in enumerate(sr):
    for i in range(-2,3):
        k=r[10+i]
        x,y,z=V[k]
        w=(2-abs(i))*.5
        t=j/8
        a=sin(t*pi)
        x+=w*(27*sin((t-.39)*5))
        y+=w*[13,42,59,64,71,69,59,49,36][j]
        z+=w*(-33+15*t)
        if abs(i)==2:x*=.78+.25*t
        if abs(i)==1:x*=.72+.3*t
        if i==0:y-=6
        V[k]=(x,y,z)
for j,(n,f,t) in enumerate(F):
    if n=='scarf' and abs(sum(x for x,y in t)/3-.5)>.40:
        F[j]=('lock',f,t)
patches['lock']=(86,97,'lock',False)
for j,(n,f,t) in enumerate(F):
    if n=='lock':
        avg=sum(x for x,y in t)/3
        F[j]=(n,f,tuple((round((x if avg<.5 else x-1)*5+.5,4),y) for x,y in t))
