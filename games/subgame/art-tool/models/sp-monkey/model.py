from math import sin,cos,pi,sqrt,atan2,exp
import numpy as np
from mathutils import Vector
V=[];W=[];F=[];T=[];seams=set(); P={}
tau=2*pi
def side(s):return '.L' if s==1 else '.R'
def blend(*pairs):
    w={}
    for k,v in zip(pairs[::2],pairs[1::2]):
        if v>0:w[k]=w.get(k,0)+v
    ks=sorted(w,key=w.get,reverse=True)[:4]
    return {k:w[k]/sum(w[x] for x in ks) for k in ks}
def sat(t):return min(1,max(t,0))
def mix(a,b,t):return a+(b-a)*t
def vertex(p,w='head'):
    V.append(Vector(p));W.append({w:1.} if type(w)==str else w);return len(V)-1
def ring(n,fun):
    return [fun(i*tau/n,i) for i in range(n)]
def setp(tag,v,p):
    P.setdefault(tag,{})[v]=p
    return v
def face(tag,*ids):
    F.append(list(ids));T.append(tag)
def stitch(tag,r,q,skip=()):
    assert len(r)==len(q)
    for i in range(len(r)):
        if i in skip:continue
        j=(i+1)%len(r)
        face(tag,r[i],r[j],q[j],q[i])
def cut(*path):
    for a,b in zip(path,path[1:]):seams.add(tuple(sorted((a,b))))
def border(path):cut(*path,path[0])
def cap(tag,r,c):
    for i in range(len(r)):face(tag,r[i-1],r[i],c)
def join(tag,r,q):
    # Align loops to minimize twisting
    opts=[]
    for a in (r,r[::-1]):
        for i in range(len(a)):
            b=a[i:]+a[:i]
            opts.append((sum((V[b[j]]-V[q[int(j*len(q)/len(b)+.5)%len(q)]]).length_squared for j in range(len(b))),b))
    r=min(opts)[1]
    n,m=len(r),len(q)
    i=j=0
    while i<n or j<m:
        d=(i+1)/n-(j+1)/m
        l=[r[i%n]]
        if d<.00001:i+=1;l.append(r[i%n])
        if d>-.00001:j+=1;l.append(q[j%m])
        l.append(q[(j-1 if d>-.00001 else j)%m])
        face(tag,*l)
    return r
def patch(rows,i,j,a,b):
    n=len(rows[0])
    return ([rows[a][x%n] for x in range(i,j)]+[rows[y][j%n] for y in range(a,b)]
            +[rows[b][x%n] for x in range(j,i,-1)]+[rows[y][i%n] for y in range(b,a,-1)])
def grid(rows,tags,holes=[]):
    for k,(a,b) in enumerate(zip(rows,rows[1:])):
        stitch(tags[k] if type(tags)==list else tags,a,b,[c%len(a) for x,y,u,v in holes if u<=k<v for c in range(x,y)])
def pathcut(rows,i):cut(*[r[i] for r in rows])
def stats(name):print(name,len(V),sum(len(f)-2 for f in F))
# trunk and the two folds of the collar
def bodyw(z):
    b=sat((z-254)/135);c=sat((z-366)/136);d=sat((z-514)/124);e=sat((z-593)/98)
    return blend('hips',1-b,'spine',min(b,1-c),'chest',min(c,1-d),'neck',min(d,1-e),'head',e)
body=[]
for k,(z,rx,ry,cy) in enumerate([
(221,193,134,1),(260,209,164,1),(304,211,176,0),(322,223,184,0),(338,231,195,-3),(368,232,195,-5),(381,218,187,-6),
(422,194,168,-6),(458,185,160,-3),(500,179,148,0),(544,161,134,1),(577,144,124,1),(590,160,139,0),
(607,191,163,0),(628,201,177,0),(649,198,174,0),(659,190,168,0),(676,207,178,0),(698,207,179,0),(716,192,164,0),(723,174,154,0)]):
    def section(t,i):
        zz=z+(6*sin(2*t-.3)+2*cos(t))*(1 if 3<=k<=10 else 0)
        if k>=12:zz+=sin(t+.1)*(11 if k==16 else 6)+4*cos(2*t)
        if 8<=k<=11:zz+=(k-9)*9*sin(t)**6
        x=rx*sin(t);y=cy-ry*cos(t)
        if 8<=k<=11 and abs(sin(t))>.8:y=cy-(ry*.86)*cos(t)
        w=bodyw(zz)
        if 8<=k<=11 and abs(sin(t))>.74:
            a=sat((abs(sin(t))-.73)*2.45)
            w=blend('chest',1-a,'shoulder'+side(1 if x>0 else -1),a)
        if k==0:
            a=abs(sin(t))*.46
            w=blend('hips',1-a,'leg1'+side(1 if x>0 else -1),a)
        v=vertex((x,y,zz),w)
        setp('shirt',v,(t,z,k)); setp('wrap',v,(t,k,0))
        return v
    body.append(ring(20,section))
