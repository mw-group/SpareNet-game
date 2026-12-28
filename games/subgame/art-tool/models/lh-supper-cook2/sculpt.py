"""Ring and patch cage for the galley seal. Dimensions here are in mm."""
import numpy as np
from math import *
from mathutils import Vector as V
P=[]; F=[]; ID=[]; cuts=set(); W=[]; U={}
def add(p,w=None):
    P.append(V(p));W.append(w if w is not None else weights);return len(P)-1
def face(f,tag=None):
    F.append(tuple(f));ID.append(tag or part)
def seam(*vs):
    for a,b in zip(vs,vs[1:]):cuts.add(tuple(sorted([a,b])))
def loop(r):seam(*r,r[0])
def bridge(a,b,cut=None,skip=()):
    # Zipper rings with unequal resolutions
    n=len(a);m=len(b)
    i=j=0
    while i<n or j<m:
        q=(i+1)*m-(j+1)*n
        ia=i%n;jb=j%m
        if i in skip:
            assert n==m
        elif q==0:face((a[ia],a[(i+1)%n],b[(j+1)%m],b[jb]))
        elif q<0:face((a[ia],a[(i+1)%n],b[jb]))
        else:face((a[ia],b[(j+1)%m],b[jb]))
        if q<=0:i+=1
        if q>=0:j+=1
    if cut is not None:seam(a[cut%n],b[cut%m])
    return b
def cap(r,co):
    c=add(co)
    for i in range(len(r)):face((r[i-1],r[i],c))
    return c
def ring(n,func):
    return [add(func(2*pi*i/n)) for i in range(n)]
def ellipse(n,ctr,ac,bc):
    c=V(ctr);a=V(ac);b=V(bc)
    return ring(n,lambda t:c+a*cos(t)+b*sin(t))
def patch(rows,lo,hi):
    r=rows[0]
    return [r[i%len(r)] for i in range(lo,hi)] + [r[hi%len(r)] for r in rows[:-1]]+[rows[-1][i%len(r)] for i in range(hi,lo,-1)]+[r[lo%len(r)] for r in rows[:0:-1]]
def split(r,i,j,mid):
    r=r[i:]+r[:i];j=(j-i)%len(r)
    return r[:j+1]+mid,r[j:]+[r[0]]+mid[::-1]
def mix(a,b,f):
    return {a:1-f,b:f}
def smooth(a,b,x):
    x=min(max((x-a)/(b-a),0),1)
    return x*x*(3-2*x)
def info(name):print(name,len(P))
# Torso from hip to shoulders, built around sockets
part="body"
torso=[]
profiles=[(116,161,137,-2),(145,188,163,-4),(185,208,184,-6),(225,217,196,-8),(270,218,201,-9),(315,211,195,-8),(360,202,183,-7),(398,192,171,-6),(443,178,157,-4),(479,151,138,-2),(503,125,119,0)]
for k,(z,rx,ry,cy) in enumerate(profiles):
    weights=mix('hips','chest',smooth(162,396,z))
    r=ring(24,lambda a:(rx*sin(a),cy-ry*cos(a)-3*max(cos(a),0)**6,z))
    for i,v in enumerate(r):
        t=sin(i*pi/12)
        if k==0:P[v].z-=16*(1-t*t)**2
        if k in (6,7,8,9) and 4<=i%12<=8:
            s=1 if i<12 else -1
            W[v]=mix('chest','arm'+('R' if s>0 else 'L'),[.09,.24,.32,.19][k-6]*(1-abs(i%12-6)*.25))
            if k==6:P[v].x*=.89
            if k==9:P[v].z+=6*abs(t)**6
    if k:
        excludes=[]
        if 1<=k-1<3:excludes+=list(range(10,14))
        if 6<=k-1<9:excludes+=[4,5,6,7,16,17,18,19]
        bridge(torso[-1],r,skip=excludes)
        # seams on rear flanks
        for j in (8,16):seam(torso[-1][j],r[j])
    torso.append(r)
