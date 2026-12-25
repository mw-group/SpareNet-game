"""The cage. Rings run over the withers, through the cheeks and down to the beard.
The front drawings use the tracing grid of the painted turnaround for landmarks."""
import math,numpy as np
from math import sin,cos,pi,sqrt
P=[]; F=[]; cut=set(); lookup={}; guides={}; attaches={}; locks={}
def vert(p,bone=None):
    key=tuple(round(float(x),6) for x in p)
    if key not in lookup:
        lookup[key]=len(P);P.append(np.array(key))
    k=lookup[key]
    if bone:locks[k]=bone
    return k
def mark(tag,ids,uv):
    for i,t in zip(ids,uv):guides[tag,i]=t
    return ids
def seam(a,b):cut.add(tuple(sorted((a,b))))
def face(t,*f):
    f=list(dict.fromkeys(f))
    if len(f)==3:F.append((t,f))
    elif len(f)==4:
        a,b,c,d=f
        def quality(a,b,c):
            p,q,r=P[a],P[b],P[c]
            return np.linalg.norm(np.cross(q-p,r-p))/(sum(np.linalg.norm(x-y)**2 for x,y in [(q,p),(r,p),(q,r)])+.00001)
        if min(quality(a,b,c),quality(c,d,a)) < min(quality(b,c,d),quality(d,a,b)):
            a,b,c,d=b,c,d,a
        F.extend([(t,[a,b,c]),(t,[c,d,a])])
    else:assert len(f)<3
def rim(t,a,b,skip=(),loop=False):
    assert len(a)==len(b)
    for i in range(len(a)-1+loop):
        j=(i+1)%len(a)
        if i not in skip:face(t,a[i],a[j],b[j],b[i])
def bridge(t,a,b,split=0):
    rim(t,a,b,loop=True)
    if split!=None:seam(a[split],b[split])
def fan(t,a,v):
    for i,p in enumerate(a):face(t,a[i-1],p,v)
def hole(grid,x0,x1,j0,j1):
    return [r[j0] for r in grid[x0:x1]]+grid[x1][j0:j1]+[r[j1] for r in grid[x1:x0:-1]]+grid[x0][j1:j0:-1]
def grid(t,g,cavities=()):
    for j,(a,b) in enumerate(zip(g,g[1:])):
        omit={i for x,y,u,v in cavities if x<=j<y for i in range(u,v)}
        rim(t,a,b,omit)
def sz(u):
    return (750-u)*.00264+max(0,u-510)*.00058
def front(s,h,v,d):return [s*.00256*h,-d*.001,sz(v)]
def line(s,rows):
    return [vert(front(s,*r)) for r in rows]
