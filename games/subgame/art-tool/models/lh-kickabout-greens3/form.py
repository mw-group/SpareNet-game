"""Loft patterns. Coordinates in millimetres, Z up. All seams share vertices."""
from math import *
import numpy as np
from mathutils import Vector
P=[]; W=[]; F=[]; UV=[]; tags=[]
def vertex(p,w):
    t=sum(w.values())
    P.append(Vector(p))
    W.append({b:v/t for b,v in w.items() if v>0})
    return len(P)-1
def mix(a,b,t):
    t=min(max(t,0),1)
    return {a:1-t,b:t}
def ss(x):return min(1,max(0,x))**2*(3-2*min(1,max(0,x)))
def face(t,idx,lst):
    if len(set(idx))!=len(idx):raise Exception((t,idx))
    F.append(idx);UV.append(lst);tags.append(t)
def vid(i,loop,start=0):return loop[(i+start)%len(loop)]
def loft(t,a,b,y,z,start=0,stop=None,off=0,off2=None):
    # two variable resolution rings, aligned on the front meridian
    n,m=len(a),len(b)
    off2=off if off2 is None else off2
    i=start;j=round(i*m/n)
    stop=start+n if stop is None else stop
    while i<stop or j<round(stop*m/n):
        da=(i+1)/n;db=(j+1)/m
        ia=i;ja=j
        if da<db-.501/max(n,m):i+=1
        elif da>db+.501/max(n,m):j+=1
        else:i+=1;j+=1
        ids=[vid(ia,a),vid(i,a),vid(j,b),vid(ja,b)]
        pts=[(ia/n+off,y),(i/n+off,y),(j/m+off2,z),(ja/m+off2,z)]
        if ia==i:del ids[0];del pts[0]
        elif ja==j:del ids[2];del pts[2]
        face(t,ids,pts)
