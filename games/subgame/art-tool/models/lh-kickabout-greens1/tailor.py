# All measurements in mm. Loops are stitched in order. The charts split at garment seams.
import numpy as np
from math import pi,sin,cos,sqrt
P=[]; W=[]; F=[]; C=[]; UV=[]
def mix(a,b,t):
    w={}
    for l in (a,b):
        if isinstance(l,dict): w.update({k:0 for k in l})
        else:w[l]=0
    for l,s in [(a,1-t),(b,t)]:
        if isinstance(l,str):l={l:1}
        for k,x in l.items():w[k]+=s*x
    return {k:v for k,v in w.items() if v>1e-5}
def vertex(x,y,z,w='head'):
    P.append([x,y,z]);W.append(w if type(w)==dict else {w:1})
    return len(P)-1
def tri(c,p,q,r):
    F.append([p[0],q[0],r[0]]); C.append(c);UV.append([p[1:],q[1:],r[1:]])
def quad(c,a,b,d,e):
    def dist(p,q):return sum((x-y)**2 for x,y in zip(P[p[0]],P[q[0]]))
    if dist(a,d)<=dist(b,e):
        tri(c,a,b,d);tri(c,a,d,e)
    else:
        tri(c,a,b,e);tri(c,b,d,e)
def strip(c,a,b,va,vb,loop=True,ua=None,ub=None,skip=()):
    if loop:a=a+a[:1];b=b+b[:1]
    m=len(a)-1;n=len(b)-1
    if ua is None:ua=np.linspace(0,1,m+1)
    if ub is None:ub=np.linspace(0,1,n+1)
    A=[(p,u,va) for p,u in zip(a,ua)];B=[(p,u,vb) for p,u in zip(b,ub)]
    i=j=0
    while i<m or j<n:
        if j==n or (i<m and (i+1)/m<(j+.52)/n):
            tri(c,A[i],A[i+1],B[j]);i+=1
        elif i==m or (j+1)/n<(i+.52)/m:
            tri(c,A[i],B[j+1],B[j]);j+=1
        else:
            if i not in skip:quad(c,A[i],A[i+1],B[j+1],B[j])
            i+=1;j+=1
def turn(r,i):return r[i:]+r[:i]
def ellipse(n,rx,ry,y,z,w,x=0):
    return [vertex(x+rx*sin(2*pi*i/n),y-ry*cos(2*pi*i/n),z,w) for i in range(n)]
def section(name): print(name,len(P),len(F))

# Waist to collar, leaving the sleeve heads open
T=[]
for j,(z,rx,ry,cy,w) in enumerate([
 (545,164,103,5,'hips'),(598,165,111,4,'hips'),(647,149,103,2,mix('hips','spine',.3)),
 (656,154,110,0,mix('hips','spine',.45)),(686,153,109,0,mix('hips','spine',.72)),
 (692,142,99,0,mix('hips','spine',.78)),(714,153,108,0,'spine'),(755,144,102,0,mix('spine','chest',.12)),
 (823,149,106,-4,mix('spine','chest',.65)),(893,155,113,-4,'chest'),(954,170,101,0,'chest'),
 (1002,176,80,0,'chest'),(1018,88,74,0,mix('chest','neck',.12)),(1037,83,70,0,mix('chest','neck',.35)),
 (1043,52,52,0,mix('chest','neck',.54)),(1071,50,48,0,mix('neck','head',.44))]):
    r=[]
    for i in range(16):
        a=2*pi*i/16
        s=sin(a);k=cos(a)
        x=rx*s;y=cy-ry*k;h=z;wt=w
        if j<3:y-=max(k,0)*[25,15,3][j]
        if j==0:
            h+=[27,14,4,0,0,0,0,4,10][min(i,16-i)]
            wt=mix(w,'leg'+('R' if x>0 else 'L'),.42*abs(s)**.5)
        if j==1:wt=mix(w,'leg'+('R' if x>0 else 'L'),.18*abs(s))
        if 2<=j<=5:h-=5*k+3*s
        if 6<=j<=8:
            x+=s*6*sin(5*a+j*2)
            h+=8*sin(3*a+j*.8)+s*8
            y+=k*4*cos(5*a+j*2)
        if 9<=j<=11 and abs(s)>.70:
            ii=abs(i%8-4)
            if j==10 and ii<2:r.append(None);continue
            x=np.sign(s)*[[136,132,115],[0,0,128],[180,162,125]][j-9][ii]
            y=-np.sign(k)*[[0,46,68],[0,0,80],[0,43,66]][j-9][ii]
            h+=[[ -19,-9,0],[0,0,0],[23,20,13]][j-9][ii]
            wt=mix('chest','arm'+('R' if x>0 else 'L'),[[.35,.30,.17],[0,0,.25],[.42,.35,.21]][j-9][ii])
        if j>=11:
            h-=[13,23,24,21,0][j-11]*max(k,0)**4
        r.append(vertex(x,y,h,wt))
    T.append(r)
    if j:strip('torso',turn(T[-2],8),turn(r,8),j-1,j,skip=[2,3,4,5,10,11,12,13] if j in (10,11) else [])
