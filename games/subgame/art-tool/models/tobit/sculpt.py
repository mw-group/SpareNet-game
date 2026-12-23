"""Tobit. Dimensions in mm, front is -Y. Each section is drawn in the
rest pose of the old rig. A stitch can join rings of different valence."""
import math, numpy as np
from math import sin,cos,pi,sqrt
V=[]; W=[]; T=[]; charts={}; labels=[]
def vert(x,y,z,w):
    V.append([float(x),float(y),float(z)])
    W.append(w if type(w)==dict else {w:1})
    return len(V)-1
def blend(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}
def chart(name,w,h):
    global tag
    tag=name;charts[name]=(w,h)
def point(k,u,v,x=0,y=0):
    return k,np.array([u,v,x,y],float)
def tri(a,b,c):
    if min(a[0],b[0],c[0])<0 or len({a[0],b[0],c[0]})<3:return
    T.append(([a[0],b[0],c[0]],tag,[a[1],b[1],c[1]]))
def quad(a,b,c,d):
    if (min(a[0],b[0],c[0],d[0])>=0 and math.dist(V[a[0]],V[c[0]])>math.dist(V[b[0]],V[d[0]])*1.03):
        tri(a,b,d);tri(d,b,c)
    else:
        tri(a,b,c);tri(c,d,a)
def join(a,b):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        u=(i+1)/(len(a)-1) if i+1<len(a) else 10
        v=(j+1)/(len(b)-1) if j+1<len(b) else 10
        if abs(u-v)<1e-6:
            quad(a[i],a[i+1],b[j+1],b[j]);i+=1;j+=1
        elif u<v:
            tri(a[i],a[i+1],b[j]);i+=1
        else:
            tri(a[i],b[j+1],b[j]);j+=1
def loft(r):
    for a,b in zip(r,r[1:]):join(a,b)
def part(name):
    labels.append((name,len(V),len(T)))
def between(q,a,b):return max(0,min(1,(q-a)/(b-a)))
def mix(a,b,t):return a+(b-a)*t