def profile(s):
    # lip, outer bevel, crease, root; nostrils carved into the end disc
    nose=[(0,440,1460),(23,446,1450),(44,462,1440),(62,482,1426),(73,502,1412),(74,520,1400),(68,538,1387),(52,550,1380),(33,553,1381),(17,551,1383),(0,549,1384)]
    A=line(s,nose)
    c=vert(front(s,0,500,1454))
    panel=A+[c]
    B=[]
    for i,(x,v,y) in enumerate(nose+[(0,500,1454)]):
        b=vert(front(s,31+(x-31)*.48,510+(v-510)*.57,1450-(v-462)*.54+8))
        B.append(b)
    rim('pad',panel,B,loop=True)
    fan('pad',B,vert(front(s,31,510,1413)))
    N=[A]
    for a,d in [(1.067,41),(.94,96),(.96,159)]:
        N.append(line(s,[(x*a,500+(v-500)*a,y-d+(v-500)*(.33 if d>45 else .5)) for x,v,y in nose]))
    N.append(line(s,[(0,421,1197),(22,426,1190),(41,441,1188),(60,454,1178),(75,471,1170),(85,498,1162),(86,525,1156),(77,549,1150),(58,562,1152),(30,565,1159),(0,565,1160)]))
    grid('bridge',N,[(2,4,4,7)])
    # 10-sided socket for the tusk
    base=hole(N,2,4,4,7)
    tusk(s,base)
    # expression loops from socket floor around the arch, lifted brow, temples
    R=[line(s,row) for row in [
    [(0,395,1158),(18,410,1166),(32,444,1165),(67,456,1140),(98,446,1114),(116,471,1117),(123,516,1085),(116,558,1096),(90,595,1100),(52,603,1108),(0,596,1125)],
    [(0,362,1165),(14,390,1185),(40,394,1188),(79,377,1143),(105,378,1107),(117,413,1092),(145,451,1054),(155,500,1039),(159,555,1018),(128,600,1000),(69,630,999),(0,623,1014)],
    [(0,335,1154),(10,373,1211),(37,380,1229),(76,353,1190),(106,351,1142),(125,372,1080),(134,410,1064),(167,446,1019),(185,505,981),(178,558,958),(148,603,940),(93,632,917),(36,653,941),(0,640,925)],
    [(0,303,1106),(27,339,1188),(49,350,1220),(75,333,1193),(100,327,1138),(122,349,1079),(137,393,1032),(172,426,1004),(190,475,983),(198,534,922),(175,584,887),(123,622,864),(69,651,857),(0,657,840)],
    [(0,268,1024),(30,284,1060),(55,304,1121),(77,312,1118),(105,311,1069),(126,330,1015),(145,378,1006),(188,412,953),(208,462,914),(209,520,872),(192,569,835),(153,615,807),(84,638,770),(0,644,752)],
    [(0,240,891),(34,256,922),(65,268,944),(89,280,957),(114,301,951),(137,338,958),(162,361,949),(197,398,890),(218,453,835),(225,505,769),(205,574,725),(156,608,715),(81,628,698),(0,630,671)],
    [(0,227,756),(42,234,773),(78,250,786),(105,277,811),(130,298,817),(150,330,830),(174,361,826),(209,406,766),(224,448,712),(213,507,673),(201,558,652),(164,588,628),(95,607,597),(0,611,586)]
    ]]
    a,b,c=R[:3]
    rim('mask',N[-1],a)
    # eye frames
    face('mask',a[0],a[1],b[1],b[0])
    for i in range(4,10):face('mask',a[i],a[i+1],b[i+2],b[i+1])
    eye=[a[1],b[1],b[2],b[3],b[4],b[5],a[4],a[3],a[2]]
    iris=line(s,[(33,420,1180),(35,405,1189),(54,398,1184),(77,386,1165),(92,395,1147),(96,414,1142),(90,435,1147),(65,443,1154),(44,438,1167)])
    rim('mask',eye,iris,loop=True)
    inner=[vert(np.array(front(s,62,415,1211))*.48+P[v]*.52+[0,-.017,0]) for v in iris]
    rim('eyes',iris,inner,loop=True)
    fan('eyes',inner,vert(front(s,62,415,1216)))
    for i in range(4):face('mask',b[i],b[i+1],c[i+1],c[i])
    face('mask',b[4],c[4],c[5])
    for i in range(4,10):face('mask',b[i],b[i+1],c[i+2],c[i+1])
    face('mask',b[10],c[11],c[12])
    face('mask',b[10],b[11],c[13],c[12])
    grid('mask',R[2:5])
    # fork out of the head to form cupped ears
    grid('temple',R[4:],[(0,2,4,6)]+([(0,2,1,4)] if s==1 else []))
    ear(s,hole(R[4:],0,2,4,6))
    if s==1:rose(s,hole(R[4:],0,2,1,4))
    return R[-1]
def tusk(s,base):
    # swept elliptical stations, short wide root to a turned-back point
    prev=base
    for k,(x,v,d,r,a,ry) in enumerate([
        (96,521,1281,28,-9,79),(119,520,1309,27,14,75),(141,509,1320,24,40,67),
        (153,491,1323,21,65,56),(156,469,1320,16,94,45),(150,445,1311,11,115,31)]):
        r*=.0026
        ang=math.radians(a)
        ids=[]
        for i in range(10):
            t=(i-1)*pi/5
            ids.append(vert(np.array(front(s,x,v,d))+[-s*sin(ang)*r*cos(t),ry*.001*sin(t),r*cos(ang)*cos(t)],'head'))
        mark('tusk',ids,[(k+1,cos((i-1)*pi/5),sin((i-1)*pi/5)) for i in range(10)])
        bridge('tusk',prev,ids,6);prev=ids
    end=vert(front(s,138,429,1292),'head')
    mark('tusk',[end],[(7,0,0)])
    mark('tusk',base,[(0,cos((i-1)*pi/5),sin((i-1)*pi/5)) for i in range(10)])
    fan('tusk',prev,end)
