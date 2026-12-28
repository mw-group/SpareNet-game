"""Cage drawn in the units of the painted elevation. t runs down the page."""
from math import *
import numpy as np
V=[];F=[];W=[];Tag=[];Aux=[];Cut=set()
merge={}
def drop(a,b): merge.update(zip(a,b))
H=1.458740472793579+.003812370589
unit=H/832
def vertex(x,y,t,w='head',u=0,v=0):
    V.append((x,y,t));W.append({w:1} if type(w)==str else w);Aux.append((u,v));return len(V)-1
def poly(p,tag):
    F.append(list(p));Tag.append(tag)
def bridge(a,b,tag,skip=None):
    assert len(a)==len(b)
    for i in range(len(a)):
        if skip and skip(i):continue
        j=(i+1)%len(a)
        poly([a[i],a[j],b[j],b[i]],tag(i) if callable(tag) else tag)
def fan(a,p,tag):
    for i in range(len(a)):poly([a[i-1],a[i],p],tag)
def seam(i,j):Cut.add(tuple(sorted((i,j))))
def hole(rows,i,j):
    n=len(rows[0])
    return [rows[0][k%n] for k in range(i,j)]+[r[j%n] for r in rows[:-1]]+[rows[-1][k%n] for k in range(j,i,-1)]+[r[i%n] for r in rows[:0:-1]]
def weights(t,*keys):
    if t<=keys[0][0]:return {keys[0][1]:1}
    for (x,a),(y,b) in zip(keys,keys[1:]):
        if t<=y:
            f=(t-x)/(y-x);f=f*f*(3-2*f)
            return {a:1-f,b:f}
    return {keys[-1][1]:1}
def blend(w,v,k):
    return {b:w.get(b,0)*(1-k)+v.get(b,0)*k for b in set(w)|set(v)}