def skull(neckF,neckB):
    part('face')
    # Half sections, ear to centre. Depth measured from the rig axis.
    # Rows wrap under the jaw, across the cheek and over the ear rim.
    # The beard rolls down in two paired waves, staggered at their tips.
    rows=[
    ([0,41,84,116,140,146],
     [195,190,164,126,82,27],
     [1211,1208,1223,1249,1271,1283]),
    ([0,41,77,112,145,167,176,164],
     [256,251,234,209,177,137,88,25],
     [1201,1200,1205,1217,1237,1254,1278,1298]),
    ([0,40,69,94,126,158,184,191,177],
     [304,310,300,278,286,249,194,123,37],
     [1216,1212,1225,1240,1244,1256,1278,1299,1313]),
    ([0,41,76,100,131,162,185,207,204,184],
     [334,338,328,306,313,284,242,183,111,29],
     [1251,1249,1255,1269,1270,1282,1299,1318,1326,1328]),
    ([0,51,86,107,140,168,196,213,207,193],
     [337,341,325,301,304,275,236,176,106,36],
     [1294,1293,1297,1301,1307,1313,1320,1331,1340,1339]),
    ([0,37,69,97,129,157,184,205,201,183],
     [311,316,302,288,287,262,225,165,95,30],
     [1331,1330,1332,1335,1340,1341,1347,1354,1357,1354]),
    ([0,35,66,97,128,153,176,192,191,190],
     [266,274,276,263,258,241,203,146,100,37],
     [1353,1355,1358,1356,1359,1363,1367,1372,1374,1370]),
    ([0,30,57,89,116,145,162,183,196,222,206],
     [275,278,290,293,277,249,208,142,107,76,24],
     [1374,1375,1377,1371,1374,1381,1386,1392,1386,1377,1379]),
    ([0,28,58,90,119,145,162,180,193,240,220],
     [298,299,304,299,289,257,215,143,110,74,14],
     [1393,1393,1394,1392,1395,1403,1408,1412,1405,1390,1392]),
    ([0,26,53,81,109,138,159,181,195,248,226],
     [296,297,294,285,275,256,215,147,112,69,8],
     [1408,1409,1413,1415,1414,1423,1428,1431,1421,1409,1412]),
    ([0,24,46,70,98,130,156,176,195,249,224],
     [313,307,285,262,249,236,217,147,113,67,8],
     [1424,1424,1427,1432,1433,1439,1445,1446,1437,1426,1432]),
    ([0,24,45,69,99,130,156,175,193,241,213],
     [317,314,289,257,246,231,204,147,109,65,14],
     [1436,1437,1440,1450,1455,1459,1460,1461,1451,1443,1449]),
    ([0,21,43,70,100,131,155,179,200,221,197],
     [313,303,267,251,239,224,195,151,103,63,18],
     [1455,1455,1457,1466,1472,1478,1476,1475,1466,1459,1465]),
    ([0,21,38,65,98,129,154,182,199,196],
     [282,268,250,252,238,219,188,140,91,23],
     [1474,1474,1480,1488,1490,1496,1492,1487,1476,1478]),
    ([0,24,55,88,124,151,184,204,211,211],
     [263,252,250,238,213,191,155,122,81,22],
     [1503,1503,1505,1510,1512,1508,1501,1497,1489,1496]),
    ([0,29,64,101,132,169,200,222,232],
     [247,245,240,227,206,183,152,113,50],
     [1540,1540,1540,1536,1536,1527,1519,1518,1539]),
    ([0,31,69,105,136,169,206,240],
     [237,235,225,212,193,164,122,53],
     [1576,1577,1576,1576,1575,1564,1557,1567]),
    ([0,35,69,106,138,171,192],
     [226,220,209,199,170,124,45],
     [1603,1610,1614,1615,1614,1610,1600])]
    # Cut side and front into the same continuous, evenly sampled chart.
    front=[];rear=[]
    vt=[0,24,47,83,119,144,162,183,207,225,239,257,277,301,321,350,377,399]
    for j,(xs,ds,zs) in enumerate(rows):
        n=len(xs)-1
        row=[]
        for i in range(-n,n+1):
            k=abs(i);a=1 if i>=0 else -1
            x=a*xs[k];y=-ds[k];z=zs[k]
            if j<6:
                z+=sin(.060*x-.53*j)*3.5
                y+=3*sin(.055*x+j*.45)
            if i<0 and j>=14:
                # His right temple has less room under the falling cap.
                z=mix(z,[0,0,0,0,0,0,0,0,0,0,0,0,0,0,1490,1500,1506,1512][j],(k/n)**2.3)
                z-= [0,11,23,39][j-14]*sin(k*pi/n)**1.8
                if j==17:z=[1603,1594,1582,1567,1550,1531,1512][k]
                if j in (15,16):x+=[9,20][j-15]*(k/n)**3
            if j in [13,14,15,16] and k==n:
                if j in [15,16]:y+=[42,33][j-15]
            row.append((vert(x,y,z,'head'),x,y,z))
        length=np.linalg.norm(np.diff(np.array(row)[:,1:],axis=0),axis=1)
        arc=np.r_[0,np.cumsum(length)]
        # Extra texels for the central portrait and eye line
        front.append([point(k,.67*arc[l]/arc[-1]+.33*l/(2*n),vt[j],j,0)
                     for l,(k,x,y,z) in enumerate(row)])
    # Broad curling locks on the nape. Drift the crests from ring to ring.
    levels=[
        (2,1271,166, 7,-.02),
        (3,1289,201,14,.06),
        (4,1308,216,15,.11),
        (6,1344,207, 7,.065),
        (8,1373,216,11,.00),
        (11,1412,211,12,-.06),
        (13,1459,207,8,-.03),
        (15,1491,217,10,.045),
        (17,1528,199,0,.00)]
    for j,z0,rad,amp,shift in levels:
        b=[]
        for i in range(11):
            a=pi*i/10
            if i in [0,10]:k=front[j][0 if not i else -1][0]
            else:
                curl=cos(i*2.76+.29*j-1)
                v=rad+amp*curl
                phi=a+shift*sin(a)
                x=-v*cos(phi)
                y=-35+.97*v*sin(phi)
                z=z0-amp*.45*curl
                if j>=13:z=mix(z0,1556+.215*x-28*sin(a),(j-13)/4)
                k=vert(x,y,z,'head')
            b.append(point(k,i,j))
        rear.append(b)
    chart('face',429,304)
    loft(front)
    chart('chin',140,37)
    join([point(k,i,0) for i,k in enumerate(neckF)],
         [point(q[0],i,1) for i,q in enumerate(front[0])])
    chart('hair',219,122)
    # Fill between the detailed ear rows and the wider nape rows.
    prev=[point(k,q,-1) for q,k in enumerate(neckB)]
    for r in rear:
        join(prev[1:-1],r[1:-1])
        for idx,near in [(0,1),(-1,-2)]:
            low=int(prev[0][1][1]);high=int(r[0][1][1])
            path=[prev[idx]]
            for j in range(low+1,high):
                path.append(point(front[j][idx][0],r[idx][1][0],j))
            path.append(r[idx])
            join(path,[prev[near],r[near]])
        prev=r
    hat([p[0] for p in front[-1]],[p[0] for p in rear[-1]])
