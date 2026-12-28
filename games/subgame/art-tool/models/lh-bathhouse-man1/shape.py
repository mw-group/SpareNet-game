"""Continuous retopology cage in mm. Rings have a local origin at the front."""
import math
from math import pi,sin,cos,exp,sqrt,radians,atan2
import numpy as np
T=2*pi
P=[];W=[];F=[];U=[];tags=[]
def sat(x):return max(0,min(1,x))
def ease(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def bell(a,w):return exp(-(a/w)**2)
def sp(a,p):return math.copysign(abs(a)**p,a)
def blend(a,b,f):return {a:1-f,b:f}
def v(x,y,z,w='head'):
    P.append((x,y,z));W.append({w:1} if type(w)==str else w)
    return len(P)-1
def verts(points,w='head'):return [v(*p,w) for p in points]
def face(name,ix,uv):
    F.append(ix);tags.append(name);U.append(uv)
def bridge(n,a,b,j,k=1,off=0,skip=None):
    m=len(a)
    assert m==len(b)
    for i in range(m):
        r=(off+i)%m
        if skip and skip(r):continue
        s=(r+1)%m
        face(n,[a[r],a[s],b[s],b[r]],[(i/m,j),((i+1)/m,j),((i+1)/m,k),(i/m,k)])
def tube(n,rings,off=0,rows=None,skip=None):
    if rows==None:rows=np.linspace(0,1,len(rings))
    for h,(a,b) in enumerate(zip(rings,rings[1:])):
        bridge(n,a,b,rows[h],rows[h+1],off,lambda i:skip and skip(i,h))
def cap(n,a,c,j=0,k=1,off=0):
    m=len(a)
    for i in range(m):
        face(n,[a[(i+off)%m],a[(i+1+off)%m],c],[(i/m,j),((i+1)/m,j),((i+.5)/m,k)])
def transition(n,a,b,j=0,k=1):
    m=len(a);l=len(b)
    i=h=0
    while i<m or h<l:
        oldh=h
        da=(i+1)*l;db=(h+1)*m
        ix=[a[i%m]];uv=[(i/m,j)]
        if da<=db or (i<m and abs(da-db)<min(m,l)*.48):
            i+=1;ix.append(a[i%m]);uv.append((i/m,j))
        if db<=da or (h<l and abs(da-db)<min(m,l)*.48):
            h+=1;ix.append(b[h%l]);uv.append((h/l,k))
        ix.append(b[oldh%l]);uv.append((oldh/l,k))
        face(n,ix,uv)
def cut(r,a,b,c,d):
    # clockwise boundary of rectangular patch, bottom at c
    at=lambda i,j:r[j][i%len(r[j])]
    return [at(i,c) for i in range(a,b)]+[at(b,j) for j in range(c,d)]+[at(i,d) for i in range(b,a,-1)]+[at(a,j) for j in range(d,c,-1)]
def roll(a,i):return a[i:]+a[:i]
def mid(i,n):return (i+n//2)%n-n//2
def torso():
    # hanging hem, obi, folded bodice, collar
    rings=[]
    data=[(390,204,150),(385,222,164),(395,229,169),(425,225,166),(476,211,155),(513,193,147),
    (533,180,139),(537,192,148),(547,196,151),(566,193,149),(569,189,146),
    (576,181,141),(596,190,150),(626,187,149),(676,176,141),(740,179,150),
    (805,184,149),(868,181,132),(914,154,106),(944,107,90),(951,83,75),(960,71,65),(968,71,64)]
    for j,(z,rx,ry) in enumerate(data):
        a=[]
        for i in range(24):
            t=i*T/24;side=1 if sin(t)>0 else -1
            s=abs(sin(t));co=cos(t);mag=1.0
            zz=z
            if j<=6:
                mag+=.02*sin(8*t+.4)*ease(6,2,j)+.027*sin(5*t-.3+j*.35)
                zz+=-6*co+3*sin(3*t)+2*sin(5*t)
            elif j<=11:zz+=3*sin(3*t)-4*co+2*sin(t)
            elif j<18:
                zz+=(-12*s*s+7*sin(3*t)+4*co)*bell(j-13,2)+6*cos(5*t+j)*bell(j-13,2)
                mag+=.027*cos(6*t+j*1.34)*bell(j-13,2)
            if 14<=j<=18 and abs(mid(i-6,12))<=2:
                d=abs(mid(i-6,12))/2
                zz=[700+14*d*d,755,807,863,917-23*d*d][j-14]
            if j>=19:zz+=(-14*co+2*sin(2*t))*ease(22,19,j)
            x=rx*sp(sin(t),.91)*mag;y=-ry*sp(co,.94)*mag
            if 14<=j<=18 and abs(mid(i-6,12))<=2:
                d=abs(mid(i-6,12))/2
                y=-[95,103,112,110,90][j-14]*mid(i-6,12)*.5*(-side)
                x=side*([164,180,185,184,153][j-14]-[23,32,36,35,21][j-14]*d*d)
            if j in [14,15] and abs(mid(i-6,12))==3:
                x*=.94
                if j==14:zz=692
            if 12<=j<=14:
                x*=1-[.035,.061,.018][j-12]*ease(.6,.97,s)
            w=blend('hips','chest' ,ease(405,694,[390,393,399,425,486,524,540,542,546,558,561,564,582,616][j] if j<=13 else z))
            if j<6:
                f=.31*ease(4,1,j)*ease(.05,.52,s)
                w['hips']-=f;w['legR' if side>0 else 'legL']=f
            if 14<=j<=18:
                f=(.10+.23*bell(j-16,1.9))*ease(.56,1,s)
                w=blend('chest','armR' if side>0 else 'armL',f)
            if j>17:w=blend('chest','head',ease(879,968,z))
            a.append(v(x,y,zz,w))
        rings.append(a)
    tube('coat',rings[:7],6,[0,.05,.115,.32,.65,.86,1])
    tube('obi',rings[6:12],6,[0,.14,.31,.68,.87,1])
    tube('blouse',rings[11:21],6,[0,.063,.15,.275,.44,.61,.76,.875,.96,1],lambda i,j:3<=j<7 and 4<=i%12<8)
    tube('neck',rings[20:],12)
    return rings
def leg(torso,side,crotch):
    tag='R' if side==1 else 'L'
    w=lambda f:blend('leg'+tag,'shin'+tag,f)
    # split pelvis at the gusset
    top=[torso[0][(side*i)%24] for i in range(13)]+crotch[::-1]
    top=roll(top,2)
    r=[top]
    data=[(359,108,101,118),(324,111,100,116),(274,116,106,109),(236,117,111,111),(221,118,111,111),(214,118,102,103),(198,118,82,84),(199,118,58,61),
          (175,118,56,58),(138,119,49,50),(103,120,45,45),
          (82,120,50,68),(67,121,60,102),(51,121,65,112),(36,121,65,112),
          (32,121,69,117),(25,121,71,120),(7,121,72,120),(0,121,68,117)]
    for j,(z,xx,rx,ry) in enumerate(data):
        ring=[]
        for i in range(16):
            t=i*T/16
            dy=[0,0,0,1,1,1,0,0,0,3,4,-7,-27,-36,-36,-36,-36,-36,-36][j]
            m=1+(.028*sin(5*t-j*.47)+.018*sin(8*t+.5))*ease(7,4,j)
            front=cos(t)
            x=rx*sp(sin(t),.92 if j<8 else (.79 if j>11 else 1))*m
            y=dy-ry*sp(front,.94 if j<12 else .78)*m
            zz=z
            if j==0:
                zz+=7*max(0,-sin(t))**2
                y*=1-.43*max(0,-sin(t))**2
                x=max(-xx,x)
            elif j<8:
                zz+=ease(7,5,j)*(4*sin(3*t)+5*sin(t)-2*front)
                x=max(x,7-xx)
            if j>=11:
                x*=1-.12*max(0,-front)
                zz+=max(0,-front)**2*[8,15,10,1,0,0,0,0][j-11]
                if j==12:
                    zz+=-4*max(0,front)+14*max(0,1-abs(front)*2)
                    if front>0:y-=5*front**3
                if j==13 and front>0:
                    zz+=2*front**2
                    y-=2*front**2
                if j in (13,14):y+=3*max(0,front)*sin(t)
                x-=.072*y
            wg=w(ease(348,154,z))
            if j<=1:
                wg=blend('hips','leg'+tag,[.354,.75][j]*ease(0,56,x+xx))
            ring.append(v(side*(xx+x),y,zz,wg))
        r.append(ring)
    tube('pants'+tag,r[:9],12,[0,.1,.26,.49,.64,.71,.77,.89,1])
    tube('calf'+tag,r[8:13],12,[0,.18,.5,.78,1])
    tube('foot'+tag,r[12:16],8,[0,.44,.78,1])
    tube('sole'+tag,r[15:],8,[0,.17,.36,.82,1])
    cap('base'+tag,r[-1],v(side*123,-36,0,w(1)))
def arms(torso,s):
    tag='R' if s==1 else 'L'
    arm='arm'+tag;fore='fore'+tag;hand='hand'+tag
    edge=cut(torso,4,8,14,18) if s>0 else cut(torso,16,20,14,18)
    # from front, over shoulder, to back then armpit
    edge=roll(edge,14 if s>0 else 6)
    if s>0:edge=[edge[(-i)%16] for i in range(16)]
    rings=[edge]
    data=[(209,827,88,105,43),(245,783,84,100,35),(267,730,89,100,30),
          (284,677,100,106,29),(286,661,101,107,29),(287,655,95,100,29),
          (279,666,76,83,29),(274,681,52,53,23),(276,653,51,52,20),
          (283,625,53,54,15),(300,565,45,46,13),(315,503,37,38,10),(319,487,36,36,8)]
    for j,(xx,z,rx,ry,deg) in enumerate(data):
        r=[]
        for i in range(16):
            t=i*T/16;a=radians(deg)
            m=1+(.029*sin(5*t+j*.57)+.018*cos(4*t-j*.7))*ease(7,4,j)
            x=xx+cos(a)*rx*sin(t)*m;y=-ry*cos(t)*m
            zz=z+sin(a)*rx*sin(t)*m
            if j==0:
                zz+=-1*max(0,sin(t))-7*max(0,-sin(t))
                x-=1*max(0,sin(t))**2
            if j<5:
                x+=.065*(zz-z)*cos(t*3+.6)
                zz+=(-1 if j==0 else 1)*sin(t)*6
                if j<3:
                    x+=[-1,7,8][j]*max(0,sin(t))**2
                    zz+=4*cos(t)**2
            if j<7:zz+=6*cos(2*t)
            if j<=4:
                inner=max(0,-sin(t))**2
                x+=[27,20,12,1,0][j]*inner
                zz+=[-20,-4,0,0,0][j]*inner
            wg=blend(arm,fore,[0,.15,.5,.71,.74,.75,.76,.805,.84,.925,1,1,1][j])
            if j==0:
                wg=blend('chest',arm,.51+.18*sin(t))
            if j==1:
                c=.21-.08*sin(t)
                wg[arm]-=c
                wg['chest']=c
            if j>=9:wg=blend(fore,hand,ease(515,434,z))
            r.append(v(s*x,y,zz,wg))
        rings.append(r)
    if s<0:
        # The reaching sleeve needs extra forward roll in the elbow bend.
        chest_shift=[(-.036,.049,-.075,.016),(-.069,-.013,-.033,0),(.014,-.083,-.022,.025)]
        fore_shift=[(.010,-.007,.053,-.043),(.093,.011,.116,-.038),(.012,.007,.064,.001),(-.001,.001,-.014,-.005)]
        for j,ring in enumerate(rings[:7]):
            for i,idx in enumerate(roll(ring,12)):
                w=W[idx]
                t=T*i/16
                basis=[1,-cos(t),sin(t),cos(2*t)]
                ch=sat(w.get('chest',0)+(np.dot(chest_shift[j],basis) if j<3 else 0))
                fo=min(1-ch,sat(w.get(fore,0)+(np.dot(fore_shift[min(j-1,3)],basis) if j else 0)))
                W[idx]={'chest':ch,arm:max(0,1-ch-fo),fore:fo}
    tube('sleeve'+tag,rings[:9],12,[0,.145,.35,.58,.79,.855,.895,.952,1])
    tube('arm'+tag,rings[8:],12,[0,.11,.29,.58,.87,1])
    grip(rings[-1],s,tag)
def grip(wrist,s,tag):
    # continuous toroidal grip with the four knuckles on the medial face
    h='hand'+tag
    rings=[]
    # outside contour in x-z, tunnel passes in Y
    for j,(y,rad) in enumerate([(-46,15),(-54,29),(-46,44),(-34,50),(-24,52),(-12,54),(0,53),(12,54),(24,52),(34,49),(44,43),(51,31),(45,15),(0,14)]):
        r=[]
        for i in range(16):
            t=i*T/16
            inner=max(0,-sin(t))
            rad1=rad
            if 3<=j<=9:rad1+=(2 if j%2 else -2.15)*max(inner,max(0,-cos(t))**2)
            # projecting thumb over curled index
            bump=bell(j-2.12,1.5)*bell(i-13,1.7)
            rad1+=23*bump
            dx=rad1*sp(sin(t),.84)
            if j in (0,12) and s>0:dx*=.9
            z=438+rad1*sp(cos(t),.81)*.96
            z-=15*bell(i-12,1.3)*bell(j-2,1.06)
            if j in [1,2,3] and i in (11,12,13):
                dx-=6
            if j>=9:z-=4.1*bell(i-12,1.6)*bell(j-10,2)
            if j in (0,12) and s>0:z=438+(z-438)*.95
            if j in (0,12):
                y=(-1 if j==0 else 1)*(48+6*max(0,-sin(t)))
            if j==12 and s>0:y=53
            if j==0 and s>0:y=-57
            if 4<=j<=8 and abs(mid(i,16))<=2:
                z=462+14*cos(t)+4*sin(t)
            elif 2<=j<=10:z-=10*max(0,cos(t))
            r.append(v(s*(330+dx),y-3-17*bump,z,h))
        rings.append(r)
    skip=lambda i,j:4<=j<8 and -2<=mid(i,16)<2
    rows=[0,.067,.145,.21,.26,.31,.36,.41,.46,.51,.578,.646,.72,.858,1]
    if s>0:
        tube('gripR',rings[:13],0,rows[:13],skip)
        cap('gripR',rings[0],v(329,-57,438,h),0,-.04)
        cap('gripR',rings[12],v(328,55,437,h),.72,.76)
    else:tube('gripL',rings+[rings[0]],0,rows,skip)
    opening=cut(rings,-2,2,4,8)
    bridge('palm'+tag,wrist,roll(opening,2),0,1,12)
def head(neck):
    # temple and nape turn into one continuous hairline
    rr=[]
    zs=[974,986,1006,1031,1065,1092,1115,1138,1170,1211,1260]
    line=[1260,1266,1255,1234,1210,1198,1183,1177,1158,1128,1094,1067,1045,1033,1025,1021,1020]
    for j,z in enumerate(zs):
        r=[]
        for i in range(32):
            t=T*i/32;a=abs(mid(i,32));co=cos(t)
            h=line[a]
            if a<=8:zz=z+(h-1260)*ease(1090,1260,z)
            else:zz=974+(z-974)*(h-974)/286
            if a>=9:
                # sparse nape surface
                zz=974+(h-974)*j/10
            rx=np.interp(zz,zs,[88,129,163,185,201,205,205,203,202,199,182])
            ry=np.interp(zz,zs,[89,119,145,162,173,176,176,173,170,167,154])
            x=rx*sp(sin(t),.95)
            y=-12-ry*sp(co,.85)
            if co>0:
                y-=8*bell(abs(x)-128,53)*bell(zz-1091,43)
                y+=4*bell(abs(x)-72,35)*bell(zz-1155,36)
                y-=3*bell(x,60)*bell(zz-1060,40)
            else:y+=26*abs(co)
            r.append(v(x,y,zz))
        rr.append(r)
    transition('jaw',neck,rr[0])
    def skip(i,j):
        return (i in (31,0) and 5<=j<7) or (i in (6,7,24,25) and 4<=j<8)
    tube('face',rr,16,[0,.067,.15,.25,.36,.45,.53,.605,.71,.84,1],skip)
    nose=cut(rr,-1,1,5,7)
    rings=[nose]
    for x,y,z,rz in [(27,-203,1115,19),(22,-216,1114,14)]:
        rings.append([v(x*sin((i-1)*T/8),y+3*cos((i-1)*T/8),z-rz*cos((i-1)*T/8)) for i in range(8)])
    tube('nose',rings,1,[0,.46,.77]);cap('nose',rings[-1],v(0,-221,1116),.77,1,1)
    for s,tag in [(1,'R'),(-1,'L')]:
        e=cut(rr,6,8,4,8) if s==1 else cut(rr,24,26,4,8)
        if s==1:e=[e[(1-i)%12] for i in range(12)]
        else:e=roll(e,1)
        rings=[e]
        for k in range(3):
            r=[]
            for i in range(12):
                t=i*T/12
                x=[219,237,243][k]+[13,11,10][k]*sin(t)-7*cos(t)-6*cos(t)**2
                z=1103-[58,51,32][k]*cos(t)
                y=-28-[48,38,24][k]*sin(t)+5*cos(t)
                r.append(v(s*x,y,z))
            rings.append(r)
        tube('ear'+tag,rings,0,[0,.37,.66,.86]);cap('ear'+tag,rings[-1],v(s*235,-25,1106),.86,1)
    hair(rr[-1],line)
def hair(last,line):
    rings=[last]
    for j in range(1,11):
        r=[]
        for i in range(32):
            a=abs(mid(i,32));s=1 if i<=16 else -1
            t=T*i/32
            front=ease(8.4,2,a);back=ease(7,13,a)
            rollwave=bell(a-4.6,2.5)
            # fan of upper waves, swept into the bun
            part=bell(a,.72)
            z0=line[a]
            brow=[1279,1313,1345,1360,1374,1382,1386,1386,1386,1387]
            temple=[1182,1196,1214,1239,1278,1313,1343,1365,1378,1384]
            nape=[1022,1048,1095,1141,1194,1252,1301,1341,1368,1382]
            z=(1-back)*(brow[j-1]*front+temple[j-1]*(1-front))+nape[j-1]*back
            z-=rollwave*[13,10,17,17,10,5,3,0,0,0][j-1]
            z-=part*[20,23,23,16,10,6,2,0,0,0][j-1]
            if j==1:z=z0+max(1,(z-z0)*.35)
            if j==2:z=max(z,z0+14)
            rx=np.interp(a,[0,3,5,7,9,12,16],np.array([
                [207,222,226,219,203,178,148,116,93,84],
                [220,237,242,235,215,188,156,122,95,84],
                [223,238,242,232,215,192,165,131,105,87],
                [220,229,239,242,235,216,182,148,112,90],
                [212,221,228,227,219,204,179,148,112,90],
                [194,214,230,236,229,211,184,151,113,91],
                [182,211,232,240,234,215,186,151,113,91]])[:,j-1])
            ry=rx*(.89+.07*back)
            g=bell(j-2.7,1.65)
            u=t+s*(.075*rollwave*(j-2)*bell(j-3,3)+.05*sin(j*.8+a*.45)*bell(a-11,3))
            scale=1-.072*part*g+.016*cos(7*t-j*.65)-.046*bell(a-7,1.2)*bell(j-2,1)
            x=rx*sin(u)*scale
            y=(-13+32*ease(1,10,j))+(-ry*sp(cos(u),.92))*scale
            if j<=2 and a>=8:
                y+=back*(6-3*j)
            if j==1:
                x0,y0,_=P[last[i]]
                if a>=9:x=x*.31+x0*.75;y=y*.31+y0*.75
            if j<9:
                # comb and roll
                w=bell(j-2-.29*a,1.6)*bell(a-3,3.1)
                curl=bell(j-4+.35*a,1.1)*bell(a-4,2.3)
                z+=w*14-8*curl
                y+=-w*8+12*curl
                z-=bell(j-2,1.7)*bell(a,.8)*8
                relief=(5*cos(a*2.1-j*.61)+2.8*sin(a*1.35+j*.43))*ease(7,11,a)*ease(1,4,j)
                y+=relief*.95
                x+=relief*sin(t)*.7
            if j>0:
                y+=front*[4,8,15,12,9,5,2,0,0,0][j-1]
                if 1<=j<=7:y+=3*sin(12*t+1.3*j)
            r.append(v(x,y,z))
        rings.append(r)
    tube('hair',rings,16,[0,.053,.137,.255,.377,.507,.635,.75,.85,.935,1])
    # rolled knot, slight skew
    small=[]
    for j,(z,rx,ry,cy) in enumerate([(1390,95,92,24),(1407,107,101,26),(1440,110,104,30),(1470,95,89,36),(1490,62,61,41),(1496,28,31,44)]):
        r=[]
        for i in range(14):
            t=i*T/14
            m=1+.025*sin(t*6+j*.6)
            r.append(v(rx*sin(t)*m+(j-2)*2,cy-ry*cos(t)*m,z-3*sin(t)))
        small.append(r)
    transition('knotneck',rings[-1],small[0])
    global stick
    stick=[cut(small,10,12,2,4),cut(small,2,4,0,2)]
    tube('knot',small,7,[0,.14,.35,.58,.8,.94],lambda i,j: (10<=i<12 and 2<=j<4) or (2<=i<4 and j<2))
    cap('knot',small[-1],v(7,44,1499.79257),.94,1,7)
def build():
    t=torso()
    crotch=[v(0,y,z,'hips') for y,z in [(-62,376),(0,364),(62,376)]]
    for s in [-1,1]:
        leg(t,s,crotch)
        arms(t,s)
    head(t[-1])
    glasses()
    pin()
    smooth()

    print('vertices',len(P),'triangles',sum(len(f)-2 for f in F))
def glasses():
    ends=[]
    for s,tag in [(-1,'L'),(1,'R')]:
        rr=[]
        for i in range(20):
            a=i*T/20;ring=[]
            for k in range(6):
                t=k*T/6
                r=54+6.2*cos(t)
                x=79+r*sin(a);z=1151+r*cos(a)
                y=-215+.00259*x*x+6.2*sin(t)+.027*(z-1150)
                ring.append(v(s*x,y,z))
            rr.append(ring)
        tube('rim'+tag,rr+[rr[0]],3,skip=lambda i,j:i in(5,0) and j in (4,5,14,15))
        for j in [5,15]:
            for i in [j-1,j+1]:
                for k in [-1,0,1]:
                    idx=rr[i][k];x,y,z=P[idx]
                    P[idx]=(x,y,1151+(z-1151)*.4)
        # boundary starts at rear, up, through front to down
        edge=[cut(rr,-1,1,4,6)[(3-i)%8] for i in range(8)]
        end=[cut(rr,-1,1,14,16)[(3-i)%8] for i in range(8)]
        ends.append(end)
        rings=[edge]
        for x,y,z,dx,dy,r in [(158,-154,1151,.98,.2,6.8),(191,-134,1151,.55,.84,5),(212,-93,1153,.28,.96,5),(217,-70,1156,.2,.98,5)]:
            rings.append([v(s*(x-r*dy*cos(i*T/8)),y+r*dx*cos(i*T/8),z+r*sin(i*T/8)) for i in range(8)])
        tube('temple'+tag,rings,0,[0,.145,.37,.74,.94])
        cap('temple'+tag,rings[-1],v(s*220,-63,1155),.94,1)
    rings=[ends[0]]
    for x,z in [(-12,1156),(0,1158),(12,1156)]:
        rings.append([v(x,-215+5.8*cos(i*T/8),z-5.8*sin(i*T/8)) for i in range(8)])
    tube('bridge',rings+[ends[1]])
def pin():
    for s,tag in [(-1,'L'),(1,'R')]:
        data=[(107,12),(137,14),(144,14),(155,26),(172,32),(190,26),(200,14)] if s<0 else [(107,12),(172,12),(179,9)]
        rr=[]
        for x,r in data:
            rr.append([v(s*x+.197*r*sin(i*T/8),26-r*cos(i*T/8),1431-.197*s*x+.98*r*sin(i*T/8)) for i in range(8)])
        rows=[0,.31,.36,.52,.68,.83,.935] if s<0 else [0,.8,.92]
        e=stick[int(s>0)]
        bridge('pinroot'+tag,[e[(7-i)%8] if s>0 else e[(3+i)%8] for i in range(8)],rr[0],0)
        tube('pin'+tag,rr,0,rows)
        cap('pin'+tag,rr[-1],v(-204 if s<0 else 182,26,1471 if s<0 else 1395),rows[-1],1)

def smooth():
    links=[set() for _ in P];mask={}
    for f,label in zip(F,tags):
        for i,j in zip(f,f[1:]+f[:1]):
            links[i].add(j);links[j].add(i)
            x,y,z=P[i];x=abs(x)
            if label.startswith(('sleeve','blouse')) and x>112 and z>737:mask[i]=.54
            if label.startswith(('sleeve','blouse')) and 146<x<210 and 688<z<739:mask[i]=.36
            if label.startswith(('face','ear')) and x>155 and y>-105:mask[i]=.37
            if label.startswith('ear') and x>229:mask[i]=.26
            if label=='hair' and y>22:mask[i]=.25
            if label=='hair' and y<-60 and x>45 and 1220<z<1325:mask[i]=.31
            if label=='hair' and y<-127 and z>1215:mask[i]=.29*ease(0,85,x)
            if label=='knot' and 1396<z<1475 and x>50:mask[i]=.23
            if label.startswith(('grip','palm')) and z>457:mask[i]=.25
            if label.startswith('grip') and y<-42 and x<312:mask[i]=.36
            if label.startswith('pants') and z>349:mask[i]=.24
    for _ in range(3):
        xyz=np.array(P)
        for i,f in mask.items():P[i]=tuple(xyz[i]*(1-f)+f*xyz[list(links[i])].mean(0))
