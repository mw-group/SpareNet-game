"""Olle. Draft rings are in millimetres, Blender space. Shared edges at each branch."""
import numpy as np, math
from math import sin,cos,pi,sqrt
V=[]; W=[]; F=[]; S={}; default='frame'
def vertex(p,w):
    V.append(np.array(p,float))
    W.append(({w:1} if isinstance(w,str) else {k:v for k,v in w.items() if v>.00001}))
    return len(V)-1
def blend(a,b,t):return {a:1-t,b:t}
def chart(name,w,h):
    key=(name,len(S));S[key]=(w,h);return key
def face(key,ids,uv):
    if len(ids)==4:
        # split across short diagonal
        a,b,c,d=[V[i] for i in ids]
        if np.linalg.norm(a-c)>np.linalg.norm(b-d)*1.02:
            ids=ids[1:]+ids[:1];uv=uv[1:]+uv[:1]
    for j in range(1,len(ids)-1):
        F.append((key,[ids[0],ids[j],ids[j+1]],[uv[0],uv[j],uv[j+1]]))
def sew(key,a,b,y,z,cut=0,skip=(),loop=True):
    n=len(a);m=n if loop else n-1
    assert n==len(b)
    for j in range(m):
        k=(j+cut)%n;l=(k+1)%n
        if k in skip:continue
        face(key,[a[k],a[l],b[l],b[k]],[(j/m,y),((j+1)/m,y),((j+1)/m,z),(j/m,z)])
def bands(key,rows,coords=None,**kw):
    if coords is None:coords=np.linspace(0,1,len(rows))
    for i in range(len(rows)-1):sew(key,*rows[i:i+2],*coords[i:i+2],**kw)
def cap(r,name='end',size=21,uv=None):
    if uv is None:uv=[(.5+.5*cos(2*pi*j/len(r)),.5+.5*sin(2*pi*j/len(r))) for j in range(len(r))]
    k=chart(name,*(size if type(size)==tuple else (size,size)))
    face(k,r,uv)
def tube(p,A,B,w,n,shape=1):
    def power(x):return math.copysign(abs(x)**shape,x)
    return [vertex(np.array(p)+np.array(A)*power(cos(2*pi*j/n))+np.array(B)*power(sin(2*pi*j/n)),w) for j in range(n)]
def lean(x,y,z,r,s,angle,w,sign,n=12,shape=1):
    t=angle*pi/180
    return tube((sign*x,y,z),(-sign*r,0,0),(0,-s*sin(t),s*cos(t)),w,n,shape)
def body():
    # Sections along the spine. Crown of speed hump grows from the back panel
    T=[];key=chart('suit',300,244)
    for i,(y,z,r,d,tilt,sp,hump) in enumerate([
        (364,961,201,143,13,0,0),(341,1039,176,146,25,.14,0),
        (307,1074,158,123,36,.35,0),(277,1095,159,115,42,.62,0),
        (249,1116,147,107,47,.82,0),(201,1153,149,113,50,1,0),
        (144,1200,171,125,50,1,14),(84,1252,190,136,49,1,46),
        (24,1302,206,138,47,1,62),(-41,1347,185,118,43,1,48),
        (-75,1373,111,92,37,1,7),(-97,1397,79,76,31,1,0)]):
        t=tilt*pi/180
        row=[]
        for j in range(16):
            a=j*pi/8
            side='R' if j<8 else 'L'
            h=hump*[1,.83,.14,0,0,0,0,0,0][abs(j-8)]
            x=r*sin(a);dep=-d*cos(a)+h
            yy=y+dep*cos(t);zz=z+dep*sin(t)
            w=blend('hips','spine',sp)
            if i==0:
                x,yy,zz=[(0,243,948),(79,231,985),(139,249,1014),(184,291,1016),(202,360,985),(193,424,949),(157,467,915),(86,479,891),(0,480,892)][min(j,16-j)]
                if side=='L':x=-x
                w=blend('hips','thigh'+side,.52*sin(a)**2)
            if i==1 and j not in (0,8):w={'hips':.86-.21*sin(a)**2,'spine':.14,'thigh'+side:.21*sin(a)**2}
            if 6<=i<=9 and abs(abs(j-8)-4)<=1:
                w=blend('spine','arm'+side, [.12,.32,.42,.24][i-6])
            if i==11:w=blend('spine','head',.42)
            row.append(vertex((x,yy,zz),w))
        T.append(row)
        if i:sew(key,T[-2],T[-1],(i-1)/11,i/11,skip=[3,4,11,12] if 6<i<=9 else [])
    crotch=[vertex((0,y,z),'hips') for y,z in [(441,866),(365,853),(273,876)]]
    for s,side in [(1,'R'),(-1,'L')]:
        socket=[T[0][j*s] for j in range(9)]+crotch
        leg(socket[-2:]+socket[:-2],s,side)
        socket=[T[i][3*s] for i in (6,7,8,9)]+[T[9][4*s]]+[T[i][5*s] for i in (9,8,7,6)]+[T[6][4*s]]
        arm(socket,s,side)
    for j in range(6,11):
        V[T[0][j]]+=np.array([0,17,-12])
        V[T[1][j]]+=np.array([0,8,-15])
    head(T[-1])
