"""Hand laid contours. Local units are stations on the turnaround.
X right, depth towards viewer, T measured down the character."""
import numpy as np, math
from math import pi,sin,cos
V=[]; F=[]; W=[]; P=[]; C=[]; seams=set()
def mix(a,b,f):
    f=min(max(float(f),0),1)
    return {k:v for k,v in ((a,1-f),(b,f)) if v>0}
def side(key,h):
    return key+('R' if h>0 else 'L')
def met(t):
    return float(np.interp(t,[13,84,154,225,245,274,390,430,455,520,600,690,730,819,924,974],
                    [1.9936518986,1.814,1.654,1.506,1.468,1.3974,1.151,1.065,1.012,.881,.706,.541,.464,.308,.103,0]))
def v(x,d,t,w,info,sc=.00242,sd=.00226,pos=None):
    V.append((x*sc,-d*sd,met(t)) if pos is None else pos)
    P.append(info)
    W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def cut(*a):
    for i,j in zip(a,a[1:]):seams.add(tuple(sorted((i,j))))
def edge(a):
    cut(*a,a[0])
def poly(tag,*a):
    F.append(list(a));C.append(tag)
def bridge(a,b,tag,start=0,end=None,skip=(),seam=None):
    n=len(a); assert n==len(b)
    for i in range(start,n if end is None else end):
        if i in skip:continue
        j=(i+1)%n
        poly(tag,a[i],a[j],b[j],b[i])
    if seam!=None:cut(a[seam],b[seam])
def ziploop(a,b,tag,seam=True):
    i=j=0;n=len(a);m=len(b)
    if seam:cut(a[0],b[0])
    while i<n or j<m:
        l=a[i%n];r=b[j%m]
        diff=(i+.5)/n-(j+.5)/m
        if abs(diff)<.28/max(n,m):
            i+=1;j+=1;poly(tag,l,a[i%n],b[j%m],r)
        elif diff<0:
            i+=1;poly(tag,l,a[i%n],r)
        else:
            j+=1;poly(tag,l,b[j%m],r)
