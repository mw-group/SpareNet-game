"""Walnut. All lengths are metres. The lofts share their perimeter vertices,
including the wing fillets, engine saddles, rudders and gear sockets."""
from math import sin,cos,pi
import numpy as np
pts=[]
faces=[]
def p(x,y,z):
    pts.append((float(x),float(y),float(z)))
    return len(pts)-1
def face(name,f):
    # (vertex, atlas x, atlas y, longitudinal, transverse)
    f=[v for j,v in enumerate(f) if v[0]!=f[j-1][0]]
    if len(f)<3:return
    if len(f)==4:
        def ll(a,b):return sum((v-w)**2 for v,w in zip(pts[f[a][0]],pts[f[b][0]]))
        # prefer the shorter diagonal
        if ll(0,2)>ll(1,3):f=f[1:]+f[:1]
    for i in range(len(f)-2):
        faces.append((name,(f[0],f[i+1],f[i+2])))
def band(name,a,b):
    assert len(a)==len(b)
    for i in range(len(a)-1):
        face(name,[a[i],a[i+1],b[i+1],b[i]])
def zipcurve(name,a,b,key=lambda v:v[4]):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and key(a[i])+key(a[i+1])<key(b[j])+key(b[j+1])):
            face(name,[a[i],a[i+1],b[j]]);i+=1
        else:
            face(name,[a[i],b[j+1],b[j]]);j+=1
def count():
    print(len(pts),len(faces))
S=[1,-1]
# y, half breadth, crown, widest section height, keel height
stations=[
(-4.95,0,-.09,-.09,-.09),
(-4.89,.251,.048,-.092,-.29),
(-4.72,.486,.177,-.091,-.515),
(-4.42,.701,.343,-.06,-.721),
(-4.02,.90,.485,-.022,-.875),
(-3.72,1.007,.556,.008,-.975),
(-3.39,1.097,.622,.048,-1.073),
(-3.22,1.135,.699,.062,-1.114),
(-2.69,1.21,1.278,.088,-1.216),
(-2.46,1.23,1.419,.094,-1.25),
(-2.12,1.25,1.486,.102,-1.28),
(-1.52,1.26,1.492,.112,-1.307),
(-1.19,1.269,1.496,.119,-1.322),
(-.64,1.273,1.497,.126,-1.332),
(-.32,1.272,1.50,.13,-1.334),
(.12,1.269,1.50,.14,-1.321),
(.77,1.242,1.49,.167,-1.265),
(1.31,1.209,1.46,.202,-1.158),
(1.84,1.141,1.412,.239,-1.039),
(2.60,.986,1.315,.312,-.795),
(3.42,.783,1.238,.408,-.492),
(4.27,.588,1.207,.552,-.144),
(5.02,.425,1.207,.748,.222),
(5.41,.353,1.246,.85,.435),
(5.95,.261,1.30,.987,.688),
(6.37,.213,1.313,1.067,.853),
(6.68,.163,1.264,1.103,.943),
(6.79,0,1.118,1.118,1.118)]
B={};K=len(stations)
def bpt(s,k,j):
    if j in (0,12) or k in (0,K-1):s=1
    if k in (0,K-1):j=0
    if (s,k,j) not in B:
        y,w,t,c,b=stations[k]
        xx=[0,.293,.55,.752,.903,.98,1,.976,.919,.814,.617,.325,0][j]
        zz=[1,.982,.922,.797,.587,.304,0,-.271,-.514,-.723,-.854,-.946,-1][j]
        # pull in the sides of the foredeck, square the glazing
        cabin=max(0,min(1,(y+3.78)*2.9,(-y+1.12)*2))
        if j<6:
            zz+=cabin*[0,-.002,-.003,.009,.015,.007][j]
            xx-=cabin*[0,.012,.018,.028,.039,.019][j]
        if 11<=k<=17:
            if j==2:
                f=min(1,(k-11)*.81,(17-k)*.81)
                xx+=.11*f;zz-=.144*f
            if j==3:zz-=.119*min(1,k-11,17-k)
            if j==4:zz-=.027
        if 22<=k<=26 and 2<=j<=8:
            # make space for the horizontal stabilizer
            zz=[.95,.87,.66,.34,.10,-.13,-.32][j-2]
        if k==26:
            xx=sin(pi*j/12)
            zz=cos(pi*j/12)
        if k in (22,23) and j in range(5,12):
            zz+=[.139,.253,.321,.353,.225,.113,.059][j-5]*(1 if k==22 else .74)
        B[s,k,j]=p(s*xx*w,y,c+zz*((t-c) if j<=6 else (c-b)))
    return B[s,k,j]