def hat(f,b):
    part('cap')
    # The rolled headband follows a diagonal. The crown spills down to
    # his right and pinches back into a hollow on the opposite side.
    for back,base in enumerate((f,b)):
        chart('cap'+str(back),258 if not back else 218,148 if not back else 126)
        rings=[]
        for j,(n,cx,cy,rx,ry,h,tilt,tx,ty) in enumerate([
            (len(base)-1,0,-45,204,186,1573,.38,0,0),
            (12,-1,-43,218,205,1585,.40,0,0),
            (12,-3,-39,223,209,1610,.41,0,0),
            (12,-3,-34,211,199,1641,.425,0,0),
            (12,-7,-31,199,184,1646,.40,0,0),
            (12,-33,-22,244,225,1612,.335,0,0),
            (12,-64,-16,267,239,1600,.425,0,0),
            (12,-91,-11,264,243,1615,.455,0,0),
            (12,-97,-8,245,218,1653,.422,0,0),
            (10,-81,-6,210,185,1704,.333,0,0),
            (8,-45,-2,154,138,1740,.247,0,0),
            (6,-15,-3,87,77,1774,.12,0,0)]):
            r=[]
            for i in range(n+1):
                a=pi*(i/n-.5); sn=sin(a);cs=cos(a)
                x=cx+rx*sn;y=cy+(-1 if not back else 1)*ry*cs
                z=h+tilt*sn*rx+cs*(35 if not back else -38)
                if j==0:k=base[i]
                elif back and i in [0,n]:k=first[j][0 if i==0 else -1][0]
                else:
                    if j<5:
                        z=1565+(j-1)*20+(.215+.037*(j-1))*x+cs*(-27 if back else 47)
                        if j==4:z-=6-11*between(-sn,.54,1)
                        if j==2:x*=1.035;y*=1.045
                    else:
                        z=h+tilt*sn*rx+cs*([42,38,38,32,23,11,2][j-5] if not back else -[30,27,24,24,17,10,6][j-5])
                        z+=8*sin(a*6+.55+back*2)*cs
                        y+=sin(a*7+back*3+j*.42)*8*cs
                        x+=cos(a*6+j*.41)*6*cs
                        if not back:
                            z+=cs*[14,31,35,20,9,4,0][j-5]
                            if j==5:y+=cs*9
                            if j==7:y-=cs*5
                        if j==5:z+=19*sn+9*between(-sn,.54,1)
                        if j==6:z+=11*sn
                        # sag at the outer end and bunch into the crown
                        sag=between(-sn,.6,1)
                        z+=sag*[-4,-16,-23,-18,3,8,0][j-5]
                        x+=sag*[0,21,10,-4,0,0,0][j-5]
                        if j in (7,8,9) and back:
                            y+=cs*12*cos(a*8+.35*j)
                        z=min(1786,z)
                    k=vert(x,y,z,'head')
                if not back and j<5:
                    tx=272+79*sn
                    bottom=np.interp(tx,[193,215,240,262,285,308,329,344,351],[177,155,131,114,102,91,88,90,94])
                    ty=bottom-[4,8,19,32,36][j]
                elif j<5:
                    tx=1260+72*sn
                    ty=164+34*sn+[6,1,-11,-19,-25][j]
                else:
                    tx=1270+107*sn
                    ty=143+38*sn+9*sn**2+[6,0,-12,-29,-54,-77,-90][j-5]
                    ty=max(ty,34+max(0,abs(tx-1235)-20)*.55)
                    if not back:tx=253-99*cs-9*sn;ty=42+118*cs**1.52+9*sn
                r.append(point(k,i/n,[0,12,33,56,64,81,99,122,151,180,205,226][j],tx,ty))
            if j==4:r=r[::2]
            if j==3 and back:r=r[::2]
            rings.append(r)
        loft(rings)
        if not back:
            first=rings
            top=vert(-12,4,1790,'head')
        for i in range(6):tri(rings[-1][i],rings[-1][i+1],point(top,.5,240,246 if not back else 1251,33 if not back else 58))