def leg(root,s,side):
    # Upper thigh to articulate knee and calf. Turn the section normals through the flexion
    # from +z (upper thigh) to -y (shin). Inner hamstring is compressed.
    a,b='thigh'+side,'shin'+side
    rows=[root];key=chart('legs',174,338)
    for i,(x,y,z,r,d,t,f) in enumerate([
        (164,192,915,99,95,4,-.87),(196,122,901,92,89,-5,-1),
        (222,48,881,83,84,-7,0),(241,-19,866,85,86,4,.12),
        (251,-56,848,90,101,33,.4),(253,-59,818,88,104,70,.6),
        (250,-35,782,82,91,102,.84),(244,-1,747,72,74,122,.97),
        (236,49,689,72,77,126,1),(231,72,655,75,80,124,1),
        (221,121,588,65,71,121,1),(211,174,519,56,64,119,1)]):
        w=blend('hips',a,-f) if f<0 else blend(a,b,f)
        row=lean(x,y,z,r,d,t,w,s)
        for j,k in enumerate(row):
            # Inner crease behind knee
            if 3<=i<=7 and j in (8,9,10):
                V[k][1:]=np.array([(34,819),(22,808),(22,799),(28,791),(42,778)][i-3]) if j==9 else .53*V[k][1:]+.47*np.array([(34,819),(22,808),(22,799),(28,791),(42,778)][i-3])
        rows.append(row)
    del rows[2]
    bands(key,rows,[0,.123,.341,.41,.49,.565,.637,.695,.771,.815,.909,1])
    # boots, horizontal sections with heel and flared toe, j3 faces forward
    rows=rows[-1:]
    for y,z,r,d,sh in [(191,487,59,88,.85),(174,461,63,123,.72),(171,429,65,132,.66),(172,409,64,128,.68)]:
        row=lean(209,y,z,r,d,90,b,s,shape=sh)
        for j,k in enumerate(row):
            if V[k][1]<125:V[k][0]+=s*(125-V[k][1])*.19
            V[k][2]+=max(0,115-V[k][1])*.12
        rows.append(row)
    bands(chart('boot',166,63),rows,[0,.35,.66,.85,1])
    cap(rows[-1],'sole',(45,70))
def arm(socket,s,side):
    a,b='arm'+side,'fore'+side
    key=chart('arms',155,247)
    # socket j0 anterior low, j4 upper, j6 posterior, j9 under. 
    rows=[socket]
    for i,(p,r,f) in enumerate([
        ((207,-23,1322),101,-.68),
        ((251,-53,1295),95,-.96),
        ((287,-87,1244),81,0),
        ((319,-114,1192),71,0),
        ((355,-143,1137),70,.12),
        ((366,-170,1099),72,.43),
        ((368,-203,1080),75,.76),
        ((361,-243,1064),78,.96),
        ((345,-311,1036),65,1),
        ((337,-350,1019),55,1),
        ((334,-365,1011),48,1)]):
        w=blend('spine',a,-f) if f<0 else blend(a,b,f)
        p=np.array(p)*[s,1,1]
        # parallel transport, local up initially toward neck and then away from elbow 
        u,v=arm_basis(i)
        row=tube(p,u*[s,1,1]*r,v*[s,1,1]*r,w,10)
        rows.append(row)
    del rows[4]
    bands(key,rows,[0,.1,.18,.29,.49,.55,.626,.716,.848,.94,1])
    hand(rows[-1],s,b)