def bv(s,k,j):
    y,w,t,c,b=stations[k]
    u=np.interp(y,[-4.95,-3.5,-2.4,2,5,6.79],[6,94,191,468,596,674])
    width=np.interp(w,[0,.3,1.27],[0,105,224])
    return bpt(s,k,j),u,230+s*width*j/12,y,j
for s in S:
    for k in range(K-1):
        for j in range(12):
            if (11<=k<17 and j<2) or (22<=k<26 and 3<=j<8):continue
            if (14<=k<15 and j in (8,9)) or (k==5 and j==11):continue
            face('body',[bv(s,k,j),bv(s,k+1,j),bv(s,k+1,j+1),bv(s,k,j+1)])
count()
# Engine barrels. The front annulus returns inside to a recessed painted radial
# and the spinner graduates from that disk.
E={}
M=16
engine=[
(-2.298,0,1.24),(-2.225,.105,1.24),(-2.018,.181,1.24),(-1.927,.19,1.24),
(-1.89,.435,1.24),(-1.976,.476,1.24),(-1.984,.518,1.24),(-1.935,.571,1.24),
(-1.76,.599,1.24),(-1.59,.605,1.24),(-1.325,.602,1.243),
(-1.128,.593,1.25),(-.774,.572,1.272),(-.121,.521,1.303),(.61,.403,1.358),
(1.135,.265,1.413),(1.424,.184,1.418),(1.622,.105,1.414),(1.70,0,1.41)]
def ep(s,i,j):
    j=j%M if engine[i][1] else 0
    if (s,i,j) not in E:
        y,r,z=engine[i]
        a=j*2*pi/M
        E[s,i,j]=p(s*(2.7+r*sin(a)),y,z+r*cos(a))
    return E[s,i,j]
def ev(s,i,j,disk):
    y,r,z=engine[i]
    if disk:
        a=j*2*pi/M
        R=[0,6,13.5,16,36,41,45,50][i]
        u=968+R*sin(a)
        v=(56 if s>0 else 168)-R*cos(a)
    else:
        u=686+np.interp(y,[-1.935,-1.59,-1.325,1.135,1.7],[0,31,49,186,222])
        v=(112 if s>0 else 336)+(j-16)/8*np.interp(r,[0,.3,.6],[0,69,106])
    return ep(s,i,j),u,v,i,j
for s in S:
    for i in range(len(engine)-1):
        for j in range(8,24):
            if (10<=i<15 and (11<=j<15 or 17<=j<21)):continue
            face('radial' if i<7 else 'motor',[ev(s,a,b,i<7) for a,b in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]])
count()
# main wing, from rolled leading edge to a blunt trailing edge
FY=[0,.023,.10,.26,.505,.757,.938,1]
FZ=[[0,.288,.461,.55,.502,.32,.132,0],[0,-.245,-.36,-.40,-.348,-.23,-.087,0]]
T=[0,.059,.149,.303,.524,.747,.93,1]
W={}
def wp(s,x,j,top):
    if x==0:s=1
    if j in (0,7):top=0
    if (s,x,j,top) not in W:
        r=max(0,x-.98)/8
        z=1.515+.31*r
        y0=-1.365+.413*r
        y1=1.167-.378*r
        thickness=.525-.186*r
        # raked, elliptical tip
        q=max(0,(x-7.78)/1.245)
        fall=1-(max(0,1-q*q))**.57
        y0+=.399*fall;y1-=1.105*fall
        thickness*=1-.64*fall
        z-=.051*fall
        y=y0+(y1-y0)*FY[j]
        W[s,x,j,top]=p(s*x,y,z+thickness*FZ[top][j]-.044*FY[j])
    return W[s,x,j,top]
def wv(s,top,h,x,t):
    u=(6 if s>0 else 518)+np.interp(x,[0,2.435,2.965,7.82,8.933,8.985],[0,141,151,425,487,500])
    v=(466+163*t) if top==0 else (640+99*t)
    return h,u,v,x,t
def wring(s,top,x):
    return [wv(s,top,wp(s,x,j,top),x,t) for j,t in enumerate(T)]