def core():
    part('coat')
    # from trousers through the turned hem and belly to the collar
    # z_front / z_side / z_back, half-width, front depth, rear depth, painting
    specs=[
    (626,614,631,267,174,185,730,654),
    (499,633,643,281,216,202,753,643),
    (485,642,652,291,242,216,753,639),
    (508,657,680,292,264,218,733,612),
    (649,702,737,289,330,214,642,562),
    (778,793,806,284,348,201,552,521),
    (874,869,863,268,320,182,478,487),
    (911,916,914,280,303,203,455,458),
    (981,1015,998,275,277,205,413,413),
    (1062,1117,1095,255,244,181,366,354),
    (1132,1200,1173,232,210,145,317,306),
    (1184,1231,1209,183,177,116,294,283),
    (1220,1245,1232,132,142,98,308,269)]
    halves=[]
    for rear in (False,True):
        chart('back' if rear else 'bib',264 if rear else 343,204 if rear else 353)
        panel=[]
        for j,(zf,zs,zb,w,d,b,t,p) in enumerate(specs):
            row=[]
            for i in range(-5,6):
                if j in [9,10] and abs(i)==5:
                    row.append(point(-1,i,j));continue
                a=i*pi/10; f=abs(i)/5;c=cos(a);s=sin(a)
                x=w*s;y=(b if rear else -d)*c
                z=mix(zs,zb if rear else zf,c)
                if j in [1,2,3,4] and not rear:
                    z=mix(zf,zs,f**7)+7*sin(a*4+.67)
                if j in [5,6,7,8,9,10,11] and abs(i)==4:
                    x*=.91
                    y+=(-1 if not rear else 1)*[17,19,23,46,54,40,9][j-5]
                if j in (6,7) and abs(i)==5:x-=np.sign(i)*10
                if j==8 and abs(i)==5:x-=np.sign(i)*23
                if j==11 and abs(i)==5:x+=np.sign(i)*36
                if j==11 and abs(i)==4:x+=np.sign(i)*24;y+=29*(1 if rear else -1)
                if j==12:
                    x*=.89;y*=.88
                    z+=8*f if not rear else 10
                if j==11 and abs(i)<4:z+=8
                if j==11:z-=14
                if j==10:z-=7
                if j in (8,9,10,11):
                    if abs(i)>=3:y*=1.067
                    if j==11 and i!=0:z+=12
                if abs(i)==5 and j in (4,5,6,7,8):x+=np.sign(i)*[9,11,10,8,6][j-4]
                if j in range(4,11):
                    x*=1-[.035,.085,.124,.15,.14,.09,.04][j-4]*f**1.6
                    if abs(i)==4 and j>6:y*=1.08
                if rear and 2<j<11:
                    y+=cos(a*8+.8*j)*7
                if j<=5 and rear and abs(i)==4:y+=16
                # The upper apron comes off his chest in a long arc.
                # Its lower edge hangs almost straight off the round belly.
                if not rear and 1<=j<=10:
                    ii=abs(i)
                    silhouette=[
                    (386,372,319,255,175,43),
                    (403,391,345,279,184,45),
                    (421,409,367,294,196,46),
                    (483,466,423,345,234,54),
                    (503,484,434,341,224,30),
                    (490,473,421,330,187,8),
                    (455,439,391,298,176,8),
                    (378,363,315,241,166,4),
                    (286,269,232,179,149),
                    (216,204,175,135,121)]
                    transverse=[
                    (100,187,254,295,310),
                    (103,194,264,305,321),
                    (104,195,265,306,322),
                    (117,212,278,313,322),
                    (115,211,274,298,296),
                    (109,199,256,267,254),
                    (105,194,250,263,251),
                    (99,184,233,230,225),
                    (86,160,216,209),
                    (72,136,186,195)]
                    x=0 if not i else np.sign(i)*transverse[j-1][ii-1]
                    y=-silhouette[j-1][ii]+(5*sin(6*a+.67) if j<=4 else 0)
                    if j in [1,2,3,4,5,6,7]:
                        z+=[-7,-7,21,-7,-49,-74,-34][j-1]*c
                        if j<=3:z+=15*f*f
                    if j<=7:
                        x*=1-[0,.035,.043,.053,.059,.05,.038,.027][j]*min(1,ii*.35)
                        if j in (3,4,5,6):y+=[6,25,21,5][j-3]*min(1,(ii/3)**2)
                        if j in (4,5,6):x*=1+.026*(1-f)
                if rear and 0<j<=11 and abs(i)<5:
                    thick=[0,24,27,34,39,44,46,52,54,48,36,13][j]
                    y+=thick*c**1.4
                    x*=1+[0,.079,.083,.083,.069,.082,.084,.078,.04,.01,.02,.02][j]
                    if j>=8 and abs(i)>=3:
                        y-=thick*c**1.4*.90
                    if j in (8,9,10) and abs(i)==4:x+=np.sign(i)*3
                if rear and f==1:k=halves[0][j][i+5][0]
                else:
                    wg=blend('hips','spine',between(z,729,900)) if z<=900 else blend('spine','chest',between(z,900,1074))
                    if j==12:wg=blend('chest','neck',.53)
                    if j>=8 and j<=11 and abs(i)>=3:
                        side='arm'+('L' if i<0 else 'R')
                        wg=blend('chest',side,[[.126,.193,.267],[.138,.218,.35],[.156,.255,.39],[.071,.172,.32]][j-8][abs(i)-3])
                    k=vert(x,y,z,wg)
                if not rear:
                    u=310+np.sign(i)*[
                     [0,57,110,151,171,179],[0,58,111,150,170,179],[0,58,111,150,170,179],
                     [0,56,109,147,169,177],[0,56,108,142,156,160],[0,50,98,132,147,158],
                     [0,43,82,119,141,153],[0,46,84,122,139,147],[0,39,78,108,127,139],
                     [0,37,74,99,118,130],[0,37,74,98,118,122],[0,32,63,91,110,119],[0,20,39,55,70,78]][j][abs(i)]
                    v=t-[0,4,2,1,0,0,0,0,0,0,0,0,0][j]-([0,0,5,8,9,10][abs(i)] if j<4 else 0)
                    if j in (10,11,12):v+=f*5
                    if j==0:v=773;u=200+abs(i)*8
                    if j==12:v=317+f*2
                else:
                    u=1250+np.sign(i)*[0,47,92,128,150,154][abs(i)]*([1,1,1,1,1,1,1,1,.96,.94,.93,.85,.54][j])
                    v=p+f**3*8
                row.append(point(k,i,([0,21,37,58,126,190,239,260,303,353,396,428,460] if not rear else [0,9,19,38,73,108,139,161,201,248,287,317,337])[j],u,v))
            panel.append(row)
        # Round out the projecting apron between the hem and sash.
        if not rear:
            arc=[]
            for i in (4,5,6):
                (k,a),(l,b)=panel[4][i],panel[5][i]
                x,y,z=(np.array(V[k])+np.array(V[l]))/2
                arc.append(point(vert(x,y-5,z,'hips'),*((a+b)/2)))
        for j in range(12):
            for i in range(10):
                if not rear and j==4 and 3<=i<=6:
                    if i in (4,5):
                        sl=slice(i-4,i-2)
                        join(panel[4][i:i+2],arc[sl])
                        join(arc[sl],panel[5][i:i+2])
                    else:
                        q=3 if i==3 else 7
                        k=4 if i==3 else 6
                        p=arc[k-4]
                        tri(panel[4][q],panel[4][k],p)
                        tri(panel[4][q],p,panel[5][q])
                        tri(panel[5][q],p,panel[5][k])
                    continue
                if rear and i in [4,5] and j in [5,6]:continue
                pts=[panel[j][i],panel[j][i+1],panel[j+1][i+1],panel[j+1][i]]
                if min(q[0] for q in pts)>=0:quad(*pts)
        halves.append(panel)
    fr,bk=halves
    def I(r):return [q[0] for q in r]
    # The saddle is shared by the two legs.
    mid=vert(0,-11,557,'hips')
    for side in [-1,1]:
        def l(a,i,j):return a[j][5+side*i][0]
        leg=[l(fr,q,0) for q in range(6)]+[l(bk,q,0) for q in reversed(range(5))]+[mid]
        trousers(side,leg)
        # axillary loop oriented from the lowest point to the front
        sleeve=[l(fr,5,8)]+[l(fr,4,j) for j in range(8,12)]+[l(fr,5,11)]+[l(bk,4,j) for j in reversed(range(8,12))]
        arms(side,sleeve)
    skull(I(fr[12]),I(bk[12]))
    return halves