def arm_basis(i):
    # j=4 points toward neck at socket. increasing j turns from anterior to superior to posterior
    D=np.array([[1,-.3,-.22],[.80,-.51,-.51],[.59,-.45,-.76],[.54,-.42,-.78],[.41,-.48,-.78],[.16,-.69,-.68],[.01,-.87,-.51],[-.16,-.91,-.39],[-.16,-.91,-.39],[-.16,-.91,-.39],[-.1,-.96,-.25]][i])
    D/=np.linalg.norm(D)
    # j4 up and toward front (-y +z) to +x by elbow
    up=np.array([[.1,-.74,.7],[.5,-.61,.6],[.6,-.45,.7],[.62,-.24,.7],[.69,-.17,.7],[.74,-.06,.7],[.76,0,.67],[.79,0,.63],[.82,0,.57],[.84,0,.5],[.81,0,.59]][i])
    up-=D*(up@D);up/=np.linalg.norm(up)
    back=np.cross(D,up)*-1
    t=-.8*pi
    return up*cos(t)+back*sin(t),-up*sin(t)+back*cos(t)
def hand(wrist,s,b):
    # Knuckle and finger pads on a continuous curled glove
    key=chart('glove',114,117)
    prev=wrist
    for i,(y,z,r,h,t,v) in enumerate([(-398,1003,58,40,8,.16),(-438,1000,61,33,25,.33),(-462,986,60,28,61,.52),(-474,965,58,24,92,.68),(-467,939,54,20,130,.85),(-446,929,51,14,162,1)]):
        ids=[]
        for j in range(10):
            x=[-1,-.92,-.48,0,.48,.92,1,.58,0,-.61][j]
            q=[-.09,.53,.93,1,.94,.6,-.13,-.81,-1,-.88][j]
            a=t*pi/180
            p=[s*(329+x*r),y-h*q*sin(a)+x*x*5,z+h*q*cos(a)-x*3]
            if i<3 and j in (0,9):
                p[0]-=s*[3,9,3][i]
                p[2]-=[9,14,4][i]
            ids.append(vertex(p,b))
        low=[0,.16,.33,.52,.68,.85][i]
        if i in (2,3):
            sew(key,prev,ids,low,v,skip=[1,2,3,4])
            for j in range(1,5):
                f=[prev[j],prev[j+1],ids[j+1],ids[j]]
                uv=[(j/10,low),((j+1)/10,low),((j+1)/10,v),(j/10,v)]
                bump=[0,-4,5] if i==2 else [0,-5,1]
                m=vertex(np.mean([V[l] for l in f],axis=0)+bump,b)
                for n in range(4):
                    face(key,[m,f[n],f[(n+1)%4]],[((j+.5)/10,(low+v)*.5),uv[n],uv[(n+1)%4]])
        else:sew(key,prev,ids,low,v)
        prev=ids
    cap(prev,'rubber',(37,14))