info("belly")
# Short legs and four padded toes
weights={'hips':1}
mid=[add((0,y,93-6*cos(y*.02))) for y in (77,0,-78)]
legs=split(torso[0],0,12,mid)
for side,s in enumerate((1,-1)):
    bone='leg'+('R' if s>0 else 'L')
    part='foot'
    r=legs[side]
    if side:r=[r[(12-i)%16] for i in range(16)]
    for i,v in enumerate(r):
        W[v]=mix('hips',bone,.58*smooth(15,100,abs(P[v].x)))
    r=r[2:]+r[:2]
    loop(r)
    for z,cx,cy,rx,ry,f,wave in [(80,107,-10,65,84,.88,0),(64,108,-32,77,107,.99,.28),(43,109,-40,85,116,1,.86),(23,110,-40,86,120,1,1),(11,110,-41,82,116,1,.84),(1,110,-40,69,102,1,.52)]:
        weights=mix('hips',bone,f)
        def foot(a):
            t=(a+pi)%(2*pi)-pi
            if abs(t)<pi*.7:t*=.83
            h=(1 if abs(t)<1.25 else 0)*wave
            return (s*(cx+rx*sin(t)-cos(t)*(-6)),cy-(ry-15*h*cos(a*8))*cos(t),z+4*h*cos(a*8))
        r=bridge(r,ring(16,foot),8)
    loop(r);cap(r,(s*110,-35,0))
info("feet")
# bifurcation of the hind flippers
part="tail"
r=patch(torso[1:4],10,14)
loop(r)
# starting bottom right (as seen from front), via the bottom centre
for y,z,rx,rz,f in [(190,160,82,52,.46),(217,139,77,49,.83),(244,113,85,47,1)]:
    weights=mix('hips','tail',f)
    r=bridge(r,ring(12,lambda a:(rx*sin(pi/3-a),y-rz*.52*cos(pi/3-a),z-rz*cos(pi/3-a))),2)
# (bottom center 2, top center 8)
mid=add((0,253,108))
flukes=split(r,2,8,[mid])
seam(r[2],mid,r[8]);seam(*r[:3]);seam(*r[8:],r[0]);seam(*r[2:9])
for side,s in enumerate((-1,1)):
    r=flukes[side]
    if side:r=[r[(6-i)%8] for i in range(8)]
    for x,y,z,w,b in [(55,272,90,49,46),(78,307,65,54,43),(98,342,55,46,37),(107,362,57,33,25)]:
        r=bridge(r,ring(8,lambda t:(s*(x+w*sin(t)-8*cos(t)),y-15*sin(t)-b*.45*cos(t),z-b*cos(t))),0)
    cap(r,(s*113,378,60))
# Cut top ridge also to spread the fin into two UV halves
info('tail')
# Arms. Orient section tangent from the armpit round the front to the outer arm
for s,idx,suffix in ((1,6,'R'),(-1,18,'L')):
    up='arm'+suffix;low='fore'+suffix
    part='arm'
    r=patch(torso[6:10],idx-2,idx+2)
    # bottom row is from front to back on R
    if s==-1:r=[r[(4-i)%14] for i in range(14)]
    loop(r)
    r=r[2:]+r[:2]
    armrings=[]
    for x,y,z,w,d,angle,f,k in [
        (205,-18,430,59,65,48,.66,0),
        (237,-24,399,58,64,31,.94,0),
        (259,-28,368,55,61,20,1,.14),
        (271,-31,332,54,60,16,1,.5),
        (280,-35,302,54,60,16,1,.86),
        (288,-40,279,54,60,18,1,.98),
        (296,-44,252,54,60,22,1,1),
        (306,-48,226,54,56,24,1,1),
        (312,-50,210,54,53,26,1,1)]:
        weights={'chest':1-f,up:f*(1-k),low:f*k}
        def armfun(a):
            t=radians(angle)
            return (s*(x-w*cos(t)*cos(a)),y+d*sin(a),z-w*sin(t)*cos(a)-6*sin(a))
        b=ring(12,armfun)
        if len(armrings)==0:
            for i,v in enumerate(b):W[v]=mix('chest',up,.65+.22*cos(i*pi/6))
        bridge(r,b,0,skip=[8,9,10] if 5<=len(armrings)-1<7 else [])
        armrings.append(b);r=b
    part="hand"
    # thumb branches from front of palm
    b=patch(armrings[5:8],8,11)
    loop(b)
    # initial rim starts on outside upper, through top, then inside
    for x,y,z,w,d in [(285,-115,247,30,19),(281,-135,227,26,21),(272,-144,206,22,19),(266,-147,196,14,13)]:
        b=bridge(b,ring(8,lambda a:(s*(x+w*cos(a+.43)),y-d*sin(a+.43),z+6*cos(a+.43)+d*.64*sin(a+.43))),4)
    cap(b,(s*261,-148,188))
    # three webbed fingertips. Front and back rims separated at the knuckles
    loop(r)
    # rim runs from inner to rear to outer, then to front
    c1=add((s*294,-50,197));c2=add((s*329,-50,212))
    seam(r[10],c1,r[2]);seam(r[8],c2,r[4])
    tips=[[r[10],r[11],r[0],r[1],r[2],c1],[r[8],r[9],r[10],c1,r[2],r[3],r[4],c2],[r[8],c2,r[4],r[5],r[6],r[7]]]
    for j,(b,x,z,a,ang) in enumerate(zip(tips,[276,323,370],[153,144,163],[.65,.61,2.12],[-2,15,35])):
        # from front-rightmost -> inner -> back: x=cos, y=-sin
        for h,q in [(0.29,1.02),(.66,1.10),(.9,.92)]:
            u=x-(1-h)*[-2,10,19][j]
            v=z+(1-h)*[45,60,61][j]
            b=bridge(b,ring(len(b),lambda t:(s*(u+17*q*cos(t+a)),-54-29*q*sin(t+a)-7*h,v+19*q*sin(radians(ang))*cos(t+a)-5*q*sin(t+a))),0)
        cap(b,(s*x,-62,z-8))
