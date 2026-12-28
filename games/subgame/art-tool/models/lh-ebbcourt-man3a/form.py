# Coordinates in millimetres. Rings start at the centre front.
import bpy, bmesh
from math import *
import numpy as np
V=[]; W=[]; D=[]; F=[]; tags=[]; seams=set()
def ease(a,b,t):
    f=min(1,max(0,(t-a)/(b-a)))
    return f*f*(3-2*f)
def v(p,w,d=(0,0,0)):
    V.append(tuple(p))
    W.append({k:x for k,x in w.items() if x>0.00001})
    D.append(d)
    return len(V)-1
def edge(i,j):return (min(i,j),max(i,j))
def seam(*l):
    for i,j in zip(l,l[1:]):seams.add(edge(i,j))
def cut(L):seam(*L,L[0])
def face(tag,*t):
    F.append(t);tags.append(tag)
def join(a,b,tag,slit=(),skip=()):
    m,n=len(a),len(b)
    for i in slit:seam(a[i],b[round(i*n/m)%n])
    for k in range(max(m,n)):
        if k in skip:continue
        i,j=round(k*m/max(m,n)),round(k*n/max(m,n))
        u,h=round((k+1)*m/max(m,n)),round((k+1)*n/max(m,n))
        face(tag,*dict.fromkeys((a[i%m],a[u%m],b[h%n],b[j%n])))
def cap(a,tag):
    face(tag,*a)
def circ(n):
    for k in range(n):
        t=2*pi*k/n
        yield k,sin(t),-cos(t)
