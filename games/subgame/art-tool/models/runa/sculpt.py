"""Pattern cutting and modelling in millimetres. Every border is sewn with shared indices."""
import numpy as np, math
from math import pi,cos,sin,sqrt
from collections import Counter
P=[];W=[];F=[];U=[];T=[];A=[]
def point(p,w='head'):
    P.append(np.array(p,dtype=float))
    W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def face(tag,a,u,aux=None):
    if aux is None:aux=[[] for _ in a]
    if len(a)==4:
        diag=lambda j:np.linalg.norm(P[a[j]]-P[a[j+2]])
        cut=((0,1,2),(2,3,0)) if diag(0)<diag(1) else ((0,1,3),(1,2,3))
        for tri in cut:face(tag,*[[q[i] for i in tri] for q in [a,u,aux]])
    else:
        assert len(set(a))==3
        F.append(list(a));U.append(list(u));A.append(list(aux));T.append(tag)
def seam(tag,a,b,ya,yb,closed=True,ua=None,ub=None,aa=None,ab=None,skip=None):
    # Zip two open or circular courses, with controlled reductions.
    n=len(a)-int(not closed);m=len(b)-int(not closed)
    if ua is None:ua=np.linspace(0,1,n+1)
    if ub is None:ub=np.linspace(0,1,m+1)
    if aa is None:aa=[[]]*(n+1);ab=[[]]*(m+1)
    i=j=0
    while i<n or j<m:
        f=(i+.5)/n if i<n else 2
        g=(j+.5)/m if j<m else 2
        di=int(f<=g+.43/max(n,m));dj=int(g<=f+.43/max(n,m))
        if i==n:di=0
        if j==m:dj=0
        if not (skip and skip(i,j)):
            ids=[a[i%len(a)]];uv=[(ua[i],ya)];aux=[aa[i]]
            if di:ids.append(a[(i+1)%len(a)]);uv.append((ua[i+1],ya));aux.append(aa[i+1])
            if dj:ids.append(b[(j+1)%len(b)]);uv.append((ub[j+1],yb));aux.append(ab[j+1])
            ids.append(b[j%len(b)]);uv.append((ub[j],yb));aux.append(ab[j])
            face(tag,ids,uv,aux)
        i+=di;j+=dj
def strip(tag,rings,vs=None,closed=True):
    if vs is None:vs=np.linspace(0,1,len(rings))
    for i in range(1,len(rings)):seam(tag,*rings[i-1:i+1],*vs[i-1:i+1],closed=closed)
def cap(tag,ring,center,lo=0,hi=1):
    n=len(ring)
    for i in range(n):face(tag,[ring[i],ring[(i+1)%n],center],[(i/n,lo),((i+1)/n,lo),((i+.5)/n,hi)])
def mirror(row):
    return [(-x,y,z) for x,y,z in row[1:][::-1]]+row
def skull(p):
    x,y,d=p
    return (x*.735,(d-1240)*.714,1450-(y-32)*.71)