def cosd(x):return cos(radians(x))
def sind(x):return sin(radians(x))
def side(d):return 'R' if d>0 else 'L'
def sp(x,n):return copysign(abs(x)**n,x)
def sc(x):return max(0,min(x,1))
# crown, the folded band, brows, cheeks, smile, jaw. Rear contour swells into locks.
nr=28;m=nr//2
# t_front,t_back, half width, projection front/back
profile=[
(34,34,33,35,30),(47,48,69,74,65),(71,90,104,109,99),
(74,104,114,113,103),(72,101,122,121,110),(79,108,130,126,120),
(91,122,132,128,123),(101,135,127,123,119),(104,137,115,115,111),
(121,150,112,114,130),(139,170,116,119,144),
(161,191,120,120,151),(181,213,123,125,146),
(202,227,121,128,138),(220,239,118,122,126),
(232,248,114,118,112),(251,258,104,113,91),(269,265,85,105,67),
(286,271,61,84,54),(290,278,40,61,39)]
hr=[]
for j,(ft,bt,r,rf,rb) in enumerate(profile):
    row=[]
    for k in range(nr):
        i=min(k,nr-k);d=1 if k<=m else -1
        a=[0,11.5,23,36,49,61,75,90,106,120,134,146,158,169,180][i]
        if j<9:a=180*i/m
        ca,sa=cosd(a),sind(a)
        q=(1-ca)*.5
        if j>=9:q=sc((i-5)/8)
        x=sa*r;y=-ca*(rf if ca>0 else rb)-6
        t=ft*(1-q)+bt*q
        if j>=9 and i>=5:
            # swept temple, scalloped tufts and nape
            f=sc((j-8)/2)*sc((18-j)/3)
            l=cos((i-7)*pi-.08*(j-11)**2)
            if j in [11,12,13,14,15] and i in [6,7,8]:t=ft+max(0,i-7)*3
            if i>=7:
                x+=sa*f*(18+6*l);y-=ca*f*6*l
                t+=f*(3*l+2*sin(3*i+j))
            if i==6:x-=f*6
            if 11<=j<=15 and i in (6,7,8):
                x,y,t=([111,122,125][i-6]+3*sin((j-11)*pi/4),[-39,-12,13][i-6], [167,181,197,214,226][j-11])
            if j in (9,10) and i in (6,7,8):x-=11 if i==7 else 0
            if j==16 and i in (6,7,8):x-=5
            if j>=17 and i>=8:t-=4
            if j in [12,13,14] and i in [9,10]:x+=8;y+=4
            if j==17 and i>=6:x+=3*sa
            if i==5 and j in (9,10,11,12):x-=4;y-=4
        if i<6 and j>=9:
            # brow planes, sockets and dimples
            if j==9:y-=(0,4,5,4,2,0)[i]
            if j in (10,11):y+=(0,1,3,3,1,0)[i]
            if j==12:y-=(2,1,1,6,8,4)[i]
            if j==13:y-=(6,6,7,8,7,3)[i]
            if j==14:y-=(1,1,5,4,4,1)[i]
            if j==15:y+= (4,3,1,0,0,0)[i]
            if j==16:y+= (2,3,2,0,0,0)[i]
            if j==17:y-= (5,4,2,0,0,0)[i]
        # shape whisker silhouette with two curving rows (moustache sits over smile)
        if j in [13,14,15] and i<=4:
            x,y,t={
            13:[(0,-143,207),(28,-139,203),(54,-133,198),(76,-116,201),(91,-94,188)],
            14:[(0,-154,215),(28,-160,211),(54,-147,209),(78,-124,209),(91,-99,202)],
            15:[(0,-129,230),(25,-132,228),(54,-119,229),(77,-102,223),(91,-88,214)]}[j][i]
        if j==11 and i<=1:
            t=165+6*i
            if i==1:x=19
            y-=8
        if j==13 and i==1:x=21;t=201
        if j==12 and i==0:t=187
        if j==12 and i==1:x=27;y=-136;t=186
        if j in (4,5,6,7):t+=1.4*sin(k*1.8+j*.6)
        if j<=8:t+=x*.012
        if j==19:t+=q*3
        row.append(vertex(x*d,y,t,'head',k,j))
    hr.append(row)
    if not j:fan(row,vertex(0,-6,30),'cap')
    else:
        def skip(k):
            i=min(k,nr-k-1)
            return (i==0 and 12<=j<=13) or (6<=i<8 and 12<=j<=15) or (k in [5,6] and j in [5,6,7])
        def select(k):
            i=min(k,nr-k-1)
            if j<=3:return 'cap'
            if j<=8:return 'band'+str(int(i>=7))
            return 'face' if i<6 else 'hair'
        if j!=15:
            bridge(hr[-2],row,select,skip)
        else:
            bridge(hr[-2],row,select,lambda k:skip(k) or min(k,nr-1-k)<4)
            loc=[(0,-149,222),(28,-154,222),(54,-141,221),(77,-118,217)]
            extra=[vertex(xx*(1 if k>=0 else -1),yy,zz) for k in range(-3,4) for xx,yy,zz in [loc[abs(k)]]]
            for k in range(-4,4):
                p,q=hr[-2][k],hr[-2][k+1]
                r,h=row[k],row[k+1]
                if k==-4:
                    poly([r,p,extra[0],h],'face');poly([p,q,extra[0]],'face')
                elif k==3:
                    poly([extra[-1],q,h,r],'face');poly([p,q,extra[-1]],'face')
                else:
                    poly([p,q,extra[k+4],extra[k+3]],'face')
                    poly([extra[k+3],extra[k+4],h,r],'face')
# nose, from bridge to nostrils
drop(hr[3],hr[2]);drop(hr[19],hr[18])
a=hole(hr[11:14],-1,1)
for dep,r,h,cent in [(-151,31,19,185),(-163,25,16,185),(-168,14,10,184)]:
    b=[vertex(sind(i*45-45)*r,dep+abs(sind(i*45-45))*2,cent-cosd(i*45-45)*h) for i in range(8)]
    bridge(a,b,'nose');a=b