section('jacket')

# One facial mask. Close loops gather around tip of nose, and part with the fringe.
A=[];H=[]
fx=[0,.095,.196,.345,.56,.76,.925,1]
for j,(z,rx,y,depth,nose,edge) in enumerate([
 (1074,98,-117,57,0,0),(1098,128,-154,86,0,7),(1148,150,-178,94,1,2),
 (1179,156,-186,94,1,0),(1190,158,-189,94,25,0),(1204,158,-189,94,32,0),
 (1218,158,-187,94,20,0),(1255,155,-183,90,2,0),(1304,156,-180,86,1,0),
 (1363,152,-173,78,0,0),(1391,156,-195,92,0,0),(1420,158,-198,96,0,0)]):
    r=[]
    for i in range(-7,8):
        q=fx[abs(i)]*(1 if i>=0 else -1)
        x=rx*q
        v=abs(q)
        yy=y+depth*(1-sqrt(1-q*q*.973))-.46*nose*(2 if i==0 else 1.54 if abs(i)==1 else .23 if abs(i)==2 else 0)
        h=z+edge*v
        if j==0:h+=20*v*v
        if j in (4,5,6) and abs(i)>1:h+=[-3,1,7][j-4]*(v**.5)
        if 3<=j<=6:yy-=6*np.exp(-((v-.69)/.24)**2)
        if j in (7,8):yy+=[-4,-1][j-7]*np.exp(-((v-.475)/.24)**2)
        if j>=8:
            bang=[-14,-29,-36,-32,-20,-8,3,18,32,43,46,33,14,-7,-19][i+7]
            h+=bang*[.44,.98,.82,.27][j-8] +5*q
            if j==10:yy-=21*np.exp(-((q+.48)/.5)**2);x-=12*(1-q*q)
            if j==11:yy-=12*np.exp(-((q+.48)/.5)**2)
        r.append(vertex(x,yy,h,mix('neck','head',.85) if j==0 else 'head'))
    A.append(r)
    if j:
        u=[.5+(.5*fx[abs(i)]*(1 if i>0 else -1)) for i in range(-7,8)]
        strip('face',A[-2],r,j-1,j,False,u,u)