def trousers(s,leg):
    part('leg')
    name='R' if s==1 else 'L'
    # Breaks in the soft trousers settle over a carved clog
    rows=[
    (0,0,0,0,0,0,0),
    (532,138,128,168,12,0,699),
    (426,141,122,144,-21,0,752),
    (371,145,127,143,-20,0,783),
    (331,147,110,126,-5,0,804),
    (292,150,126,126,3,0,827),
    (268,152,109,108,4,0,844),
    (232,151,104,111,7,0,870),
    (191,151,96,102,4,0,891),
    (153,153,102,120,-7,32,900),
    (134,154,122,183,-60,27,908),
    (103,156,131,208,-78,16,921),
    (76,157,134,219,-86,2,939),
    (61,157,139,224,-86,0,950),
    (20,157,137,221,-86,0,977),
    (0,157,126,209,-86,0,983)]
    panels=[]
    for inner in (0,1):
        chart('leg'+name+str(inner),132 if not inner else 96,207 if not inner else 168)
        rings=[]
        for j,(z,cx,rx,ry,cy,rise,t) in enumerate(rows):
            r=[]
            for i in range(7):
                # toe to heel, break on the inner side of the leg
                ind=((1+i) if not inner else (1-i))%12
                a=i*pi/6
                p=cos(a);q=sin(a)
                if j==0:k=leg[ind]
                elif inner and i in (0,6):k=panels[0][j][0 if i==0 else -1][0]
                else:
                    if j>=10:
                        p=math.copysign(abs(p)**.78,p);q=q**.72
                    if j==1 and not inner:a=i*pi/6-.16
                    xx=cx+rx*q*(1+.087*p)*(1 if not inner else -1)
                    yy=cy-ry*p
                    zz=z+p*rise
                    if j<9:
                        if j==8:zz+=17*p
                        zz+=sin(2*a+1.36*j)*[0,7,14,21,13,18,13,11,5][j]
                        xx+=7*sin(3*a+j*1.3)
                        yy+=8*sin(a*4+j)
                    else:
                        xx+=.155*(-yy-40)
                        if j in [9,10,11]:zz+=10*p*p+4*abs(q)
                        if j>=14 and i==4:zz+=23
                        if j==15 and i in (0,6):zz=5
                    wg=blend('leg'+name,'shin'+name,between(zz,500,300)) if zz>240 else blend('shin'+name,'foot'+name,between(zz,239,106))
                    if j==1:wg=blend('hips','leg'+name,.64)
                    k=vert(xx*s,yy,zz,wg)
                u=750-[85,98,99,98,78,89,69,64,53,75,113,124,125,125,120,116][j]*p
                if j<9:
                    u+=12-j*1.25
                    v=t if j else 673
                    if j<=2:u+=27*p
                    if j==8:v-=max(0,p)*33
                else:
                    v=t-([39,26,12,3,1,0,0][j-9])*max(p,0)
                    u-=18
                    if j==9:u=765-p*63
                r.append(point(k,i,[0,37,78,102,120,140,155,170,185,201,223,245,261,271,289,300][j],u,v))
            # Thin the nearly planar sections of the calf,
            # retaining the outer contour and all joint stations.
            if j==7 or (inner and j==6):r=r[::2]
            rings.append(r)
        loft(rings);panels.append(rings)
    chart('sole'+name,60,93)
    sole=panels[0][-1]+panels[1][-1][-2:0:-1]
    for i in range(1,11):
        tri(*[point(sole[j][0],sin(j*pi/6),cos(j*pi/6),720+50*sin(j*pi/6),980+2*cos(j*pi/6)) for j in [0,i,i+1]])