for s in S:
    for top in range(2):
        # inner saddle open on the belly of the wing
        for xs in [[0,.51,.977,1.165,1.886,2.01],[3.39,3.55,4.35,5.65,7.01,7.82,8.29,8.62,8.835,8.933]]:
            for a,b in zip(xs,xs[1:]):
                if a<.97 and top:continue
                band('wing'+str(top),wring(s,top,a),wring(s,top,b))
        for side,x,hx in [(-1,2.01,2.435),(1,3.39,2.965)]:
            j=1 if not top else 5
            edge=[(10,3),(10,(3+j)//2)]+[(i,j) for i in range(10,16)]+[(15,(3+j)//2),(15,3)]
            bb=[wv(s,top,ep(s,i,a*side),hx,t) for (i,a),t in zip(edge,[0,.061,.119,.203,.32,.525,.777,.891,.946,1])]
            zipcurve('wing'+str(top),wring(s,top,x),bb)
    # front and rear skirts of wing root
    for j,k,half in [(0,11,0),(7,17,1)]:
        def skirt(q,h):
            return (h,6+q*29+72*((s<0)+2*half),755+(20 if h in B.values() else 0),q,half)
        band('apron',[skirt(q,bpt(s,k,q)) for q in range(3)],[skirt(q,wp(s,x,j,0)) for q,x in enumerate([0,.51,.977])])
    root=[wv(s,1,bpt(s,k,2),.09,t) for k,t in zip(range(11,18),[0,.135,.334,.471,.620,.817,1])]
    zipcurve('wing1',root,wring(s,1,.977))
    # wingtip lens and socket
    def tv(top,j,level):
        t=j/4
        key=(s,'tip',level,j,0 if j in (0,4) else top)
        if key not in W:
            a=pi*t
            W[key]=p(s*[8.982,9.009,9.051758][level],-.5-[.122,.06006,0][level]*cos(a),1.785+(-1)**top*[.093,.05493,0][level]*sin(a))
        return W[key]
    for top in range(2):
        end=[wv(s,top,tv(top,j,0),8.985,j/4) for j in range(5)]
        zipcurve('wing'+str(top),wring(s,top,8.933),end)
        for level in range(2):
            def lp(j,L):
                a=j*pi/4;R=[10,7,0][L]
                return (tv(top,j if L<2 else 0,L),311+R*cos(a)+(s<0)*35,761+30*level+R*(-1)**top*sin(a),L,j)
            band('lamp' if level else 'bezel',*[ [lp(j,L) for j in range(5)] for L in [level,level+1]])
count()
# Inverted teardrop rudders, rounded down below the stabilizer.
fin=[(.446,5.621,6.278,.069),(.515,5.336,6.545,.098),
    (.68,5.142,6.705,.122),(.87,5.073,6.766,.134),
    (1.277,5.14,6.808,.134),(1.65,5.27,6.807,.126),
    (2.155,5.48,6.766,.12),(2.48,5.674,6.703,.107),
    (2.665,5.897,6.576,.091),(2.755,6.124,6.401,.079)]
F={};TC=[0,.057,.243,.54,.813,.963,1];TX=[0,.626,.99,1,.78,.524,0]
def fp(s,inside,k,j):
    if j in (0,6):inside=0
    key=s,inside,k,j
    if key not in F:
        z,a,b,r=fin[k]
        F[key]=p(s*(2.974+.047*(z-1)+(-1)**inside*TX[j]*r),a+(b-a)*TC[j],z)
    return F[key]
def fv(s,inside,k,j):
    idx=fp(s,inside,k,j);x,y,z=pts[idx]
    return idx,6+((s<0)*2+inside)*150+138*(y-5.073)/1.735,807+(z-.446)*89,y,z
for s in S:
    for inside in (0,1):
        for k in range(len(fin)-1):
            for j in range(6):
                if k==3 and inside and 1<=j<5:continue
                face('fin',[fv(s,inside,i,a) for i,a in [(k,j),(k,j+1),(k+1,j+1),(k+1,j)]])
    for k in (0,len(fin)-1):
        def cap(h,j):
            v=fp(s,h,k,j)
            return v,395+((s<0)+2*(k>0))*50+TC[j]*37,767+(-1)**h*TX[j]*8,0,0
        band('rim',*[ [cap(h,j) for j in range(7)] for h in (0,1)])
    # tailplane
    for top in (0,1):
        def tailuv(idx,x,t):
            return idx,(606 if s>0 else 817)+201*(x-.23)/2.64,751+top*148+(135 if not top else 118)*t,x,t
        def ts(x,j):
            key=s,'tail',0 if j in (0,6) else top,x,j
            if key not in W:
                f=x/2.97
                W[key]=p(s*x,5.073+.198*f+TC[j]*(1.583-.25*f),1.045+.054*f+(-1)**top*TX[j]*(.152-.043*f))
            return tailuv(W[key],x,[0,.086,.25,.53,.806,.948,1][j])
        a=([ (22,5),(22,4) ]+[(i,3) for i in range(22,27)]+[(26,4),(26,5)]) if top==0 else ([(22,5),(22,6),(22,7)]+[(i,8) for i in range(22,27)]+[(26,7),(26,6),(26,5)])
        tc=[0,.052,.105,.301,.548,.757,.887,.95,1] if not top else [0,.05,.104,.15,.33,.53,.748,.856,.905,.95,1]
        prev=[tailuv(bpt(s,k,j),.23,t) for (k,j),t in zip(a,tc)]
        for x in [.534,.79,2.512,2.713]:
            nex=[ts(x,j) for j in range(7)]
            if x==.534:zipcurve('tail'+str(top),prev,nex)
            else:band('tail'+str(top),prev,nex)
            prev=nex
        # the ends of these two runs share the vertical edge of the opening
        k=4-top
        nex=[tailuv(fp(s,1,k,j),2.87,t) for j,t in zip(range(1,6),[.078,.266,.524,.785,.944])]
        zipcurve('tail'+str(top),prev,nex)
        for j,i,t in [(1,0,0),(5,-1,1)]:
            if not top:
                face('tail0',[prev[i],nex[i],tailuv(fp(s,1,3,j),2.87,t)])
count()
# Monocoque gear sockets with inward-facing wheel shields.
def gear(s):
    if s:
        ring=[bpt(s,k,j) for k,j in [(14,10),(14,9),(14,8),(15,8),(15,9),(15,10)]]
        profiles=[(1.069,-.1,-.968,.174,.209),(1.146,-.1,-1.067,.124,.158),
                 (1.441,-.1,-1.307,.092,.122),(1.545,-.1,-1.438,.069,.169),
                 (1.585,-.1,-1.713,.059,.231),(1.585,-.064,-1.976,.052,.159),(1.585,-.017,-2.104,.037,.082)]
    else:
        ring=[bpt(a,k,j) for k,a,j in [(5,-1,11),(5,1,12),(5,1,11),(6,1,11),(6,1,12),(6,-1,11)]]
        profiles=[(0,-3.515,-1.115,.172,.165),(0,-3.51,-1.224,.112,.109),
                 (0,-3.50,-1.356,.115,.132)]
    row=0 if s==1 else 1 if s==-1 else 2
    def uv(id,j,q):
        return id,921+j*16,228+row*77+q*(65 if s else 58),q,j
    def strip(a,q):return [uv(id,j,q) for j,id in enumerate(a+a[:1])]
    a=strip(ring,0)
    for i,(x,y,z,rx,ry) in enumerate(profiles):
        r=[]
        for j in range(6):
            u=-cos((j+.5)*pi/3)
            r.append(p((s or 1)*(x+rx*u),y-ry*sin((j+.5)*pi/3),z+rx*u*(.86 if s and i<3 else 0)))
        b=strip(r,(i+1)/7)
        band('strut',a,b);a=b
    def pad(ids):
        h=len(ids)
        face('strut',[(v,31+row*65+13*sin(j*2*pi/h),791+7*cos(j*2*pi/h),1,j) for j,v in enumerate(ids)])
    if s:
        pad(r)
    else:
        # Split the end of the fork, leaving a clear wheel slot
        for sign in [1,-1]:
            h=[1,2,3,4] if sign==1 else [4,5,0,1]
            def uv2(i,t):return i,921+(0 if sign>0 else 54)+t*10,417,3/7,t
            b=[uv2(r[h[t%4]],t) for t in range(5)]
            for i,(x,y,z,w,d) in enumerate([(.151,-3.50,-1.419,.046,.079),(.158,-3.50,-1.752,.044,.104),(.158,-3.50,-1.848,.043,.068)]):
                n=[p(x*sign+w*xx*sign,y+d*yy*sign,z) for xx,yy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                c=[(k,921+(0 if sign>0 else 54)+t*10,426+i*13,(5+i)/7,t) for t,k in enumerate(n+n[:1])]
                band('strut',b,c);b=c
            face('strut',[(v,402+sign*15+xx*7,791+yy*7,1,j) for j,(v,(xx,yy)) in enumerate(zip(n,[(-1,-1),(1,-1),(1,1),(-1,1)]))])
for s in [1,-1,0]:gear(s)
count()