def ear(s,base):
    # first vertex on lower crown, next to back
    outer=[(119,306,1102),(135,274,1068),(170,257,994),(193,224,970),(214,274,929),(202,316,961),(172,346,1032),(138,343,1077)]
    back=[vert(np.array(front(s,*p))+[.001*s,.094,-.021],'head') for p in outer]
    edge=[vert(front(s,*p),'head') for p in outer]
    inside=[vert(P[v]*.73+np.array(front(s,163,303,1100))*.27+[0,-.023,0],'head') for v in edge]
    for row,q in [(base,0),(back,1),(edge,2)]:mark('earback',row,[(q,cos(i*pi/4),sin(i*pi/4)) for i in range(8)])
    rim('earback',base,back,loop=True);rim('earback',back,edge,loop=True)
    seam(base[0],back[0]);seam(back[0],edge[0])
    rim('ear',edge,inside,loop=True)
    end=vert(front(s,160,310,987),'head')
    fan('ear',inside,end)
    uv=np.array([(377,308),(407,277),(446,263),(466,241),(477,282),(463,320),(430,346),(400,339)])
    mark('ear',edge,uv);mark('ear',inside,(uv-[429,311])*.75+[429,311]);mark('ear',[end],[(423,310)])
def rose(s,base):
    mid=np.array([.161,-.935,1.347]);normal=np.array([.12,-.71,.69])
    right=np.array([.99,.12,-.05]);up=np.cross(normal,right)
    prev=base
    for k,(r,z) in enumerate([(1,0),(1.025,.052),(.91,.099),(.60,.122)]):
        ring=[]
        for j in range(10):
            a=pi*(1.215-j*.2)
            x,y=cos(a),sin(a)
            p=mid+normal*(z+(.01 if j%2 else 0)*r)+right*.143*x*r+up*.128*y*r
            ring.append(vert(p,'head'))
        mark('rose',ring,[(359+cos(pi*(1.215-j*.2))*61*r,215-sin(pi*(1.215-j*.2))*49*r,k) for j in range(10)])
        rim('rose',prev,ring,loop=True)
        if k<2:seam(prev[0],ring[0])
        prev=ring
    end=vert(mid+normal*.125,'head')
    fan('rose',prev,end)
    mark('rose',[end],[(359,215,4)])
    mark('rose',base,[(359+cos(pi*(1.215-j*.2))*68,215-sin(pi*(1.215-j*.2))*55,-1) for j in range(10)])
def trunk(s,start):
    # y, half-breadth, crest height, brisket, ruff, tuck
    rows=[
     (-.596,.554,1.423,.335, .04,.00),
     (-.474,.572,1.437,.314, .01,.00),
     (-.352,.580,1.440,.308, .02,.00),
     (-.23,.562,1.432,.307, .04,.00),
     (-.103,.515,1.406,.319, .02,.00),
     (.042,.494,1.377,.339, .00,.01),
     (.196,.457,1.329,.362, .00,.03),
     (.33,.415,1.279,.396, .00,.025),
     (.452,.419,1.234,.384, .01,.00),
     (.575,.426,1.202,.371, .01,.00),
     (.698,.413,1.153,.388, .02,.00),
     (.808,.365,1.114,.441, .00,.00),
     (.895,.279,1.067,.533, .00,.00),
     (.955,.172,1.010,.632, .00,.00)]
    G=[]
    for i,(y,w,z,b,r,t) in enumerate(rows):
        path=[]
        for j,(h,v) in enumerate([(0,1),(.216,.991),(.411,.968),(.566,.919),(.71,.859),(.833,.777),(.915,.677),(.969,.574),(1,.47),(.967,.325),(.867,.17),(.577,.075),(.261,.023),(0,0)]):
            x=w*h;u=b+(z-b)*v;d=y
            if 5<=j<10:x+=r*(sin(i*1.35+j*1.45))
            if j>=6 and i<4:d+=max(0,8-j)*-.012+max(0,j-8)*.009*(1-i/4)
            if j>=10 and i<=4:
                x=[.459,.282,.096,0][j-10]+[.004,-.006,.006,0][j-10]*(i-2)**2
                u=[.55,.43,.397,.39][j-10]+[0,-.008,-.012,0][j-10]*abs(i-2)
                if j==10 and i in (0,4):u-=.06
                if j==12:u+=.054
            if j>=10 and 7<=i<=11:
                x=[.38,.258,.095,0][j-10]-[.012,.005,-.004,0][j-10]*(i-9)**2
                u=[.598,.463,.453,.399][j-10]+.022*(i==11)
            if i==0 and j>=10:d+=.044
            path.append(vert((x*s,d,u)))
        G.append(path)
    grid('flank',[start,G[0]])
    horns=[(1,6),(3,8),(8,6)]
    grid('flank',G,[(0,4,10,12),(7,11,10,12)]+[(a,a+1,b,b+1) for a,b in horns])
    for k,(a,b) in enumerate(horns):
        base=hole(G,a,a+1,b,b+1);c=np.mean([P[i] for i in base],0)
        n=np.array([s,.17,.15]);u=np.array([0,1,0]);v=np.array([0,0,-1])
        if k==0:n[2]=.67
        # soften into the hide
        d=.092 if k!=2 else .078
        pts=[vert(c+(.024*n)+.062*(cos(j*pi/2-2.356)*u+sin(j*pi/2-2.356)*v)) for j in range(4)]
        rim('spur',base,pts,loop=True)
        tip=vert(c+[s*(.077 if k==0 else .102),.077,.103 if k!=1 else -.06])
        fan('spur',pts,tip)
        mark('spur',base+pts+[tip],[(q,cos(j*pi/2),sin(j*pi/2)) for q in (0,.26) for j in range(4)]+[(1,0,0)])

    for j in (0,7):
        leg(s,j==0,hole(G,j,j+4,10,12))
    return G