fan(a,vertex(0,-170,184),'nose')
# ears, swept outward with inset concha
for d in [-1,1]:
    a=hole(hr[11:16],6,8)
    if d<0:a=[hr[int(Aux[p][1])][-int(Aux[p][0])] for p in a]
    for j,(cx,cy,r,h,tilt) in enumerate([(133,-3,25,27,.83),(137,-22,28,33,.54),(135,-30,17,23,.57),(139,-28,11,16,.6)]):
        b=[]
        for i in range(12):
            ang=30*(i-1);u=sind(ang);v=-cosd(ang)
            x=cx+u*r*(1-tilt*.55)-v*5;y=cy+u*r*tilt
            if j==0:x-=v*v*6;y-=6*v*v
            b.append(vertex(x*d,y,193+h*v,'head',u*([1,1,.6,.4][j]),v*([1,1,.62,.4][j])))
        if j==3:drop(b,a)
        bridge(a,b,'earB' if j<1 else 'ear');seam(a[4],b[4]) if j==0 else None;a=b
    fan(a,vertex(d*134,-23,193),'ear')
# knot at right temple and two flared tails
a=hole(hr[4:8],5,7)
for x,r in [(132,18),(141,16)]:
    b=[]
    for i in range(10):
        ang=(i-1)*36
        b.append(vertex(x+4*sind(ang),-33+r*sind(ang),101-r*cosd(ang)))
    bridge(a,b,'knot');seam(a[4],b[4]);a=b
for k in [0,1]:
    sign=2*k-1
    a=[b[i%10] for i in range(-1+5*k,5+5*k)]
    for j,(cx,cy,t,w,r) in enumerate(([(151,-34,81,12,12),(164,-33,65,20,16),(180,-30,52,17,14),(190,-28,43,6,6)] if not k else [(154,-29,112,11,10),(175,-22,118,20,18),(191,-16,129,16,14),(200,-13,137,6,6)])):
        c=[]
        for i in range(6):
            th=(i-2.5)*60
            u=-sign*sind(th);v=sign*cosd(th)
            c.append(vertex(cx-v*(.8 if not k else .45)*sign*w,cy+u*r,t+v*w*.8,'head',u,v))
        bridge(a,c,'tail');seam(a[0],c[0]);a=c
    poly(c,'tail')
print('head points',len(V))
# Body. The neck narrows into a collar. Shoulder and crotch cutouts share all vertices.
def bodyweights(t):return weights(t,(258,'head'),(290,'neck'),(325,'chest'),(393,'chest'),(471,'spine'),(528,'hips'))
def reduce_ring(a,b,tag):
    n=len(a);m=len(b)
    i=j=0
    while i<n or j<m:
        u=(i+1)/n;v=(j+1)/m;p=[a[i%n],b[j%m]]
        if abs(u-v)<.5/max(n,m):
            j+=1;i+=1;p.extend([b[j%m],a[i%n]])
        elif u<v:i+=1;p.append(a[i%n])
        else:j+=1;p.append(b[j%m])
        poly(p,tag)