info("arms")
# scarf folds
part='collar'
r=torso[-1];loop(r)
bands=[r]
for i,(z,rx,ry,head) in enumerate([(501,151,143,.04),(503,165,156,.10),(521,166,157,.22),(532,156,150,.33),(542,165,154,.46),(558,158,149,.64),(562,136,128,.85)]):
    weights=mix('chest','head',head*.69)
    def collar(a):
        f=cos(a-.49)
        return ((rx+5*sin(2*a))*sin(a),-ry*cos(a)-9*max(f,0)**4,z+4*sin(a-.6)-4*cos(a+1.1*i/7))
    r=bridge(r,ring(24,collar),12,skip=[1,2] if 2<=i<=5 else [])
    bands.append(r)
loop(r)
part="tie"
b=patch(bands[2:7],1,3)
loop(b)
# knot front faces slightly down and right
weights=mix("chest","head",.18)
knots=[]
for x,y,z,w,h in [(86,-147,529,43,37),(94,-165,526,45,40),(99,-184,524,39,35),(102,-194,524,23,19)]:
    t0=-pi*.70
    v=ring(12,lambda a:(x+w*cos(a+t0)*.86+5*sin(a+t0),y+w*cos(a+t0)*.51-7*sin(a+t0),z+h*sin(a+t0)))
    # local x positive is right, z negative bottom
    bridge(b,v,9,skip=[1,2,3,4] if 1<=len(knots)<=2 else [])
    b=v;knots.append(b)
cap(b,(103,-197,524))
part="ends"
b=patch(knots[:3],1,5)
loop(b)
# inside to outside around right rim, then back
for x,y,z,w,d in [(128,-161,490,34,21),(147,-165,463,44,21),(166,-163,438,38,18),(179,-160,422,24,15)]:
    b=bridge(b,ring(10,lambda a:(x-w*cos(a)*.86,y+d*sin(a)+6*cos(a),z-w*cos(a)*.66)),2)
cap(b,(197,-151,411))
info('collar')
# face: cheek pads, brow line, eye sockets, muzzle, mouth, bridge of nose
part='head'
weights={'head':1}
def ga(u):return exp(-u*u)
def features(x,z):
    x=abs(x)
    # sockets with rounded cornea
    d=hypot((x-104)/54,(z-785)/58)
    push=29*ga(d/.82)-6*ga((d-1.06)/.30)+14*ga((x-105)/80)*ga((z-826)/55)
    push+=7*ga((z-850+.002*(x-93)**2)/22)*ga((x-113)/61)
    push+=16*ga((z-711)/50)*ga((x-155)/54)
    # smile, lower lip and chin
    push-=11*ga(x/47)*ga((z-673)/20)
    push+=32*ga(x/97)*ga((z-634)/29)+13*ga(x/73)*ga((z-657)/19)
    # bulbous lobes of the muzzle
    u=(x-54)/66
    v=(z-721+0.14*(x-57))/52
    d=hypot(u,v)
    push+=49*max(0,1-(d*.87)**2)**1.0+20*ga(d)
    push+=33*ga(x/35)*ga((z-735)/49)
    push-=6*ga(x/11)*ga((z-706)/25)
    return push