def leg(s,fore,base):
    cx=.286 if fore else .265
    cy=-.39 if fore else .55
    prev=base
    key=('F' if fore else 'B')+('R' if s>0 else 'L')
    # Blend elbow into body, knuckle, turned fur cuff, narrow coronet, bell shaped divided hoof
    mark('limb',base,[(-1,cos((j-2)*pi/6),sin((j-2)*pi/6)) for j in range(12)])
    for k,(z,dy,rx,ry) in enumerate([(.375,.018,.16,.181),(.292,.0,.134,.147),(.227,.009,.144,.146),(.164,.021,.155,.156),(.136,.016,.119,.126),(.101,-.001,.136,.157),(.0,-.014,.148,.168)]):
        ring=[]
        for j in range(12):
            a=(j-2)*pi/6
            u=cos(a);v=sin(a)
            x=cx+rx*u*(1 if fore else .935)
            y=cy+dy+ry*.85*v*(1 if fore else .974)
            h=z
            if k==0:
                h+=.028*u+(.066 if not fore else 0)-.023*abs(v)
                x+=u*.004 if fore else -.018*u
            if k in (1,2,3,4):
                h+=.017*cos(2*a+.48*k)+.012*v
                if k==2:x+=.011
            if k>=5:
                if j in (0,4,6,10):x+=.009*u
                if j in (10,0):y-=.022
                if j==11:y+=[.013,.05,.057][k-5]
            ring.append(vert((s*x,y,h)))
        if k==0:
            for i in range(12):attaches[base[i]]=(key,-1)
        for i in ring:attaches[i]=(key,k)
        mark('limb',ring,[(k,cos((j-2)*pi/6),sin((j-2)*pi/6)) for j in range(12)])
        bridge('limb',prev,ring,5)
        prev=ring
    center=vert((s*cx,cy,0));attaches[center]=(key,9)
    fan('sole',prev,center)