def torso_ring(t,r,front,back):
    row=[]
    for i in range(16):
        a=i*22.5;u=min(i,16-i);d=1 if i<=8 else -1
        x=r*sp(sind(a),.94);y=-(front if u<4 else back)*cosd(a)
        z=t
        if t==282:z+=8+8*max(cosd(a),0)
        if t==290:z+=8+8*max(cosd(a),0)
        if t in (302,317,365,404):
            if u in [2,3,4,5,6]:
                z,x,y={
                302:[(313,69,-59),(299,91,-43),(289,98,0),(299,91,43),(313,69,57)],
                317:[(350,81,-64),(349,104,-44),(346,109,0),(349,104,44),(350,81,62)],
                365:[(379,89,-60),(390,104,-50),(395,112,0),(390,104,50),(379,89,57)],
                404:[(403,93,-64),(399,106,-41),(398,114,0),(399,106,40),(403,93,58)]}[t][u-2];x*=d
            elif t==302:z+=10
            elif t==317:z=350
            elif t==365:z=386
            elif t==404:z=410
        if t in (438,451) and u==4:x-=d*8
        if t>=410:
            if u in [2,3,4,5,6]:z+=(i%3-1)*(5 if t in [438,451] else 1)
            if u<=2:y-=3
            if u==2 and t in (438,451,466):y+=4
        w=bodyweights(z)
        if u in [2,3,4,5,6] and t in (302,317,365,404):
            w=blend({'chest':1},{'arm'+side(d):1},[.10,.11,.12,.11,.10][u-2]*(.75 if t==404 else 1))
        if t>=486 and u!=0 and u!=8:
            w=blend(w,{'leg'+side(d):1},{486:.04,492:.06,520:.18,548:.43}[t]*(.74 if u in [1,7] else 1))
        row.append(vertex(x,y,z,w))
    return row
body=[]
for t,r,f,b in [(282,34,43,33),(290,44,49,40),(302,91,64,60),(317,108,80,69),(365,111,86,75),(404,121,95,80),(438,132,110,88),(451,136,117,93),(466,128,121,87),(471,131,122,90),(486,131,123,91),(492,128,123,89),(520,136,120,99),(548,136,112,102)]:
    row=torso_ring(t,r,f,b)
    if not body:reduce_ring(hr[-1],row,'neck')
    else:
        bridge(body[-1],row,lambda i:('neck' if t<302 else 'shirt'+str(int(4<=i<12))),lambda k: t in (317,365,404) and 2<=min(k,15-k)<6)
    if t==492:drop(row,body[-1])
    body.append(row)