# Sculpted flutes continue round the bob, taper and tuck under the jaw
for j,(z,rx,ry,cut,stagger,gouge,wind) in enumerate([
 (1074,153,142,1.00,8,10,-.03),(1041,185,172,.87,20,11,-.12),
 (1054,208,200,.8,23,20,-.12),(1098,235,215,.82,18,22,-.07),
 (1154,247,222,.80,8,24,.038),(1218,233,225,.77,1,21,.13),
 (1262,221,217,.78,1,16,.025),(1314,223,207,.75,4,15,-.115),
 (1353,218,200,.78,5,11,-.08),(1392,209,197,.84,4,7,.02),
 (1410,198,194,.85,4,4,.07),(1417,193,191,.87,2,3,.07)]):
    r=[A[j][14]]
    for i in range(25):
        a=cut+i/24*(2*pi-2*cut)
        lock=cos(2*pi*i/4)
        k=(.53*lock+.47)
        side=abs(i-12)/12
        skew=(wind*sin(a*1.5+2.4)+.02*cos(i*.8+j*.52))*sin(i*pi/24)**.45
        a+=skew
        x=(rx-gouge*k+5*sin(.55*i+j/4))*sin(a)
        y=7-(ry-gouge*k+6*cos(i*1.1))*cos(a)
        h=z+stagger*(k+.43*sin(i*1.16))+5*sin(2*a+.4*j)
        if i in (0,24):
            b=1 if i==0 else -1
            x=b*[114,122,132,141,153,157,156,157,158,167,175,169][j]
            y=[-75,-95,-116,-134,-151,-152,-142,-138,-139,-138,-144,-131][j]
            h+=15 if j in (1,2) else -13 if j==0 else 0
            if j>6:h=P[A[j][14 if b>0 else 0]][2]+5
        if i in (1,2,3,21,22,23):
            x+=np.sign(x)*[0,-9,-2,18,12,1,-6,5,13,5,0,0][j]*sin(i%4*pi/4)
            y-=[0,6,14,34,42,25,17,39,28,10,2,0][j]*(1 if i in (1,23) else .62)
        r.append(vertex(x,y,h))
    r.append(A[j][0]); H.append(r)
    if j:strip('hair',H[-2],r,j-1,j,False)
def headloop(j):return A[j][7:]+H[j][1:]+A[j][1:7]
strip('jaw',T[-1],headloop(0),0,1)
# soften the sweep at the temples; relax the ends of the locks
for j in range(1,10):
    for i in range(2,25):
        p=np.array(P[H[j][i]])
        if j in (2,3,4,5,6,7,8):
            p=.66*p+.17*(np.array(P[H[j-1][i]])+np.array(P[H[j+1][i]]))
        if i==2 or i==24:
            p[1]-=20*sin(j*pi/10)
            p[0]*=1+.038*sin(j*pi/10)
        if i in (3,4,22,23) and j in (2,3):p[2]+=10
        P[H[j][i]]=list(p)
section('head')
# continuous bent hat brim, twill binding, band and crown
r=headloop(-1)
for j in range(6,12):
    for i,id in enumerate(H[j][2:-2]):
        x,y,z=P[id]
        top=1396-0.092*y-.03*x
        P[id][2]=top-[143,103,66,39,17,0][j-6]+2*cos(i)
# Even spacing along the back of the hairstyle
for j in (5,6,7):
    for i in range(3,24):
        id=H[j][i]
        p=np.array(P[id])
        p=.42*p+.29*(np.array(P[H[j-1][i]])+np.array(P[H[j+1][i]]))
        P[id]=p.tolist()
for j in range(8,12):
    for i,id in enumerate(A[j]):
        x,y,z=P[id]
        if j==9:z-=10
        if j==10:z-=12
        if j==11:z=1425-8*x/150
        P[id][2]=z
for id in [H[6][1],H[6][-2]]:P[id][2]=1228
for j in [10,11]:
    for i in [1,-2]:
        P[H[j][i]][1]+=(j-9)*8
        P[H[j][i]][2]=P[H[j][0 if i==1 else -1]][2]+1