def arms(s,socket):
    part('sleeve')
    name='R' if s==1 else 'L'
    rows=[
    # cx,z,rx,ry, angle, weight
    (0,0,0,0,0,{}),
    (327,1064,116,132,.59,blend('chest','arm'+name,.72)),
    (362,1020,110,123,.63,blend('arm'+name,'fore'+name,.065)),
    (381,1005,121,137,.58,blend('arm'+name,'fore'+name,.11)),
    (402,972,128,138,.53,blend('arm'+name,'fore'+name,.25)),
    (417,949,119,124,.50,blend('arm'+name,'fore'+name,.41)),
    (419,943,95,105,.48,blend('arm'+name,'fore'+name,.49)),
    (446,908,105,111,.47,blend('arm'+name,'fore'+name,.67)),
    (481,861,101,107,.48,blend('arm'+name,'fore'+name,.87)),
    (524,802,79,85,.48,blend('fore'+name,'hand'+name,.1)),
    (548,766,63,69,.45,blend('fore'+name,'hand'+name,.42))]
    rings=[]
    chart('sleeve'+name,240,194)
    for j,(cx,z,r,d,ang,wg) in enumerate(rows):
        row=[]
        for i in range(11):
            a=i*pi/5
            if i==10:k=row[0][0]
            elif j==0:k=socket[i]
            else:
                h=-cos(a)*r
                x=cx+cos(ang)*h+[0,17,34,44,53,57,59,59,53,38,28][j]+max(0,-h)*[0,.28,.15,.12,.10,.10,0,0,0,0,0][j]
                y=-d*sin(a)-max(0,j-6)*4
                zz=z+sin(ang)*h+max(h,0)*[0,.34,.2,.12,.06,0,0,0,0,0,0][j]
                if j<6:
                    zz+=max(0,-h)*(.10 if j==1 else .05)
                    zz+=7*sin(2*a-j*.92)
                    x+=4*cos(3*a+j*.6)
                # Curve the outside of the shoulder up. Turn the cuff clear
                # of the elbow and keep the inner arc soft in the wave.
                f=(1-cos(a))*.5
                x+=[0,-34,-24,-37,-50,-57,-49,-32,-17,-5,0][j]*f
                zz+=[0,24,35,45,51,53,53,38,21,4,0][j]*f
                zz+=[0,6,10,17,19,21,22,12,0,0,0][j]*(1-f)
                if j==1:x-=f*22;zz+=3*f
                if j==2:zz+=3*f
                if j<=9:
                    wg=blend('arm'+name,'fore'+name,[0,.01,.026,.05,.10,.156,.222,.415,.635,.871][j])
                    if j==1:wg=blend('chest','arm'+name,.559+.164*f)
                    if j==2:wg=blend('chest','arm'+name,.865+.042*f)
                    if j==3:wg={'chest':.095,'arm'+name:.865,'fore'+name:.04}
                    if j==4:wg={'chest':.047,'arm'+name:.855,'fore'+name:.098}
                    if j==5:wg={'chest':.018,'arm'+name:.826,'fore'+name:.156}
                k=vert(s*x,y,zz,wg)
            row.append(point(k,i,[0,41,65,76,97,112,125,143,170,203,229][j]))
        rings.append(row)
    # Break the long shoulder span with a convex transition arc.
    cap=[]
    for i in range(1,10):
        a,b=rings[0][i][0],rings[1][i][0]
        x,y,z=(np.array(V[a])+np.array(V[b]))*.5
        h=math.sin(.1*i*math.pi)
        x+=12*s*h
        y+=(-1 if i<5 else 1)*17*math.sin(i*.2*math.pi)**2
        z+=12*h**2
        w=blend('chest','arm'+name,.323+.192*h)
        cap.append(point(vert(x,y,z,w),i,20))
    join(rings[0][1:10],cap);join(cap,rings[1][1:10])
    for i,j in ((0,1),(10,9)):
        mid=cap[0 if i==0 else -1]
        tri(rings[0][i],rings[0][j],mid)
        tri(rings[0][i],mid,rings[1][i])
        tri(rings[1][i],mid,rings[1][j])
    loft(rings[1:])
    hand(s,name,[q[0] for q in rings[-1][:-1]])