def cyc(a,k):return a[k:]+a[:k]
def head():
    # candle, wick and molten lip
    prev=None
    for t,n,x,d,r,tilt in [(13,5,-4,14,3.18,0),(17,5,-6,14,3.18,0),(40,5,-7,12,3.25,0),
                       (35,10,-8,11,11,1.7),(27,12,-8,11,17,2.4),(32,12,-8,11,21,2),(48,12,-8,11,20,1.4),
                       (69,12,-7,10,20,1.8),(86,16,-5,9,27,2)]:
        ring=[]
        for i in range(n):
            a=2*pi*i/n
            rad=r+(1.4*sin(a*3.0+.1*t)+.75*cos(a*5))*(n>=10)
            z=t+tilt*(sin(3*a)+.45*cos(a*4)-.6*sin(a))
            xx=x+sin(a)*rad;dd=d+cos(a)*rad
            ring.append(v(xx,dd,z,'head',[xx,z,dd,i/n,rad,t],.00222,.00224))
        if not prev:poly('wick',*ring);edge(ring)
        else:
            if t in [35,27,32,48,86]:edge(prev) if t in [35,32,48] else None
            ziploop(cyc(prev,len(prev)//2),cyc(ring,n//2),'wick' if n==5 else 'rim' if t<=35 else 'head')
        prev=ring
    # facial planes: offset from sagittal plane, relief, optional height
    rows=[
    (98,[(0,54,89),(17,50,91),(31,43),(41,25,104),(44,6,111),(38,-17,112),(26,-30,107),(0,-35,105)]),
    (116,[(0,59),(12,58),(26,54,113),(35,49),(43,45),(51,31),(54,11,126),(48,-12,127),(39,-29),(24,-37),(0,-42)]),
    (132,[(0,61),(7,61,129),(12,60,130),(18,59),(26,56,135),(33,51,137),(38,56,134),(47,46),(52,34,135),(55,12,137),(50,-15,139),(41,-33),(23,-43),(0,-46)]),
    (144,[(0,64),(6,61),(10,58,143),(17,57,141),(25,54,145),(32,50,148),(38,55),(47,45),(54,34,145),(57,10,148),(55,-20,148),(46,-38,144),(25,-46),(0,-50)]),
    (154,[(0,68),(6,60),(9,53),(17,51),(26,49,155),(33,48,157),(39,55,157),(47,50,154),(58,32,155),(63,6,162),(58,-21,160),(47,-41,155),(28,-48),(0,-54)]),
    (165,[(0,74),(6,60),(10,55,163),(17,55,165),(25,54,164),(34,50),(41,45,168),(49,49,164),(60,36,166),(67,8,173),(62,-18,172),(51,-39,169),(30,-51),(0,-52)]),
    (176,[(0,81,179),(6,70,178),(10,61,179),(16,56,175),(24,52,172),(31,48,172),(39,40,177),(49,45,175),(60,36,178),(64,10,181),(60,-14,186),(47,-37),(27,-49),(0,-54)]),
    (186,[(0,83,185),(6,73,185),(10,64,184),(15,55),(22,48,183),(29,43,181),(37,37,187),(48,40,184),(54,31,188),(56,10,190),(51,-14,193),(42,-33,192),(27,-48,187),(0,-51,189)]),
    (193,[(0,63,190),(5,62,189),(9,59,188),(15,54,194),(21,48,193),(27,40,191),(36,31,193),(45,32,196),(51,19,195),(53,1,198),(49,-23,202),(37,-39,199),(22,-47,201),(0,-52,199)]),
    (199,[(0,66,196),(6,64,197),(10,60,199),(14,56,202),(20,47,201),(25,38,202),(34,28,199),(45,34,204),(54,23,205),(57,4,209),(52,-24,214),(39,-37,210),(23,-45,210),(0,-55,212)]),
    (202,[(0,59,201),(6,58,201),(10,55,203),(14,53.3,205),(20,46,206),(25,37,208),(31,27,208),(41,32,212),(51,24,215),(55,3,218),(52,-20,221),(40,-37,220),(20,-48,220),(0,-55,225)]),
    (208,[(0,64,205),(6,63,205),(10,58,206),(14,52,210),(19,45,212),(23,34,215),(30,25,216),(36,32,222),(46,20,222),(49,3,227),(48,-21,229),(37,-36,230),(18,-45,231),(0,-54,237)]),
    (218,[(0,66,215),(7,63,216),(13,56,218),(19,44,218),(23,31,222),(29,24,224),(35,26,230),(42,12,232),(41,-12,235),(34,-30,236),(20,-39,239),(0,-48,243)]),
    (225,[(0,58,225),(8,54,223),(14,43),(21,29,227),(29,22,229),(34,12,235),(34,-9,238),(25,-26,240),(0,-38,244)])]
    ringlist=[]
    for k,(t,pts) in enumerate(rows):
        n=len(pts)-1
        ring=[]
        for i in range(-n+1,n+1):
            p=pts[abs(i)];x=p[0]*(-1 if i<0 else 1);d=p[1];z=p[2] if len(p)>2 else t
            # swept lock on the brow, undulating nape
            if k<4:
                d+=max(0,1-abs(x+30)/22)*max(0,1-abs(z-125)/36)*9
                x-=max(0,1-abs(z-106)/29)*3
            if abs(i)>n*.42 and z>115:
                x+=2.3*sin(z*.087+d*.05)+.8
                z+=1.8*sin(x*.08+z*.2)
            if z>205 and abs(x)>25:z-=min((z-205)*.12,3.)
            w='head'
            if k>=9 and abs(i)<=5:
                w=mix('head','jaw',[.02,.43,.89,.96,.78][k-9]*float(np.interp(abs(x),[0,11,18,26],[1,1,.63,0])))
            elif k>=11:w=mix('head','neck',max(0,(z-220)/40)*.54)
            if k>=8:
                amt=float(np.interp(z,[191,213,228,243],[0,.24,.62,.88]))
                if d<35:amt=min(1.,amt*1.24)
                if isinstance(w,dict) and 'jaw' in w:
                    w={n:c*(1-amt) for n,c in w.items()}|{'neck':amt}
                else:w=mix('head','neck',amt)
            ring.append(v(x,d,z,w,[x,z,d,(i%(2*n))/(2*n),0,t],.00221,.00224))
        ring=cyc(ring,n-1)
        if k in [4,5]:
            bridge(prev,ring,'head',skip=[2,3,22,23],seam=n)
        else:
            ziploop(cyc(prev,len(prev)//2),cyc(ring,n),'head')
        if k==0:edge(prev)
        prev=ring;ringlist.append(ring)
    # continuous socket walls and emissive pupil inlays
    for h in [1,-1]:
        a=[ringlist[r][h*i] for r,i in [(3,3),(3,4),(4,4),(5,4),(5,3),(5,2),(4,2),(3,2)]]
        b=[]
        for j in range(8):
            ang=j*pi/4
            x=17.25+5.55*sin(ang);t=154.3-6.15*cos(ang);d=56-.25*(x-17)
            b.append(v(h*x,d,t,'head',[h*x,t,d,.1,0,154],.00221,.00224))
        bridge(a,b,'head')
        m=v(17.25*h,58,154.3,'head',[17.25*h,154.3,58,.1,0,154],.00221,.00224)
        for i in range(8):poly('eye',b[i-1],b[i],m)
    edge(prev)
    return prev

def coat(prev):
    rings=[]
    # center front at index zero, armhole between 4 and 8
    for k,(t,rx,rd,off) in enumerate([(236,37,36,5),(250,84,57,1),(287,84,67,1),(333,74,64,1),
                                     (380,61,55,0),(411,57,52,1),(425,61,54,1),(432,60,55,1),
                                     (451,61,55,1),(461,61,55,1),(507,76,62,0)]):
        n=24 if k<10 else 32
        ring=[]
        for i in range(n):
            a=i*2*pi/n;u=sin(a);f=cos(a);s=1 if i<=n//2 else -1
            j=min(i,n-i)
            z=t
            if k==0:z+=5-5*f
            if k==1:z+=u*u*5 + 6*f*f
            
            if k==2:z-=max(0,j-4 if j<7 else 8-j)*1
            if k==3:z+=8*u*u
            if k in [4,5,6]:z+=(3 if k==5 else 1.0)*sin(3*a)
            x=rx*u
            d=f*rd+off
            if k==0:x*=.92
            if k==1 and 4<=j<=8:
                x=s*[65,78,85,78,65][j-4]
                d=[43,27,0,-27,-43][j-4]
                z=[263,251,246,251,263][j-4]
            if k==2 and j in [4,8]:
                x=s*68;d=47*(1 if j==4 else -1);z=296
            if k==3 and 4<=j<=8:
                x=s*[63,68,71,68,63][j-4];d=[33,20,0,-20,-33][j-4];z=[323,332,336,332,323][j-4]
            # collar ridges, the waist gathers and falls of the lappets
            if k in (1,2,3,4):
                d+=f*([0,5,9,5][k-1] if (i in (1,22,3,10,12,14)) else -1)
                if j==12 and k==4:d-=5
            if k==5:d+=3*sin(a*7)
            if k in (7,8):
                d+=f*(2+4*(i==0));x*=1.02
            if k==10:
                x*=1-.04*cos(a*8)
                d+=3*cos(8*a)*f
                if i==0:d-=17
                if j==1:x=s*11
            w='chest'
            if k==0:
                w=mix('neck','chest',.21)
                if f>.7:w={'head':.24,'neck':.68,'jaw':.08}
                z+=4*f+2+max(0,-f)*3.5
            if k==1 and j not in [4,5,6,7,8]:w=mix('neck','chest',.76)
            if k==1 and 4<=j<=8:w=mix('chest',side('arm',s),([.2381,.23977,.23977,.23977,.04513] if s>0 else [.31398,.33723,.33723,.33723,.0665])[j-4])
            if k in [2,3] and 4<=j<=8:w=mix('chest',side('arm',s),((.20439 if j==4 else .14386) if k==2 else .15248) if s>0 else ((.18961 if j==4 else .11299) if k==2 else .08437))
            if k in [4,5,6,7,8,9]:w=mix('spine','hips',[0,.13,.32,.42,.62,.72][k-4])
            if k==4:w=mix('chest','spine',.64)
            if k==10:w=mix('hips',side('leg',s),abs(u)*.23)
            ring.append(v(x,d,z,w,[x,z,d,u,f,k]))
        if k==0:ziploop(cyc(prev,len(prev)//2),cyc(ring,n//2),'neck')
        elif k in [2,3]:
            for i in range(24):
                j=(i+1)%24
                if i in [4,5,6,7,16,17,18,19]:continue
                poly('torso',prev[i],prev[j],ring[j],ring[i])
        else:ziploop(cyc(prev,len(prev)//2),cyc(ring,n//2),'torso',False)
        if k==1:edge(prev)
        
        if k>=4:cut(prev[6],ring[n//4]);cut(prev[-6],ring[-n//4])
        if k==1:cut(prev[6],ring[6]);cut(prev[-6],ring[-6])
        if k==9:edge(ring)
        prev=ring;rings.append(ring)
    for s in [1,-1]:
        hole=[rings[k][s*j] for k,j in [(2,4),(1,4),(1,5),(1,6),(1,7),(1,8),(2,8),(3,8),(3,7),(3,6),(3,5),(3,4)]]
        edge(hole)
        sleeve(hole,s)
    coatpatch.extend(rings[-2:])
    return prev
def sleeve(prev,s):
    arm,fore,hand=[side(k,s) for k in ['arm','fore','hand']]
    # stations down the humerus, ulna, turned cuff, wrist
    for k,(t,r,b,n) in enumerate([(298,32,.68,12),(320,28,.92,10),(363,25,1,10),
        (379,28,.78,10),(390,24,.44,10),(405,26,.12,10),(438,23,0,8),
        (449,23,0,8),(451,30,0,8),(481,29,0,8),(484,25,0,8),(484,15,0,8),(499,14,0,8)]):
        ring=[]
        for i in range(n):
            a=i*2*pi/n;u=sin(a);f=cos(a)
            rr=r*(1+.038*sin(a*3+k*2)) if k in [2,3,4,5] else r
            # perpendicular to the arm in the XZ plane
            x0=.215+.00143*(t-274)
            y0=.03*max(0,(t-390)/110)
            x=x0+u*.00194*rr
            d=y0+f*.00230*rr
            z=1.3974-(t-274)*.002134+u*.00133*rr
            if k==0:
                z+=max(0,u)*.013
                x+=.002-.020*max(u,0)**2
            if k in [3,4]:z+=.009*sin(a+.68)
            w=mix(arm,fore,1-b)
            if k in [0,1]:
                # Lifts twist the arm almost half a turn. Keep the axilla
                # with the ribs, let the deltoid roll with the humerus.
                outer,inner,front,back=[(.95,.15421,.69968,.73956),(1.,.53975,1.,.84321)][k]
                if s<0:outer,inner,front,back=[(.95,.13163,.94351,.61625),(1,.69183,1.,.70719)][k]
                w=mix('chest',arm,((outer if u>0 else inner)*abs(u)+(front if f>0 else back)*abs(f))/(abs(u)+abs(f)))
            if k==6:continue
            if k>=9:w=mix(fore,hand,[.09,.15,.21,.48][k-9])
            ring.append(v(0,0,0,w,[u,t,f,k,s,0],pos=(s*x,-d,z)))
        if k==6:continue
        if k==0:
            bridge(prev,ring,'yoke',seam=9)
            edge(ring)
        else:
            ziploop(cyc(prev,3*len(prev)//4),cyc(ring,3*n//4),'sleeve' if k<11 else 'wrist')
        if k==10:edge(ring)
        prev=ring
    fingers(prev,s)
def fingers(prev,s):
    # hand fan with common webs and a radial thumb saddle
    hand=side('hand',s)
    def pt(length,width,depth,w=hand):
        x=.542+.566*length+.824*width
        z=.9211-.824*length+.566*width
        d=.03+.13*length+depth
        return v(0,0,0,w,[length,width,depth,s,0,0],pos=(s*x,-d,z))
    a=[pt(.047,sin(i*pi/4)*.052,cos(i*pi/4)*.031,mix(side('fore',s),hand,.92)) for i in range(8)]
    bridge(prev,a,'wrist',seam=2)
    b=[pt(.084-abs(sin(i*pi/4))*.004,sin(i*pi/4)*.054,cos(i*pi/4)*.024) for i in range(8)]
    bridge(a,b,'palm',skip=[5,6],seam=2)
    # thumb
    base=[a[7],a[6],a[5],b[5],b[6],b[7]]
    edge(base)
    for k,(l,r,y,rad) in enumerate([(.078,-.068,.007,.018),(.107,-.079,.018,.014),(.132,-.081,.029,.009)]):
        c=[]
        if k==0:
            # front -> proximal -> back -> distal
            c=[pt(l+.011,r+.005,y+.016),pt(l-.011,r-.007,y+.013),pt(l-.011,r-.007,y-.013),pt(l+.011,r+.005,y-.016)]
        else:
            c=[pt(l+.004,r+rad,y+rad*.73),pt(l-.004,r-rad,y+rad*.73),pt(l-.004,r-rad,y-rad*.73),pt(l+.004,r+rad,y-rad*.73)]
        if k==0:
            poly('digit',a[7],a[6],c[1]);poly('digit',a[6],a[5],c[2],c[1]);poly('digit',a[5],b[5],c[2])
            poly('digit',b[5],b[6],c[3],c[2]);poly('digit',b[6],b[7],c[0],c[3]);poly('digit',b[7],a[7],c[1],c[0])
            cut(b[6],c[3])
        else:bridge(base,c,'digit',seam=3)
        base=c
    poly('digit',*base);edge(base)
    # base circumference, two vertices shared at each web
    roots=[[pt(.104-.008*(j/2)**2,j*.026,h*.016) for h in [1,-1]] for j in range(-2,3)]
    a=[p[0] for p in roots]+[p[1] for p in reversed(roots)]
    ziploop(cyc(b,6),a,'palm',False)
    cut(b[2],a[5]);edge(a)
    for j in range(4):
        base=[*roots[j][::-1],*roots[j+1]]
        cut(*roots[j]);cut(*roots[j+1])
        end=[.186,.202,.19,.168][j]
        for u in [.40,.84,1.]:
            ring=[]
            for k in range(4):
                sign=[-1,-1,1,1][k];front=[-1,1,1,-1][k]
                r=.0115-.003*u-(.003 if u==1 else 0)
                l=.103+(end-.103)*u
                width=(j-1.5)*(.026+.012*u)+sign*r-.011*u*u
                d=.008*u+.016*u*u+front*r*1.08
                ring.append(pt(l,width,d))
            bridge(base,ring,'digit',seam=0)
            base=ring
        poly('digit',*ring)

def skirt(prev):
    r=[]
    for j in range(32):
        a=j*pi/16; s=1 if j<=16 else -1
        u=sin(a);f=cos(a);i=min(j,32-j)
        x=89*u*(1+.045*sin(6*a))
        d=71*f*(1+.065*cos(6*a))
        if i==1:x=s*19
        if i in (0,16):d*=.54
        z=557 if i not in (0,16) else 548
        r.append(v(x,d,z,mix('hips',side('leg',s),abs(u)*.59),[x,z,d,u,f,11]))
    bridge(prev,r,'torso');cut(prev[8],r[8]);cut(prev[-8],r[-8])
    coatpatch.append(r)
    shared=v(0,0,581,'hips',[0,581,0,0,0,12])
    cut(r[0],shared,r[16])
    for s in [-1,1]:
        a=[r[s*i] for i in range(17)]+[shared]
        leg=side('leg',s)
        for k in range(3):
            b=[]
            for i in range(18):
                ang=i*pi/16
                u=sin(ang);f=cos(ang)
                x=[4,28,42,61,80,90,103,104,113,104,100,90,77,59,41,22,4,4][i]
                d=[43,81,76,70,68,42,34,14,-1,-27,-39,-54,-58,-68,-73,-74,-43,0][i]
                t=[611,670,642,632,650,678,656,683,649,641,665,654,625,646,680,652,613,617][i]
                if s<0:t+=[0,6,-4,2,11,7,3,-8,-12,9,5,-8,3,7,-5,-7,0,0][i]
                if k==0:
                    x=.87*x+.13*89*u
                    d=d*.94
                    t=.27*t+440
                if k==2:
                    x=x*.82+8;d*=.8;t-=12
                if i in [0,16,17]:
                    x=[5,9,13][k]
                    if k==0:t=590
                    if k==2:t=621
                w=mix('hips',leg,[.72,.94,.94][k]-(.17 if i in [0,16,17] else 0))
                b.append(v(x*s,d,t,w,[x*s,t,d,u*s,f,k+12]))
            bridge(a,b,'torso' if k<2 else 'lining',seam=8)
            if k==0:cut(a[0],b[0]);cut(a[16],b[16])
            if k==1:cut(a[0],b[0]);cut(a[16],b[16]);edge(b)
            if k==2:cut(a[17],b[17])
            if k==0:upper=b
            if k==1:hem=b
            if k==2:
                for drop in ([1,7] if s<0 else [5,14]):
                    wick_drop(upper,hem,b,drop,s)
            a=b
        boot(a,s)
def wick_drop(upper,hem,lower,i,s):
    # Open the point of the scallop and turn it into a wax pendant.
    tip=hem[i]
    x,d,t=P[tip][0],P[tip][2],P[tip][1]
    a=i*pi/16
    u,f=sin(a)*s,cos(a)
    n=[upper[i],hem[i+1],lower[i],hem[i-1]]
    rings=[]
    for offset,radius in [(0,4.5),(12,6.3)]:
        ring=[]
        for j in range(4):
            q=a+j*pi/2
            xx=x+s*sin(q)*radius-u*2
            dd=d+cos(q)*radius-f*3
            ring.append(v(xx,dd,t+offset,W[tip],[xx,t+offset,dd,u,f,13]))
        rings.append(ring)
    b,c=rings
    for k in range(len(F)):
        if tip not in F[k]:continue
        face=F[k];j=face.index(tip)
        left=n.index(face[j-1]);right=n.index(face[(j+1)%len(face)])
        face[j:j+1]=[b[left],b[right]]
    for j in [0,1,3]:cut(b[j],n[j]) if j else None
    edge(b);bridge(b,c,'drop',seam=2)
    point=v(x-u*2,d-f*3,t+18,W[tip],[x,t+18,d,u,f,13])
    for j in range(4):poly('drop',c[j-1],c[j],point)
    cut(c[2],point)
def boot(prev,s):
    leg,shin,foot=[side(n,s) for n in ['leg','shin','foot']]
    for k,(t,rx,rd,offset,xc,n) in enumerate([
        (646,33,34,4,45,8),(687,28,29,5,45,8),(709,28,28,7,45,8),(729,25,24,6,45,8),
        (758,30,28,1,46,8),(798,24,24,0,46,8),(816,25,22,0,46,8),(821,29,27,0,46,8),
        (835,27,25,-1,46,8),(871,22,21,0,46,8),(886,24,24,2,46,8),(900,20,22,3,46,8),
        (914,22,24,4,46,10),(932,26,36,10,46,10),(943,30,58,22,46,12),(960,32,60,23,46,12),
        (974,31,59,23,46,12)]):
        ring=[]
        for i in range(n):
            a=i*2*pi/n;u=sin(a);f=cos(a)
            x=u*rx;d=f*rd;t1=t
            if k in [3,4,5,6,10,11,12]:
                t1+=sin(a*2+k*2.3)*3
                x+=cos(a*3+k)*1.9
                d+=cos(a*3+k)*2.1
            if k>=13:
                x=u*rx*(1.03+.23*f)+.092*(d+offset)
                if k>=14:x+=u*6*abs(f)
                if k==13:t1-=max(0,-f)*7
                if k==14:t1+=6*max(0,f)
            d+=offset
            w=mix(leg,shin,[0,.14,.44,.77,1][min(k,4)])
            if k>=10:w=mix(shin,foot,[.05,.16,.37,.72,.96,1,1][k-10]+max(f,0)*.17)
            ring.append(v(s*(xc+x),d,t1,w,[x,t1,d,u,f,s]))
        if k==0:
            # map upper leg front to index 2, back to 14
            edge(ring)
            ziploop(cyc(prev,8),cyc(ring,2),'lining');cut(prev[17],ring[6])
        else:
            ziploop(cyc(prev,3*len(prev)//4),cyc(ring,3*n//4),'leg')
        if k in (6,12,16):edge(ring)
        prev=ring
    poly('sole',*prev)
def pouch():
    # inset the bag into the coat patch, removing all underlying faces
    aa=coatpatch[0][2:6];bb=coatpatch[1][3:7];cc=coatpatch[2][3:7]
    patch=set(aa+bb+cc)
    for i in reversed(range(len(F))):
        if set(F[i])<=patch:
            del F[i],C[i]
    boundary=aa+[bb[-1]]+cc[::-1]+[bb[0]]
    edge(boundary)
    rows=[]
    for k,(t,r,h) in enumerate([(459,19,4),(468,24,12),(497,24,15),(513,23,10),(546,23,11),(556,20,6)]):
        row=[]
        for j,u in enumerate([-1,-.79,0,.79,1]):
            f=.29 if abs(u)==1 else 1.
            x=57+.194*(t-455)+u*r*.63+(f*h+1)*.78
            d=41+.12*(t-455)-u*r*.78+(f*h+1)*.63
            z=t+1.7*u+((1-abs(u))*6 if k==2 else 0)
            w=mix('hips','legR',float(np.interp(t,[459,507,557],[.02,.184,.45])))
            row.append(v(x,d,z,w,[u,t,f,k,0,0]))
        if k>0:bridge(rows[-1],row,'bag',end=4)
        rows.append(row)
    outer=rows[0]+[row[-1] for row in rows[1:-1]]+rows[-1][::-1]+[row[0] for row in rows[-2:0:-1]]
    edge(outer)
    for a,b in [(boundary[:4],rows[0]),([aa[-1],bb[-1],cc[-1]],[row[-1] for row in rows]),(cc,rows[-1]),([aa[0],bb[0],cc[0]],[row[0] for row in rows])]:
        cut(a[0],b[0]);cut(a[-1],b[-1])
        if len(a)==4:
            poly('leather',a[0],a[1],b[1],b[0])
            poly('leather',a[1],b[1],b[2])
            poly('leather',a[1],a[2],b[2])
            poly('leather',a[2],b[2],b[3])
            poly('leather',a[2],a[3],b[4],b[3])
        else:
            for j in range(5):poly('leather',a[(j+1)//2],b[j],b[j+1])
            for j in range(2):poly('leather',a[j],a[j+1],b[2*j+1])
coatpatch=[]
def layout():
    if V:return
    skirt(coat(head()));pouch()
    used=set(sum(F,[]))
    print(len(V),len(used),len(F),sum(len(f)-2 for f in F))
if __name__=='__main__':layout()