print('torso',len(V))
# Set in sleeves, gathered above the double turned cuff
for d in [-1,1]:
    a=hole(body[2:6],2,6)
    if d<0:a=[r[-r.index(p)] for p in a for r in body if p in r]
    sd=side(d)
    def aw(t):return weights(t,(294,'chest'),(351,'arm'+sd),(372,'arm'+sd),(450,'fore'+sd),(477,'fore'+sd),(519,'hand'+sd))
    def aring(cx,cy,t,r,dep,angle,station,n=14):
        row=[]
        for i in range(n):
            th=(i-2)*360/n + (29 if station==0 else -19 if station<=2 else -8 if station==3 else 0)
            u,v=cosd(th),sind(th)
            x=cx+u*r*sind(angle);z=t-u*r*cosd(angle);y=cy+v*dep
            if station==0 and u<0:x+=10*u*u;z-=9*u*u
            if station in (1,2,3):
                h=sin(th*pi/90+station*.9)*3
                x+=h*u;y+=h*v;z-=u*h
            w=aw(max(350,t)) if station>=0 else {'hand'+sd:1}
            if station==0:w=blend(w,{'chest':1},.12)
            row.append(vertex(x*d,y,z,w,station,u))
        return row
    for j,(x,y,t,r,dep,angle) in enumerate([
            (128,0,354,54,60,17),(159,0,378,48,53,36),(167,0,384,50,57,39),
            (177,-1,397,49,51,41),(180,-2,406,44,46,41),
            (182,-2,407,52,53,41),(187,-2,412,56,55,41),(203,-4,432,55,54,40),
            (209,-5,440,49,49,39),(208,-5,439,39,37,39),(222,-6,453,37,36,39),
            (239,-8,478,30,29,36),(250,-10,493,27,27,32)]):
        b=aring(x,y,t,r,dep,angle,j)
        if j==0: tag='sleeve'
        elif j<=4:tag='sleeve'
        elif j<=9:tag='cuff'
        else:tag='arm'
        # seam underneath arm
        if j==2:drop(a,b)
        bridge(a,b,tag);seam(a[8],b[8]) if j<=9 else seam(a[13],b[13]);a=b
    # Palm cross sections. Rows run from thumb side to little finger.
    hw='hand'+sd
    def palm(cx,cy,t,r,h,tilt,j):
        row=[]
        for i in range(10):
            v=[-1,-.87,-.46,.025,.54,.88,1,.52,.025,-.46][i]
            u=[0,.58,.93,1,.9,.54,0,-.77,-1,-.8][i]
            x=cx+r*u*cosd(tilt)+v*4
            z=t-r*u*sind(tilt)-v*v*5-v*2
            y=cy+h*v
            row.append(vertex(d*x,y,z,hw,j,u))
        return row
    # transition from sleeve ring to front surface of hand
    a=a[13:]+a[:13]
    b=palm(258,-11,507,27,34,28,0)
    reduce_ring(a,b,'arm');seam(a[0],b[0]);a=b;palms=[b]
    for j,params in enumerate([(264,-12,524,25,41,19),(267,-12,540,21,40,13)]):
        b=palm(*params,j+1)
        bridge(a,b,'palm',lambda k:k in [0,9])
        seam(a[6],b[6]);a=b;palms.append(b)
    # thumb, angled into the palm
    thumb=hole(palms,-1,1)
    for j,(x,y,t,r) in enumerate([(243,-59,520,15),(233,-66,539,14),(231,-66,551,10)]):
        b=[]
        for i in range(8):
            ang=(i-3)*45
            b.append(vertex(d*(x+r*cosd(ang)),y+r*sind(ang)*.8,t+4*cosd(ang)+(11 if j==0 else 4)*sind(ang),hw,j,cosd(ang)))
        bridge(thumb,b,'thumb');seam(thumb[6],b[6]);thumb=b
    poly(b,'thumb')
    # rounded, slightly curled fingers, each grown from its own web
    webs=[a[0]]
    for i in [2,3,4]:
        x,y,t=np.mean([V[a[i]],V[a[11-i]]],axis=0) # web
        webs.append(vertex(d*267,y,542,hw))
    webs.append(a[6])
    for i in range(4):
        l=[1,2,3,4][i];m=9-i
        base=[[a[1],a[2],webs[1],a[9],a[0]],
              [a[2],a[3],webs[2],a[8],a[9],webs[1]],
              [a[3],a[4],webs[3],a[7],a[8],webs[2]],
              [a[4],a[5],a[6],a[7],webs[3]]][i]
        cy=[-42,-20,1,21][i]
        cx=267+(i-1.5)*3
        for j,(z,shift,r,h) in enumerate([(554,-1,13,8.5),(571,-5,11,9.3),(577,-8,7,6)]):
            c=[]
            for ang in ([ -51,31,92,146,225] if i==0 else [-33,46,115,184,245] if i==3 else [-30,30,90,150,210,270]):
                u=cosd(ang);v=sind(ang)
                c.append(vertex(d*(cx+shift+r*u),cy+v*h+(i-1.5)*j*1.2,z+[0,6,3,-7][i]+u*3,hw,j,u))
            bridge(base,c,'finger'+str(i));seam(base[-1],c[-1]);base=c
        poly(c,'finger'+str(i))
