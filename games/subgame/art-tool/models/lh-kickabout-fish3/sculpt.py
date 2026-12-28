# Pattern space is the orthographic drawing. V runs from crown to ground.
import math
from math import *
import numpy as np
V=[]; W=[]; F=[]; UV=[]; REG=[]; BOX={}
def mix(a,b,t):
    return {a:1-t,b:t}
def bone(side,a):
    return a+('R' if side==1 else 'L')
def pt(x,y,v,w='head'):
    V.append((x,y,v))
    W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def chart(name,x0,y0,x1,y1):
    global region
    region=name
    BOX[name]=(x0,y0,x1-x0,y1-y0)
def face(ix,uv):
    if len(ix)==4:
        p,q,r,t=[V[i] for i in ix]
        if (region.startswith("arm") and uv[0][1]==0) or dist(p,r)>dist(q,t):
            ix=ix[1:]+ix[:1];uv=uv[1:]+uv[:1]
        face(ix[:3],uv[:3]);face([ix[j] for j in (0,2,3)],[uv[j] for j in (0,2,3)])
    else:
        F.append(ix);UV.append(uv);REG.append(region)
def bridge(a,b,ta,tb,skip=(),seam=0):
    m=len(a);n=len(b)
    i=j=0
    while i<m or j<n:
        x=(i+1)*n; y=(j+1)*m
        ii=i;jj=j
        # stagger transitions to the closest corresponding vertex
        if abs(x-y)*2<=min(n,m) and i<m and j<n: i+=1;j+=1
        elif x<y:i+=1
        else:j+=1
        if (ii+seam)%m in skip:continue
        v=[a[(ii+seam)%m]]; uv=[(ii/m,ta)]
        if i!=ii:v+=[a[(i+seam)%m]];uv+=[(i/m,ta)]
        if j!=jj:v+=[b[(j+seam)%n]];uv+=[(j/n,tb)]
        v+=[b[(jj+seam)%n]];uv+=[(jj/n,tb)]
        face(v,uv)
def cap(a,p,ta,tb,seam=0):
    n=len(a)
    for i in range(n):
        face([a[(i+seam)%n],a[(i+1+seam)%n],p],[(i/n,ta),((i+1)/n,ta),((i+.5)/n,tb)])
def rotate(a,k):
    return a[k:]+a[:k]
def mid(a):return tuple(np.mean([V[i] for i in a],axis=0))
def sp(x,p):return copysign(abs(x)**p,x)
def rad(i,n):return i*2*pi/n
def cut(rows,c,d):
    return ([rows[0][(c+i)%len(rows[0])] for i in range(-d,d)]+
            [r[(c+d)%len(r)] for r in rows[:-1]]+
            [rows[-1][(c-i)%len(rows[-1])] for i in range(-d,d)]+
            [r[(c-d)%len(r)] for r in rows[:0:-1]])