def head():
    # Half courses from midline to temple, with depth landmarks from the profile.
    cheeks=[
    [(0,235,945),(36,224,943),(69,230,944),(95,253,951),(117,282,968),(142,306,994),(168,321,1022),(181,340,1056)],
    [(0,286,890),(33,280,891),(64,276,900),(96,292,918),(121,314,944),(148,329,970),(174,342,1008),(188,361,1053)],
    [(0,334,865),(33,331,856),(66,325,855),(95,327,871),(124,339,891),(151,351,935),(179,367,993),(192,386,1046)],
    [(0,383,870),(34,387,883),(61,382,888),(93,376,884),(124,386,901),(151,401,943),(182,407,991),(195,412,1039)],
    [(0,416,869),(34,424,904),(60,423,910),(91,418,903),(122,420,921),(154,431,964),(184,433,994),(199,435,1040)],
    [(0,445,820),(35,452,863),(60,456,908),(92,452,909),(126,451,922),(159,448,946),(190,449,982),(205,454,1034)],
    [(0,472,790),(37,474,806),(63,481,854),(88,473,894),(123,470,895),(160,468,924),(192,470,971),(210,476,1037)],
    [(0,505,791),(38,502,797),(68,502,843),(89,505,888),(124,501,904),(161,494,921),(195,497,975),(209,499,1047)],
    [(0,534,827),(36,526,836),(64,522,864),(91,528,897),(124,536,930),(155,528,943),(186,532,983),(205,533,1057)],
    [(0,572,845),(44,564,853),(83,554,883),(110,541,927),(130,558,955),(158,552,968),(184,557,1010),(203,558,1081)],
    [(0,607,842),(43,598,860),(76,591,892),(103,576,913),(129,581,954),(155,578,986),(181,581,1037),(201,577,1108)],
    [(0,636,853),(42,637,859),(73,625,897),(103,615,926),(128,613,960),(151,609,1007),(175,602,1066),(193,596,1138)],
    [(0,659,885),(42,662,914),(74,648,946),(105,640,992),(128,633,1026),(150,628,1075),(171,620,1126),(187,611,1170)]]
    beams=[mirror(row) for row in cheeks]
    ids=[[point(skull(p)) for p in row] for row in beams]
    # Flatten with extra area at the temple, so both paints retain their own scale.
    for i in range(1,len(ids)):
        def attr(k):
            return [(x,y,d,abs(j-7)) for j,(x,y,d) in enumerate(beams[k])]
        seam('face',ids[i-1],ids[i],(i-1)/12,i/12,False,aa=attr(i-1),ab=attr(i))
    for k in (5,6,7,8,11):
        for j in ([7] if k in (5,8,11) else [6,7,8]):
            split(ids[k][j],ids[k+1][j],(0,{5:-3,6:-6,7:-6,8:6,11:-4}[k]*(1 if j==7 else .65),0))
    root=cheeks[0]+[row[-1] for row in cheeks[1:]]
    edge=[row[0] for row in ids[:0:-1]]+ids[0]+[row[-1] for row in ids[1:]]
    # Snowy forelock. Each arc runs over the parting and down behind both ears.
    curl=[(0,181,913),(46,170,908),(92,180,896),(132,213,886),(158,248,888),(192,278,899),(221,300,921),(240,315,948),
          (235,336,988),(219,371,1009),(226,396,1010),(240,411,1022),
          (242,435,1060),(235,453,1083),(222,479,1096),(228,511,1109),(223,544,1126),(211,561,1150),(226,580,1178),(218,599,1208)]
    lock=[(0,144,968),(53,142,947),(107,162,925),(155,209,922),(188,247,908),(226,266,908),(262,270,922),(284,299,975),
          (283,336,1029),(281,363,1074),(311,377,1096),(322,407,1115),
          (272,430,1151),(269,454,1130),(252,480,1120),(257,507,1141),(247,531,1151),(236,553,1169),(276,584,1231),(252,592,1247)]
    outer=[(0,131,1027),(60,128,1021),(120,147,1015),(168,194,1003),(207,228,1008),(250,244,1019),(283,257,1043),(307,288,1084),
          (307,325,1129),(305,350,1166),(332,381,1202),(336,413,1224),
          (314,448,1242),(327,468,1263),(332,494,1278),(329,525,1284),(316,551,1284),(300,574,1277),(278,588,1262),(260,596,1261)]
    # Ear's boundary and sculpted helix.
    curl[12:19]=[(236,445,1128),(224,460,1118),(214,481,1115),(206,510,1122),(203,536,1132),(208,564,1145),(226,584,1163)]
    lock[12]=(276,432,1183);lock[18]=(251,592,1214)
    rows=[root,curl,lock,outer]
    hair=[edge]+[[point(skull(p)) for p in mirror(row)] for row in rows[1:]]
    # Reference control curves on the front and side of the hair.
    front=[[ (x,y) for x,y,d in r] for r in rows]
    front[0][9:]=[(190,382),(192,411),(200,430),(209,449),(213,471),(210,500),(212,518),(207,535),(202,548),(200,552),(198,555)]
    front[1][12:]=[(226,450),(225,468),(225,483),(224,499),(220,524),(216,536),(209,546),(206,550)]
    front[2][10:]=[(282,394),(292,408)]+[(221,421)]*8
    front[3][10:]=[(299,388),(322,407),(291,427)]+[(302,422)]*7
    def strands(k):
        a=[]
        for t,(x,y,d) in enumerate(mirror(rows[k])):
            j=abs(t-19)
            u,v=front[k][j]
            a.append((u*(-1 if t<19 else 1),v,d,y,j,k))
        return a
    for k in range(3):
        seam('hair',hair[k],hair[k+1],k/3,(k+1)/3,False,aa=strands(k),ab=strands(k+1),
            skip=lambda i,j:k and (1<=i<7 or 31<=i<37))
    for s,side in [(-1,'L'),(1,'R')]:
        def ix(k,j):return hair[k][19+s*j]
        rim=[ix(2,12)]+[ix(3,j) for j in range(12,19)]+[ix(2,18)]+[ix(1,j) for j in range(18,11,-1)]
        # Rounded projecting ear, with its tragus and depressed concha.
        name='ear'+side
        ring=rim
        uv=lambda i,r:(.5+r*sin(pi*i/8),.5-r*cos(pi*i/8))
        a=.5
        for t,r in [(0,.404),(1,.263)]:
            new=[]
            for i,v in enumerate(ring):
                ang=pi*i/8
                x=(284 if t==0 else 269)+(53 if t==0 else 36)*sin(ang+.12)
                d=(1174 if t==0 else 1160)+(57 if t==0 else 38)*sin(ang-.15)+18*t*max(0,-sin(ang))**4
                y=509-(68 if t==0 else 45)*cos(ang)
                new.append(point(skull((s*x,y,d))))
            for j in range(16):
                b=(j+1)%16
                face(name,[ring[j],ring[b],new[b],new[j]],[uv(j,a),uv(b,a),uv(b,r),uv(j,r)])
            ring=new;a=r
        c=point(skull((s*249,515,1180)))
        for j in range(16):face(name,[ring[j],ring[(j+1)%16],c],[uv(j,a),uv(j+1,a),(.5,.5)])
    # Curved cable rim, then the gathered back of the hood.
    hood=[hair[3]]
    lip=[(0,90,939),(111,102,945),(205,174,961),(289,239,1010),(333,310,1085),
         (350,367,1151),(349,408,1213),(343,448,1274),(334,491,1311),(315,550,1311),(277,600,1292)]
    top=[(0,46,1002),(122,65,1004),(219,127,1021),(296,211,1072),(346,287,1142),
         (366,361,1219),(362,418,1288),(352,464,1326),(333,512,1347),(306,561,1352),(266,606,1335)]
    for row in (lip,top):
        hood.append([point(skull(p)) for p in mirror(row)])
    for z,x,depth,h,dl,seg in [(32,346,1143,561,207,8),(55,326,1330,508,103,8),(122,283,1461,444,27,7),(228,212,1538,320,-8,6),(375,130,1568,158,-5,4)]:
        row=[]
        for j in range(seg+1):
            a=j/seg*1.94
            row.append((x*sin(a),z+h*(1-cos(a))/1.36,depth+dl*sin(a*.81)))
        hood.append([point(skull(p)) for p in mirror(row)])
    strip('hood',hood,[0,.112,.207,.35,.52,.68,.85,1],False)
    # Transition from jaw and hood down to the cowl.
    relax([r[i] for r in hood[3:] for i in (0,-1,1,-2)],.345,2)
    return ids[-1]+[r[-1] for r in hair[1:3]+hood[:-1]]+hood[-1][::-1]+[r[0] for r in (hair[1:3]+hood[:-1])[::-1]]