def headrow(z,rx,ry,n,nb,custom=0):
    # sample more densely around the features
    w=mix('head','chest',.36*smooth(640,563,z))
    row=[]
    for i in range(-n,n+1):
        if custom:
            a=[0,.067,.132,.212,.298,.388,.48,.58,.68,.79,.913,1.06,1.22,1.39,pi/2][abs(i)]*(1 if i>0 else -1)
        else:a=pi/2*i/n*(.85+.15*(i/n)**2)
        x=rx*sin(a)
        y= -ry*max(0,1-abs(sin(a))**2.24)**(1/2.24)
        row.append(add((x,y-features(x,z),z),w))
    for i in range(1,nb):row.append(add((rx*cos(i*pi/nb),ry*sin(i*pi/nb),z),w))
    return row[n:]+row[:n]
base=spiral=[]
# front to right, rear then left
for z,rx,ry,n,nb in [(573,124,115,6,12),(587,162,145,9,12),(606,197,174,14,14),
                     (631,229,194,14,14),(651,246,207,14,14),(672,258,216,14,14),(685,264,221,14,14),
                     (698,268,224,14,14),(715,271,227,14,14),(733,272,229,14,14),
                     (749,271,230,14,14),(763,268,231,14,14),(777,264,230,14,14),
                     (795,259,228,14,14),(816,251,223,14,14),(836,243,217,14,14),
                     (854,235,211,14,14)]:
    a=headrow(z,rx,ry,n,nb,n==14)
    if 749<=z<=777:
        pass
    bridge(r,a,skip=[0,1,40,41] if 733<z<=777 else [])
    if n==6:loop(a)
    else:
        for i in (1,-1):
            nn=(len(r)-(12 if len(r)<=30 else 14))//2
            # choose nearest edge on the side
            seam(r[nn*i],a[n*i])
    r=a;spiral.append(r)
# little rounded triangular nose
part='nose'
b=patch(spiral[9:13],-2,2)
loop(b)
for j,k in enumerate(b):
    a=j*pi/6-5*pi/6
    P[k]=V((47*cos(a)*(1+.23*sin(a)),-270+14*sin(a),753+27*sin(a)))
for y,w,h in [(-293,41,26),(-306,39,23),(-315,27,16)]:
    b=bridge(b,ring(12,lambda a:(w*cos(a-2.618)*(1+.42*sin(a-2.618)),y+(1 if y==-286 else 2)*sin(a-2.618),753+h*sin(a-2.618))),0)
cap(b,(0,-322,756))
info('head')
# converge onto the underside of the tilted sailor's cap
part='head'
N=V((-.27,.285,1)).normalized()
A=V((1,0,.27)).normalized();B=N.cross(A)
O=V((-44,48,929))
def hat(t,rx,ry,h):
    return O+A*(rx*sin(t))-B*(ry*cos(t))+N*h
def crown(t):
    return V((235*sin(t),-214*cos(t),854))
crownrows=[]
for i,(h,rx,ry) in enumerate([(.31,166,149),(.67,166,149),(1,166,149)]):
    v=ring(32,lambda t:crown(t).lerp(hat(t,rx,ry,0),h)+V((sin(t),-cos(t),.37))*sin(pi*h)*10)
    # map to horizontal face row with suitable angles
    if i==0:
        def join(a,b,where):
            table=[0,3,5,7,9,10,12,13,14,15,16,17,18,18,19,20,21,22,23,24,24,25,26,27,28,29,30,32,33,35,37,39,42]
            for j,(l,u) in enumerate(zip(table,table[1:])):
                if j in where:continue
                for k in range(l,u):
                    if k==l:face([a[k],a[(k+1)%42],b[(j+1)%32],b[j]])
                    else:face([a[k],a[(k+1)%42],b[(j+1)%32]])
                if l==u:face([a[l],b[(j+1)%32],b[j]])
        join(r,v,())
        seam(r[14],v[8]);seam(r[-14],v[-8])
    else:
        bridge(r,v,skip=[0,1,2])
        seam(r[8],v[8]);seam(r[-8],v[-8])
    crownrows.append(v)
    r=v