def hand(s,name,wrist):
    part('hand')
    start=len(V)
    bone='hand'+name
    chart('palm'+name,134,74)
    rings=[]
    # Wrist into the four knuckles, thumb emerges from the radial edge.
    for j,(cx,yc,z,rad,wid) in enumerate([(0,0,0,0,0),(570,-24,734,66,90),(589,-27,691,64,99),(610,-25,660,57,96)]):
        row=[]
        for i in range(11):
            a=i*pi/5
            if i==10:k=row[0][0]
            elif j==0:k=wrist[i]
            else:
                x=-cos(a)*rad
                y=-sin(a)*wid
                if j==3:
                    x=rad*(-1 if i<=2 or i>=8 else 1)*.88
                    if i in [2,3,7,8]:x*=.67
                    y=wid*[0,-.5,-.94,-.94,-.5,0,.5,.94,.94,.5][i]
                zz=z+x*.47+y*.086
                k=vert(s*(cx+x*.89+24-j*4),yc+y,zz,blend('fore'+name,bone,.82 if j==1 else 1))
            row.append(point(k,i,j))
        rings.append(row)
    for j in range(3):
        for i in range(10):
            if j in (1,2) and i in [1,2]:continue
            quad(rings[j][i],rings[j][i+1],rings[j+1][i+1],rings[j+1][i])
    R=[[a[0] for a in r] for r in rings]
    # close thumb port before the fingers
    x0=vert(580*s,-107,634,bone)
    y0=vert(611*s,-129,659,bone)
    chart("web"+name,32,23)
    quad(point(R[3][1],1,3),point(x0,1,4),point(y0,2,4),point(R[3][2],2,3))
    tri(point(R[3][2],2,3),point(y0,2,4),point(R[3][3],3,3))
    port=[R[1][1],R[1][2],R[1][3],R[2][3],R[3][3],y0,x0,R[3][1],R[2][1]]
    chart('thumb'+name,83,67)
    prev=[point(k,i/len(port),0) for i,k in enumerate(port+port[:1])]
    for j,(xx,yy,zz,rad) in enumerate([(544,-135,685,39),(527,-164,643,33),(523,-161,615,22)]):
        q=[]
        for i in range(6):
            a=i*pi/3-.68
            k=vert((xx+14+rad*sin(a))*s, yy-rad*cos(a)*.56-rad*sin(a)*.22,zz+cos(a)*rad*.85-.22*sin(a)*rad,bone)
            q.append(point(k,i/6,j+1))
        q.append(point(q[0][0],1,j+1))
        join(prev,q);prev=q
    tip=vert(539*s,-155,603,bone)
    for i in range(6):tri(q[i],q[i+1],point(tip,.5,3.7))

    # map each curl to its own small region in atlas
    for j,(a,b,c,d) in enumerate([(2,3,4,1),(1,4,5,0),(0,5,6,9),(9,6,7,8)]):
        chart('digit'+name+str(j),62,52)
        last=[point(R[3][i],u/4,0) for u,i in enumerate([a,b,c,d,a])]
        for l,(cx,z,r,w) in enumerate([(647,621,35,21),(657,582,29,19),(649,558,19,16)]):
            row=[]
            for i in range(4):
                x=cx+6+r*[-1,1,1,-1][i]*[1,.87,.59][l]+[0,6,2,-7][j]
                y=-25+(j-1.5)*(48-l*1.15)+w*[-1,-1,1,1][i]
                zz=z-r*[-1,1,1,-1][i]*[-.17,.27,.74][l]+[3,-4,7,21][j]
                row.append(point(vert(x*s,y,zz,bone),i/4,l+1))
            row.append(point(row[0][0],1,l+1))
            join(last,row);last=row
        tip=vert(s*(634+[0,6,2,-7][j]),-25+(j-1.5)*44,550+[3,-4,7,21][j],bone)
        for i in range(4):tri(row[i],row[i+1],point(tip,.5,3.72))
    # Relax the palm inward around the forearm axis. Rotate in the
    # local right-hand frame, fading at the wrist.
    axis=np.array([.5,0,-.866025404])
    origin=np.array([582,-22,754])
    for k in range(start,len(V)):
        d=np.array(V[k])*[s,1,1]-origin
        alpha=.46*between(np.dot(d,axis),-18,81)
        q=d*cos(alpha)+np.cross(axis,d)*sin(alpha)+axis*np.dot(axis,d)*(1-cos(alpha))
        q+=origin+[7*alpha,-20*alpha,0]
        V[k]=list(q*[s,1,1])