def prune():
    ids=sorted(set(i for f in F for i in f))
    remap={v:i for i,v in enumerate(ids)}
    P[:]=[P[i] for i in ids];W[:]=[W[i] for i in ids]
    for f in F:f[:]=[remap[i] for i in f]

def ramp(x,a,b):
    q=min(1,max(0,(x-a)/(b-a)))
    return q*q*(3-2*q)
def turn(a,i):return a[i:]+a[:i]
def lerpweights(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def side(x):return 'L' if x<0 else 'R'
def dressweight(x,z):
    a=ramp(x,-82,82)
    sh=ramp(z,410,235)
    legs={'legL':(1-a)*(1-sh),'legR':a*(1-sh),'shinL':(1-a)*sh,'shinR':a*sh}
    h=ramp(z,440,588)
    sw=ramp(z,555,694)
    body=lerpweights({'hips':1},{'spine':1},sw)
    body=lerpweights(body,{'chest':1},ramp(z,646,786))
    return lerpweights(legs,body,h)
def cowlweight(x,y,z):
    w=lerpweights({'chest':1},{'neck':.42,'head':.58},ramp(z,886,1010))
    w=lerpweights(w,{'head':1},ramp(z,982,1048))
    arm=ramp(abs(x),147,286)*ramp(z,1017,844)*ramp(abs(y),183,91)
    return lerpweights(w,{'arm'+side(x):1},arm)
def cowl(neck):
    # 0 = centre back, growing towards her left, centre front halfway round.
    neck=turn(neck,28)
    collar=[neck]
    for k in range(7):
        row=[]
        n=48 if k==5 else 24
        for i in range(n):
            a=(i/n-.5)*2*pi
            t=sin(a);f=cos(a)
            d=abs(t)
            # Tuck the first course in tight and roll two folds out from the neck.
            if k<3:
                rx,ry,cy,cz=[(195,175,-19,1002),(235,208,-11,960),(233,194,-4,919)][k]
                x=t*rx;y=cy-f*ry
                z=cz-39*f-22*max(0,f)**3+10*sin(2*a+.42)
            else:
                q=(i*24/n)
                if i*24/n>12:q=24-q
                # q runs from centre back (0) to centre front (12).
                scallop=1 if k==5 and i%2==1 else 0
                # Control the sleeve line independently of the fall of the front and back points.
                prof=[
                [(0,214,897),(75,209,915),(143,185,933),(194,149,943),(241,107,935),(274,59,921),(282,0,912),(270,-62,903),(236,-113,895),(192,-153,881),(140,-190,868),(68,-210,832),(0,-221,818)],
                [(0,206,781),(71,203,806),(138,180,842),(197,149,866),(244,103,872),(291,57,899),(309,0,906),(289,-56,891),(239,-103,855),(186,-143,819),(131,-173,787),(68,-191,748),(0,-198,730)],
                [(0,220,722),(76,215,752),(143,188,783),(206,151,811),(258,104,823),(307,59,856),(331,0,875),(307,-60,854),(252,-121,819),(194,-152,770),(137,-183,734),(71,-201,700),(0,-205,683)],
                [(0,179,715),(61,173,736),(113,153,755),(167,128,782),(236,86,803),(281,57,847),(306,0,862),(280,-58,845),(231,-89,799),(151,-142,753),(107,-150,724),(56,-171,689),(0,-180,673)]
                ][k-3]
                x,y,z=[np.interp(q,np.arange(13),u) for u in zip(*prof)]
                x*=1 if t>0 else -1
                if scallop:
                    z-=26-13*d**5;x+=12*t*d**4;y-=5*f
                if q>8:z+=11*t
            row.append(point((x,y,z),cowlweight(x,y,z)))
        collar.append(row)
    # Connect the arch to the neck matching the seam direction.
    vv=[0,.157,.29,.392,.517,.747,.917,1]
    for k in range(7):
        seam('shawl',collar[k],collar[k+1],vv[k],vv[k+1],skip=lambda i,j:k in (1,2) and i in (8,9))
    braid(collar[1][8:11]+[collar[2][10]]+collar[3][10:7:-1]+[collar[2][8]])
    rim=collar[-1]
    # Four vertices across each armhole are replaced with the armpit course.
    pits={}
    for sign,key,ind in [(1,'R',18),(-1,'L',6)]:
        bridge=[]
        for x,y,z in [(207,-52,764),(171,-29,749),(162,0,740),(176,39,761),(200,69,778)]:
            w=lerpweights({'chest':1},{'arm'+key:1},.315+.002*(x-166))
            bridge.append(point((x*sign,y,z),w))
        pits[key]=bridge
    waist=rim[:5]+pits['L'][::-1]+rim[8:17]+pits['R']+rim[20:]
    for sign,key,ind in [(1,'R',18),(-1,'L',6)]:
        armhole=[rim[ind+sign*j] for j in range(-2,3)]+pits[key][::-1]
        sleeve(sign,key,armhole)
    return waist
def dress(waist):
    skirt=[waist]
    for k,(z,rx,ry,cy,fold) in enumerate([(667,166,148,3,5),(594,188,171,10,4),(536,202,187,17,6),(453,226,207,23,10),(350,253,216,16,16),(281,271,225,9,21),(188,291,238,7,25),(166,284,228,7,24),(182,242,194,6,17)]):
        row=[]
        for i in range(24):
            a=(i/24-.5)*2*pi
            a+=.04*sin(3*a+.56)*k/8
            dr=fold*(.72*cos(9*a+.7)+.32*sin(5*a+.3)+.26*cos(3*a+1.5))
            x=(rx+dr)*sin(a);y=cy-(ry+dr)*cos(a)
            h=z+.39*fold*cos(a*6+.27)+fold*(.22*cos(a)+.14*sin(a*3))+.4*max(0,P[waist[round(i*28/24)]][2]-695)*(k==0)
            if k==0:h-=36
            row.append(point((x,y,h),dressweight(x,h)))
        skirt.append(row)
    strip('dress',skirt,[0,.127,.209,.287,.425,.595,.707,.892,.94,1])
    rim=skirt[-1]
    crotch=[point((0,y,213),dressweight(0,213)) for y in [-95,0,97]]
    for sign,key in [(-1,'L'),(1,'R')]:
        opening=[rim[(12+sign*i)%24] for i in range(13)]+crotch[::-1]
        boot(sign,key,turn(opening,6))
def boot(sign,key,opening):
    courses=[opening]
    # Start on the outside edge, proceed round the heel.
    for i,(z,cx,cy,rx,ry) in enumerate([(192,94,-1,62,65),(159,95,-1,75,75),(128,95,-4,80,82),(111,96,-15,69,85),(90,100,-46,80,117),(61,101,-58,86,137),(31,101,-61,87,141),(19,101,-60,91,144),(0,101,-60,88,141)]):
        row=[]
        for j in range(12):
            a=j*pi/6
            f=sin(a)
            x=sign*(cx+rx*cos(a)*(1-.115*f)-10*f)
            y=cy+ry*f
            h=z+([0,6,9,0,-10,-4,0,0,0][i])*f
            t=ramp(h,156,59)
            row.append(point((x,y,h),{'foot'+key:t,'shin'+key:1-t}))
        courses.append(row)
    strip('boot'+key,courses,[0,.195,.294,.39,.471,.602,.703,.808,.861,.934])
    cap('boot'+key,courses[-1],point((101*sign,-58,0),'foot'+key),.934,1)
def sleeve(sign,key,start):
    rings=[start]
    for i,(l,r,d,cy) in enumerate([(139,69,78,0),(173,69,76,1),(194,57,67,1),(217,57,63,-1),(259,62,65,-5),(295,57,57,-10),(307,61,62,-12),(350,58,57,-14),(357,38,39,-15)]):
        row=[]
        for j in range(10):
            a=2*pi*(j-2)/10
            rj=r*(1+.042*sin(3*a+i*.6))
            x=(175+.621*l+.784*rj*cos(a)+14*ramp(l,105,177)*ramp(l,346,232))*sign
            z=898-.784*l+.621*rj*cos(a)
            y=cy+d*sin(a)+(11 if j in (8,9) and i==0 else 0)
            x+=sign*(17 if j in [0,8,9] else 6 if j==7 else 0)*ramp(l,195,139)
            t=ramp(l,121,272)
            w={'arm'+key:1-t,'fore'+key:t}
            w=lerpweights(w,{'hand'+key:1},ramp(l,329,401))
            row.append(point((x,y,z),w))
        rings.append(row)
    strip('sleeve'+key,rings,[0,.143,.274,.35,.452,.592,.72,.769,.932,1])
    hand(sign,key,rings[-1])
def hand(sign,key,wrist):
    left=key=='L'
    def pos(u,v,l):
        # u positive outwards and v positive toward back. The crook hand is turned in.
        if not left:
            a,b=u,v
            u= .44*a-.898*b-10
            v= .898*a+.44*b+15
        return point((sign*(404+.621*l+.784*u),-15+v-.075*l,609-.784*l+.621*u),
                lerpweights({'fore'+key:1},{'hand'+key:1},ramp(l,-44,28)))
    base=turn(wrist,7 if left else 9)
    base=base[:1]+base[:0:-1]
    palm=[base]
    for k,(l,r,h) in enumerate([(9,40,31),(37,51,30),(63,50,22)]):
        ring=[]
        for i in range(10):
            a=(i-5)*pi/5
            u=r*cos(a);v=-h*sin(a)
            if k==2:
                u=[-49,-25,0,25,46,48,24,0,-25,-47][i]
                v=[16,20,23,20,14,-14,-18,-22,-18,-16][i]
                l=65-((u-10)/49)**2*11
                v+=6 if left else -4
            if k==1:
                u+=4;v+=5 if left else -1
            ring.append(pos(u,v,l))
        palm.append(ring)
    name='palm'+key
    for k in range(3):
        seam(name,palm[k],palm[k+1],[0,.26,.62][k],[.26,.62,1][k],skip=lambda i,j:k==1 and i in [0,9])
    # A six-sided opening carries the thumb away from the palm.
    base=[palm[1][i] for i in [-1,0,1]]+[palm[2][i] for i in [1,0,-1]]
    rings=[base]
    for k,(x,y,z,r) in enumerate([(-59,1,29,15),(-76,-8,51,15),(-78,-16,71,11.9)]):
        if not left:y-=k*6
        rings.append([pos(x-[.23,.86,.99][k]*r*cos(a),y+r*sin(a),z-[.98,.52,.19][k]*r*cos(a)+.34*r*sin(a)) for a in [(j-1)*pi/3 for j in range(6)]])
    if not left:
        for k,verts in enumerate(palm[1:]):
            for idx in verts:
                P[idx]+=np.array([7,0,3])*(1.42 if k==1 else 1 if k==0 else .55)
        # Sweep in the resting wrist frame, then transform back into bind space.
        m=np.array([[.914,-.139,.382],[-.021,.922,.386],[-.406,-.361,.839]])
        wristCenter=np.array([273,-105,547])
        local=lambda q:np.array([404,-15,609])+m.T@(q-wristCenter)
        for row,(x,y,z,r,theta) in zip(rings[1:],[(279,-171,538,17,.29),(298,-195,531,16,1.21),(323,-199,516,13,1.64)]):
            for j,idx in enumerate(row):
                a=1.09+j*pi/3
                P[idx]=local((x+r*cos(theta)*cos(a),y+r*sin(theta)*cos(a),z+r*sin(a)))
    strip('thumb'+key,rings,[0,.38,.72,.925])
    cap('thumb'+key,rings[-1],pos(-76,-22 if left else -32,77),.925,1)
    if not left:P[-1]=local((336,-195,510))
    for j in range(4):
        x=(j-1.5)*24
        rings=[[palm[3][k] for k in [j,j+1,8-j,9-j]]]
        length=[38,49,54,47][j]
        for k in [1,2]:
            r=10.1 if k==1 else 7.8
            t=[.50,.91][k-1]
            y=(6-t*t*17 if left else -5-t*t*38)
            l=(64+length*t if left else 64+length*t*(1.07-.36*t))
            if j==0:l-=7
            rings.append([pos(x*(1+.094*t)+r*dx,y+dy*r*(.98 if left else 1-.55*t),l+r*dy*t*(.65 if left else 1)) for dx,dy in [(-1,1),(1,1),(1,-1),(-1,-1)]])
        tag='digit'+key+str(j)
        strip(tag,rings,[0,.455,.856])
        cap(tag,rings[-1],pos(x*1.09,y-6,l+(5 if left else 1)),.856,1)
def staff():
    path=[(300,-129,0),(300,-130,19),(291,-127,143),(302,-137,304),(326,-177,435),
          (333,-183,491),(355,-130,551),(398,-99,643),(406,-91,696),(380,-99,754),(322,-119,837),(302,-124,945),
          (291,-113,1042),(311,-159,1113),(327,-191,1184),(337,-207,1238),
          (361,-205,1270),(397,-195,1279),(432,-184,1263),(451,-173,1231),(452,-170,1199),(438,-171,1171),(412,-175,1162),(387,-179,1174)]
    rows=[]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    for i,p in enumerate(path):
        a=np.array(path[min(i+1,len(path)-1)])-np.array(path[max(i-1,0)])
        if i==0:a=np.array((0,0,1))
        ang=math.atan2(a[0],a[2])
        normal=np.array([cos(ang),0,-sin(ang)])
        binormal=np.cross(a/np.linalg.norm(a),normal)
        r=[21,24,21,22,23,21,21,24,22,21,21,22,23,24,22,22,23,24,23,22,21,20,20,20][i]
        ring=[]
        for j in range(7):
            theta=j*2*pi/7+pi/2+.12*sin(i*.7)
            x=r*cos(theta)
            ring.append(point(p+normal*x+binormal*(r*sin(theta)),'root'))
        rows.append(ring)
    strip('staff',rows,d/d[-1]*.973+.009)
    cap('staff',rows[0],point((300,-129,0),'root'),.009,0)
    cap('staff',rows[-1],point((380,-182,1181),'root'),.982,1)
def braid(start):
    rings=[turn(start[::-1],2)]
    # The lock grows from the hood opening and hangs clear of the raised folds.
    for k,(x,y,z,r,lean) in enumerate([(-169,-183,984,43,1.01),(-161,-213,928,43,.69),(-154,-231,884,41,.28),(-136,-233,839,44,.18),(-140,-228,795,43,0),(-129,-224,758,41,0),(-127,-219,722,37,-.09),(-124,-217,700,23,-.18),(-124,-212,672,23,-.2),(-119,-207,649,37,-.19),(-119,-214,621,39,-.14),(-122,-213,589,30,-.07),(-126,-211,570,17,0)]):
        ring=[]
        for i in range(8):
            a=i*pi/4
            xx=r*sin(a);dy=r*cos(a)*.81
            w=lerpweights({'chest':1},{'neck':.41,'head':.59},ramp(z,886,1030))
            w=lerpweights(w,{'spine':1},ramp(z,750,572))
            ring.append(point((x+xx*.966+dy*.26,y-xx*.26+dy*cos(lean),z-dy*sin(lean)),w))
        rings.append(ring)
    strip('braid',rings,[0,.082,.16,.249,.334,.416,.5,.573,.614,.706,.78,.844,.916,.956])
    cap('braid',rings[-1],point((-135,-214,554),'spine'),.956,1)
    relax(rings[1],.53,2)
    relax(rings[2],.46,1)
    relax(rings[0],.25,1)
    for i,v in enumerate(rings[0]):
        P[v]+=np.array((0,-[10,11,15,24,26,25,17,10][i],[6,12,24,28,28,26,15,7][i]))
    for i,v in enumerate(rings[1]):
        P[v]+=np.array((0,3,19-6*cos(i*pi/4)))

def finish():
    prune()
    # The forward set of the head is carried down the back to the waist.
    for i,p in enumerate(P):
        if 'root' in W[i]:continue
        x,y,z=p
        p[1]-=ramp(z,876,1190)*52
        p[1]-=ramp(z,803,1118)*(47+24*ramp(y,126,-208))
        p[1]+=ramp(y,0,166)*ramp(z,345,586)*ramp(z,859,762)*38
        # Let the back of the dress fall in one graceful bell curve.
        p[1]+=ramp(y,53,180)*(29*math.exp(-((z-612)/80)**2)-14*math.exp(-((z-442)/69)**2))
        if 391<z<673:p[1]-=ramp(-y,0,160)*ramp(z,395,543)*ramp(z,670,594)*12
        p[1]+=ramp(y,40,190)*ramp(z,602,863)*ramp(z,1200,999)*22
    # Relax joint weights along the sewn edge flow, taking account of edge length.
    bones=sorted(set(k for weights in W for k in weights))
    edges=sorted(set(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])))
    a,b=np.array(edges).T
    length=np.linalg.norm(np.array(P)[a]-np.array(P)[b],axis=1)
    c=length**(-1.44)
    d=np.bincount(a,c,minlength=len(P))+np.bincount(b,c)
    mat=np.array([[w.get(k,0) for k in bones] for w in W],float)
    alpha=np.array([ramp(abs(x),78,181)*ramp(z,623,745)*ramp(z,1066,917) if 'root' not in w else 0 for (x,y,z),w in zip(P,W)])
    delta=np.zeros_like(mat)
    for _ in range(6):
        delta.fill(0)
        diff=(mat[b]-mat[a])*c[:,None]
        np.add.at(delta,a,diff);np.add.at(delta,b,-diff)
        mat+=delta*(alpha*.78/d)[:,None]
    for _ in range(10):
        delta.fill(0)
        diff=mat[b]-mat[a]
        dmax=np.max(abs(diff),axis=1)
        strength=.3*np.maximum(alpha[a],alpha[b])*np.maximum(0,1-length*.005/(dmax+.00001))
        np.add.at(delta,a,diff*strength[:,None]);np.add.at(delta,b,-diff*strength[:,None])
        mat+=delta
    for i,row in enumerate(mat):
        W[i]={k:v for k,v in zip(bones,row) if v>.002}
        x,y,z=P[i]
        if 670<z<950 and abs(x)>90 and 'root' not in W[i]:
            w=W[i]
            f=ramp(z,674,749)
            for name in ['hips','spine','fore'+side(x)]:
                if name in w:
                    isarm=name.startswith('fore')
                    keep='arm'+side(x) if isarm else 'chest'
                    t=(ramp(abs(x),295,219)*.24 if isarm else 1)*f*w[name]
                    w[keep]=w.get(keep,0)+t
                    w[name]-=t
def relax(ids,strength,iterations):
    hood=set(ids)
    links={i:set() for i in ids}
    for f in F:
        for i in hood.intersection(f):links[i].update(set(f)-{i})
    for k in range(iterations):
        new={i:np.mean([P[j] for j in links[i]],axis=0) for i in ids}
        for i in ids:P[i]+=strength*(new[i]-P[i])
def split(a,b,delta):
    i=point(.5*(P[a]+P[b])+delta)
    for k,f in list(enumerate(F)):
        if a in f and b in f:
            x=f.index(a);y=f.index(b)
            g=f.copy();f[x]=i;g[y]=i
            F.append(g);T.append(T[k])
            for vals in (A,U):
                p=vals[k]
                v=.5*(np.array(p[x])+np.array(p[y]))
                u=p.copy();u[y]=v;p[x]=v;vals.append(u)