grid(body,['pelvis']*3+['shirt']*9+['wrap']*8,[(9,11,1,3),(3,7,8,11),(-7,-3,8,11),(0,2,13,15)])
for i in (3,12,16,20):border(body[i])
pathcut(body[3:],10)
pathcut(body[:4],0)
pathcut(body[:4],10)
# knit scarf end
r=patch(body,0,2,13,15)
border(r)
rows=[]
for k,(cx,cy,z,rx,ry,skew) in enumerate([(60,-178,615,54,20,12),(67,-194,589,57,24,14),(72,-203,535,57,24,15),(77,-215,478,56,24,16),(83,-227,422,60,26,18),(87,-229,398,58,24,18),(89,-231,384,53,20,18),(90,-233,367,57,22,17),(90,-233,352,52,18,16)]):
    def point(t,i):
        v=vertex((cx+sin(t)*rx,cy-cos(t)*ry+skew*sin(t),z+sin(t)*6),bodyw(min(590,z+9)))
        return setp('end',v,(sin(t),z,cos(t)))
    q=ring(8,point)
    if k==0:
        for v in r:setp('end',v,((V[v].x-60)/60,640,.5))
        r=join('end',r,q)
    else: stitch('end',r,q)
    rows.append(q);r=q
cap('end',r,setp('end',vertex((90,-234,345),bodyw(351)),(0,345,0)))
pathcut(rows,2);pathcut(rows,6)
cut(rows[-1][2],len(V)-1,rows[-1][6])
# pelvis down to legs
crotch=[vertex((0,y,z),'hips') for y,z in [(-77,181),(0,162),(77,181)]]
cut(body[0][0],*crotch,body[0][10])
for s in (1,-1):
    sideid=side(s)
    base=[body[0][(s*i)%20] for i in range(11)]+crotch[::-1]
    last=base
    rows=[]
    for k,(z,cx,cy,rx,ry) in enumerate([(197,105,-7,91,101),(166,111,-13,87,93),(132,113,-8,80,85),(109,115,-2,75,78),(96,117,-8,82,90),(86,124,-40,98,128),(66,129,-57,110,149),(42,131,-59,114,157),(18,130,-58,105,144),(4,129,-56,94,134),(0,127,-51,63,87)]):
        def leg(t,i):
            t=t-2*pi/14
            x=cx+rx*sin(t)+max(-cos(t),0)*(-9)-cos(t)*10
            y=cy-ry*cos(t)
            zz=z
            if k==0:zz-=31*max(-sin(t),0)**3
            if k==1:zz-=14*max(-sin(t),0)**3
            if k==4:zz+=7*cos(t)
            if k>=5 and k<9:
                x+=sin(t)*8*max(cos(t),0)
                if i in [0,2]:y+=9;zz-=4
            a=sat((z-169)/91)*.52
            b=sat((211-z)/90)
            c=sat((140-z)/61)
            d=sat((-y-83)/76)*c
            w=blend('hips',a,'leg1'+sideid,1-b-a,'leg2'+sideid,min(b,1-c),'foot'+sideid,c-d,'toe'+sideid,d)
            return vertex((s*x,y,zz),w)
        q=ring(14,leg)
        tag='legs' if k<5 else 'feet'
        if not k:base=join(tag,base,q)
        else:stitch(tag,last,q)
        rows.append(q);last=q
    cap('feet',last,vertex((s*126,-50,0),'foot'+sideid))
    pathcut([base]+rows,12)
    border(rows[4]);border(rows[8])
    # separate crotch dart
    cut(base[12],base[13],base[0],base[1],base[2])
    cut(*base[7:13])