loop(r)
info("crown")
for row in crownrows:print("roots",[[round(f) for f in P[k]] for k in row[:5]])
# swept forelock with two tips
part="lock"
for i in [0,1]:
    b=patch(crownrows,i,1 if not i else 3)
    loop(b)
    if not i:
        seq=[(-18,-178,933,32,26),(-9,-209,918,33,24),(9,-218,888,29,21),(32,-230,873,24,18),(54,-229,864,15,11)]
        for x,y,z,w,d in seq:
            v=ring(8,lambda a:(x+w*cos(a-2.0),y-d*sin(a-2.0)+7*cos(a-2.0),z+w*.80*cos(a-2.0)+d*.76*sin(a-2.0)))
            b=bridge(b,v,0)
        seam(b[0],cap(b,(70,-218,865)))
    else:
        seq=[(46,-158,937,34,32),(60,-180,930,30,26),(81,-189,922,28,23),(106,-183,914,22,18),(127,-170,913,13,10)]
        for x,y,z,w,d in seq:
            v=ring(8,lambda a:(x+w*.74*cos(a-2.35)-d*.62*sin(a-2.35),y-d*sin(a-2.35)+6*cos(a-2.35),z+w*cos(a-2.35)+d*.3*sin(a-2.35)))
            seam(b[4],v[4]);b=bridge(b,v,0)
        seam(b[0],cap(b,(146,-154,919)),b[4])
info('hair')
# hat
part='band'
for h,rx,ry in [(4,175,159),(11,181,163),(23,180,163),(32,177,161)]:
    r=bridge(r,ring(32,lambda t:hat(t,rx,ry,h)),16)