def sgn(x):return 1 if x>=0 else -1
def powr(x,p):return sgn(x)*abs(x)**p
def side(s):return 'R' if s>0 else 'L'
def mix(a,b,f):return {a:1-f,b:f}
def torso():
    global hip,hole,neck
    A=[]
    # height, width, depth, centre, undulation, label. Cloth roll at bottom
    for z,x,y,c,wr,tag in [
        (706,191,119,10,0,'short'),(752,189,117,8,0,'short'),
        (824,166,101,2,0,'short'),(827,184,116,2,1,'hem'),(853,181,112,2,1,'hem'),
        (890,166,103,1,2,'top'),(919,171,107,1,3,'top'),(950,164,102,1,3,'top'),
        (994,168,106,1,1,'top'),(1059,185,121,0,0,'top'),(1102,199,130,-3,0,'top'),
        (1143,201,131,-4,0,'top'),(1190,219,137,-4,0,'top'),(1236,222,123,0,0,'top'),
        (1279,220,103,4,0,'top'),(1305,184,94,4,0,'top')]:
        B=[]
        for k,u,h in circ(24):
            if 1143<z<1305 and k%12 in (5,6,7):
                B.append(None);continue
            a=k*pi/12
            X=x*powr(u,.92);Y=y*h+c;Z=z
            f=ease(805,1025,z)
            w=mix('hips','chest',f)
            if z<=752:
                Z+= (abs(u)**.65)*(34 if z==706 else 12)
                w=mix('hips','leg'+side(u),(.63 if z==706 else .29)*ease(0,90,abs(X)))
                if h>0:Y-=14*exp(-(X/34)**2)
            if wr:
                q=sin(3*a+.5+.35*wr)*wr*1.7
                X+=q*u;Y+=q*h
                Z+=wr*(4*sin(2*a-.9)+3*sin(a*3+.4))
            if z==824:Z+=4*sin(2*a-.9)+3*sin(a*3+.4)
            if z>=1102:
                if z<=1143:
                    X-=sgn(X)*(30 if z==1143 else (33 if z==1102 else 22))*abs(u)**5
                    if z==1143: Z-=7*abs(u)**6
                if z in (1190,1236,1279):
                    X-=sgn(X)*abs(u)**4*(21 if z!=1279 else 29)
                    Y*=1.03
                if z==1279:Z-=5*abs(u)**3
                if z==1305:
                    Z-=(13 if h<0 else 5)*abs(h)**2+12*abs(u)**3
                    if k%12 in (5,7):Y=sgn(h)*45;Z=1294
                    if k%12==6:Z=1304
                w=mix('chest','arm'+side(u),ease(112,258,abs(X))*ease(1090,1210,z)*.91)
                if z==1143:w=mix('chest','arm'+side(u),ease(130,206,abs(X))*.39)
            B.append(v((X,Y,Z),w,(z,0,0)))
        if z==706: hip=B
        if z==1143: A=[]
        if z!=706:
            join(last,B,tag,[] if z>1143 else [6,18], ([4,5,6,7,16,17,18,19] if z>1143 else []))
        if z in (824,):cut(B)
        A.append(B);last=B
    hole={}
    for s in (1,-1):
        def q(j,i):return A[j][(s*i)%24]
        hole[s]=[q(2,4),q(3,4),q(4,4),q(4,5),q(4,6),q(4,7),q(4,8),q(3,8),
                 q(2,8),q(1,8),q(0,8),q(0,7),q(0,6),q(0,5),q(0,4),q(1,4)]
        cut(hole[s])
    # bring trapezius to collar then neck
    for z,x,y,c,n,tag in [(1313,125,80,2,24,'top'),(1337,89,77,2,24,'top'),(1346,79,73,3,20,'collar'),(1342,70,63,3,20,'neck'),(1377,68,64,5,20,'neck')]:
        B=[]
        for k,u,h in circ(n):
            Z=z-((7 if z==1313 else 17) if h<0 else 4)*abs(h)**3
            if z==1377:Z=z+8*h
            B.append(v((x*u,y*h+c,Z),mix('chest','head',ease(1296,1380,Z)),(z,0,0)))
        join(last,B,tag,[len(last)//4,-len(last)//4])
        if z==1342:cut(B)
        last=B
    neck=B;cut(neck)
def legs(s):
    global crotch
    label=side(s)
    leg='leg'+label;shin='shin'+label
    if s==1:
        crotch=[v((0,y,z),{'hips':1}) for y,z in [(78,683),(0,672),(-71,681)]]
    a=[hip[(s*i)%24] for i in range(13)]+crotch
    a=a[2:]+a[:2]
    seam(hip[12],*crotch,hip[0])

    # free half of trousers
    for z,x,y,rx,ry,n in [
        (650,107,4,100,108,16),(592,111,1,97,98,16),(529,113,-2,101,102,16),
        (495,114,-3,104,105,16),(485,114,-3,101,101,16),(488,113,-4,69,69,12),
        (456,113,-6,63,64,12),(423,112,-9,60,61,12),(393,114,-2,58,59,12),
        (343,119,10,65,68,12),(303,122,14,62,63,12),(221,122,10,46,49,12),
        (154,121,4,38,41,12),(111,122,3,38,39,12),(85,123,0,43,52,12)]:
        tag='short' if z>=485 and z!=488 else 'leg'
        b=[]
        for k,u,h in circ(n):
            X=x+rx*u;Y=y+ry*h;Z=z
            if tag=='short':
                bump=(cos(k*pi*6/n+z*.011)*3+sin(k*pi*12/n-.2)*2)
                X+=u*bump;Y+=h*bump
                Z+= 7*h-3*u + 3*sin(2*pi*k/n*3+.9*s)
                if z==650: Z+=14*u
            elif z==488:Z+=7*h-3*u
            if z==85:Z-=17*h
            w=mix(leg,shin,ease(506,356,Z))
            if z==650:w=mix(leg,'hips',.10-.065*u)
            b.append(v((s*X,Y,Z),w,(z,0,0)))
        join(a,b,tag,[4,12] if z>488 else [(-len(a))//4])
        a=b
        if z in [485,85]:cut(a)
    # arch, heel, toe box
    for z,x,y,rx,fore,back,n in [(59,125,-7,49,88,64,12),(42,130,-34,56,112,94,16),
          (29,132,-50,59,121,111,20),(13,132,-51,59,122,111,20),(0,132,-50,55,114,105,16)]:
        b=[]
        for k,u,h in circ(n):
            l=powr(h,.77);Y=y+(fore if h<0 else back)*l
            X=x+rx*powr(u,.8)*(1-.24*max(0,h))-.12*(Y-y)
            if Y<-98:Y+=11*u*ease(-99,-155,Y)
            Z=z
            if z==59:Z-=h*7
            if z==42:Z-=8*max(0,-h)
            if z in (29,13):Z-=5*max(0,-h)
            b.append(v((s*X,Y,Z),{shin:1}))
        join(a,b,'foot',[len(a)//2]);a=b
    cut(a);cap(a,'sole')
def arms(s):
    label=side(s);arm='arm'+label;fore='fore'+label;hand='hand'+label
    a=hole[s]
    for z,x,y,rx,ry,lift,n in [
      (1197,208,0,36,76,76,16),(1165,228,0,49,72,60,16),(1126,234,0,55,64,27,12),
      (1081,241,1,55,62,12,12),(1028,249,5,48,53,7,12),
      (978,255,6,43,46,4,12),(950,260,1,46,49,5,12),(906,272,-5,51,56,8,12),
      (863,278,-6,46,48,8,12),(789,283,-7,35,38,5,12),
      (782,284,-7,44,45,6,12),(771,285,-8,45,46,6,12),(723,291,-8,42,43,5,12),
      (716,292,-9,33,34,4,12),(698,294,-11,32,33,3,12)]:
        b=[]
        for k,u,h in circ(n):
            X=x+rx*u;Y=y+ry*h;Z=z+lift*u
            if z==1193: Y*=1+.06*abs(u)
            if z>1100:
                f=ease(1340,1120,Z)*.6+.4*ease(135,233,X)
                if z<=1135:f=.98
                w=mix('chest',arm,f)
            elif z>820:w=mix(arm,fore,ease(1057,902,Z))
            else:w=mix(fore,hand,ease(766,676,Z))
            b.append(v((s*X,Y,Z),w,(z,0,0)))
        join(a,b,('band' if 723<=z<=782 else 'arm'),[3*len(a)//4]);a=b
    cut(a)
    def palm(X,Y,z,d=(0,0,0)):
        return v((s*(297+.87*X+.493*Y),-14-.493*X+.87*Y,z),{hand:1},d)
    # local palm ring, u from thumb side towards little finger
    palmrows=[a]
    for z,c,l,w in [(674,-3,44,33),(644,0,48,32),(616,2,48,25)]:
        b=[]
        for k,u,h in circ(12):
            X=powr(u,.72)*w+(669-z)*.095
            Y=c+l*powr(h,.85)
            if z==616 and k not in (0,6):
                Y=-46+24*(min(k,12-k)-1)
                X=5+sgn(u)*(20+4*abs(u))
            if k==11 and z==644:b.append(None);continue
            b.append(palm(X,Y,z+(6*h if z==616 else 0)))
        # rotate wrist seam to match orientation
        if z==674:a=a[-1:]+a[:-1]
        join(a,b,'hand',[3,9],([10,11] if z<=644 else []))
        a=b;palmrows.append(a)
    # separate digits sharing the palm. bases use 2 edges each side, 1 across
    P=palmrows
    thumb=[P[1][10],P[1][11],P[1][0],P[2][0],P[3][0],P[3][11],P[3][10],P[2][10]]
    cut(thumb)
    a=thumb
    for X,Y,z,r in [(-31,-57,640,18),(-39,-69,619,15),(-42,-73,600,13),(-42,-72,589,9)]:
        b=[]
        for k,u,h in circ(8):
            t=(k-3.65)*pi/4
            dx=cos(t);dy=sin(t)
            b.append(palm(X+dx*r,Y+dy*r,z-(dx*.5+dy*.65)*r))
        join(a,b,'hand',[6]);a=b
    cap(a,'hand')
    a=P[-1];cut(a)
    # 4 hexagonal finger roots partition the twelve knuckle edges
    # palm end runs 0..6 and 6..12. interpolate central knuckles
    cross=[a[0]]
    for j in range(1,4):
        cross.append(palm(5,-46+24*j,606+j*3))
    cross+=[a[6]]
    for j in range(4):
        b=[cross[j],a[1+j],a[2+j],cross[j+1],a[10-j],a[11-j]]
        seam(b[1],b[0],b[5])
        seam(b[2],b[3],b[4])
        start=614+3*j; length=[67,75,69,56][j]
        for frac,r in [(.23,10.6),(.51,10.7),(.86,10.1),(1,7.7)]:
            X=7+sin(frac*3)*5-frac**2*13
            Y=-36+25.3*j+(j-1.5)*4.5*frac
            Z=start-length*frac
            nxt=[]
            for k,u,h in circ(6):
                nxt.append(palm(X+r*1.18*u,Y+r*h,Z-u*r*.47*frac,(j+1,u,frac)))
            join(b,nxt,'finger',[0]);b=nxt
        cap(b,'finger')
head={'head':1}
def skull():
    global hairline
    a=neck
    ears=[]
    # jaw to temples. Nose projects continuously from the eye socket planes
    profiles=[
    #  z   halfwidth  front back center  nose
    (1362, 82, 119, 75, 0,0),
    (1373,103, 136, 90, 0,0),
    (1394,121, 146, 111,0,0),
    (1421,138, 150, 133,0,0),
    (1442,148, 155, 146,0,0),
    (1461,155, 157, 155,0,1),
    (1475,159, 157, 160,0,12),
    (1489,161, 155, 163,0,30),
    (1501,161, 153, 166,0,26),
    (1517,160, 151, 170,0,15),
    (1538,159, 150, 172,0,9),
    (1564,160, 153, 172,0,4),
    (1593,162, 155, 171,0,1),
    (1625,163, 151, 166,0,0)]
    for j,(z,x,y,r,c,tip) in enumerate(profiles):
        b=[]
        for k,u,h in circ(32):
            i=min(k,32-k)
            f=[0,.085,.184,.348,.531,.717,.87,.969,1][i] if i<=8 else u*sgn(u)
            if j in [5,6,7,8] and i==8:b.append(None);continue
            X=x*sgn(u)*f
            if i<=8:
                a1=[1,.992,.968,.943,.891,.774,.575,.308,0][i]
                Y=-a1*y-tip*[1,.78,.12,0,0,0,0,0,0][i]
                Y+=exp(-((z-1536)/26)**2)*[0,2,5,7,6,3,1,0,0][i]
                Y-=exp(-((z-1484)/23)**2)*[0,0,2,4,8,7,2,0,0][i]
                if i==3 and j in (4,5):Y+=4
            else:Y=h*r
            if i>=6:
                # undercut follows the skull
                recess=7*exp(-((z-1538)/51)**2)
                X-=recess*u
                Y-=recess*h
                if j>10:Y+=h*6;X+=u*6
            Z=z+max(h,0)*max(0,(1420-z))*.36
            if j==13:
                Z+=[5,6,10,14,18,13,3,-10,-19,-23,-26,-27,-29,-28,-27,-28,-31][i]
                X+=u*4;Y+=h*4
            b.append(v((X,Y,Z),head))
        if j>=4:ears.append(b)
        join(a,b,'skin',[round(len(a)*10/32),round(len(a)*22/32)],([6,7,8,9,22,23,24,25] if 5<=j<=9 else []))
        a=b
    hairline=a;cut(a)
    for s in [-1,1]:
        def at(j,i):return ears[j][i*s]
        # fill areas bordering the ear
        for j in range(5):
            for i in [6,9]:face('skin',at(j,i),at(j,i+1),at(j+1,i+1),at(j+1,i))
        a=[at(0,i) for i in range(7,10)]+[at(j,9) for j in range(1,5)]+[at(5,i) for i in range(9,6,-1)]+[at(j,7) for j in range(4,0,-1)]
        cut(a)
        for j,(x,y,z,w,h,c) in enumerate([(168,1,1485,46,49,0),(181,-7,1487,36,38,1),(185,-15,1489,23,27,2),(174,-9,1487,12,14,3)]):
            b=[]
            for k,u,t in circ(10):
                t0=(k-.8)*pi/5
                U=sin(t0);T=-cos(t0)
                b.append(v((s*(x+w*.68*U+h*.13*T),y+w*.78*U,z+h*T),head,(U,T,c+1)))
            join(a,b,'ear',[-2] if j<2 else [])
            a=b
        cap(a,'ear')
tips=set()
def hair():
    global grid_end
    # five swept forelocks, undercut nape and three rear waves 
    a=hairline
    grid=[a]
    for j,(z,w,d,c) in enumerate([(1646,169,157,4),(1672,153,130,6),(1700,134,104,7),(1729,103,77,14),(1741,65,50,14)]):
        b=[]
        for k,u,h in circ(32):
            lift=max(0,-h)**1.5*7*(1-j/5)-5*h
            P=(w*u+j*2,d*h+c,z+lift-9-10*max(0,h) if j>2 else z+lift-9)
            b.append(v(P,head))
        grid.append(b)
    grid_end=len(V)
    def tuft(lo,hi,start,end,loops,idx,back=False):
        # underside then crown side round root
        root=[grid[start][i%32] for i in range(lo,hi)]+[grid[j][hi%32] for j in range(start,end)]+[grid[end][i%32] for i in range(hi,lo,-1)]+[grid[j][lo%32] for j in range(end,start,-1)]
        cut(root);a=root
        for k,i in enumerate(root):
            ang=(k-(hi-lo)*.5)*2*pi/len(root)
            # per corner data for root may belong to more than one lock, set by face later
            lockD[idx,i]=(sin(ang),-cos(ang),0.)
        for j,(x,y,z,w,d,swing,pitch) in enumerate(loops):
            b=[]
            n=min(len(root),6 if j==len(loops)-1 else 8 if j>=2 else 10)
            for k,u,h in circ(n):
                ang=(k/n-(hi-lo)*.5/len(root))*2*pi
                U=sin(ang);H=-cos(ang)
                ax=radians(swing);ay=radians(pitch)
                X=cos(ax)*U*w+sin(ax)*sin(ay)*H*d
                Y=cos(ay)*H*d
                Z=-sin(ax)*U*w+cos(ax)*sin(ay)*H*d
                if back:X=-X;Y=-Y
                P=np.array((x+X,y+Y,z+Z))
                if j==0:
                    P=P*.68+np.array(V[root[round(k*len(root)/n)%len(root)]])*.32
                b.append(v(P,head))
                lockD[idx,b[-1]]=(U,H,(j+1)/(len(loops)+.45))
            if j==0:slot=len(root)*3//4
            next_slot=round(slot*n/len(a))%n
            seam(a[slot],b[next_slot])
            join(a,b,'curl'+str(idx));a=b;slot=next_slot
        tips.update(a)
        cap(a,'curl'+str(idx))
    specs=[
    (-8,-5,0,2,[(-159,-61,1645,35,34,-53,25),(-180,-66,1653,24,26,-65,17),(-199,-70,1665,12,15,-46,10),(-205,-69,1679,5,5,-21,0)]),
    (-5,-2,0,2,[(-110,-138,1663,42,31,-35,38),(-140,-137,1679,43,41,-59,9),(-176,-142,1694,29,30,-47,2),(-195,-144,1714,16,15,-24,0),(-202,-145,1738,5.6,5.6,1,0)]),
    (-2,1,0,2,[(-20,-167,1667,51,31,-9,36),(-41,-176,1697,49,41,-14,13),(-49,-168,1730,35,35,-8,-13),(-43,-157,1755,19,21,14,-23),(-24,-144,1782,5.5,6,37,-29)]),
    (1,4,0,2,[(66,-149,1666,43,32,23,29),(80,-157,1703,47,44,36,8),(108,-149,1729,36,38,55,-2),(138,-145,1746,18,17,75,-5),(166,-142,1749,6,6,95,-6)]),
    (4,8,0,2,[(143,-82,1646,39,46,46,20),(168,-93,1650,29,36,72,16),(192,-96,1658,23,26,60,9),(212,-96,1675,13,16,37,3),(222,-95,1692,5,6,19,0)]),
    (-2,2,2,4,[(7,-93,1730,53,28,13,13),(23,-89,1755,47,33,35,5),(49,-82,1776,32,32,48,-2),(78,-80,1790,15,16,65,0),(103,-78,1796,5.8,6,82,0)])]
    # rear locks radiate tangentially
    rear=[(9,13,1,3,[(143,100,1686,38,33,-24,35),(160,118,1695,29,31,-50,34),(178,136,1694,16,22,-85,27),(196,144,1689,6,6,-105,22)]),
        (13,18,1,3,[(22,161,1689,61,34,-18,51),(47,182,1698,48,34,-49,46),(75,195,1696,31,24,-74,38),(102,201,1686,16,14,-98,29),(117,202,1675,6,6,-121,28)]),
        (18,23,1,3,[(-107,133,1684,51,34,27,41),(-128,149,1694,37,33,65,40),(-152,166,1691,21,22,88,32),(-172,174,1682,7,6,116,16)])]
    masked=set()
    for idx,(lo,hi,st,en,L) in enumerate(specs+rear):
        for i in range(lo,hi):
            for j in range(st,en): masked.add((j,i%32))
        tuft(lo,hi,st,en,L,idx,idx>=len(specs))
    for j in range(5):
        a,b=grid[j:j+2]
        for k in range(32):
            if (j,k) not in masked:face('hair',a[k],a[(k+1)%32],b[(k+1)%32],b[k])
    c=[v((38*u+9,32*h+8,1758-12*h),head) for k,u,h in circ(12)]
    join(b,c,'hair');cap(c,'hair')
lockD={}
def build():
    torso();legs(1);legs(-1);arms(1);arms(-1)
    print('Body',len(V))
    skull();print('head',len(V));hair()
    used=sorted(set(i for f in F for i in f))
    print('complete',len(used),'tri',sum(len(f)-2 for f in F))
    inds={j:i for i,j in enumerate(used)}
    vs=np.array(V)[used]
    vs[:,2]*=1801.7578125/vs[:,2].max()
    # relax boundaries between patches
    adj={i:set() for i in used}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):
            adj[a].add(b);adj[b].add(a)
    for rep in range(4):
        prev=vs.copy()
        for i,j in enumerate(used):
            x,y,z=prev[i]
            t=0
            if hairline[0]<=j:
                t=.34*ease(1750,1700,z) if j<grid_end or j not in tips else 0
                if rep==3 and j>=hairline[0]:
                    if y<-38 and z>1610:
                        d=ease(1610,1680,z)*ease(1810,1720,z)
                        prev[i,0]+=d*7
                        prev[i,2]-=d*9*ease(-65,-160,y)
                    if y>60 and z>1610:prev[i,2]-=ease(1610,1670,z)*19*ease(10,115,y)
            if 1100<z<1304 and abs(x)>136:t=.31
            if 670<z<737 and abs(x)<215:t=.22
            if 1380<z<1443 and j<hairline[0] and abs(x)<145:t=.18
            if j>=hairline[0] and rep==1:
                prev[i,0]+=5*ease(1540,1730,z)
            vs[i]=prev[i]*(1-t)+t*np.mean([prev[inds[m]] for m in adj[j]],axis=0)
    for i,(x,y,z) in enumerate(vs):
        if z>1580:
            vs[i,0]+=19*ease(1610,1800,z)
            q=exp(-((z-1678)/66)**2)
            vs[i,2]-=q*ease(-117,-180,y)*14
        if 1350<z<1430 and abs(x)>72:
            vs[i,2]+=max(0,y+98)*.142*ease(72,110,abs(x))*ease(1430,1380,z)
        if 1350<z<1444 and y<-60:
            vs[i,0]*=1-.062*ease(1444,1380,z)
            vs[i,2]+=6*ease(1444,1380,z)*ease(30,84,abs(x))
        if 1352<z<1398 and abs(x)>43:
            vs[i,2]+=ease(1398,1372,z)*ease(43,91,abs(x))*ease(-106,-48,y)*14
        if 1380<z<1500 and abs(x)>110:vs[i,0]*=1+.026*exp(-((z-1450)/50)**2)
        if 1480<z<1503 and abs(x)<20 and y<-174:vs[i,1]+=5
    vs[:,2]*=1801.7578125/vs[:,2].max()
    for i,j in enumerate(used):
        x,y,z=vs[i]; X=abs(x)
        s=side(x)
        if 1080<z<1317 and X>=112:
            if z>1306:
                vs[i,2]-=6*ease(82,113,X)
                W[j]=mix('chest','head',.02)
                continue
            p=W[j].get('arm'+s,0)
            if X>135:
                vs[i,2]+=26*exp(-((X-171)/23)**2-((z-1128)/54)**2) + 13*exp(-((X-245)/58)**2-((z-1236)/65)**2)
                vs[i,0]-=sgn(x)*(13*exp(-((X-165)/24)**2-((z-1140)/68)**2)+8*ease(162,222,X)*ease(1060,1160,z))
            if z>1300 and X<134:
                vs[i,2]-=6*ease(82,113,X)
            f=ease(125,216,X)*.14*ease(1090,1190,z)
            if j in hole[sgn(x)]:f=.1
            elif p>.51:
                if D[j][0]==1197:f=.12+.46*ease(1240,1130,z)
                elif D[j][0]==1165:f=.68+.23*ease(1212,1130,z)
                else:f=.98
            W[j]=mix('chest','arm'+s,f)
        if 890<z<1073 and X>198:
            W[j]=mix('arm'+s,'fore'+s,ease(1082,874,z))
    # even out the shoulder rollover
    P=vs.copy()
    for i,j in enumerate(used):
        x,y,z=P[i]
        if 1235<z<1320 and abs(x)>127:
            vs[i]=.66*P[i]+.34*np.mean([P[inds[m]] for m in adj[j]],axis=0)
        if 450<z<884 and abs(x)>222:
            vs[i,0]+=sgn(x)*5.5*ease(882,720,z)
        if 1357<z<1397 and j>=neck[0] and j<hairline[0]:
            vs[i,2]+=(2.5*exp(-((abs(x)-86)/19)**2))
        if 0<=z<100:
            if y>0:vs[i,0]-=(x-123*sgn(x))*.115*ease(2,60,y)

    mesh=bpy.data.meshes.new('soft')
    mesh.from_pydata((vs*.001).tolist(),[],[[inds[k] for k in f] for f in F])
    mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('vol',bm.calc_volume(signed=True),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'bad verts',sum(not e.is_manifold for e in bm.verts))
    assert all(v.is_manifold for v in bm.verts) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh);bm.free()
    for p in mesh.polygons:p.use_smooth=True
    return mesh,used