stats('legs')
# swept, coiled tail
def sweep(pts,n,r,tag,weights,attr,split=False):
    rows=[];ax=None;length=0
    for k,(x,y,z,rad) in enumerate(pts):
        p=Vector((x,y,z));d=(Vector(pts[min(len(pts)-1,k+1)][:3])-Vector(pts[max(0,k-1)][:3])).normalized()
        if k:length+=(p-Vector(pts[k-1][:3])).length
        if ax is None:ax=Vector((0,-1,0))
        ax=(ax-d*d.dot(ax)).normalized()
        ay=d.cross(ax).normalized()
        q=ring(n,lambda t,i:setp(tag,vertex(p+rad*(cos(t)*ax+sin(t)*ay),weights(k)),attr(t,length,k)))
        if not k:
            r=join(tag,r,q)
            border(r)
            for i,v in enumerate(r):setp(tag,v,attr(i*tau/len(r),-32,0))
        else:stitch(tag,r,q)
        rows.append(q);r=q
    cap(tag,r,setp(tag,vertex(p+d*rad*.38,weights(k)),attr(0,length+10,k)))
    pathcut(rows,n//2)
    if split: pathcut(rows,0);cut(q[0],len(V)-1,q[n//2])
    return rows
def tailw(i):
    a=sat((i-2.8)/4);b=sat((i-9.5)/4.5)
    return blend('tail1',1-a,'tail2',a-b,'tail3',b)
tail=sweep([(0,201,294,49),(-22,250,267,48),(-67,301,241,44),(-134,345,225,42),(-214,375,224,41),(-300,392,234,41),(-381,400,257,42),(-451,403,296,43),(-507,401,349,44),(-542,397,410,45),(-554,392,473,45),(-539,387,536,45),(-501,382,590,45),(-449,377,621,44),(-389,371,628,43),(-335,365,608,41),(-297,358,571,39),(-284,349,524,38),(-297,339,482,36),(-329,329,458,34),(-366,320,457,30),(-390,313,472,22)],9,patch(body,9,11,1,3),'tail',tailw,lambda t,l,i:(t,l,i))
border(tail[9])
# arms. Cross section axes point up/out and forward.
for s in (1,-1):
    sid=side(s)
    armhole=patch(body,3,7,8,11) if s>0 else patch(body,-7,-3,8,11)
    border(armhole)
    rows=[]
    for k,(x,y,z,r,h,ang,shoulder,upper,lower,hand) in enumerate([
        (209,0,510,73,73,24,.42,.58,0,0),(240,-3,483,75,72,39,.12,.88,0,0),(270,-7,456,70,66,42,0,.78,.22,0),
        (294,-12,430,73,71,44,0,.44,.56,0),(310,-17,411,71,70,49,0,.17,.83,0),(316,-19,404,77,75,49,0,.12,.88,0),
        (337,-26,378,77,75,49,0,0,.89,.11),(348,-29,367,67,67,49,0,0,.73,.27),
        (351,-32,363,53,56,49,0,0,.56,.44),(366,-34,344,55,65,47,0,0,.24,.76),
        (386,-39,324,57,72,46,0,0,.07,.93),(404,-43,304,51,73,47,0,0,0,1)]):
        def pt(t,i):
            u=r*cos(t)*(1.14 if k>=9 else 1);v=h*sin(t)*(1.075 if k>=9 else 1); a=ang*pi/180
            wf=(.19 if k==10 else .44 if k==11 else 0)
            w=blend('shoulder'+sid,shoulder,'arm1'+sid,upper,'arm2'+sid,lower,'hand'+sid,hand-wf,'fingers'+sid,wf)
            return setp('sleeve',vertex((s*(x+u*sin(a)),y-v,z+u*cos(a)),w),(t,((x-198)**2+(z-512)**2)**.5,0))
        rows.append(ring(12,pt))
    for v in armhole:setp('sleeve',v,(atan2(-V[v].y,V[v].z-507)%tau,-22,0))
    join('sleeve',armhole,rows[0])
    grid(rows,['sleeve']*8+['hand']*3,[(3,5,9,11)])
    pathcut(rows,6);border(rows[8])
    # thumb
    r=patch(rows,3,5,9,11)
    border(r);pars=[]
    for x,y,z,a,w in [(351,-115,325,36,.52),(349,-140,304,34,.87),(350,-145,283,26,1)]:
        q=ring(8,lambda t,i:vertex((s*(x+a*cos(t)),y-a*.66*sin(t),z+a*.75*sin(t)),blend('thumb'+sid,w,'hand'+sid,1-w)))
        if not pars: join('hand',r,q)
        else:stitch('hand',r,q)
        pars.append(q);r=q
    cap('hand',r,vertex((s*353,-146,271),'thumb'+sid))
    pathcut(pars,4)
    # three rounded finger lobes, webbed at knuckle
    r=rows[-1]
    p1=vertex((s*404,-67,303),blend('hand'+sid,.39,'fingers'+sid,.61))
    p2=vertex((s*404,-18,303),W[p1])
    cut(r[1],p1,r[5]);cut(r[-1],p2,r[7])
    for g,base in enumerate([[r[1],r[2],r[3],r[4],r[5],p1],[r[-1],r[0],r[1],p1,r[5],r[6],r[7],p2],[r[7],r[8],r[9],r[10],r[11],p2]]):
        xx=422+(g==1)*7;yy=-43+(g-1)*52;zz=278+(g==2)*7
        last=base
        for k in range(2):
            def fp(t,i):
                u=cos(t)*(46-16*k)
                return vertex((s*(xx+u*.74+k*5),yy-sin(t)*(26-k*4),zz+u*.68-21*k),blend('fingers'+sid,.87+.13*k,'hand'+sid,.13-.13*k))
            q=ring(len(base),fp)
            if not k:aligned=join('hand',last,q);cut(aligned[len(q)//2],q[len(q)//2])
            else:stitch('hand',last,q);cut(last[len(q)//2],q[len(q)//2])
            last=q
        cap('hand',last,vertex((s*(xx+7),yy,zz-31),'fingers'+sid))
stats('arms')
def headw(x,z,t):
    a=sat((z-720)/38)
    w=bodyw(723) if z<740 else {'head':1.}
    j=exp(-(x/138)**2)*sat((842-z)/76)*sat((z-719)/30)*max(cos(t),0)**3*.64
    return blend('head',1-j-(1-a)*.13,'jaw',j,'neck',(1-a)*.13)
# Skull and cheek volume
head=[]
profiles=[(738,216,198),(755,253,227),(787,291,248),(820,312,268),(855,322,273),(880,324,271),
          (916,321,270),(950,314,266),(983,302,257),(1017,285,246),(1044,270,232),
          (1067,265,221),(1080,274,231),(1103,267,225),(1134,248,210),(1152,228,195),
          (1159,207,176),(1183,164,139),(1198,103,90)]
def face_y(x,z):
    dep=np.interp(z,[k[0] for k in profiles],[k[2] for k in profiles])
    rx=np.interp(z,[k[0] for k in profiles],[k[1] for k in profiles])
    y=dep*sqrt(max(0,1-(x/rx)**2))
    y+=57*exp(-(x/150)**2-((z-828)/72)**2)
    y+=23*exp(-((abs(x)-158)/86)**2-((z-841)/82)**2)
    y+=12*exp(-((abs(x)-101)/116)**2-((z-958)/102)**2)
    return -y
for k,(z,rx,ry) in enumerate(profiles):
    def skull(t,i):
        j=min(i,36-i)
        x=rx*sin(t)
        y=-ry*cos(t)
        zz=z
        if k<=10:
            if j<=6:x=(1 if i<=18 else -1)*[0,37,77,118,157,198,236][j]*rx/305
            if j<=6:y=face_y(x,z)
            if j==7:x=(1 if i<18 else -1)*rx*.918;y=-ry*.399
            if 7<=j<=9 and k==2:zz-=7
        if k>=6:
            f=sat((k-6)/5)*sat((18-k)/3)
            zz+=f*(-36*(1-cos(t))+8*sin(t))
        if k in (8,9,10) and j<=6:zz+= [8,3,1][k-8]
        v=vertex((x,y,zz),headw(x,zz,t))
        return setp('band',v,(t,k,0))
    head.append(ring(36,skull))
join('fur',body[-1],head[0])
grid(head,['fur']*11+['band']*5+['crown']*2,[(-4,4,1,5),(-5,-1,5,8),(1,5,5,8),(8,10,2,8),(-10,-8,2,8),(-1,1,5,6), (3,6,13,16),(-5,1,16,18)])
cap('crown',head[-1],vertex((0,0,1200)))
for k in (11,16):border(head[k])
pathcut(head[:12],10);pathcut(head[:12],-10)
# cut behind ears along seam
pathcut(head[11:17],18)
stats('skull')
# mouth. 9 x 7 lattice across the lip and recessed smile
def mouthw(u,h):
    b=abs(u)**1.55
    return blend('head',(1-b)*(1-h),'jaw',(1-b)*h,'mouth'+side(1 if u>=0 else -1),b)
mr=[]
for k,(width,zc,corner,depth,jaw) in enumerate([(135,758,795,-2,.66),(126,774,824,-7,.89),(119,783,848,-3,.96),(115,792,849,7,.91),(115,805,850,12,.63),(116,813,852,9,.08),(119,824,853,-1,0),(125,833,860,-5,0),(136,846,868,-1,0)]):
    row=[]
    for i in range(9):
        u=(i-4)/4
        x=width*u;z=mix(zc,corner,abs(u)**2.05)
        if k in [3,4,5] and not i%8:
            row.append(mr[2][i]);continue
        if k==6 and i%8==0:row.append(mr[2][i]);continue
        if k in [0,1,7,8]:
            w=mouthw(u,jaw)
            f=[.47,.78,0,0,0,0,0,.76,.43][k]
            w=blend('head',1-(w.get('jaw',0)+w.get('mouth'+side(1 if u>0 else -1),0)*f),'jaw',w.get('jaw',0),'mouth'+side(1 if u>0 else -1),w.get('mouth'+side(1 if u>0 else -1),0)*f)
        else:w=mouthw(u,jaw)
        if k in [3,4] and abs(u)<.75:
            a=(.25 if k==3 else .135)*(1-abs(u)*1.25)
            w={name:v*(1-a) for name,v in w.items()};w['tongue']=a
        v=vertex((x,face_y(x,z)+depth,z),w)
        setp('smile',v,(u,k,0));row.append(v)
    mr.append(row)
for k in range(8):
    for i in range(8):
        poly=list(dict.fromkeys([mr[k][i],mr[k][i+1],mr[k+1][i+1],mr[k+1][i]]))
        face('smile',*poly)
# Stitch outer lip patch to skull
for i in range(8):
    face('fur',head[1][i-4],head[1][i-3],mr[0][i+1],mr[0][i])
    face('fur',head[5][i-4],head[5][i-3],mr[-1][i+1],mr[-1][i])
for s in (1,-1):
    i=8 if s==1 else 0
    r=[head[k][s*4] for k in range(1,6)]
    q=[mr[k][i] for k in [0,1,2,7,8]]
    for j in range(4):face('fur',r[j],r[j+1],q[j+1],q[j])
# nose embossed above upper lip
r=patch(head,-1,1,5,6)
# position nose base extending downward
for v in head[5][-1:]+head[5][0:2]:
    V[v].z=854 if abs(V[v].x)<20 else 863
    V[v].y=face_y(V[v].x,V[v].z)
for a,radius,y in [(43,21,-327),(36,19,-342)]:
    q=ring(12,lambda t,i:vertex((a*cos(t),y+cos(t)**2*6,884+radius*sin(t)+3*cos(t)**2)))
    join('fur',r,q);r=q
cap('fur',q,vertex((0,-348,884)))
# fitted eye beds, lids and brows
for s in (1,-1):
    sid=side(s)
    er=[]
    for k,(z,arc,rise,depth,lid) in enumerate([(884,5,0,1,0),(896,10,0,-3,0),(913,3,0,-12,.10),(935,-4,0,-16,.5),(957,-12,0,-13,.91),(968,-17,0,-7,1),(982,-14,0,-2,.68)]):
        row=[]
        for j in range(7):
            u=(j-3)/3
            x=s*(115+u*(65 if 0<k<6 else (60 if k==6 else 71)))
            zz=z+arc*u*u+u*2
            if j in (0,6) and 0<k<6:zz=[0,904,915,929,943,951,0][k]+u*2
            l=lid*(1-.35*u**4)
            v=vertex((x,face_y(x,zz)+depth*(1-.69*u**2),zz),blend('lid'+sid,l,'head',1-l))
            setp('eye',v,(u,k,s));row.append(v)
        er.append(row)
    for k in range(6):
        for j in range(6):face('eye',er[k][j],er[k+1][j],er[k+1][j+1],er[k][j+1])
    for k,h in [(0,5),(6,8)]:
        r=[head[h][s*x] for x in range(1,6)];q=er[k]
        for j in range(4):face('fur',r[j],r[j+1],q[j+2],q[j+1])
        face('fur',r[0],q[0],q[1]);face('fur',r[-1],q[-2],q[-1])
    for j,b in [(0,1),(6,5)]:
        r=[head[h][s*b] for h in range(5,9)]
        for k in range(3):
            face('fur',r[k],r[k+1],er[2*k+1][j],er[k*2][j])
            face('fur',r[k+1],er[2*k+2][j],er[k*2+1][j])
    for k in (8,9,10):
        for j in range(1,6):
            v=head[k][s*j];w=[.28,1,.61][k-8]*[.5,.93,1,.95,.44][j-1]
            W[v]=blend('head',1-w,'brow'+sid,w)
            if k==9:V[v].y-=7
stats('features')
# Ears are a rolled bowl, with the back stitched into the skull
for s in (1,-1):
    r=patch(head,8,10,2,8) if s>0 else patch(head,-10,-8,2,8)
    border(r)
    sid=side(s); rows=[]
    for k,(x,y,z,rx,rz,tilt) in enumerate([(327,26,882,53,102,.52),(370,44,886,103,137,.29),(393,18,889,135,155,.21),(399,-17,890,144,160,.20),(401,-55,891,139,154,.21),(403,-78,892,116,130,.20),(403,-68,892,95,109,.2),(402,-37,892,83,93,.2),(395,-8,889,48,55,.2)]):
        def ear(t,i):
            xx=[322,356,388,393,392,389,391,394,394][k]+[10,30,78,110,114,99,80,67,41][k]*cos(t)+sin(t)*6
            yy=[5,22,6,-30,-67,-91,-77,-47,-19][k]+[72,101,109,101,86,63,47,35,21][k]*cos(t)
            w=sat((xx-298)/179)*.26
            return setp('ears',vertex((s*xx,yy,z+rz*sin(t)),blend('head',1-w,'ear1'+sid,w)),(cos(t),sin(t),k))
        q=ring(16,ear)
        if not k:
            r=join('ears',r,q)
            for i,v in enumerate(r): setp('ears',v,(cos(i*tau/16),sin(i*tau/16),-1))
        else:stitch('ears',r,q)
        rows.append(q);r=q
    cap('ears',r,setp('ears',vertex((s*394,-12,889),W[r[3]]),(0,0,9)))
    border(rows[3]);pathcut(rows[:4],8)
stats('ears')
# knitted pom
r=patch(head,3,6,13,16);border(r)
ax=Vector((.6,-.53,.61)).normalized();ex=ax.cross(Vector((0,0,1))).normalized();ey=ex.cross(ax)
rows=[]
for k,(h,rad) in enumerate([(0,54),(29,77),(70,97),(112,86),(143,59),(158,32)]):
    def pom(t,i):
        c=Vector((193,-166,1120))+ax*h
        return vertex(c+(ex*cos(t)+ey*sin(t))*(rad+4*cos(t*5+k*1.7)))
    q=ring(12,pom)
    if not k:join('pom',r,q)
    else:stitch('pom',r,q)
    rows.append(q);r=q
cap('pom',r,vertex(Vector((193,-166,1120))+ax*165))
border(rows[2]);pathcut(rows[:3],0)
# high swept lock of plush hair
sweep([(-64,-122,1173,52),(-83,-134,1208,62),(-130,-151,1220,55),(-172,-153,1212,55),(-212,-147,1227,41),(-236,-135,1253,29),(-247,-122,1285,16)],12,patch(head,-5,1,16,18),'lock',lambda k:'head',lambda t,l,k:(t,l,k),True)
stats('total')
teamtags={'wrap','end','pom'}
# Surface fairing at transitions, preserving the rolled lips and ribbing
neighbor=[set() for v in V];region=[set() for v in V]
for tag,poly in zip(T,F):
    for i,v in enumerate(poly):
        u=poly[i-1];neighbor[v].add(u);neighbor[u].add(v);region[v].add(tag)
def relax(factors,iterations):
    for j in range(iterations):
        src=V[:]
        for v,f in enumerate(factors):
            if f and neighbor[v]:V[v]=src[v].lerp(sum((src[u] for u in neighbor[v]),Vector())/len(neighbor[v]),f)
def diffusion(factors,iterations):
    for j in range(iterations):
        src=W[:]
        for v,f in enumerate(factors):
            if not f or not neighbor[v]:continue
            w={n:(1-f)*a for n,a in src[v].items()}
            for u in neighbor[v]:
                for n,a in src[u].items():w[n]=w.get(n,0)+f*a/len(neighbor[v])
            ks=sorted(w,key=w.get,reverse=True)[:4];den=sum(w[k] for k in ks)
            W[v]={k:w[k]/den for k in ks}
def adj(v):
    tags=region[v];x,y,z=V[v];x=abs(x)
    if 'ears' in tags:
        k=P['ears'][v][2]
        return .77 if k<2 else .42 if k==2 else .055
    if 'lock' in tags:
        k=P['lock'][v][2]
        return .73 if k<2 else .11
    if 'pom' in tags:return .56 if z<1150 else .06
    if 'hand' in tags:return .34
    if 'sleeve' in tags:return .78 if P['sleeve'][v][1]<72 else .41 if P['sleeve'][v][1]<115 else .04
    if 'shirt' in tags and z>375 and x>140:return .47
    if 'fur' in tags and len(tags)==1:
        if y<-180 and x<213 and z<1000:return .08
        return .21
    if 'legs' in tags and z>128:return .21
    if 'end' in tags and z>575:return .34
    return 0
relax(list(map(adj,range(len(V)))),5)
diffusion([.54 if tags & {'pelvis','legs','shirt','wrap','end','sleeve'} else .31 if 'feet' in tags or 'hand' in tags else 0 for tags in region],4)
# Open darts to the nearest border so the unwrap can lay flat
def closest_cut(r,q):
    pairs=[((V[a]-V[b]).length,a,b) for a in r for b in q if a in neighbor[b]]
    if pairs:
        d,a,b=min(pairs);cut(a,b)
for k in (10,-10):closest_cut([head[0][k]],body[-1])
for tag in ['sleeve','tail','lock','end','pom']:
    pts=[i for i,t in enumerate(region) if tag in t]
    for i in pts:
        cuts=[a for a in neighbor[i] if tuple(sorted((i,a))) in seams]
        if len(cuts)==1 and region[i]=={tag}:
            borderpts=[j for j in neighbor[i] if len(region[j])>1 and tag in region[j]]
            if borderpts:closest_cut([i],borderpts)
# second cut on rear of ears
for s in (-1,1):
    group=[i for i in P['ears'] if V[i].x*s>0]
    for a in [0,8]:
        rows=[]
        for k in range(4):
            rows.append(min([i for i in group if P['ears'][i][2]==k],key=lambda i:(P['ears'][i][0]-cos(a*pi/8))**2+(P['ears'][i][1]-sin(a*pi/8))**2))
        cut(*rows)
        closest_cut([rows[0]],[i for i in group if P['ears'][i][2]<0])
# Round out the palm
for v in range(len(V)):
    if region[v]=={'hand'}:
        x,y,z=V[v];V[v].x+= (1 if x>0 else -1)*4*sat((319-z)/54)
border(body[0])
# Shift the ear bowls towards the face and soften their curve at the roots
for i,p in enumerate(V):
    x,y,z=p;s=1 if x>0 else -1
    if 'ears' in region[i]:
        a,b,k=P['ears'][i]
        taper=sat((k+1)/4)
        p.x-=s*(7*(1-a)*sat((k-3)/2)*sat((7-k)/2))
        p.y-=taper*(14-12*a)
    if 'fur' in region[i] and abs(x)>208 and y<0:
        p.y-=5*sat((abs(x)-207)/55)*sat((1020-z)/120)
    if region[i] & {'shirt','pelvis','legs'} and 280<z<510:
        p.x*=1-.06*exp(-((z-335)/48)**2)+.048*exp(-((z-399)/44)**2)
        p.y-=6*exp(-((z-395)/60)**2)
    if 'end' in region[i]:
        p.x=56+.97*(x-72);p.y+=4;p.z+=sat((570-z)/240)*19
    if 'sleeve' in region[i] or 'hand' in region[i]:
        p.x+=s*sat((abs(x)-215)/92)*10
    if 'lock' in region[i]:
        t,l,k=P['lock'][i]
        p.y-=sat((k+1)/2)*(36+12*sin(t*3+k*.6))
        p.z+=15*sat(k/3)*cos(t)**2
        p.x+=.12*(l-75)
    if 'pom' in region[i]:
        p.x-=7;p.y-=3
    if 'tail' in region[i]:
        t,l,k=P['tail'][i]
        p.y+=sat(k/12)*39 +sat((k-17)/4)*24
        p.z+=sat((k-18)/3)**2*29
        p.x-=sat((k-12)/7)*30
# Swept lower tuft, built out of the hairline itself
locks=[list(range(len(V)-85+j*12,len(V)-85+(j+1)*12)) for j in range(7)]
root=patch(locks,10,12,1,3)
for i in reversed(range(len(F))):
    if locks[2][11] in F[i]:del F[i],T[i]
border(root)
r=root
for k,(x,y,z,h,ang) in enumerate([(-133,-232,1157,32,-39),(-160,-242,1137,37,-21),(-195,-239,1130,34,0),(-229,-223,1139,28,23),(-252,-204,1158,23,43),(-264,-186,1180,15,61)]):
    def curl(t,i):
        b=ang*pi/180
        return setp('lock',vertex((x+sin(b)*cos(t)*h+.33*h*sin(t),y+.73*h*sin(t),z+cos(b)*cos(t)*h)),(t,k*31,k))
    q=ring(8,curl)
    if k:stitch('lock',r,q)
    else:r=join('lock',r,q)
    cut(r[2],q[2]);cut(r[6],q[6])
    r=q
cap('lock',r,setp('lock',vertex((-266,-179,1190)),(0,170,6)))
cut(r[2],len(V)-1,r[6])
neighbor=[set() for v in V];region=[set() for v in V]
for tag,poly in zip(T,F):
    for i,v in enumerate(poly):
        u=poly[i-1];neighbor[v].add(u);neighbor[u].add(v);region[v].add(tag)
relax([.49 if v in root else .16 if v>=len(V)-49 else 0 for v in range(len(V))],3)
# rear keeper threads from the collar to the nape, joining the entire body
for i,tag in enumerate(T):
    if tag=='wrap' and {v%20 for v in F[i]} in ({9,10},{10,11}):
        T[i]='keeper'
P['keeper']=P['wrap']
for k in range(12,21):
    p=V[body[k][10]];p.y+=9+(6 if k==16 else 0)
# Shape the belly into a rounder arc
for i,p in enumerate(V):
    x,y,z=p
    if 'shirt' in region[i] or 'pelvis' in region[i]:
        p.x*=1-.069*exp(-((z-340)/28)**2)+.039*exp(-((z-424)/54)**2)
        if y<0:p.y+=12*exp(-((z-335)/34)**2)
    if 'legs' in region[i] or 'pelvis' in region[i]:
        p.x*=1-.056*exp(-((z-184)/74)**2)
        p.y*=1-.068*exp(-((z-218)/60)**2)
    if region[i] & {'sleeve','hand'}:
        s=1 if x>0 else -1
        b=sat((abs(x)-205+503-z)/340)
        p.x-=s*19*b*b
        if 'hand' in region[i]:
            a=.39*sat((abs(x)-348+370-z)/100)
            d=(abs(x)-402+z-314)*.707
            v=y+39
            j=.707*(d*(cos(a)-1)+v*sin(a))
            p.x+=s*j
            p.z+=j-8*sat((300-z)/51)
            p.y+=v*(cos(a)-1)-d*sin(a)
        if 'sleeve' in region[i]:
            a=P['sleeve'][i][1]
            if a>0:
                t=sat(a/46)*sat((235-a)/44)
                p.y-=.09*(y+16)*t
                p.z-=6*t
    if 'feet' in region[i]:
        p.y+=sat((-y-98)/120)*13
        p.z+=6*sat(z/45)*sat((101-z)/34)
        p.x+=(1 if x>0 else -1)*(-.08*(abs(x)-127))
stats('Final sculpt')
for i in (9,11):pathcut(body[12:],i)
for i,p in enumerate(V):
    x,y,z=p
    if region[i] & {'shirt','pelvis'}:
        # taper the ribbed welt, soften the underarm
        p.x*=1-.069*sat((abs(x)-121)/67)*exp(-((z-424)/54)**2)-.059*exp(-((z-367)/19)**2)
        if z<385 and y<0:p.y+=4*sat((z-303)/25)
    if 'hand' in region[i]:
        # plush heel of the hand
        p.x+=(1 if x>0 else -1)*7*sat((abs(x)-374)/32)
        p.z+=5*sat((291-z)/28)
    if 'legs' in region[i]:
        p.x-=(1 if x>0 else -1)*1.3*sat((95-abs(x))/55)*sat((245-z)/57)
relax([.27 if tags & {'shirt','sleeve'} and abs(V[i].x)>145 and 384<V[i].z<493 else .0 for i,tags in enumerate(region)],2)
# arc the tail away from the back to show the coil in side view
for v in range(len(V)):
    p=V[v];x,y,z=p
    if region[v]=={'tail'}:
        t,l,k=P['tail'][v]
        p.y+=44*sin(k*pi/12)*sat(k/3)-32*sat((k-15)/5)
        p.z+=17*exp(-((k-5.2)/2.2)**2)*-1
    if 'shirt' in region[v]:
        p.x+=x*.038*exp(-((z-431)/52)**2)*sat((abs(y)-44)/60)
        p.y-=6*sat((-y-124)/51)*exp(-((z-429)/60)**2)
    if 'end' in region[v] and 'wrap' not in region[v]:
        p.y+=12*sat((z-390)/93)*sat((631-z)/44)
    if 'feet' in region[v]:
        p.z+=6*exp(-((y+135)/60)**2)*sat((z-46)/34)
    if region[v]=={'hand'}:
        p.z+=4*sat((z-306)/44)
    if 'smile' in region[v]:
        u,k,_=P['smile'][v]
        w=W[v]
        for b in list(w):
            if b.startswith('mouth'):
                dw=w[b]*(.08+.09*abs(u)**4)
                w[b]-=dw;w['head']=w.get('head',0)+dw
        if abs(u)>.94 and k<7:
            p.y+=4;p.z+=2
    if 'ears' in region[v]:
        a,b,k=P['ears'][v]
        if k>3:p.z+=10*sat((k-3)/2)*a
# keep the chin soft when the mouth corners are pulled down
diffusion([.35 if ('smile' in r and abs(P['smile'][i][0])>.96) else .18 if r=={'fur'} and V[i].y<-138 and V[i].z<860 else 0 for i,r in enumerate(region)],1)