loop(r)
part='hat'
for h,rx,ry,puff in [(32,197,183,4),(50,213,195,7),(81,211,196,8),(109,191,175,9),(132,147,137,7),(142,87,82,6),(144,46,44,3)]:
    def cotton(t):
        d=cos(8*t+.25+h*.012)
        return hat(t,rx+d*puff*.73,ry+d*puff*.73,h+d*puff*.53+6*sin(t-1.33)*sin((h-32)*pi/112))
    v=ring(32 if h<142 else 16,cotton)
    if h<109:bridge(r,v,len(v)//2)
    else:bridge(r,v)
    r=v
    if h==81:loop(r)
loop(r)
part="pom"
for h,rad in [(157,52),(181,53),(202,42),(216,26)]:
    r=bridge(r,ring(12,lambda a:hat(a,rad,rad,h)),6 if h<202 and len(r)==12 else None)
    if h==181:loop(r)
cap(r,O+N*223)
info("entire")

from collections import defaultdict
nbr=defaultdict(set)
tags=defaultdict(set)
for f,tag in zip(F,ID):
    for j,i in enumerate(f):
        tags[i].add(tag)
        nbr[i].update((f[j-1],f[(j+1)%len(f)]))
for k in range(5):
    new=P[:]
    for i,nn in nbr.items():
        x,y,z=P[i]
        t=tags[i]
        a=.0
        if t&{'foot','tail','body','arm','hand'}:a=.45 if k<3 else .12
        if 'tail' in t:a=.43 if k<2 else .07
        if z<23:a*=.28
        if 'hand' in t:a=.405 if k<3 else .116
        if 'head' in t:a=.30 if k<2 else 0.
        if 'band' in t:a=.45 if k<2 else .12
        if 'nose' in t:a=.33 if k<2 else .0
        if 'collar' in t:a=.43 if k<2 else .0
        if t&{'tie','ends','lock'}:a=.52 if k<4 else .13
        if 'lock' in t and 'band' in t:a=0
        if a:
            new[i]=P[i].lerp(sum([P[j] for j in nn],V())/len(nn),a)
    P=new
for v in P:v.z=max(0,v.z-.6)
for i,t in tags.items():
    if 'pom' in t:P[i].z+=(1137.695-max(v.z for v in P))*smooth(1055,1120,P[i].z)
# soften the elbows and fill out the finger pads
for i,t in tags.items():
    p=P[i]
    if 'hand' in t:
        s=1 if p.x>0 else -1
        f=smooth(211,172,p.z)
        if p.y>-100:
            c=min((276,323,370),key=lambda x:abs(abs(p.x)-x))
            p.x+=.265*f*(p.x-s*c)
            p.y+=.08*f*(p.y+60)
        else:
            p.x+=.12*(p.x-s*274)
# ensure continuity of each seam changing ring density
import heapq
for va,vb in list(cuts):
    if vb in nbr[va]:continue
    q=[(0,va,[va])];seen=set()
    while q:
        length,j,path=heapq.heappop(q)
        if j==vb:
            seam(*path)
            break
        if j in seen:continue
        seen.add(j)
        for k in nbr[j]:
            if k not in seen:heapq.heappush(q,(length+(P[k]-P[j]).length,k,path+[k]))
# free the lower edge of the scarf and the rim of the beret
for i,t in tags.items():
    p=P[i]
    if 'body' in t or 'arm' in t:
        p.z-=smooth(428,493,p.z)*11
    if 'collar' in t and 'arm' not in t and 'body' not in t:
        p.z+=smooth(522,501,p.z)*3
    if 'band' in t or 'hat' in t:
        p+=N*(smooth(-2,13,(p-O).dot(N))*smooth(65,24,(p-O).dot(N))*6)
    if p.z<6:p.z=0
    if 'foot' in t:
        p.x=(p.x-copysign(110,p.x))*1.086+copysign(110,p.x)
        p.y-=9*smooth(72,32,p.z)
    if 'arm' in t and 'hand' not in t:
        p.x+=copysign(5*smooth(340,424,p.z)*smooth(200,236,abs(p.x)),p.x)
    if 'lock' in t and 'band' not in t:
        p.y-=6
        p.z+=4
for k in range(12):
    for i in nbr:
        for j in nbr[i]:
            if i<j:
                d=P[j]-P[i]
                if d.length<8.6:
                    dp=d.normalized()*(8.6-d.length)*.5
                    P[i]-=dp; P[j]+=dp
def weights_for_motion():
    for i,group in tags.items():
        x,y,z=P[i]
        s="R" if x>0 else "L"
        ax=abs(x)
        if 'arm' in group and 'collar' not in group:
            old=W[i].get("fore"+s,0)
            u=smooth(141,267,ax)
            f=.96*u+.04
            if 'body' in group:f*=.82
            W[i]={"chest":(1-f)*(1-old),"arm"+s:f*(1-old),"fore"+s:old}
        if group & {'foot','body'} and z<190 and 'tail' not in group:
            old=W[i].get('chest',0)
            f=smooth(191,5,z)
            center=smooth(73,0,ax)
            f*=1-.33*center
            W[i]={'hips':(1-f)*(1-old),'chest':old,'leg'+s:f*(1-old)}
weights_for_motion()
# progressive influence of the torso into the outer sleeve
def shoulder():
    for i,t in tags.items():
        if 'arm' not in t and 'hand' not in t:continue
        p=P[i];x,y,z=p
        ax=abs(x); s='R' if x>0 else 'L'
        if 'body' in t or 'collar' in t:continue
        chest=W[i].get('chest',0)
        part=smooth(220,375,z)
        w=.23*part+.021
        w*=smooth(173,275,ax)
        w=chest+w*(1-chest)
        fr=W[i].get('fore'+s,0)
        W[i]={'chest':w,'arm'+s:(1-w)*(1-fr),'fore'+s:(1-w)*fr}
shoulder()
for i,t in tags.items():
    if 'arm' not in t and 'hand' not in t:continue
    p=P[i];x,y,z=p
    ax=abs(x)
    k=smooth(359,270,z)*smooth(126,208,z)*smooth(245,331,ax)
    p.x-=copysign(21*k,x)
    p.y-=22*k
    p.z-=21*k
    if 'hand' in t:
        p.z-=8*smooth(209,164,z)
for i,t in tags.items():
    if 'head' in t:
        p=P[i]
        p.y+=5*smooth(65,145,-p.y)*smooth(110,180,abs(p.x))*smooth(760,683,p.z)

# toe pads and silhouette
for i,t in tags.items():
    p=P[i]
    x,y,z=p
    if 'foot' in t and z<70:
        w=exp(-((z-27)/24)**2)
        p.y-=7*w*smooth(-61,-117,y)
        p.z+=5*exp(-((z-51)/19)**2)*smooth(-52,-120,y)
        if z<.1:p.z=0
    if 'hand' in t and y>-115:
        p.x+=copysign(2*smooth(179,143,z),x)
        if abs(p.x)<289:p.x-=copysign(4*smooth(185,138,z),x)
    if 'arm' in t and 'body' not in t and 'hand' not in t:
        p.x-=copysign(7*smooth(280,235,abs(x))*smooth(350,300,z),x)