print('with arms',len(V))
# Joined inseam. Trouser legs and boot forms continue without caps or internal faces.
crotch=[vertex(0,y,t,'hips') for y,t in [(62,586),(-1,604),(-68,587)]]
for d in [-1,1]:
    sd=side(d)
    a=[body[-1][k*d] for k in range(9)]+crotch
    # seam from middle apron front around outer leg, then back to groin
    def lw(t):return weights(t,(513,'hips'),(570,'leg'+sd),(626,'leg'+sd),(702,'shin'+sd),(776,'shin'+sd),(838,'foot'+sd))
    for j,(t,cx,r,f,back,ex) in enumerate([
        (592,67,72,107,92,.85),(636,69,68,96,70,.8),(667,70,68,88,61,.85),
        (674,70,66,87,58,.84),(676,68,60,71,57,.92),
        (695,66,61,64,58,.95),(712,64,59,58,54,1),(727,64,50,49,47,1),
        (729,64,55,56,53,1),(735,64,57,57,56,1),(756,64,56,56,55,1),(764,64,53,52,52,1),
        (764,64,45,46,45,1),(791,64,44,49,46,.93),(808,64,48,101,49,.9),
        (819,64,53,125,52,.79),(834,64,54,134,53,.74),(839,64,53,133,52,.74),
        (841,64,56,137,54,.72),(856,64,55,137,54,.72),(862,64,54,135,52,.73)]):
        b=[]
        for i in range(12):
            angle=(i-2)*30
            if j<=4:angle=[-73,-42,-9,25,57,89,119,150,180,206,231,256][i]
            u=sp(sind(angle),ex);v=-sp(cosd(angle),ex)
            y=(f+back)*v/2+(back-f)*.5
            x=cx+u*r
            z=t
            # Apron extends around the front, while back follows gathered wool pants
            if j<=4:
                if i<=4:
                    x=[[9,29,60,100,128],[12,30,63,105,137],[13,31,65,110,141],[10,27,65,109,140],[18,30,64,101,122]][j][i]
                    y=-f+[13,6,1,11,35][i]*(1 if j<4 else .86)
                    if i==4 and j==4:y+=14
                    if j in (2,3):z-=[2,0,1,4,10][i]
                if i in [5,6,7,8,9,10,11]:
                    x=max(x,4)
                    if j==3:z+=3
                    if j==4:z+=8
                    if j==0 and i in (10,11):z+=19
                    if i==11:y=[-42,-37,-32,-31,-26][j];x=[9,10,12,12,10][j]
            if j==5:z+=sin(i*1.2)*5
            if j==6:z+=cos(i*1.5)*4
            if j==14:z-=7*max(0,v)
            if j>=14:
                x-=5*v
                if j==14 and v<0:z+=3*(-v)
            w=lw(z)
            if j<=1:w=blend(w,{'hips':1},([.20,.015][j] if i not in [0,9,10,11] else [.45,.1][j]))
            if j>=14:w={'foot'+sd:1}
            b.append(vertex(x*d,y,z,w,j,i))
        if j in (3,17):drop(b,a)
        if j==20:drop(a,b)
        name='pants' if j<8 else 'roll' if j<13 else 'boots' if j<18 else 'tread'
        if j<=7:
            bridge(a,b,lambda i:name+str(int(5<=i<11)))
        else:
            bridge(a,b,name);seam(a[11],b[11])
        a=b
    fan(a,vertex(d*64,-37,862,'foot'+sd),'sole')
print('full',len(V),sum(len(p)-2 for p in F))

# Remove redundant control loops before triangulation
def weld():
    faces=[];tags=[]
    for face,name in zip(F,Tag):
        p=list(dict.fromkeys(merge.get(k,k) for k in face))
        if len(p)>=3:faces.append(p);tags.append(name)
    F[:]=faces;Tag[:]=tags
    edges=list(Cut);Cut.clear()
    for a,b in edges:seam(merge.get(a,a),merge.get(b,b))
weld()
# Ease the control cage, preserving designed silhouettes and the soles
adj={};zones={}
for p,tag in zip(F,Tag):
    for a,b in zip(p,p[1:]+[p[0]]):
        adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
        zones.setdefault(a,set()).add(tag)