def bow(back):
    part('bow')
    # woven through an eight-vertex opening at the small of the back.
    # The two lobes and trailing ties share the four sides of the knot.
    w=blend('hips','spine',.72)
    idx=[(4,5),(5,5),(6,5),(6,6),(6,7),(5,7),(4,7),(4,6)]
    base=[back[j][i][0] for i,j in idx]
    R=[base]
    for y,rx,rz in [(225,47,38),(275,46,43),(296,36,35)]:
        row=[]
        for i,j in idx:
            row.append(vert((i-5)*rx,y-(5 if i!=5 and j!=6 else 0),854+(j-6)*rz,w))
        R.append(row)
    chart('knot',132,51)
    for j in range(3):
        for i in range(8):
            if j==1 and i not in (4,5):continue
            def p(a,b):
                return point(R[a][b%8],b,a,1251+(idx[b%8][0]-5)*18,504+(6-idx[b%8][1])*23)
            quad(p(j,i),p(j,i+1),p(j+1,i+1),p(j+1,i))
    chart('knotTop',48,48)
    top=vert(0,302,854,w)
    def sp(i):
        x,z=idx[i%8]
        return point(R[3][i%8],x,z,1251+(x-5)*17,504+(6-z)*23)
    for i in range(8):tri(sp(i),sp(i+1),point(top,5,6,1251,504))
    for s in (-1,1):
        chart('loop'+str(s),137,68)
        ids=[(2,2),(2,3),(2,4),(1,4),(1,3),(1,2)] if s==1 else [(2,0),(2,7),(2,6),(1,6),(1,7),(1,0)]
        rows=[[point(R[j][i],q,0,1250+s*20,506+[19,0,-19,-19,0,19,19][q]) for q,(j,i) in enumerate(ids+ids[:1])]]
        for j,(cx,yc,z,ry,rz) in enumerate([(85,250,873,29,45),(141,231,880,42,71),(176,204,868,37,65),(191,196,869,23,46)]):
            row=[]
            for i in range(6):
                k=vert(s*(cx+[-5,2,1,-6,1,-8][i]),yc+ry*[.91,.61,.91,-.76,-1,-.76][i],z+rz*[-.93,0,1,.86,0,-.96][i]+4*s,w)
                row.append(point(k,i,j+1,1250+s*[35,71,89,96][j],510+[1,0,-1,-.85,0,.85][i]*[20,34,35,31][j]))
            row.append(point(row[0][0],6,j+1,*row[0][1][2:]))
            rows.append(row)
        loft(rows)
        quad(row[0],row[1],point(row[4][0],.92,4.6,*row[4][1][2:]),point(row[5][0],0,4.6,*row[5][1][2:]))
        quad(row[1],row[2],point(row[3][0],2,4.6,*row[3][1][2:]),point(row[4][0],.92,4.6,*row[4][1][2:]))
        chart('tie'+str(s),105,125)
        ii=2 if s==1 else 0
        ids=[(2,1),(2,ii),(1,ii),(1,1)]
        prev=[point(R[j][i],q,0,1251+s*[10,24,24,10,10][q],536) for q,(j,i) in enumerate(ids+ids[:1])]
        for j,(cx,yc,z,rx) in enumerate([(38,263,774,27),(85,253,678,57),(108,235,565,76)]):
            row=[]
            for i in range(4):
                x=cx+rx*[-1,1,1,-1][i]
                y=yc+[21,13,-10,-9][i]-(x/160)**2*30
                zz=z+([10,24,25,10][i] if j<2 else [-26,32,31,-26][i])+13*s
                k=vert(x*s,y,zz,w)
                row.append(point(k,i,j+1,1250+s*[[16,46],[18,76],[19,94]][j][int(i in [1,2])],[565,622,694][j]-(26 if i in [1,2] and j==2 else 0)))
            row.append(point(row[0][0],4,j+1,*row[0][1][2:]))
            join(prev,row);prev=row
        quad(row[0],row[1],point(row[2][0],1,3.2,*row[2][1][2:]),point(row[3][0],0,3.2,*row[3][1][2:]))
def build():
    _,b=core()
    bow(b)
    print(labels,len(V),len(T),sum(x*y for x,y in charts.values()))
    # Round the arms out to rest softly alongside the curved apron.
    for a,group,_ in labels:
        if a not in ('hand','sleeve'):continue
        stop=next(b for _,b,_ in labels if b>group)
        for k in range(group,stop):
            x,y,z=V[k]
            t=1. if a=='hand' else between(abs(x)*.5-.866*z,-770,-375)
            V[k]=[x+np.sign(x)*33*t, y, z+22*t]
    # The knot and loops ride with the soft back under the belt.
    for pt in V[labels[-1][1]:]:
        pt[1]+=46
    # Relabel only vertices actually used.
    used=sorted(set(i for ids,n,c in T for i in ids))
    remap={k:i for i,k in enumerate(used)}
    return np.array([V[i] for i in used])*.001,[W[i] for i in used],[(tuple(remap[i] for i in ids),n,c) for ids,n,c in T]