# skull and muzzle: sectional curves, inset eye plane and lifted cheek bones
chart('head',6,6,1018,342)
def H(a,b,ta,tb,skip=()):
    bridge(rotate(a,len(a)//2),rotate(b,len(b)//2),ta,tb,[(i+len(a)//2)%len(a) for i in skip])
neck=[pt(27*sin(rad(i,12)),-5-28*cos(rad(i,12)),243-6*(1-cos(rad(i,12))),mix('head','neck',.22)) for i in range(12)]
hr=[neck];tv=[1]
# front controls x,y from center to ear, then occipital arch
for v,xx,yy,bk,bv,t in [
 (255,[0,10,18,27,34,39,41],[-70,-69,-66,-60,-49,-32,-9],46,239,.942),
 (241,[0,13,27,41,54,61,64],[-86,-85,-82,-73,-60,-37,-9],65,224,.893),
 (222,[0,16,33,49,62,71,74],[-94,-93,-89,-81,-67,-41,-8],81,217,.835),
 (205,[0,18,35,52,65,76,79],[-96,-95,-92,-87,-71,-43,-7],94,209,.779),
 (192,[0,20,36,53,66,76,79],[-96,-94,-92,-86,-69,-42,-7],101,199,.73),
 (178,[0,17,34,51,65,75,78],[-95,-92,-90,-82,-63,-40,-7],109,186,.68),
 (165,[0,16,32,50,64,75,79],[-94,-93,-92,-81,-64,-39,-6],115,174,.628),
 (145,[0,16,33,50,66,81,94],[-94,-91,-87,-79,-66,-42,-6],118,163,.563),
 (126,[0,17,34,51,69,85,96],[-96,-95,-90,-82,-67,-41,-6],120,155,.51),
 (110,[0,19,37,55,71,85,92],[-92,-90,-86,-77,-64,-40,-6],114,146,.476)]:
    r=[]
    for i in range(24):
        a=min(i,24-i);sg=1 if i<=12 else -1
        if a<=6:
            x=xx[a];y=yy[a];z=v
            if v<=145:z+=(bv-v)*(.33 if v>=126 else .24)*(a/6)**2 + (2.3*sin(.57*i) if v==110 else 0)
            if v>=241:z-=(v-bv)*.42*(a/6)**2
            if v==145 and a==6:x+=4;z+=5
        else:
            u=(a-6)*pi/12
            x=xx[-1]*cos(u);y=yy[-1]+(bk-yy[-1])*sin(u)
            z=bv+(V[r[6]][2]-bv)*(1-sin(u))
            if v in (126,145,165,178):
                x+=3*sin(a*3+v*.23)*cos(u)
                y+=2.5*sin(a*2.1+v*.18)*sin(u)
                if v==126:z+=max(0,6*sin(u))
        if v==255:z-=8*min(1,max(0,(y+69)/60))
        if v==241:z-=4*min(1,max(0,(y+79)/60))
        if v==110:
            b=rad(i,24)
            x=90*abs(sin(b));y=10-100*cos(b);z=132-18*cos(b)-4*sin(2*b)
        r.append(pt(sg*x,y,z))
    skip=[]
    if v in (205,192,178,165):skip+=[5,6,17,18]
    if v in (192,178):skip+=[23,0]
    H(hr[-1],r,tv[-1],t,skip)
    hr.append(r);tv.append(t)
# nose patch within the face chart
rr=cut(hr[4:7],0,1)
coords=[(-1,.779),(0,.779),(1,.779),(1,.73),(1,.68),(0,.68),(-1,.68),(-1,.73)]
prev=[(.5+x/24,t) for x,t in coords]
for k,arr in enumerate([[( -12,-103,201),(0,-105,204),(12,-103,201),(16,-102,194),(11,-101,184),(0,-105,179),(-11,-101,184),(-16,-102,194)],
 [(-7,-110,198),(0,-112,199),(7,-110,198),(10,-111,193),(7,-110,186),(0,-112,184),(-7,-110,186),(-10,-111,193)]]):
    nxt=[pt(*p) for p in arr];f=[.76,.43][k]
    un=[(.5+x/24*f,.73+(t-.73)*f) for x,t in coords]
    for i in range(8): face([rr[i-1],rr[i],nxt[i],nxt[i-1]],[prev[i-1],prev[i],un[i],un[i-1]])
    rr=nxt;prev=un
tip=pt(0,-115,191)
for i in range(8):face([rr[i-1],rr[i],tip],[prev[i-1],prev[i],(.5,.73)])
for l,sg in enumerate((1,-1)):
    # rim turns outward and forward around the concha
    chart('ear'+str(l),648+l*106,646,742+l*106,734)
    root=cut(hr[3:8],sg*6,1)
    if sg==-1:root=rotate(root[::-1],-3)
    ang=[rad(i-1,12) for i in range(12)]
    def ec(f):return [(.5+.49*f*sin(a),.5+.49*f*cos(a)) for a in ang]
    prev=ec(1)
    for k,(cx,cy,rx,ry,h,f) in enumerate([(89,0,15,15,27,.81),(92,-11,15,12,26,.61),(92,-19,10,8,19,.43),(89,-13,6,5,12,.26)]):
        nxt=[]
        for a in ang:
            # angle 0 bottom, pi/2 rear, pi top
            u=sin(a);d=cos(a)
            nxt.append(pt(sg*(cx+rx*u-5*d),cy+ry*u-2*d,196+d*h-3*u))
        un=ec(f)
        for i in range(12):face([root[i-1],root[i],nxt[i],nxt[i-1]],[prev[i-1],prev[i],un[i],un[i-1]])
        root=nxt;prev=un
    t=pt(sg*87,-10,196)
    for i in range(12):face([root[i-1],root[i],t],[prev[i-1],prev[i],(.5,.5)])
chart('head',6,6,1018,342)
# twisted headband, rear lower than front
br=[]
for k,(dz,r,t) in enumerate([(0,99,.45),(-6,105,.419),(-17,105,.381),(-24,99,.35),(-26,93,.331)]):
    ring=[]
    for i in range(24):
        a=rad(i,24);v=128-18*cos(a)+dz-4*sin(2*a)
        rr=r+1.4*sin(5*a+dz*.11)
        ring.append(pt(rr*sin(a),10-(rr+10)*cos(a),v))
    H(hr[-1],ring,tv[-1],t,[4,5] if k in (2,3) else [])
    br.append(ring);hr.append(ring);tv.append(t)
# waves over the band with offset ridges and swept tips
for k,(n,rx,ry,ev,ht,amp,t) in enumerate([(32,103,111,88,18,4,.29),(32,104,111,73,16,7,.235),(32,92,98,54,12,10,.17),(32,73,78,41,8,11,.11),(24,49,53,31,5,8,.065),(12,26,28,26,1,4,.027)]):
    r=[]
    for i in range(n):
        a=rad(i,n);p=7*a-.74*k+.34*sin(3*a+1)
        wr=sin(p)*.69+.31*sin(10*a-k*.96+.4)
        x=(rx+amp*wr)*sin(a)+1.7*k
        y=12-(ry+amp*wr)*cos(a)
        v=ev-ht*cos(a)-amp*.74*wr-3*sin(3*a+k)
        if k in (2,3,4) and i in (4,11,20,27):
            v-=6
        if k==0:v-=4*sin(2*a)
        if k==0 and i==30:v+=15;y-=20;x-=3
        if k==1 and i==30:v+=8;y-=11
        if k==3 and i in (4,27):v-=9;x-=6
        if k==4 and i==1:v=18;x-=10
        if k==5 and i==0:v=25
        if k==3 and i==27:v=30
        if k==2 and i==26:v-=5
        if k==1 and i in (27,25):x-=6
        if k==0 and i==30:v+=2
        r.append(pt(x,y,max(18,v)))
    H(hr[-1],r,tv[-1],t);hr.append(r);tv.append(t)
cap(hr[-1],pt(6,10,28),tv[-1],0,len(hr[-1])//2)
# headband knot and two fabric loops branching from the knot
chart('knot',860,646,932,734)
root=cut(br[1:4],5,1)
# first edge on the lower/front side, ring order bottom-back-top-front
for i,(x,cy,vv,ry,rv,t0,t) in enumerate([(105,-20,106,19,17,0,.46),(115,-23,105,14,13,.46,1)]):
    new=[pt(x+3*sin(rad(j-1,8)),cy+ry*sin(rad(j-1,8)),vv+rv*cos(rad(j-1,8))) for j in range(8)]
    bridge(root,new,t0,t);root=new
c=pt(114,-23,105)
for l,sg in enumerate([1,-1]):
    chart('tie'+str(l),944,646+83*l,1018,717+83*l)
    line=[root[j%8] for j in ([7,0,1,2,3] if sg==1 else [3,4,5,6,7])]+[c]
    for k,(x,h,r,deep,t0,t) in enumerate([(127,10,13,10,0,.32),(141,19,14,9,.32,.62),(149,27,9,6,.62,.85)]):
        new=[]
        for j in range(6):
            a=rad(j-2,6)
            new.append(pt(x-r*cos(a)*.5,-25+sg*5+deep*sin(a)*sg,105+sg*(h+r*.86*cos(a))))
        bridge(line,new,t0,t);line=new
    cap(line,pt(155,-25+sg*5,105+sg*31),.85,1)
def report(n):
    print(n,len(V),len(F),len(set(i for f in F for i in f)),flush=True)
report('head')
# collar, bib, and hips. The openings for the armholes are bounded by 12 edge loops.
chart('coat',6,354,468,634)
tor=[neck];ts=[0]
for j,(v,rx,ry,cy,p,t,wt) in enumerate([
(266,28,30,-4,1,.072,mix('neck','head',.26)),
(276,34,37,-2,.92,.107,mix('neck','chest',.55)),
(286,46,44,0,.94,.15,mix('neck','chest',.8)),
(296,96,53,1,.88,.254,'chest'),
(337,85,64,1,.78,.395,'chest'),
(381,70,63,2,.78,.544,mix('chest','spine',.48)),
(409,69,58,2,.77,.631,mix('chest','spine',.81)),
(426,76,61,1,.75,.695,mix('spine','hips',.14)),
(437,69,56,1,.77,.73,mix('spine','hips',.35)),
(442,74,60,1,.76,.754,mix('spine','hips',.47)),
(460,75,63,0,.76,.81,mix('hips','spine',.34)),
(468,72,59,0,.79,.838,mix('hips','spine',.24)),
(489,81,65,2,.79,.916,'hips'),
(519,86,67,3,.83,1,'hips')]):
    n=12 if j<3 else 20
    a=[]
    for i in range(n):
        u=rad(i,n);sn=sin(u);cs=cos(u);m=min(i,n-i)
        x=rx*sp(sn,p);y=cy-ry*sp(cs,p);z=v;w=wt
        if j in (1,2):
            z+=-8+19*max(cs,0)**3
            if j==2:z+=cs*3
        if j==3:
            z+=4*abs(sn)**2+9*max(cs,0)**4
            if m in (3,4,5,6,7):x*=.825
        if j==4 and m in (3,7):z-=14
        if j==5 and m in (3,4,5,6,7):
            z-=20+5*abs(sn)
            x*=.94
        if j==4:
            z+=3*abs(sn)
            if m<3:y-=3
        if j==5:z-=5*abs(sn)
        if j in (3,4,5) and m in (3,4,5,6,7):
            w=mix('chest',bone(1 if sn>0 else -1,'arm'),[.045,.079,.097,.079,.045][m-3]*(1 if j==3 else .68 if j==4 else .75))
        if j in (6,7):
            y+=2*sin(4*u+2*j)
            z+=3*sin(3*u-1)
        if j>7 and m<=2:y-=4
        if j>=12 and m not in (0,10):
            w=mix('hips',bone(1 if sn>0 else -1,'leg'),(.11 if j==12 else .39)*(.55+.45*abs(sn)))
        a.append(pt(x,y,z,w))
    H(tor[-1],a,ts[-1],t,[3,4,5,6,13,14,15,16] if j in (4,5) else [])
    tor.append(a);ts.append(t)
report('torso')
for l,sg in enumerate([1,-1]):
    armstart=len(V)
    chart('arm'+str(l),480+275*l,354,743+275*l,634)
    ar,fo,ha=[bone(sg,b) for b in ['arm','fore','hand']]
    arm=cut(tor[4:7],sg*5,2)
    if sg<0:arm=rotate(arm[::-1],-5)
    # Bias the diagonal flow round the shoulder for the 150 degree twist in cheer
    arm=rotate(arm[::-1],-5)
    for j,p in enumerate(arm):
        # bevel the arm socket
        u=rad(j-1.44,12)
        x,y,v=V[p]
        V[p]=(sg*(72+6*cos(u)-8*abs(sin(u))),.2*y-31*sin(u),321-29*cos(u))
    rings=[arm];t0=0
    for j,(x,y,v,r,d,angle,t,w) in enumerate([
        (109,1,336,36,39,67,.109,mix(ar,'chest',.04)),
        (126,2,357,35,36,39,.215,ar),
        (134,1,378,39,36,31,.285,mix(ar,fo,.172)),
        (140,0,386,35,35,37,.327,mix(ar,fo,.244)),
        (144,0,390,42,41,39,.36,mix(ar,fo,.335)),
        (152,0,404,43,38,36,.431,mix(ar,fo,.465)),
        (159,-1,415,43,38,34,.499,mix(ar,fo,.596)),
        (167,-2,427,39,39,34,.56,mix(ar,fo,.73)),
        (166,-2,427,27,27,34,.603,mix(ar,fo,.743)),
        (181,-4,447,24,24,36,.697,mix(ar,fo,.929)),
        (200,-7,477,17,17,34,.81,mix(fo,ha,.14)),
        (210,-9,491,17,20,31,.884,mix(fo,ha,.56)),
        (217,-9,502,18,26,22,.941,mix(fo,ha,.89)),
        (222,-9,516,15,28,16,1,ha)]):
        n=12 if j<9 else 10
        a=[]
        for i in range(n):
            u=rad(i,n);sn=sin(u);cs=cos(u);an=radians(angle)
            rr=r;vv=v
            if j in (1,2,3):rr+=3*sin(4*u+j*2);vv+=3*cos(3*u+j)
            if j>=4 and j<=8:vv+=1.5*sin(3*u+1)
            if j<8 and cs<0:
                rr-=(-cs)*[8,4,7,8,9,11,12,10][j]
            if j==0 and cs<0:vv+=2
            if j==0 and cs>.25:rr+=2
            if j==1 and cs>.25:rr+=2
            if j==1 and cs<-.6:vv+=4
            if j==13:
                # knuckle row spans from index to little finger
                f=[2,1,0,0,1,2,3,4,4,3][i]
                outer=i in (8,9,0,1,2)
                coord=[-25,-12,1,14,26][f]
                xx=x+([10,14,15,13,9] if outer else [-9,-11,-12,-11,-9])[f]
                a.append(pt(sg*xx,y+coord,518+(3 if not outer else -3)-max(0,f-2)*2,w))
            else:
                a.append(pt(sg*(x+rr*cs*cos(an)),y-d*sn,vv-rr*cs*sin(an),w))
        bridge(rings[-1],a,t0,t,[2,3] if j in (12,13) else [])
        rings.append(a);t0=t
    # thumb emerging from thenar pad
    chart('thumb'+str(l),864,746+70*l,930,804+70*l)
    root=cut(rings[-3:],3,1)
    t0=0
    for x,y,v,r,t in [(202,-37,510,11,.33),(201,-42,523,10,.62),(204,-43,531,8,.86)]:
        a=[]
        for j in range(8):
            u=rad(j-1,8)
            a.append(pt(sg*(x-r*.84*sin(u)-r*.51*cos(u)),y-r*.7*cos(u)+r*.54*sin(u),v-r*.62*cos(u),ha))
        bridge(root,a,t0,t);root=a;t0=t
    cap(root,pt(sg*206,-43,536,ha),t0,1)
    # fingers grow out of four adjacent edge spans
    for k in range(4):
        chart('finger%d%d'%(l,k),648+54*k,746+70*l,690+54*k,804+70*l)
        r=rings[-1];line=[r[(2-k)%10],r[(1-k)%10],r[4+k],r[3+k]]
        t0=0;yy=-27.5+12.8*k;vf=[549,554,551,542][k]
        for j,(x,y,v,rx,ry,t) in enumerate([(227,yy+.66*(k-1),527-1.8*k,10,5.9,.325),(226,yy+1.89*(k-1),vf-13,8.2,5.9,.61),(224,yy+2.65*(k-1),vf-5,6.5,5.25,.865)]):
            a=[]
            for m in range(4):
                a.append(pt(sg*(x+rx*(1 if m in (0,1) else -1)),y+ry*(1 if m in (1,2) else -1),v+(m<2)*2,ha))
            bridge(line,a,t0,t);line=a;t0=t
        cap(line,pt(sg*222,y,vf,ha),t0,1)

    for j in range(armstart,len(V)):
        x,y,v=V[j]
        if v<453: continue
        a=radians(14)*min(1,max(0,(v-460)/49))
        c=min(222,210+(v-491)*.55)
        ax=sg*x-c;ay=y+9
        V[j]=(sg*(c+ax*cos(a)+ay*sin(a)+min(1,max(0,(v-467)/47))*9),ay*cos(a)-ax*sin(a)-9-min(1,max(0,(v-467)/47))*5,v)
report('arms')
# bifurcate at the crotch. Front panels have a folded return at the hem.
crotch=[pt(0,y,v,'hips') for y,v in [(34,550),(0,556),(-35,549)]]
for l,sg in enumerate((1,-1)):
    chart('leg'+str(l),6+321*l,646,315+321*l,1018)
    leg,shin,boot=[bone(sg,b) for b in ('leg','shin','foot')]
    line=[tor[-1][sg*i] for i in range(11)]+crotch
    t0=0
    for j,(v,t,wt) in enumerate([(563,.135,mix('hips',leg,.78)),(609,.251,leg),(647,.356,mix(leg,shin,.29)),(665,.405,mix(leg,shin,.49)),(663,.438,mix(leg,shin,.51))]):
        a=[]
        for i,(x,y) in enumerate([
         (7,-71),(36,-71),(64,-65),(84,-53),(94,-32),(94,-6),(89,1),(83,33),(66,49),(45,54),(22,49),(7,34),(4,6),(6,-30)]):
            if j==0:
                x-= [1,4,0,2,6,6,4,0,0,0,4,3,2,3][i]
                y+= [1,2,3,6,5,4,5,6,9,11,6,2,0,-3][i]
            else:
                x+= [6,4,3,4,6,6,0,0,0,0,0,0,0,0][i]*(j/3)
                y+= [2,2,2,2,0,0,-2,-4,-9,-10,-10,-5,-6,-2][i]*(j/3)
            if j==4:
                x,y=[(17,-42),(37,-52),(59,-51),(78,-43),(86,-29),(88,-10),(88,4),(80,25),(65,40),(44,45),(24,38),(10,22),(6,-1),(9,-25)][i]
            z=v
            if j==3:
                z+=5-10*min(i/5,1)
            if j==4:
                z+=10 if i>=6 else 0
            if j==0 and i in (11,12,13):z+=9
            if j==2:z-=5*max(0,sin(i))
            if j in (0,1,2,3,4) and i in (7,8,9,10,11):
                y-=[4,9,12,12,16][j]*sin((i-6)*pi/6)
            if j==0 and i in (0,1,2,3,4,13):
                y+=6
            if i>=11:x+=7 if i==13 else 10
            if i==0:x+=3
            a.append(pt(x*sg,y,z,wt))
        bridge(line,a,t0,t);line=a;t0=t
    # 12 point loops, phase for transition from asymmetric apron to trouser legs
    for j,(v,rx,ry,cy,p,t,w) in enumerate([
        (683,43,45,-3,.92,.486,mix(leg,shin,.78)),
        (706,36,37,0,.95,.54,shin),
        (711,41,43,1,.89,.561,shin),
        (737,40,42,2,.89,.634,shin),
        (742,34,35,1,.92,.656,shin),
        (780,31,36,0,.91,.74,mix(shin,boot,.1)),
        (796,34,48,-10,.87,.79,mix(shin,boot,.42)),
        (802,36,60,-21,.74,.828,mix(shin,boot,.72)),
        (814,40,68,-28,.77,.871,mix(shin,boot,.94)),
        (829,40,70,-29,.68,.906,boot),
        (835,38,68,-29,.68,.924,boot),
        (838,42,72,-29,.68,.943,boot),
        (850,41,72,-29,.68,.98,boot),
        (854,38,69,-29,.68,1,boot)]):
        a=[]
        for i in range(12):
            u=rad(i-1,12)-.13
            if j>=5:u=rad(i-1,12)-.1
            sn,cs=sin(u),cos(u)
            x=47.5+rx*sp(sn,p)
            y=cy-ry*sp(cs,p)
            if j<=3 and y>0:y*=[.72,.73,.84,.92][j]
            z=v
            if j==0:
                x+=2.5*sin(u*3+1);z+=4*cos(u*2)
            if j in (2,3):z+=1.6*sin(2*u+.3)
            if j>=7:
                y-=5*max(0,cs)**4
                x+=max(0,-y)*.055-max(-sn,0)*2*max(0,cs)
                z-=3*max(0,cs) if j<12 else 0
            a.append(pt(sg*x,y,z,w))
        bridge(line,a,t0,t);line=a;t0=t
    chart('sole'+str(l),648+182*l,886,818+182*l,1018)
    capv=pt(49*sg,-27,854,boot)
    def base(i):
        x,y,z=V[i];return (.5+(y+29)/165,.5+(x*sg-49)/98)
    for i in range(len(line)):face([line[i-1],line[i],capv],list(map(base,[line[i-1],line[i],capv])))
report('legs')
# spread compressed edges in tight turns
edges=set(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
for j in range(6):
    for a,b in sorted(edges):
        d=dist(V[a],V[b])
        if d<4.5:
            delta=(np.array(V[a])-V[b])*(4.51-d)/d*.5
            V[a]=tuple(V[a]+delta);V[b]=tuple(V[b]-delta)

# Soft skin envelopes over the main creases.
for i,(x,y,v) in enumerate(V):
    sg=1 if x>=0 else -1
    if 'legR' in W[i] or 'legL' in W[i] or 'shinR' in W[i] or 'shinL' in W[i]:
        if v>745:continue
        if v<596:
            w=np.interp(v,[465,489,519,563,597],[0,.15,.41,.74,.95])
            if y<-14:
                w=np.interp(v,[465,489,519,563,597],[0,.09,.23,.54,.83])
                w*=np.interp(abs(x),[0,15,28],[.63,.9,1])
            W[i]=mix('hips',bone(sg,'leg'),float(w))
        else:
            w=np.interp(v,[598,614,647,665,683,706,738],[0,.07,.32,.49,.68,.84,.98])
            if y<-25 and v<615:
                W[i]={bone(sg,'leg'):.959,bone(sg,'shin'):.025,'hips':.016}
            else:W[i]=mix(bone(sg,'leg'),bone(sg,'shin'),float(w))
for row,d in [(13,.08),(14,.27)]:
    W[tor[row][0]]={'legL':d/2,'legR':d/2,'hips':1-d}

for p in crotch: W[p]={'legL':.25,'legR':.25,'hips':.5}
for i,(x,y,v) in enumerate(V):
    if y>6 and 602<=v<=740 and abs(x)<100:
        sg=1 if x>0 else -1
        w=np.interp(v,[600,610,647,666,683,705,739],[.085,.139,.36,.49,.61,.76,.94])
        W[i]=mix(bone(sg,'leg'),bone(sg,'shin'),float(w))