for it in range(2):
    old=V[:]
    for a,neigh in adj.items():
        x,y,t=old[a]
        tgs=zones[a]
        fac=0
        if 'sleeve' in tgs and 'cuff' not in tgs:fac=.24
        if tgs & {'shirt0','shirt1'} and t<420:fac=.26
        if tgs & {'arm','palm','thumb'} and t>483:fac=.24
        if tgs & {'earB','hair'} and t>135:fac=.205
        if 'face' in tgs and t>230:fac=.19
        if tgs & {'knot','tail'}:fac=.13
        if fac:
            V[a]=tuple(np.array(old[a])*(1-fac)+np.mean([old[k] for k in neigh],axis=0)*fac)
# Joint clearance and skinning falloff in limb space.
def ramp(value,lo,hi):
    t=sc((value-lo)/(hi-lo))
    return t*.8+.2*t*t*(3-2*t)
def dress():
    for a in adj:
        tg=zones[a]
        x,y,t=V[a];d=1 if x>0 else -1;x=abs(x);sd=side(d)
        if tg & {'shirt0','shirt1','pants0','pants1'}:
            x*=1-.10*ramp(t,356,432)*(1-ramp(t,580,708))
            y*=1-.06*ramp(t,343,438)*(1-ramp(t,543,670))
        if tg & {'sleeve','cuff','arm','palm','thumb'} or any(tag.startswith('finger') for tag in tg):
            l=(t-323)*.764+(x-111)*.645
            u=(x-111)*.764-(t-323)*.645
            if not tg & {'shirt0','shirt1'}:
                flare=ramp(l,31,112)
                w=flare*(20-11*ramp(l,146,214)+15*ramp(l,198,290))
                if tg & {'sleeve','cuff','arm'}:
                    w-=u*(.10+.12*ramp(-u,0,47))*flare*(1-ramp(l,150,193))
                    y*=1-.077*flare*(1-ramp(l,153,193))
                if tg & {'sleeve','cuff','arm'} and l<203:
                    # Inside elbow compresses as the arm comes up.
                    f=ramp(l,76+min(0,y)*.85,173-min(0,y)*.68)
                    h=ramp(l,193,242)
                    k=.82+.14*ramp(l,75,107)
                    if Aux[a][0]==0:f=0;k=.28
                    elif Aux[a][0]==2:k=.76
                    elif Aux[a][0]>=4:k=1
                    W[a]=blend(blend({'chest':1},{'arm'+sd:1},k),blend({'fore'+sd:1},{'hand'+sd:1},h),f)
                x+=.764*w;t-=.645*w
        if tg & {'pants0','pants1','roll','boots','tread','sole'} or tg & {'shirt0','shirt1'} and t>405:
            knee=ramp(t,606-min(y if y>0 else 0,56)*.85,730+max(y,0)*.91)
            ankle=ramp(t,770,816)
            if t<775:ankle=0
            elif y<-54:ankle=1
            after=blend({'shin'+sd:1},{'foot'+sd:1},ankle)
            hip=ramp(t,467,622)
            if y<0:
                hip=hip+(ramp(t,409,692)-hip)*ramp(-y,20,80)

            if x<48:hip*=.91+.09*ramp(x,0,48)
            if t<611:hip*=.96+.04*(ramp(x,1,22)+ramp(t,549,611)*(1-ramp(x,1,22)))
            hip=hip+(1-hip)*ramp(t,616,688)
            if x<1:
                hip*=.95
                knee=0
            base=weights(t,(344,'chest'),(422,'spine'),(529,'hips'))
            legs={'leg'+sd:1}
            if t<651 and x<74:
                legs=blend(legs,{'leg'+side(-d):1},.50*(1-ramp(x,0,74))*(1-ramp(t,579,652)))
            if x<1:
                legs={'legL':.5,'legR':.5}
            if t<661 and x<38:
                knee*=.48+.52*ramp(t,611,660)
            W[a]=blend(blend(base,legs,hip),after,knee)
        if 'neck' in tg or tg & {'face','hair'} and t>249:
            W[a]=weights(t,(242,'head'),(298,'neck'),(323,'chest'))
        V[a]=(d*x,y,t)
dress()