def rear(g):
    rim0=g[1][-1]+g[-1][-1][-2:0:-1]
    # sloping rump to the root of a spiral tail
    tailring=[]
    for i in range(8):
        a=i*pi/4
        tailring.append(vert((.086*sin(a),.997,.858+.085*cos(a))))
    # back fan
    keys=[0,3,6,9,13,17,20,23,26]
    for i,(a,b) in enumerate(zip(keys,keys[1:])):
        m=(a+b)//2
        for j in range(a,b):
            face('rump',rim0[j],rim0[(j+1)%26],tailring[(i+(j>=m))%8])
        face('rump',rim0[m],tailring[i],tailring[(i+1)%8])
    prev=tailring
    # Sweep into a curl tipped with hoarfrost
    stations=[(.052,1.065,.830,.073),(.135,1.107,.836,.067),(.199,1.126,.906,.063),(.197,1.133,.987,.059),(.144,1.135,1.052,.056),(.057,1.133,1.067,.054),(-.008,1.131,1.014,.052),(-.016,1.13,.954,.044),(.024,1.135,.915,.036),(.072,1.15,.927,.027)]
    centers=np.array([(0,.997,.858)]+[q[:3] for q in stations]+[(.087,1.17,.966)])
    B=np.array([0,0,1.])
    for k,(x,y,z,r) in enumerate(stations):
        T=centers[k+2]-centers[k];T/=np.linalg.norm(T)
        U=np.cross(T,B);U/=np.linalg.norm(U);B=np.cross(U,T)
        ids=[vert(centers[k+1]+r*(cos(i*pi/4)*B+sin(i*pi/4)*U),'tail') for i in range(8)]
        mark('curl',ids,[(k+1,cos(i*pi/4),sin(i*pi/4)) for i in range(8)])
        bridge('curl',prev,ids,6);prev=ids
    end=vert(centers[-1],'tail')
    mark('curl',[end],[(11,0,0)])
    mark('curl',tailring,[(0,cos(i*pi/4),sin(i*pi/4)) for i in range(8)])
    fan('curl',prev,end)
def comb(g):
    # A common footprint, joined valley edges, no internal walls.
    for s in (-1,1):
        for i in range(10):
            for j in range(4):locks[g[s][i][j]]='body'
    def point(i,j):
        p=g[-1 if j<0 else 1][i][abs(j)]
        # exposed perimeter follows the snowline. Interior valleys stand above it.
        if i in (0,9) or abs(j)==3:return p
        return vert(P[p]+[0,0,.026],'body')
    def cell(key,ij,top,frac):
        base=[point(*p) for p in ij]
        mid=np.mean([P[x] for x in base],axis=0)
        t='ice'+str(key)
        apex=np.array(top)
        ring=[]
        for j,p in enumerate(base):
            f=frac+.076*sin(j*7.9+key*2.3)
            v=P[p]-mid
            pos=mid+(apex-mid)*f+v*(.93-.42*f)
            pos[2]+= .02*cos(3*j+key)
            ring.append(vert(pos,'body'))
        bridge(t,base,ring,None)
        end=vert(apex,'body')
        fan(t,ring,end)
        mark(t,base+ring+[end],[(0,)]*len(base)+[(.58,)]*len(ring)+[(1.,)])
    k=0
    for i,h,y,x in [(0,1.675,-.248,-.052),(3,1.803,.21,.052),(6,1.576,.599,-.028)]:
        cell(k,[(i,-1),(i,0),(i,1),(i+1,1),(i+2,1),(i+3,1),(i+3,0),(i+3,-1),(i+2,-1),(i+1,-1)],(x,y,h),.57);k+=1
    for s in [-1,1]:
        for i,n,h,y,x in [(0,2,1.593,-.381,.29),(2,3,1.684,.062,.335),(5,2,1.534,.416,.344),(7,2,1.38,.702,.314)]:
            outline=[(i,s),(i,2*s),(i,s*3)]+[(j,s*3) for j in range(i+1,i+n+1)]+[(i+n,2*s)]+[(j,s) for j in range(i+n,i,-1)]
            cell(k,outline,(s*x,y+.03*s,h+s*.033*(-1 if i==0 else 1)),.46);k+=1
def sculpt():
    g={s:trunk(s,profile(s)) for s in [-1,1]}
    rear(g)
    for p in P:
        x,y,z=p
        if y<-.62 and z<.53:
            p[2]+=.066*min(1,(-.62-y)/.22)*min(1,(.53-z)/.14)
    # tilt outer cheeks back a little to show more of the eye in profile
    for i,p in enumerate(P):
        x,y,z=p
        if y<-.94:
            p[1]+=.055*math.exp(-((z-.89)/.22)**2)*min(1,abs(x)/.325)**1.9*min(1,(-y-.94)/.15)*min(1,max(0,(y+1.28)/.08))
        if y<-.94 and .74<z<1.053 and abs(x)<.30:
            p[0]+=x*.07*math.exp(-((z-.89)/.112)**2-((y+1.166)/.108)**2)
    comb(g)