def head(neck):
    # Nested rim of the face opening, full skull continuous into the neck gaiter
    H=[neck]
    k=chart('helmet',390,184)
    # height, half breadth, center Y, face depth, rear depth, lift front corners
    specs=[
        (1415,80,-133,86,79,-13),(1431,113,-169,146,120,-26),
        (1451,134,-193,182,137,-27),(1475,143,-199,190,146,-13),
        (1512,153,-198,179,154,-7),(1565,157,-197,180,153,0),
        (1611,151,-199,177,146,12),(1661,131,-201,140,128,3),
        (1698,91,-201,95,92,0),(1716,46,-201,47,46,0)]
    for i,(z,r,y,f,b,d) in enumerate(specs):
        ring=[]
        for j in range(16):
            n=min(j,16-j);a=j*pi/8
            X=r*sin(a);Y=y-(f if n<4 else b)*cos(a);Z=z+d*max(0,cos(a))
            # visor has a pointed chin, broad opening, angled temples
            if n<=3 and 2<=i<=7:
                X,Y,Z=[
                    [(0,-382,1398),(55,-369,1409),(93,-326,1426),(122,-268,1443)],
                    [(0,-396,1445),(50,-379,1449),(94,-334,1461),(134,-280,1486)],
                    [(0,-377,1496),(57,-350,1500),(103,-324,1511),(144,-291,1518)],
                    [(0,-380,1560),(62,-360,1560),(105,-326,1564),(146,-290,1570)],
                    [(0,-381,1621),(53,-370,1620),(101,-344,1617),(137,-300,1606)],
                    [(0,-344,1664),(49,-332,1661),(91,-306,1656),(120,-265,1650)]][i-2][n]
                if j>8:X=-X
            w=blend('spine','head',.74) if i==0 else 'head'
            ring.append(vertex((X,Y,Z),w))
        H.append(ring)
        if i<2:
            if i==0:ng=chart('neck',156,43)
            sew(ng,H[-2],ring,i/2,(i+1)/2)
        else:
            sew(k,H[-2],ring,(i-2)/8,(i-1)/8,skip=[13,14,15,0,1,2] if 4<=i<=6 else [])
    cap(H[-1],'helmetTop',45)
    # perimeter from chin towards right
    rim=[H[4][i] for i in range(-3,4)]+[H[i][3] for i in (5,6)]+[H[7][i] for i in range(3,-4,-1)]+[H[i][-3] for i in (6,5)]
    # inset leather binding and cheek pads
    outer=[];inner=[]
    for j,a in enumerate(rim):
        x,y,z=V[a]
        outer.append(vertex([x*.95,y+11,1533+(z-1533)*.92],'head'))
        inner.append(vertex([x*.83,y+28,1533+(z-1533)*.86],'head'))
    for idx in (0,6):V[inner[idx]][:]=[(-1 if idx==0 else 1)*104,-273,1461]
    bands(chart('lining',278,39),[rim,outer,inner],[0,.38,1])
    # shaped face grid
    rs=[]
    for i,(z,xs,ys) in enumerate([
        (1461,[0,19,37,54,73],[-337,-336,-327,-316,-297]),
        (1476,[0,19,39,58,83],[-348,-345,-337,-323,-291]),
        (1496,[0,20,41,66,92],[-350,-347,-343,-330,-285]),
        (1506,[0,16,39,67,95],[-364,-349,-345,-332,-284]),
        (1517,[0,14,39,68,97],[-357,-345,-343,-331,-283]),
        (1540,[0,19,41,69,98],[-349,-342,-339,-327,-282]),
        (1560,[0,23,46,71,98],[-354,-349,-344,-331,-283]),
        (1580,[0,24,48,71,96],[-354,-350,-342,-330,-284]),
        (1597,[0,22,45,68,88],[-349,-346,-339,-324,-288])]):
        row=[]
        for j in range(-4,5):
            n=abs(j)
            row.append(vertex((np.sign(j)*xs[n],ys[n],z+(max(0,n-2)**2*(1.8 if i==0 else -1.1 if i==8 else 0))),'head'))
        rs.append(row)
    bands(chart('face',200,163),rs,[0,.105,.245,.32,.40,.565,.71,.855,1],loop=False)
    edge=rs[0]+[r[-1] for r in rs[1:-1]]+rs[-1][::-1]+[r[0] for r in rs[-2:0:-1]]
    k=chart('pads',223,29)
    for i in range(18):
        # corners at 0,6,9,15 in inner map to 0,8,16,24 
        def rem(u):
            return int(round(np.interp(u,[0,6,9,15,18],[0,8,16,24,32])))
        l,m=rem(i),rem(i+1)
        ids=[inner[i],inner[(i+1)%18]]+[edge[j%32] for j in range(m,l-1,-1)]
        uv=[(l/32,0),(m/32,0)]+[(j/32,1) for j in range(m,l-1,-1)]
        for j in range(len(ids)-2):
            if j==0:ii=[0,1,2+((m-l)//2)]
            elif j<=(m-l)//2:ii=[1,j+1,j+2]
            else:ii=[0,j+1,j+2]
            face(k,[ids[q] for q in ii],[uv[q] for q in ii])
    crest()
    fringe()
def crest():
    # single swept, serrated comb with bevel
    rows=[]
    for y,z,yy,zz,r in [(-363,1631,-371,1646,15),(-308,1681,-294,1718,22),(-265,1706,-216,1749,24),(-232,1713,-223,1735,24),(-183,1715,-126,1752.44140625,24),(-146,1707,-149,1736,23),(-110,1690,-57,1723,21),(-81,1666,-76,1705,20),(-64,1632,-22,1670,16),(-49,1592,-13,1611,14)]:
        rows.append([vertex((q*r,y+(yy-y)*h,z+(zz-z)*h),'head') for q,h in [(-1,0),(-.55,.86),(0,1),(.55,.86),(1,0)]])
    bands(chart('crest',62,181),rows,loop=False)
    for r in (rows[0],rows[-1]):cap(r,'copper',12)
def fringe():
    # curved locks falling across the brow
    for points in [
        [(19,-363,1618,19),(12,-378,1598,22),(-5,-379,1577,17),(-6,-372,1553,2)],
        [(-23,-361,1617,19),(-31,-378,1595,21),(-55,-379,1583,19),(-77,-366,1569,12),(-82,-354,1552,1)],
        [(-66,-343,1612,19),(-75,-360,1592,19),(-101,-359,1596,14),(-119,-352,1611,1)],
        [(61,-348,1614,18),(70,-363,1597,18),(88,-344,1576,12),(88,-329,1557,1)]]:
        rows=[]
        for i,(x,y,z,r) in enumerate(points[:-1]):
            X,Y,Z,_=points[i+1];xx,yy,zz,_=points[max(i-1,0)]
            t=math.atan2(Z-zz,X-xx) if i else -pi/2
            rows.append(tube((x,y,z),(-r*sin(t),0,r*cos(t)),(0,-r*.69,0),'head',6))
        key=chart('hair',52,60)
        bands(key,rows,np.linspace(0,.75,len(rows)))
        tip=vertex(points[-1][:3],'head')
        for j in range(6):face(key,[rows[-1][j],rows[-1][(j+1)%6],tip],[(j/6,.75),((j+1)/6,.75),((j+.5)/6,1)])
def relax():
    from collections import defaultdict
    near=defaultdict(set);alpha={}
    for (name,i),ids,uv in F:
        for j,(u,v) in zip(ids,uv):
            if name in ('suit','legs','boot','arms'):
                near[j].update(set(ids)-{j})
                a={'suit':.28 if v<.32 or v>.52 else .06,'legs':.25 if v<.24 else .14,'arms':.27 if v<.3 else .1,'boot':.24 if v<.72 else .05}[name]
                alpha[j]=max(a,alpha.get(j,0))
    for _ in range(3):
        vs=np.array(V)
        for j,nn in near.items():
            V[j]=vs[j]+alpha[j]*(vs[list(nn)].mean(axis=0)-vs[j])
def bike():
    # tank, side rails, gearbox, seat and tail swept in a single hull
    rows=[]
    for y,zt,w,r,h,zb,d in [
        (-441,948,71,87,863,779,59),(-386,984,105,118,818,666,81),
        (-298,1017,135,146,776,463,104),(-219,1033,147,159,757,362,130),
        (-86,1034,151,157,730,339,146),(32,991,135,143,703,338,148),
        (123,907,108,121,697,358,137),(181,873,88,97,720,477,114),
        (241,858,81,90,743,622,83),(329,867,87,94,769,733,69),
        (456,884,103,111,803,774,80),(536,924,103,112,834,802,75),
        (652,978,92,98,894,848,76),(812,1012,78,86,941,904,61),
        (939,1031,66,73,985,965,52),(964,1022,60,65,994,981,50)]:
        points=[(0,zt),(w*.74,zt-min(19,(zt-h)*.2)),(w,zt-(zt-h)*.46),(r,h),(d,zb+(h-zb)*.16),(d*.74,zb)]
        rows.append([vertex((x,y,z),'frame') for x,z in points+[(-x,z) for x,z in points[:0:-1]]])
    bands(chart('hull',296,353),rows,[0,.046,.114,.179,.27,.35,.423,.485,.546,.604,.688,.749,.82,.91,.98,1])
    cap(rows[0],'rubber',39);cap(rows[-1],'rubber',(41,18))
    # fork fairing
    rows=[]
    for y,zt,w,h,zb in [(-949,947,70,918,885),(-878,1016,125,927,841),(-789,1068,154,928,807),(-696,1117,161,951,784),(-603,1114,151,948,779),(-542,1069,133,913,790),(-478,1007,99,913,848)]:
        pts=[(0,zt),(.7*w,zt-.2*(zt-h)),(w*.94,zt-.65*(zt-h)),(w,h),(w*.82,zb+.22*(h-zb)),(w*.46,zb)]
        if y==-949:pts=[(0,971),(12,962),(18,947),(23,915),(25,895),(16,878)]
        if y==-878:pts=[(0,1016),(88,995),(115,976),(128,933),(107,862),(61,841)]
        rows.append([vertex((x,y,z),'fork') for x,z in pts+[(-x,z) for x,z in pts[:0:-1]]])
    bands(chart('nose',256,163),rows);cap(rows[0],'noseend',(41,21));cap(rows[-1],'dash',(75,51))
    # Lenses use a subset of the fairing skin. Never a second surface over the paint.
    # bubble screen
    rows=[]
    for y,z,r,dy,dz in [(-729,1096,116,34,-31),(-660,1214,122,37,-33),(-539,1280,89,19,-19)]:
        rows.append([vertex((r*t,y+dy*t*t,z+dz*t*t),'fork') for t in [-1,-.59,0,.59,1]])
    panel('screen',rows,[0,8.5,-6],(106,96))
    # front arch
    rows=[]
    for y,z,r in [(-1030.7617,621,51),(-960,697,67),(-848,737,75),(-725,744,86),(-608,712,85),(-539,665,63)]:
        rows.append([vertex((r*t,y,z-39*abs(t)**2.8),'fork') for t in [-1,-.48,.48,1]])
    panel('mudguard',rows,[0,0,-13],(64,142))
    for s in [1,-1]:
        # sculpted side panels. Soft top ridge feeding into a sharp trailing edge
        poly=[(-585,870,159),(-444,905,194),(-236,931,182),(-147,892,168),(-159,798,183),(-96,750,178),(11,729,162),(-48,643,183),(-156,596,187),(-184,474,165),(-261,405,148),(-367,503,158),(-434,663,181),(-503,788,182)]
        rows=[]
        for o,r in [(-32,.95),(0,1),(14,.915)]:
            rows.append([vertex((s*(x+o),-308+(y+308)*r,711+(z-711)*r),'frame') for y,z,x in poly])
        bands(chart('edge',296,25),rows,[0,.57,1])
        for r,z,name,sz in [(rows[0],139,'under',79),(rows[-1],237,'wing',196)]:
            key=chart(name,sz,int(sz*.95))
            mid=vertex((z*s,-334,742),'frame')
            for j in range(len(r)):
                ids=[mid,r[j],r[(j+1)%len(r)]]
                face(key,ids,[((V[i][1]+588)/604,(V[i][2]-400)/536) for i in ids])
        # Fork tubes, cast swing arms, bar grips
        rows=[tube((s*111,-740+290*f,330+670*f),(s*r,0,0),(0,-.92*r,.4*r),'fork',7) for f,r in [(-.033,35),(.058,35),(.08,29),(.54,29),(.569,41),(.87,41)]]
        bands(chart('fork',66,181),rows,[0,.102,.14,.64,.68,1])
        cap(rows[0],'axle')
        rows=[tube((s*x,y,z),(s*w,0,0),(0,d*.34,d),'frame',6,.69) for x,y,z,w,d in [(103,128,535,34,62),(104,228,479,33,60),(126,659,350,34,47),(126,724,330,34,38)]]
        bands(chart('swing',87,162),rows,[0,.22,.88,1]);cap(rows[-1],'axle')
        rows=[tube((x*s,y,z),(0,r,0),(0,0,r),'fork',6) for x,y,z,r in [(80,-490,972,21),(178,-468,991,21),(260,-438,977,22),(284,-421,958,18),(391,-412,959,18),(413,-409,959,23)]]
        bands(chart('bar',40,99),rows,[0,.29,.52,.61,.934,1]);cap(rows[-1],'axle',16)
        rows=[tube((s*x,y,z),(s*r,-3,-r*.79),(0,r,0),'fork',4) for x,y,z,r in [(214,-459,991,14),(321,-485,1116,14),(369,-469,1151,19)]]
        bands(chart('stem',22,54),rows)
        rows=[]
        for x,y,z,r,h in [(339,-472,1139,17,22),(379,-472,1154,28,40),(452,-458,1172,24,34),(475.09765,-451,1191,10,16)]:
            rows.append(tube((s*x,y,z),(0,r,0),(0,0,h),'fork',6,.72))
        bands(chart('mirror',72,66),rows,[0,.28,.82,1]);cap(rows[0],'rubber',15);cap(rows[-1],'mint',12)
        rows=[tube((s*x,232,398),(0,29,0),(0,0,15),'frame',4,.62) for x in [117,268]]
        bands(chart('peg',24,28),rows);cap(rows[-1],'axle',13)
    # Satin steel exhaust, one flared bell
    rows=[]
    for x,y,z,r in [(119,-221,371,28),(142,-177,320.115625,30),(150,111,320.115625,30),(175,304,361,32),(193,396,391,58),(216,839,505,61),(220,911,521,57),(221,953,530,44),(225,963,533,31)]:
        rows.append(tube((x,y,z),(r,0,0),(0,-.24*r,.97*r),'frame',8))
    bands(chart('pipe',129,272),rows,[0,.071,.28,.45,.53,.855,.91,.956,1])
    cap(rows[-1],'exhaust',41)
    # plate stays and number board
    rows=[tube((0,y,z),(r,0,0),(0,-d,-.54*d),'frame',4,.6) for y,z,r,d in [(782,935,38,26),(877,814,25,19),(971,677,25,19)]]
    bands(chart('stem',27,85),rows)
    ids=[vertex((x,1010.51094-(z-676)*.54,z),'frame') for x,z in [(-85,753),(85,753),(85,607),(73,596),(-73,596),(-85,607)]]
    under=[vertex(V[j]+[0,-10,-5],'frame') for j in ids]
    cap(under,'plateBack',42);sew(chart('stem',130,9),ids,under,0,1)
    cap(ids,'plate',75,[((V[i][0]+85)/170,(V[i][2]-596)/157) for i in ids])
def panel(name,rows,d,size):
    back=[[vertex(V[i]+d,'fork') for i in r] for r in rows]
    bands(chart(name,*size),rows,loop=False)
    bands(chart(name+'Back',int(size[0]*.69),int(size[1]*.69)),back,loop=False)
    def boundary(g):
        return g[0]+[r[-1] for r in g[1:-1]]+g[-1][::-1]+[r[0] for r in g[-2:0:-1]]
    sew(chart(name+'Lip',195,9),boundary(rows),boundary(back),0,1)
def soften():
    # Heat diffusion near branch joints, limited to the upper arms and pelvis
    from collections import defaultdict
    adj=defaultdict(set);radius={}
    for (name,_),f,uv in F:
        if name not in ('suit','legs','arms'):continue
        for j,(u,v) in zip(f,uv):
            adj[j].update(set(f)-{j})
            a=.53 if name=='suit' and v<.24 else .46 if name=='legs' and v<.28 else .21 if name=='arms' and v<.31 else .1
            radius[j]=max(a,radius.get(j,0))
    for _ in range(3):
        ws=W.copy()
        for j,r in radius.items():
            weights=defaultdict(float)
            for i in adj[j]|{j}:
                for b,w in ws[i].items():weights[b]+=w*(1-r if i==j else r/len(adj[j]))
            vals=sorted([(w,b) for b,w in weights.items() if w>.009],reverse=True)[:4]
            W[j]={b:w/sum(p[0] for p in vals) for w,b in vals}