for j,(n,rx,ry,z,wave) in enumerate([
 (40,255,249,1407,.58),(32,341,309,1393,1),(32,351,317,1406,1),
 (32,341,310,1418,1),(28,206,202,1438,.43),(24,196,193,1445,.4),
 (24,187,185,1483,.26),(22,168,167,1520,.23),(18,126,125,1556,.15),(12,71,72,1577,.05)]):
    q=[]
    for i in range(n):
        a=i*2*pi/n
        c=cos(a);s=sin(a)
        lift=44*c+17*cos(3*a+.8)-13*s+14*cos(5*a-1.4)
        if j==0:
            a=a-.27*sin(a)-.035*sin(3*a)
            c=cos(a);s=sin(a)
            lift=43*c-12*s
        q.append(vertex(rx*s-9*j/10, -ry*c-7,z+lift*wave))
    strip('hat',turn(r,len(r)//2),turn(q,n//2),j,j+1)
    r=q
top=vertex(-10,-5,1583.35367)
for i in range(len(r)):
    m=len(r)
    tri('hat',(r[(i+m//2)%m],i/m,10),(r[(i+1+m//2)%m],(i+1)/m,10),(top,(i+.5)/m,11))
section('hat')
gusset=vertex(0,0,500,'hips')
for sign,label in ((1,'R'),(-1,'L')):
    leg='leg'+label;shin='shin'+label;foot='foot'+label
    index=lambda i: T[0][(sign*i)%16]
    r=[index(i) for i in range(9)]+[gusset]
    for j,(z,cx,rx,cy,ry,wt) in enumerate([
     (503,83,83,-6,106,mix('hips',leg,.66)),
     (439,85,81,-15,94,mix('hips',leg,.89)),
     (387,88,81,-19,94,mix(leg,shin,.19)),
     (393,88,74,-8,76,mix(leg,shin,.22)),
     (346,90,68,-11,71,mix(leg,shin,.47)),
     (313,90,66,-6,67,mix(leg,shin,.70)),
     (278,90,71,2,69,mix(leg,shin,.91)),
     (250,90,62,3,60,shin),
     (246,90,74,3,73,shin),
     (226,90,76,3,75,shin),
     (185,90,74,1,74,shin),
     (177,90,61,0,61,shin),
     (136,90,60,-2,63,mix(shin,foot,.28)),
     (115,90,63,-6,72,mix(shin,foot,.54)),
     (94,91,69,-46,115,mix(shin,foot,.76)),
     (72,92,76,-54,126,mix(shin,foot,.91)),
     (41,92,78,-54,128,foot),
     (30,92,80,-54,130,foot),
     (8,92,80,-54,130,foot),
     (0,92,71,-54,122,foot)]):
        q=[]
        n=10 if j<13 else 12
        for i in range(n):
            a=2*pi*(i-(2 if n==10 else 2.5))/n
            s=sin(a);c=cos(a);h=z
            x=cx+rx*s;y=cy-ry*c
            if j<4:
                # wrap fronts of each thigh, small working vent in centre
                if j==0:
                    x=[4,55,98,145,165,159,124,74,26,7][i]
                    y=[-126,-126,-114,-86,-30,29,77,91,66,1][i]
                    h+=[-8,0,0,0,0,0,-5,-12,-24,-40][i]
                elif i<=5:
                    x=[[5,53,96,141,166,161],[7,56,99,144,169,165],[20,50,87,133,155,157]][j-1][i]
                    y=[[-126,-128,-119,-99,-64,-11],[-127,-132,-125,-106,-68,-9],[-58,-79,-85,-70,-43,-6]][j-1][i]
                    h+=[0,-4,-4,1,9,14][i]*(1 if j==2 else .28)
                if j==2 and i>5:h+=18
            elif j<=8:
                h+=sin(2*a+sign*j)*6
                if j==6:y+=4*c*cos(3*a)
            elif j<=11:h+=s*5
            if j>=13:
                x=cx+rx*np.sign(s)*abs(s)**.73
                y=cy-ry*np.sign(c)*abs(c)**.84
                if j==13:h+=2*c+4*abs(s)
                if j==14:h-=4*c
                if j==15:h-=5*c
                x+=max(0,-y)*.032
            q.append(vertex(x*sign,y,h,wt))
        strip('leg'+label,r,q,j,j+1)
        r=q
    for i in range(12):
        tri('sole'+label,(r[i],.5+.5*sin(2*pi*i/12),.5+.5*cos(2*pi*i/12)),(r[(i+1)%12],.5+.5*sin(2*pi*(i+1)/12),.5+.5*cos(2*pi*(i+1)/12)),(-1,.5,.5))
    v=vertex(sign*92,-54,0,foot)
    for f in F[-12:]:f[2]=v
section('pants')
sleeve0=len(P)
for sign,label in ((1,'R'),(-1,'L')):
    up='arm'+label;fore='fore'+label;hand='hand'+label
    r=[T[j][(i*sign)%16] for j,i in ((11,4),(11,5),(11,6),(10,6),(9,6),(9,5),(9,4),(9,3),(9,2),(10,2),(11,2),(11,3))]
    def local(x,y,z,u,v,wt,a=.626):
        return vertex(sign*(x+u*cos(a)),y+v,z+u*sin(a),wt)
    for j,(d,ru,rv,b,wt) in enumerate([
     (57,73,72,7,mix('chest',up,.72)),(106,65,65,1,mix('chest',up,.92)),
     (151,67,65,2,mix(up,fore,.23)),(180,59,59,-1,mix(up,fore,.39)),(203,65,62,0,mix(up,fore,.51)),
     (215,74,70,0,mix(up,fore,.56)),(233,77,74,0,mix(up,fore,.66)),(270,72,70,0,mix(up,fore,.87)),
     (279,52,51,-2,mix(up,fore,.91)),(328,44,41,0,fore),(373,31,33,0,mix(fore,hand,.18)),
     (395,30,37,-2,mix(fore,hand,.68))]):
        q=[]
        n=10
        for i in range(n):
            a=i*2*pi/n
            t=d
            if j in (1,2,3,4):t+=8*sin(2*a+j*.9)+4*cos(a)
            if j in (5,6,7,8):t+=5*sin(a+.7)
            u=ru*cos(a)+b
            if j in (1,2,3):u+=5*sin(3*a+j*2)*cos(a)
            q.append(local(171.5+.5855*t,-max(0,t-202)*.081,969-.8107*t,u,rv*sin(a),wt))
        strip('arm'+label,r,q,j,j+1)
        r=q
    # palm, thumb and four independently rounded finger tips
    B=[]
    for j,(x,y,z,ru,rv) in enumerate([(419,-18,625,32,50),(431,-16,603,28,49)]):
        q=[]
        for i in range(10):
            a=i*pi/5
            u=ru*cos(a)
            v=rv*sin(a)
            if j==1:
                u=(21 if i in (2,3,7,8) else 25)*(1 if cos(a)>0 else -1)
                v=[0,24,45,45,24,0,-24,-45,-45,-24][i]
            q.append(local(x,y,z,u,v,hand,.44))
        strip('arm'+label,r,q,12+j,13+j,skip=[7] if j==1 else [])
        B.append(q);r=q
    base=[B[0][i] for i in (7,8)]+[B[1][i] for i in (8,7)]
    for j,(x,y,z,ru,rv) in enumerate([(417,-86,606,19,14),(416,-93,584,16,13),(410,-98,573,10,9)]):
        q=[local(x,y,z,ru*cos(3.92+i*pi/3),rv*sin(3.92+i*pi/3),hand,.3) for i in range(6)]
        strip('thumb'+label,base,q,j,j+1);base=q
    def cap5(id,r,c,j):
        n=len(r)
        for i in range(n):tri(c,(r[i],i/n,j),(r[(i+1)%n],(i+1)/n,j),(id,(i+.5)/n,j+1))
    cap5(vertex(408*sign,-99,563,hand),base,'thumb'+label,3)
    # Radial loop from dorsal and palmar ridges; shared webs
    web=[vertex(431*sign,-16+v,591,hand) for v in [-24,0,24]]
    for k in range(4):
        q=[r[(8+k)%10],r[(9+k)%10]]
        if k<3:q.append(web[k])
        q.extend([r[6-k],r[7-k]])
        if k>0:q.append(web[k-1])
        y=-16+[-37,-12,13,38][k]
        l=[50,57,52,38][k]
        n=len(q)
        for j,(length,ru,rv,dx) in enumerate([(.48,16,9.6,11),(.91,12,9.35,12)]):
            b=[]
            for i in range(n):
                a=(i-.5)*2*pi/n
                b.append(local(431+dx,y+(k-1.5)*2*length,603-length*l,ru*cos(a),rv*sin(a),hand,.13))
            strip('f'+str(k)+label,q,b,j,j+1);q=b
        cap5(vertex(437*sign,y+(k-1.5)*2,599-l,hand),q,'f'+str(k)+label,2)
section('arms')
# Open a pouch in the apron and loft its contents from the opening.
# use natural belt span around the hips
outer=[16,17,18,34,50,49,48,32]
for i in range(len(F)-1,-1,-1):
    if set(F[i]) <= set(outer+[33]):
        for ar in (F,C,UV):ar.pop(i)
base=[]
for i,(x,y,z) in enumerate([(41,-126,625),(64,-133,614),(86,-119,621),(93,-110,638),(84,-103,645),(60,-110,646),(40,-111,646),(34,-119,639)]):
    if i==0:P[33]=[x,y,z];base.append(33)
    else:base.append(vertex(x,y,z,mix('hips','spine',.31)))
for i in range(8):
    j=(i+1)%8
    def pouch(id):
        x,y,z=P[id]
        if id in outer:
            return (id,.5+(id%16)/16,id//16)
        return (id,.5+x/960,1+(z-598)/37)
    quad('torso',pouch(outer[i]),pouch(outer[j]),pouch(base[j]),pouch(base[i]))
for j,(x,y,z,rx,ry) in enumerate([(65,-141,653,28,23),(75,-144,707,35,32),(80,-142,727,31,27),(83,-151,735,16,14),(85,-151,766,41,16),(89,-151,790,48,18)]):
    n=[8,8,8,6,6,12][j]
    q=[]
    for i in range(n):
        a=2*pi*(i/n-1/8)
        h=z
        if j==0:h-=11*cos(a)
        if j>=4:h-=((j-3)*10)*sin(a)**2
        if j==4:h-=11
        if j==5:h+=10*cos(3*a)
        if j==5:
            a=2*pi*(i-1.5)/n
            h=[766,805,809,768,796,792,772,801,804,765,787,791][i]
            dx=[-30,-5,10,27,51,52,23,7,-7,-24,-47,-45][i]
            rx=dx/sin(a)
        q.append(vertex(x+rx*sin(a),y-ry*cos(a),h,mix('spine','chest',max(0,(h-720)/260)) if h>706 else mix('hips','spine',min(1,max(0,(h-594)/118)))))
    strip('crop',base,q,j,j+1)
    base=q
bud=vertex(91,-149,813,mix('spine','chest',.36))
for start in (3,9):
    patch=[base[(i+start)%12] for i in range(4)]
    quad('leaf',*((id,(P[id][0]-32)/122,(P[id][1]+172)/44)for id in patch))
for i,j in [(0,1),(1,2),(2,3),(3,6),(6,7),(7,8),(8,9),(9,0)]:
    tri('leaf',*((id,(P[id][0]-32)/122,(P[id][1]+172)/44)for id in [base[i],base[j],bud]))
section('finish')
# Shape the lines of flexion. Keep the middle of the turn on the inside
# of the knee, and carry the long apron panels out over the thigh.
for sign,l in [(1,'R'),(-1,'L')]:
    L='leg'+l;S='shin'+l
    for j in range(9):
        r=T[j]
        for ii in (3,4,5):
            i=r[ii*sign]
            if j>=2:
                P[i][0]*=[1,1,.97,.96,.96,.95,.92,.93,.945][j]
    for k in (1,2):
        i=T[0][k*sign]
        W[i]=mix('hips',L,[0,.19,.28][k])
    i=T[0][0]
    W[i]={'hips':.84,'legR':.08,'legL':.08}
    for j in range(11):
        for k in range(10):
            i=gusset+1+215*(sign==-1)+10*j+k
            if k<4 and j in (0,1,2):
                W[i]=[mix('hips',L,.445),mix('hips',L,.68),mix(mix(L,S,.135),'hips',.06)][j]
                if k==0:
                    P[i][0]=[10,11,11][j]*sign
                    W[i]=mix(W[i],'leg'+('R' if sign<0 else 'L'),.09 if j==0 else .035)
                if k<3:
                    P[i][1]+=[7,10,4][j]
            if j in (2,3,4,5,6,7,8,9,10) and k>=5:
                f=[.26,.31,.49,.61,.70,.79,.82,.90,.985][j-2]
                intensity=max(0,1-.11*(k-7)**2)
                W[i]=mix(W[i],mix(L,S,f),intensity)
                P[i][1]-=intensity*[10,9,8,6,6,4,1,1,0][j-2]
            if j==1 and k>5:
                P[i][1]-=7
    # upper sleeve
    for j in range(8):
        for k in range(10):
            i=sleeve0+210*(sign==-1)+10*j+k
            if j==0:W[i]=mix('chest','arm'+l,.63)
            if j>=1:
                t=1-max(0,cos(k*pi/5))*.7
                W[i]=mix(W[i],'chest',t*[0,.11,.14,.15,.15,.15,.143,.086][j])
    for jj in (9,10,11):
        for k in (2,3,4,5,6):
            i=T[jj][k*sign]
            if i is not None:
                W[i]=mix('chest','arm'+l,[.28,.27,.30][jj-9]+(.06 if k==4 else 0))
# distribute forearm turn at sleeve head
for idx in (0,1):
    for j in range(5):
        for k in range(10):
            i=sleeve0+210*idx+10*j+k
            p=np.array(P[i]);p[0]*=1-idx*2
            axis=np.array([cos(.626),0,sin(.626)])
            u=(p-[171.5,0,969])@axis
            b=p[1]
            a=-[.32,.27,.18,.09,.04][j]
            p+=axis*((cos(a)-1)*u-sin(a)*b)
            p[1]+=sin(a)*u+(cos(a)-1)*b
            p[0]*=1-idx*2
            P[i]=p.tolist()
for idx,l in enumerate(('R','L')):
    for i,f in [(3,.2),(4,.32),(5,.31),(6,.26),(7,.19),(8,.08)]:
        a=sleeve0+idx*210+i
        P[a]=list((1-f)*np.array(P[a])+f*np.array(P[a+10]))
    for i in (4,5,6):
        for j in (1,2,3):
            a=sleeve0+idx*210+i+10*j
            P[a][0]+=(1-idx*2)*(5 if i!=5 else 11)
    for i in (7,8):
        W[sleeve0+idx*210+i]=mix('chest','arm'+l,.59)
for j in range(4):
    for idx in range(1,26):
        W[H[j][idx]]=mix('head','neck',[.36,.34,.22,.095][j])
        if idx in (2,3,23,24):P[H[j][idx]][2]+=[0,11,6,3][j]
for sign,l in [(1,'R'),(-1,'L')]:
    i=sleeve0+6+210*(sign<0)
    P[i][2]+=9
    P[i][0]+=12*sign
    for k in range(2,7):
        i=T[11][k*sign]
        P[i][2]-=[0,0,1,6,13,6,1][k]
# Round the toe box, tuck in the temples and soften the two edges of the jaw.
for i in range(gusset+1,gusset+431):
    x,y,z=P[i]
    if y<-90 and 80<z<100:
        f=min(1,(-90-y)/57)
        P[i][1]+=8*f
        P[i][2]+=6*f
    if y<-115 and 50<z<80:
        P[i][2]+=4
    if z<=11 and abs(y+42)<35:
        P[i][2]+=3.5
for j in range(1,9):
    for k in (1,25):
        i=H[j][k]
        x,y,z=P[i]
        if j in (1,2,3):
            P[i][0]=x*.95
            P[i][1]-=7
        if j in (4,5):
            P[i][1]-=6
for i in A[0]:
    x,y,z=P[i]
    P[i][2]=z+9*(abs(x)/100)**2