def wrap(t,a,b,y,z):
    loft(t,a,b,y,z,-len(a)//2,off=.5)
def fan(t,a,o,y,z):
    for i in range(-len(a)//2,len(a)//2):
        face(t,[vid(i,a),vid(i+1,a),o],[(i/len(a)+.5,y),((i+1)/len(a)+.5,y),((i+.5)/len(a)+.5,z)])
def sp(x,p):return copysign(abs(x)**p,x)
def roundring(n,w,fun):
    return [vertex(fun(i,2*pi*i/n),w) for i in range(n)]
def H(x):return exp(-x*x)
def patch(t,loop,rings,center,w):
    # polar disk
    def pt(r,i):
        u=2*pi*i/len(loop)
        return (.5+.49*r*sin(u),.5-.49*r*cos(u))
    a=loop;old=1
    for r,ps in rings:
        b=[vertex(p,w) for p in ps]
        for i in range(len(loop)):
            j=(i+1)%len(loop)
            face(t,[a[i],a[j],b[j],b[i]],[pt(old,i),pt(old,j),pt(r,j),pt(r,i)])
        old=r;a=b
    o=vertex(center,w)
    for i in range(len(loop)):
        j=(i+1)%len(loop)
        face(t,[a[i],a[j],o],[pt(old,i),pt(old,j),(.5,.5)])
def leg(s):
    name='L' if s==-1 else 'R'
    leg,shin,foot='leg'+name,'shin'+name,'foot'+name
    t='leg'+name
    # sole, welt, vamp, gathered sock, breeches, and the flared apron panels
    coords=[(0,-1),(.65,-.946),(.975,-.674),(1,-.19),(.87,.40),(.714,.878),(0,1),(-.71,.878),(-.79,.40),(-.938,-.19),(-.915,-.674),(-.6,-.946)]
    levels=[
    # z,cx,y,rx,ry,boot mix,uv
    (0,91,-50,68,117,1,0),(9,91,-50,74,121,1,11),(31,91,-50,74,122,1,34),
    (39,91,-50,70,118,1,43),(67,91,-50,70,117,1,72),(89,91,-46,67,111,1,98),
    (106,90,-24,60,88,.82,125),(125,88,-5,54,66,.3,153),
    (165,87,0,55,59,0,196),(184,87,0,57,61,0,216),
    (193,87,0,68,68,0,231),(220,87,0,68,69,0,259),(231,87,0,59,60,0,274),
    (244,87,0,57,62,0,286),(263,88,2,72,74,0,310),(293,87,0,73,77,0,340),
    (325,86,-6,64,69,0,374),(355,86,-11,64,68,0,404),(381,86,-9,66,70,0,432),
    (390,87,-9,70,74,0,451),(404,87,-8,72,76,0,467),
    (501,84,-2,76,82,0,565),(552,82,0,76,88,0,618)]
    for j,(z,x,y,rx,ry,boot,v) in enumerate(levels):
        w=mix(foot,shin,ss((z-58)/90)) if z<180 else mix(shin,leg,ss((z-281)/145))
        if z>480:w=mix(leg,'hips',ss((z-483)/194)*.8)
        n=12 if z<=125 or z>=355 else 10
        def shape(i,u):
            X=sin(u);Y=-cos(u);Z=z
            if boot:
                X=X*(1-boot)+coords[i][0]*boot
                Y=Y*(1-boot)+coords[i][1]*boot
            if 57<z<140:Z+=min(1,boot*1.4)*max(0,1-abs(z-100)/40)*(9*Y-6*X**2)
            if 184<=z<=231:Z+=3*cos(u+s)
            if 244<=z<=355:
                Z+=(6*sin(2*u+s*.6)+4*sin(u))*H((z-302)/43)
                dr= (.052*cos(3*u+s+.035*z)+.036*sin(5*u))*H((z-294)/47)
                X*=1+dr;Y*=1+dr
            X=x+rx*X-(min(Y,0)*boot*5)
            Y=y+ry*Y
            if z>=390:
                a=max(0,min(1,(z-400)/160))
                # apron cut on bias, free between the knees
                panel={10:(12-6*a,-90-6*a),11:(23-6*a,-111-3*a),0:(87-6*a,-114+3*a),1:(139-7*a,-92+3*a),2:(169-10*a,-55+4*a),3:(175-11*a,-8),4:(160-9*a,25)}
                if i in panel:
                    X,Y=panel[i];Y+=12*ss((-Y-70)/40)*ss((493-z)/95);Z+=(1-a)*(-9+18*(X/178)**2)
                if i==9:X=max(7,X)
                if 7<=i<=10 and z>404:
                    X+=[-5,5,8,4][i-7]
                    if z==552 and i==10:Y+=25
                    if z==552 and i==9:Z+=12
            if s>0 and i==0 and z>=501:
                X+=16
                Y-=9
            if z==552:
                Z+={7:-14,8:-24,9:-31,10:-23,11:-4,2:5,3:10,4:9}.get(i,0)
            return (s*X,Y,Z)
        b=roundring(n,w,shape)
        if j==0:patch('sole'+name,b,[],(91*s,-50,0),w)
        elif z==552 and s>0:
            loft(t,a,b,ov/670,v/670,-6,-1,.5)
            loft(t,a,b,ov/670,v/670,0,6,.5)
            carrot([a[-1],a[0],b[0],b[-1]])
        else:wrap(t,a,b,ov/670,v/670)
        a=b;ov=v
    return a
def torso():
    legs={s:leg(s) for s in [1,-1]}
    r,l=legs[1],legs[-1]
    for k in range(7,11):
        face('gusset',[r[k],r[k+1],l[k+1],l[k]],[(0,(k-7)/4),(0,(k-6)/4),(1,(k-6)/4),(1,(k-7)/4)])
    rows=[
    (599,160,112,102,0),(652,148,107,98,52),(678,126,95,88,87),
    (688,137,102,95,99),(713,137,100,94,124),(720,124,90,87,136),
    (743,138,99,96,158),(765,134,94,91,179),(787,127,94,85,210),
    (867,138,111,93,290),(921,150,109,96,346),(998,166,96,84,423),
    (1044,150,81,74,470),(1060,80,70,66,516),(1068,78,67,65,526),
    (1092,71,62,59,552),(1098,54,50,48,568)]
    R=[]
    for j,(z,x,fr,bk,v) in enumerate(rows):
        w=mix('hips','spine',ss((z-627)/156)) if z<790 else mix('spine','chest',ss((z-790)/166))
        if z>1000:w=mix('chest','neck',.76*ss((z-1026)/81))
        def shape(i,u):
            sn=sin(u);co=cos(u)
            X=x*sp(sn,.87);Y=-(fr if co>0 else bk)*sp(co,.92);Z=z
            if j<3:
                Y-=max(0,co)*6
                Z+=abs(sn)*7-6*co
            if 3<=j<=5:Z+=3*sn-5*co
            if 6<=j<=9:
                dr= (.048*cos(5*u+.032*z)+.026*sin(7*u))*H((z-745)/65)
                X*=1+dr;Y*=1+dr
                Z+= (7*sin(2*u+1.05*j)+4*sin(4*u))*H((z-757)/61)
            if j in (10,11,12):
                k=min(i,16-i)
                if k in [2,3,4,5,6]:
                    step=k-2
                    X=[(104,119,128,119,104),(125,155,166,155,125),(113,140,151,140,113)][j-10][step]*(1 if i<8 else -1)
                    Y=[(-78,-47,0,47,73),(-88,-47,0,47,82),(-62,-38,0,38,59)][j-10][step]
                    Z+=[(19,-3,-12,-3,19),(0,0,0,0,0),(2,0,-3,0,2)][j-10][step]
            if j>=13:Z-=max(0,co)**4*(16 if j==13 else 8)
            return X,Y,Z
        b=roundring(16,w,shape)
        if j==0:
            for s,a in legs.items():
                name='L' if s<0 else 'R'
                for k in range(-1,7):
                    face('leg'+name,[a[k],a[k+1],b[s*(k+2)%16],b[s*(k+1)%16]],[(k/12+.5,618/670),((k+1)/12+.5,618/670),((k+1)/12+.5,1),(k/12+.5,1)])
            for k,i in [(7,8),(11,0)]:
                face('gusset',[l[k],r[k],b[i]],[(1,0 if k==7 else 1),(0,0 if k==7 else 1),(.5,-.3 if k==7 else 1.3)])
        elif j in [11,12]:
            for start,end in [(-8,-6),(-2,2),(6,8)]:loft('body',R[-1],b,ov/568,v/568,start,end,.5)
        else:wrap('body',R[-1],b,ov/568,v/568)
        ov=v;R.append(b)
    for s in [1,-1]:
        a=[R[j][i*s] for j,i in [(11,2),(12,2),(12,3),(12,4),(12,5),(12,6),(11,6),(10,6),(10,5),(10,4),(10,3),(10,2)]]
        arm(s,a)
    return R[-1]
def arm(s,a):
    name='L' if s<0 else 'R'
    t='arm'+name
    # longitudinal distance along the rest axis, radius along Y and out, ring divisions, cloth offsets
    rows=[(40,88,86,12,0),(102,76,73,10,-4),(146,74,72,10,1),
          (172,70,70,10,-5),(199,62,62,10,1),(211,74,74,10,3),(254,73,72,10,2),
          (266,51,50,10,0),(299,49,47,8,0),(356,36,34,8,0),(387,35,30,8,0),
          (412,43,29,8,0),(444,50,25,8,-2)]
    def pt(d,y,k):
        return (s*(164.50+.5574*d+.83025*k),y-14*ss((d-199)/180),999.60-.83025*d+.5574*k)
    def wt(d):
        if d<=100:return mix('chest','arm'+name,ss((d+45)/140))
        if d<=278:return mix('arm'+name,'fore'+name,ss((d-139)/127))
        return mix('fore'+name,'hand'+name,ss((d-345)/80))
    # arm opening starts at the anterior deltoid
    ov=0
    for j,(d,ry,rk,n,off) in enumerate(rows):
        def shape(i,u):
            r=1;dd=d
            if 90<d<=199:
                r+=.066*cos(3*u+j*1.52)+.026*sin(5*u)
                dd+=9*cos(2*u+j*1.2)
            if d==40:
                dd+=12*sin(u)
                r-=.16*max(-sin(u),0)
            if d>=387:
                return pt(dd,-ry*sp(cos(u),.76),off+rk*sp(sin(u),.82))
            return pt(dd,-ry*r*cos(u),off+rk*r*sin(u))
        b=roundring(n,wt(d),shape)
        v=d+46
        if j==12:
            for i,k in [(-4,-1),(1,4)]:loft(t,a,b,ov/516,v/516,i,k,.5)
            thumb=[a[-1],a[0],a[1],b[1],b[0],b[-1]]
        else:wrap(t,a,b,ov/516,v/516)
        a=b;ov=v
    # thumb and joined knuckles
    w={'hand'+name:1}
    ta=thumb
    for j,(d,y,k,r) in enumerate([(443,-60,-19,16),(468,-70,-33,14)]):
        tb=roundring(6,w,lambda i,u:pt(d-r*cos(u-1.047),y-8*cos(u-1.047)-.55*r*sin(u-1.047),k+1.06*r*sin(u-1.047)))
        wrap('thumb'+name,ta,tb,j*.38,(j+1)*.38)
        ta=tb
    fan('thumb'+name,tb,vertex(pt(480,-73,-40),w),.76,1)
    kn=[]
    for side in [1,-1]:
        for i in range(5):
            l=i if side>0 else 4-i
            kn.append(vertex(pt(470-3*(l-1.5)**2,-49+24.5*l,side*(18-2.7*(l-2)**2)-5),w))
    # kn0..4 outward, 5..9 inward
    ids=[kn[0],kn[1],kn[2],kn[3],kn[4],kn[5],kn[6],kn[7],kn[8],kn[9]]
    # connect 8-sided palm to the 10 corners, cutting UV along rear
    uvs=[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]
    front=[a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7]]
    for k in range(8):
        i=(k+4)%8
        m=[4,6,7,8,9,11,12,13,14]
        kl=list(range(m[k],m[k+1]+1))
        face(t,[front[i],front[(i+1)%8]]+[kn[h%10] for h in kl[::-1]],[(k/8,ov/516),((k+1)/8,ov/516)]+[((h-4)/10,1) for h in kl[::-1]])
    for i in range(4):
        digit='finger'+name+str(i)
        a=[kn[i],kn[i+1],kn[8-i],kn[9-i]]
        y=-36.75+24.5*i;length=[61,68,61,47][i]
        for j,(f,rad,k) in enumerate([(.46,10.8,-11),(.88,9.4,-21)]):
            b=[vertex(pt(465+f*length,y*(1+f*.17)+rad*dy,k+rad*dk),w) for dy,dk in [(-1,1),(1,1),(1,-1),(-1,-1)]]
            loft(digit,a,b,j*.405,(j+1)*.405)
            a=b
        fan(digit,b,vertex(pt(465+length,y*1.17,-25),w),.81,1)
def head(a):
    w={'head':1}
    # neck, chin, lips, alae, malar plane, orbits, brows, hairline, temple to brim
    rows=[(1128,63,94,56,16),(1142,108,146,108,20),(1163,143,185,135,28),
          (1196,162,202,163,28),(1230,172,202,183,28),(1256,175,201,191,28),
          (1282,176,197,198,28),(1319,177,195,204,28),(1356,179,195,205,28),
          (1385,181,202,205,28),(1411,182,197,201,28),(1430,194,211,196,28),
          (1457,196,211,193,28)]
    R=[]
    for j,(z,rx,fr,bk,n) in enumerate(rows):
        def shape(i,u):
            co=cos(u)
            k=min(n-i,i)
            if n==28 and k<=7:
                u=[0,.181,.377,.577,.790,1.024,1.286,pi/2][k]*(1 if i<14 else -1)
            co=cos(u);sn=sin(u)
            X=rx*sn;Y=-co*(fr if co>0 else bk);Z=z
            if j==0:Y-=9
            if k>=5 and j>=4:Z-=ss((k-5)/5)*ss((j-4)/6)*30
            if j==1:
                Z-=20*max(co,0)**1.25
                Y-=9
            if j==2:Z-=18*max(co,0)**1.4
            if j==0 and k<=4:Z-=9*co
            if j==3:
                Z-=11*max(co,0)**2
                Y-=9*H(X/50)*max(co,0)
            if j>=2 and k<=6:
                # flatter face across cheeks, curved around temples
                Y+=(co-sp(co,.82))*(fr)*.86
                Y+=max(0,co)*(7*H((z-1323)/40)*H((abs(X)-78)/42) - 8*H((z-1252)/46)*H((abs(X)-102)/47))
                if j==4:Y-=6*H(X/47)
                if j==6:Y-=8*H(X/30)
            if j>=3 and k>=5:
                t=ss((k-5)/2)
                dr= (12+7*cos(6*u+z*.017)+5*cos(11*u-z*.023))*t
                X+=sn*dr;Y-=co*dr
                if j==3:Z+=t*10
                if 6<=k<=8 and j in (3,7):
                    Y*=.87
                    X*=.969
                    Z+=(8 if j==3 else -4) if k!=7 else 0
                if j==4 and k>7:Z+=8*sin(u*7.5)
            if j==8 and k>=6:Z-=4
            if j>=9:
                # wavy upsweep on the forehead
                if k<=5:
                    wave=[0,-11,-4,11,-2,-21] if i<14 else [0,8,0,-9,-15,-24]
                    Z+=wave[k]*[.16,.83,.76,.22][j-9]
                    if j==11:Y-=(13+12*cos(4*u+2))*co
                    if j>=10:X+=(9 if j==11 else -3)*cos(2*u)
                if k>=6:Z-= [5,8,11,14][j-9]*(1-co)
                if j==12:Z+=8*co
            return (X,Y,Z)
        b=roundring(n,w if j else mix('neck','head',.6),shape)
        v=[.061,.167,.246,.331,.415,.483,.551,.644,.732,.803,.864,.94,1][j]
        if j in (4,5,6,7):
            for i in range(-14,14):
                if i in (-8,-7,6,7):continue
                if j in (5,6) and i in (-1,0):continue
                loft('head',a,b,prev,v,i,i+1,.5)
        else:wrap('head',a,b,prev if j else 0,v)
        R.append(b)
        a=b;prev=v
    # nose within the face chart
    loop=[R[j][i] for j,i in [(4,0),(4,1),(5,1),(6,1),(6,0),(6,-1),(5,-1),(4,-1)]]
    def ring(j):
        coords=[[(0,-228,1228),(28,-222,1236),(38,-220,1253),(25,-220,1272),(0,-222,1278)],
                [(0,-240,1236),(21,-237,1242),(27,-235,1254),(18,-235,1266),(0,-234,1271)]][j]
        return [vertex((x*(1 if i<=4 else -1),y,z),w) for i in range(8) for x,y,z in [coords[min(i,8-i)]]]
    a1=ring(0);a2=ring(1)
    def npnt(i,r):
        return (.5+r*[0,1,1,1,0,-1,-1,-1][i%8]/28,.483+r*.068*[-1,-1,0,1,1,1,0,-1][i%8])
    tip=vertex((0,-245,1252),w)
    for i in range(8):
        q=(i+1)%8
        for p,b,r,u in [(loop,a1,1,.72),(a1,a2,.72,.41)]:
            face('head',[p[i],p[q],b[q],b[i]],[npnt(i,r),npnt(q,r),npnt(q,u),npnt(i,u)])
        face('head',[a2[i],a2[q],tip],[npnt(i,.41),npnt(q,.41),(.5,.483)])
    for s in [1,-1]:
        # auricle opening has four longitudinal spans and two around
        boundary=[R[j][s*i] for j,i in [(3,7),(3,6),(4,6),(5,6),(6,6),(7,6),(7,7),(7,8),(6,8),(5,8),(4,8),(3,8)]]
        def ear(r,y,x,z):
            return [(s*(x-sin(u)*26*r-5*cos(u)),y-29*r*sin(u)+4*cos(u),z-55*r*cos(u)) for i in range(12) for u in [i*pi/6]]
        patch('ear'+('R' if s>0 else 'L'),boundary,[(.78,ear(.99,-18,205,1254)),(.50,ear(.785,-43,207,1255))],(s*202,-23,1255),w)
    return a
def hat(a):
    w={'head':1}
    # underside, pipe binding, shallow brim, russet band and crown
    rows=[(250,1432,28,.122),(305,1436,32,.242),(315,1446,32,.275),(310,1461,32,.313),
          (235,1466,28,.479),(188,1462,24,.578),(187,1471,24,.6),
          (180,1504,24,.68),(171,1509,22,.702),(149,1553,20,.813),
          (103,1597,16,.905),(55,1618,12,.957)]
    prev=0
    for r,z,n,v in rows:
        def shape(i,u):
            f=sin(u);c=cos(u)
            dr=1+.015*sin(u*3+.2)+.009*cos(5*u)
            dz=(27*c+8*f-7*cos(u*2)+5*sin(u*3))*min(1,r/212)
            if r<188:dz*=min(1,(1625-z)/118)
            return (r*dr*f+4,-c*r*dr*.97-6,z+dz)
        b=roundring(n,w,shape)
        wrap('hat',a,b,prev,v)
        prev=v;a=b
    fan('hat',a,vertex((3,-7,1624.82154),w),prev,1)
def build():
    hat(head(torso()))
    # ease the deltoid into the sleeve, soften the jaw line
    adj=[set() for _ in P]
    for f in F:
        for i,k in enumerate(f):adj[k].update((f[i-1],f[(i+1)%len(f)]))
    for run in range(2):
        B=P[:]
        for i,(x,y,z) in enumerate(B):
            if not adj[i]:continue
            amount=.64*ss((abs(x)-93)/65)*ss((z-872)/90)*ss((1080-z)/35)
            if z>1100 and z<1200 and y<-60:amount=.28*H((z-1126)/32)
            if amount:
                avg=sum((B[m] for m in adj[i]),Vector())/len(adj[i])
                P[i]=B[i].lerp(avg,amount)
    # Longer weight transitions on the compressed sides of elbows, knees and hips.
    # Pull the web between the legs towards both thighs right across the midline.
    groups=[set() for _ in P]
    for f,t in zip(F,tags):
        for i in f:groups[i].add(t)
    for i,((x,y,z),g) in enumerate(zip(P,groups)):
        s='R' if x>=0 else 'L'
        if 'leg'+s in g or 'gusset' in g:
            a=abs(x)
            if z>233:
                rear=ss((y+29)/86)
                knee=min(1,max(0,.5+(z-353)/(117+137*rear)))
                knee=ss(knee)*(1-rear)+rear*knee
                front=ss((11-y)/108)
                side=ss((a-20)/98)
                low=466-112*front-31*rear-90*ss((70-a)/54)*(1-front)
                high=678-22*front-24*rear
                l=min(1,max(0,(high-z)/(high-low)))
                l=ss(l)*(1-front)+front*l
                l-=.088*front*H((z-418)/56)
                l*=1-.4*ss((z-395)/140)*ss((90-a)/90)
                other=l*.1*ss((z-470)/80)*ss((45-a)/45)
                W[i]={'shin'+s:1-knee,'leg'+s:knee*l-other,'hips':knee*(1-l),'leg'+('L' if s=='R' else 'R'):other}
        if 'root' in g and 'legR' not in g:
            t=max(0,min(1,(677-z)/364))
            W[i]={'legR':t,'hips':1-t-.45*ss((z-610)/115),'spine':.45*ss((z-610)/115)}
        if 'arm'+s in g:
            d=(abs(x)-164.5)*.5574+(999.6-z)*.83025
            k=(abs(x)-164.5)*.83025+(z-999.6)*.5574
            inner=ss((-k+5)/56)
            # soften compressed inside seam
            f=max(0,min(1,.50+(d-203)/(139+118*ss((-y+20)/65))))
            if d<340:
                delta=inner*19*ss((d-27)/66)*ss((339-d)/68) if k<0 else 0
                chest=1-ss((abs(x)+.83*delta-110+.16*(1000-z-.56*delta)-.15*y)/200)
                chest*=1-ss((d-115)/111)
                W[i]={'chest':chest,'arm'+s:(1-chest)*(1-f),'fore'+s:(1-chest)*f}
                if k<0:
                    delta=inner*19*ss((d-27)/66)*ss((339-d)/68)
                    P[i].x+=copysign(.83*delta,x)
                    P[i].z+=.56*delta
        W[i]={b:v for b,v in W[i].items() if v>.000001}
        total=sum(W[i].values())
        W[i]={b:v/total for b,v in W[i].items()}
    # remove unused guide points
    ids=sorted(set(k for f in F for k in f))
    mapping={i:k for k,i in enumerate(ids)}
    F[:]=[[mapping[i] for i in f] for f in F]
    P[:]=[P[i] for i in ids];W[:]=[W[i] for i in ids]
    print('total',len(P),'verts',sum(len(f)-2 for f in F),'tri')

def carrot(a):
    # the visible part emerges from a turned pocket lip
    old=0
    for x,y,z,r,h,n,v in [(66,-144,555,34,22,6,.16),(70,-144,576,30,24,8,.255),
                             (87,-142,687,35,28,8,.58),(87,-142,708,31,25,8,.659),
                             (87,-142,718,14,13,8,.713)]:
        w=mix('legR','hips',ss((z-484)/152))
        if z>=636:w=mix('hips','spine',.55)
        b=roundring(n,w,lambda i,u:(x+r*sin(u-.56),y-h*cos(u-.56),z-r*.16*sin(u-.56)))
        loft('root',a,b,old,v)
        a=b;old=v
    for j in range(2):
        pts=[(-12,-6,22),(-1,-15,26),(21,-7,31),(27,3,25),(8,13,32),(-9,10,34),(-23,6,29),(-21,-5,27)] if j==0 else [(-9,-13,51),(4,-18,88),(36,-10,58),(35,12,70),(8,18,47),(-12,15,76),(-38,6,61),(-33,-13,48)]
        b=[vertex((87+x,-142+y,718+z),w) for x,y,z in pts]
        v=[.814,.968][j]
        loft('root',a,b,old,v)
        old=v;a=b
    fan('root',b,vertex((87,-142,762),w),.968,1)
