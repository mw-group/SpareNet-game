"""Pim. Dimensions throughout this file are millimetres.
Cross sections share their boundary vertices. Forks stitch into the previous
section at the armpit, crotch, thumb saddle, finger webs, hairline and ears.
"""
import numpy as np
from math import sin,cos,atan2,sqrt,pi,exp,copysign
import bpy,bmesh
from mathutils import Vector
P=[];W=[];F=[];charts={};groups={}
tau=2*pi
def unit(x):
    return x/np.linalg.norm(x)
def mix(a,b,t):return a+(b-a)*t
def wt(a,b,t):
    t=max(0,min(1,t));return {a:1-t,b:t}
def v(p,b='head'):
    P.append(np.array(p,float));W.append({b:1} if isinstance(b,str) else b)
    return len(P)-1
def ring(n,fn,b='head'):
    return [v(fn(tau*i/n,i),b) for i in range(n)]
def turn(r,n):
    n=n%len(r);return r[n:]+r[:n]
def strip(a,b,key,va,vb,skip=(),seam=.5,start=0,end=1):
    # zipper between sections of potentially different valences
    n,m=len(a),len(b)
    i=int(round(-n*seam));j=int(round(-m*seam))
    I=i+int(round(n*start));J=j+int(round(m*start))
    while I<i+round(n*end) or J<j+round(m*end):
        k,l=I,J
        d=(I-i+1)*m-(J-j+1)*n
        if d<=0:I+=1
        if d>=0:J+=1
        if k%n in skip:continue
        ids=[a[k%n],b[l%m]]; uvs=[((k-i)/n,va),((l-j)/m,vb)]
        if J!=l:ids.append(b[J%m]);uvs.append(((J-j)/m,vb))
        if I!=k:ids.append(a[I%n]);uvs.append(((I-i)/n,va))
        if len(ids)==4:
            # use shorter diagonal
            if np.linalg.norm(P[ids[1]]-P[ids[3]])<np.linalg.norm(P[ids[0]]-P[ids[2]]):
                ids=turn(ids,1);uvs=turn(uvs,1)
        for e in range(1,len(ids)-1):
            F.append((key,[ids[0],ids[e],ids[e+1]],[uvs[0],uvs[e],uvs[e+1]]))
def tip(a,p,key,va,vb,b='head',seam=.5):
    k=v(p,b);n=len(a)
    for i in range(n):
        j=i-round(n*seam)
        F.append((key,[a[j%n],a[(j+1)%n],k],[(i/n,va),((i+1)/n,va),((i+.5)/n,vb)]))
    return k
def patch(grid,x,y,w,h):
    def g(i,j):return grid[y+j][(x+i)%len(grid[y+j])]
    return ([g(i,0) for i in range(w)]+[g(w,j) for j in range(h)]+
            [g(w-i,h) for i in range(w)]+[g(0,h-j) for j in range(h)])
def loft(key,grid,vs,cuts=(),seam=.5):
    for j,(a,b) in enumerate(zip(grid,grid[1:])):
        skip=[i%len(a) for x,y,w,h in cuts if y<=j<y+h for i in range(x,x+w)]
        strip(a,b,key,vs[j],vs[j+1],skip,seam)
def oval(z,x,y,n,b,cy=0):
    return ring(n,lambda t,i:(x*sin(t),cy-y*cos(t),z),b)
def sz(name,w,h):charts[name]=(w,h);return name
def ps(x,k=.82):return copysign(abs(x)**k,x)
def checksize(name):
    print(name,len(P),len(F))
def trunk():
    # hips, braces, and roomy linen bodice
    data=[(410,150,90),(460,143,93),(510,113,76),(525,116,77),(542,113,74),
          (554,106,70),(566,119,87),(600,107,84),(666,123,89),(728,141,94),(781,126,72)]
    grid=[]
    for j,(z,rx,ry) in enumerate(data):
        def point(t,i):
            x=rx*ps(sin(t));y=-ry*ps(cos(t),.89)
            h=z
            if j==9:h-=32*abs(cos(t))**3
            if j==10:h-=50*abs(cos(t))**3
            if j==0:
                if i in (0,8):y*=.68;h-=16
                if i in (1,7,9,15):h-=9
                if i in (4,12):h-=5
            if j in (6,7,8):
                x*=1+.035*sin(t*5+j*.47)
                y+=4*cos(t*6-j*.48);h+=6*sin(4*t-.84*j)
            if j>=8 and i in [3,4,5,11,12,13]:
                s=1 if i<8 else -1
                x=s*([103,133,139][j-8] if i%2 else [104,145,149][j-8])
                y=([46,69,41][j-8]*(1 if i in (5,11) else -1)) if i%2 else 0
                h=[680,732,779][j-8]+([0,-5,5][j-8] if i%2==0 else 0)
            return (x,y,h)
        b=wt('hips','spine',(z-462)/102) if z<565 else wt('spine','chest',(z-565)/130)
        grid.append(ring(16,point,b))
        if j>=8:
            for s,suf in [(1,'R'),(-1,'L')]:
                for i in (3,4,5):
                    W[grid[-1][s*i]]=wt('chest','arm'+suf,[.18,.24,.29][j-8]+(.09 if i==4 else 0))
    loft(sz('shirt',345,176),grid[:3]+grid[4:],[410,460,510,545,558,580,615,680,746,800],[(3,7,2,2),(11,7,2,2)])
    for i,k in enumerate(grid[1]):
        if i%8:W[k]=wt('hips','leg'+('L' if i>8 else 'R'),min(.45,abs(P[k][0])*.0033))
    saddle=v((0,0,379),'hips')
    for s,suf in [(1,'R'),(-1,'L')]:
        thigh=[grid[0][s*i] for i in range(9)]+[saddle]
        leg(s,suf,turn(thigh,2))
        hole=patch(grid,3 if s==1 else 11,8,2,2)
        if s==-1:hole=hole[:1]+hole[:0:-1]
        arm(s,suf,turn(hole,5 if s>0 else 3))
    return grid[-1]
def leg(s,suf,start):
    # gathered breeches
    key=sz('pants'+suf,188,113)
    g=[start];vs=[0]
    for j,(dist,z,x,y,rx,ry,q) in enumerate([
        (56,351,79,-1,76,91,.07),(105,302,86,-6,81,97,.25),
        (144,259,85,-10,76,86,.55),(172,234,80,-9,60,60,.75),
        (189,227,77,-8,43,46,.82),(201,217,77,-8,50,53,.89),(221,198,76,-7,41,43,1)]):
        def pt(t,i):
            d=1+(.068 if j in (2,3) else .024)*sin(4*t+.58*j+s)
            X=max(6,x+rx*ps(sin(t),.91)*d)
            return (s*X,y-ry*cos(t)*d,z+sin(t+.68*s)*[6,11,9,6,5,6,5][j])
        g.append(ring(10 if j<=3 else 8,pt,wt('leg'+suf,'shin'+suf,q)));vs.append(dist)
    for i in start[:7]:
        w=P[i]
        if abs(w[0])>6:W[i]=wt('hips','leg'+suf,min(.92,.34+abs(w[0])*.004))
    loft(key,g,vs)
    key=sz('stocking'+suf,98,79)
    r=g[-1];u=0
    for j,(d,z,rx) in enumerate(([(14,198,28),(45,170,29),(54,158,36),(70,143,35),(105,115,29)]
                    if s<0 else [(14,198,28),(41,170,29),(69,153,24),(82,149,42),(99,132,43),(110,124,28),(120,117,39)])):
        rr=ring(8,lambda t,i:(s*(75+rx*sin(t)), -6-rx*1.04*cos(t),z+(4 if s<0 else 6)*sin(t+j*.68)),wt('shin'+suf,'foot'+suf,max(0,(131-z)/75)))
        strip(r,rr,key,u,d);r=rr;u=d
    # toe box and welt
    key=sz('shoe'+suf,245,118)
    g=[r];vs=[0]
    for j,(d,z,rx,front,back) in enumerate([(17,91,31,40,30),(34,124,53,67,56),(52,100,61,91,62),
                    (96,91,64,155,61),(134,63,75,188,63),(161,38,74,195,64),(174,27,79,201,68),(201,0,79,202,68)]):
        def pt(t,i):
            cy=(back-front)/2
            yy=cy-(back+front)*.5*ps(cos(t),.72)
            toe=max(0,cos(t))
            X=rx*ps(sin(t),.8)*(1+.072*cos(t))
            return (s*(77+X-.125*yy),yy,z+([0,12,9,8,5,1,0,0][j]*toe)-([1,0,9,18,10,0,0,0][j]*max(0,-cos(t))))
        g.append(ring(8 if j==0 else 12,pt,wt('shin'+suf,'foot'+suf,[.5,.71,.84,.92,1,1,1,1][j])))
        vs.append(d)
    loft(key,g,vs)
    a=g[-1];k=sz('sole'+suf,56,88)
    uv=[(sin(tau*i/12),-cos(tau*i/12)) for i in range(12)]
    for i in [0,1,2,3,4,5]:
        ids=[i,i+1,(11-i)%12,(-i)%12]
        for js in ((0,1,2),(0,2,3)):
            I=[ids[j] for j in js]
            if len(set(I))==3:F.append((k,[a[j] for j in I],[uv[j] for j in I]))
def arm(s,suf,hole):
    # X axis of each cross-section goes over the outside of the arm
    key=sz('sleeve'+suf,190,119)
    g=[hole];vs=[0]
    def local(d,w,f):
        return np.array([s*(140+.604*d+.797*w),-max(0,d-154)*.084-f,755-.797*d+.604*w])
    for j,(d,r,b,vv) in enumerate([(32,64,.48,54),(72,59,.74,101),(88,66,.85,118),
                    (107,63,.95,139),(118,52,.92,155),(129,64,.84,171),(149,64,.68,192),(161,54,.55,210)]):
        def pt(t,i):
            w=r*cos(t);f=r*1.04*sin(t)
            q=d+4*sin(t*2+.53*j+s)+5*sin(t+s)
            if j==0:
                w=w*.87+6;q+=19*max(0,-cos(t))
            if j in (2,3):w+=5
            if j>0:w+=max(-cos(t),0)**1.6*[0,14,14,14,13,16,17,14][j]
            return local(q,w,f)
        weights=wt('chest','arm'+suf,b) if d<110 else wt('fore'+suf,'arm'+suf,b)
        g.append(ring(8,pt,weights));vs.append(vv)
    loft(key,g,vs)
    key=sz('wrist'+suf,95,111)
    a=g[-1]
    u=0
    for j,(d,w,r,rr) in enumerate([(154,0,29,31),(187,0,30,32),(238,1,23,24),(293,1,20,21)]):
        weights=wt('arm'+suf,'fore'+suf,[.50,.82,1][j]) if j<3 else wt('fore'+suf,'hand'+suf,.29)
        b=ring(8,lambda t,i:local(d+3*sin(t+s),w+r*cos(t),rr*sin(t)),weights)
        strip(a,b,key,u,d-128);a=b;u=d-128
    hand(s,suf,a,local)
def hand(s,suf,r,local):
    key=sz('palm'+suf,98,65);g=[r];bone='hand'+suf
    # relaxed palm faces in and slightly forward
    def pt(d,w,f):
        return local(d,w*.88+f*.475,f*.88-w*.475)
    for i in range(8):
        t=tau*i/8;P[r[i]]=pt(293,19*cos(t),20*sin(t))
    for j,(d,w,c,rr) in enumerate([(312,23,1,27),(336,25,2,40),(362,20,0,41)]):
        g.append(ring(8,lambda t,i:pt(d+cos(2*t)*2,c+w*ps(cos(t),.8),rr*ps(sin(t),1.45)),bone if j else wt('fore'+suf,bone,.76)))
    loft(key,g,[0,20,46,75],[(1,1,2,1)])
    a=patch(g,1,1,2,1)
    # thumb
    k=sz('thumb'+suf,44,40)
    for j,(d,w,f,rad) in enumerate([(330,-19,53,15),(352,-34,61,13)]):
        b=ring(6,lambda t,i:pt(d-rad*sin(t+pi/6)*.76,w+rad*cos(t+pi/6),f+rad*.64*sin(t+pi/6)),bone)
        strip(a,b,k,j*30,(j+1)*30);a=b
    tip(a,pt(369,-42,57),k,60,76,bone)
    # web of four digits
    a=g[-1]
    ends=[a[2],v(pt(361,0,20),bone),v(pt(363,0,0),bone),v(pt(360,0,-20),bone),a[6]]
    for i in range(4):
     
        # four webs meet at the two long edges of the palm
        b=[a[(2-i)%8],a[(1-i)%8],ends[i+1],a[3+i],a[2+i],ends[i]]
        b=[n for h,n in enumerate(b) if n!=b[h-1]]
        f=30-20*i
        k=sz('digit'+suf+str(i),31,37)
        length=[52,59,54,41][i]
        # section order follows dorsal, outside, palm, inside
        for h,(d,w,r) in enumerate([(18,-1,11),(length-7,-11+4*s,9.8)]):
            rr=ring(4,lambda t,u:pt(362+d,w+12*cos(t-.52),f*(1+d*.0035)-r*sin(t-.52)),bone)
            strip(b,rr,k,h*.4,(h+1)*.4);b=rr
        tip(b,pt(365+length,-17+5*s,f*1.16),k,.8,1,bone)
def neck(r):
    # scarf with dipped folds and an offset knot
    g=[r];vs=[0]
    for j,(h,rx,ry,d,vv) in enumerate([(791,119,92,48,23),(804,130,110,50,48),(822,121,110,47,69),
                            (829,109,93,44,89),(846,118,104,42,109),(859,107,88,39,129),(840,45,44,7,171)]):
        def pt(t,i):
            offset=d*max(0,cos(t+.14))**4+.52*d*max(0,-cos(t))**2
            return (rx*sin(t),-ry*cos(t)-3,h-offset+6*sin(2*t+j*.38))
        g.append(ring(10 if j==6 else 16,pt,wt('chest','neck',[.1,.23,.29,.35,.46,.52,.68][j])));vs.append(vv)
    loft(sz('scarf',317,92),g,vs,[(1,2,2,3)])
    # form the binding and fork its end in two
    b=wt('neck','chest',.69)
    a=patch(g,1,2,2,3)
    # root winds around right/front from bottom left, then up
    gg=[a]
    for x,y,z,w,h in [(103,-117,799,42,39),(135,-117,799,40,37),(149,-117,799,27,29)]:
        gg.append(ring(10,lambda t,i:(x+w*.56*sin(t-.69),y+w*sin(t-.69),z-h*cos(t-.69)-w*.15*sin(t-.69)),b))
    loft(sz('knot',126,60),gg,[0,27,58,83])
    r=turn(gg[-1],1);center=v((150,-117,799),b)
    # separate tails about horizontal axis
    for side in (1,-1):
        a=turn(r,2 if side==1 else 7)[:6]+[center]
        key=sz('tail'+str(side),82,83)
        for j,(x,y,z,w,h) in enumerate(([(173,-115,837,22,28),(207,-100,857,18,31),(242,-84,852,13,19)]
                        if side==1 else [(176,-125,762,23,29),(221,-120,728,21,40),(259,-104,721,13,25)])):
            def pt(t,i):
                d=t-.2
                return (x-.36*h*sin(d),y+side*w*cos(d),z+side*h*sin(d))
            c=ring(6,pt,b);strip(a,c,key,j*34,(j+1)*34);a=c
        tip(a,(266,-76,837) if side==1 else (279,-96,693),key,102,130,b)
    r=g[-1]
    c=oval(865,40,42,12,wt('neck','head',.64),-6)
    strip(r,c,sz('neck',133,32),0,30)
    return c
def head(r):
    # radial sections biased to front of skull. Carve the upper lip, dimple,
    # nose and orbital hollows into the cheek volume.
    g=[r]
    data=[
    # chin height, half-width, base profile, temple, side height, nape height, rear depth
        (859,67,102,-19,873,878,59),
        (872,89,126,-15,890,891,85),
        (894,109,140,-13,909,905,105),
        (928,125,143,-10,934,928,119),
        (959,134,151,-8,963,950,128),
        (982,137,149,-7,987,975,136),
        (1000,139,147,-6,1006,998,143),
        (1017,140,146,-5,1023,1019,149),
        (1057,146,151,-3,1052,1040,155),
        (1092,149,155,-2,1071,1060,155),
        (1126,145,150,0,1090,1082,152)]
    prof=[
        (7,6,6,0,-2,0,0,0),
        (9,9,7,4,0,0,0,0),
        (0,2,4,1,0,0,0,0),
        (-11,-11,-3,2,0,4,1,0),
        (8,7,4,1,2,4,3,0),
        (19,13,6,5,4,0,0,0),
        (34,26,7,2,0,0,0,0),
        (24,14,1,-2,-1,0,0,0),
        (4,-2,-4,-3,0,3,0,0),
        (2,3,3,3,1,0,0,0),
        (0,0,0,0,0,0,0,0)]
    for j,(h,rx,depth,y0,side,back,ry) in enumerate(data):
        def pt(t,i):
            i=min(i,22-i)
            if i>7:
                a=(i-7)*pi/8
                return rx*cos(a),y0+ry*sin(a),mix(side,back,sin(a))
            co=[0,.152,.30,.475,.665,.834,.955,1][i]
            if j in (5,6,7) and i<3:co*=.85
            X=rx*co
            D=sqrt(max(0,1-co**2))**.83
            Y=y0-(depth+y0)*D-prof[j][i]
            Z=mix(h,side,co**2)
            if j==4:Z+=4*exp(-((X-61)/21)**2)
            if j==3:Z+=6*exp(-((X-62)/28)**2)
            if j==6:Z-=4*exp(-((X-16)/10)**2)
            if j==7:Z+=4*exp(-((X-40)/25)**2)
            return X,Y,Z
        loop=ring(22,pt)
        for i in range(12,22):P[loop[i]][0]*=-1
        g.append(loop)
    strip(g[0],g[1],sz('jaw',157,45),0,1)
    # split the face at the temples, allocate most of the paint to the features
    vs=[0,0,26,54,91,123,148,171,193,232,266,297]
    for j in range(1,len(data)):
        for i in range(-7,15):
            if any(y<=j<y+h and (i-x)%22<w for x,y,w,h,*_ in locks):continue
            if 3<=j<5 and i in [13,14,7,8]:continue
            a=g[j];b=g[j+1]
            k=sz('face',341,296) if i<7 else sz('nape',154,110)
            ids=[a[i],a[(i+1)%22],b[(i+1)%22],b[i]]
            uvs=[(i,vs[j]),(i+1,vs[j]),(i+1,vs[j+1]),(i,vs[j+1])]
            if i<0:ids=turn(ids,1);uvs=turn(uvs,1)
            for m in (1,2):F.append((k,[ids[0],ids[m],ids[m+1]],[uvs[0],uvs[m],uvs[m+1]]))
    for s in [-1,1]:
        key=sz('ear'+str(s),123,81)
        a=patch(g,7 if s==1 else -9,3,2,2)
        if s<0:a=turn(a[:1]+a[:0:-1],-2)
        # loops: base, outer rim, turned rim, concha
        for j,(x,y,z,w,h,lean) in enumerate([(166,13,938,29,45,.92),(170,-15,942,37,47,.49),(164,-32,942,35,39,.44),(164,-36,942,21,26,.42)]):
            def pt(t,i):
                t-=.65
                return (s*(x+w*sin(t)-6*cos(t)),y+w*lean*sin(t)+7*cos(t),z-h*cos(t))
            r=ring(10 if j in [1,2,3] else 8,pt)
            strip(a,r,key,j*30,j*30+30);a=r
        tip(a,(s*161,-19,942),key,120,149)
    # Two support arcs soften the bridge and tip without a separate nose shell
    for j in (6,7):
        for i in (-1,0,1):
            l,m=g[j][i],g[j+1][i]
            n=v((P[l]+P[m])*.5+[0,-(7 if i==0 else 4),0])
            for f,(name,ids,uv) in list(enumerate(F)):
                if l in ids and m in ids:
                    o=next(a for a in range(3) if ids[a] not in [l,m])
                    a,b,c=turn(ids,o);u,w,h=turn(uv,o)
                    th=tuple((np.array(w)+h)*.5)
                    F[f]=name,[a,b,n],[u,w,th]
                    F.append((name,[a,n,c],[u,th,h]))
    return g
# Walk along the scalp in sections. Each curl replaces a patch of skull.
locks=[
 (5,7,2,4,[(157,-86,1049,40),(167,-103,1008,31),(153,-103,984,19),(127,-117,960)]),
 (-7,7,2,4,[(-162,-90,1050,43),(-174,-112,1009,29),(-153,-121,983,20),(-118,-121,963)]),
 (7,6,2,4,[(178,58,1042,51),(211,81,1025,23),(223,66,984)]),
 (-9,6,2,4,[(-180,32,1019,40),(-217,40,1021,21),(-244,32,1054)]),
 (9,4,2,4,[(85,148,964,53),(113,154,918,22),(160,124,900)]),
 (-11,4,2,4,[(-72,157,960,55),(-95,144,914,22),(-130,108,873)]),
 (-2,11,3,1,[(-7,-177,1143,43),(-34,-196,1119,34),(-42,-198,1089,23),(-31,-192,1069,13),(-12,-183,1051)]),
 (-5,11,3,1,[(-92,-148,1148,41),(-121,-156,1124,34),(-126,-163,1092,21),(-108,-157,1060)]),
 (1,11,4,1,[(97,-153,1138,38),(139,-131,1124,26),(166,-94,1108)]),
 (5,11,3,1,[(183,0,1127,42),(217,6,1135,32),(239,10,1156,19),(246,14,1196)]),
 (-8,11,3,1,[(-186,4,1125,42),(-218,-8,1138,34),(-232,-12,1170,19),(-222,-14,1209)]),
 (8,10,3,2,[(121,146,1091,58),(147,159,1060,34),(194,139,1031)]),
 (-11,10,3,2,[(-123,157,1112,51),(-142,176,1074,29),(-187,147,1023)]),
 (-6,12,4,1,[(-100,-84,1199,44),(-137,-79,1210,33),(-162,-69,1233,20),(-169,-55,1270)]),
 (3,12,4,1,[(132,-47,1191,45),(158,-44,1216,24),(153,-43,1258)]),
 (8,12,5,1,[(24,171,1213,40),(72,187,1197,27),(117,194,1172)])]
def rotate(a,b):
    x,y,z=np.cross(a,b)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
    return np.eye(3)+k+k@k/(1+a@b+1e-12)
def curl(a,path,k,n=5):
    root=np.array([P[i] for i in a])
    pts=[root.mean(0)]+[np.array(p[:3],float) for p in path]
    r=root-pts[0]
    l=tau*np.arange(len(r))[:,None]/len(r)
    u=unit((r*np.cos(l)).sum(0));d=unit(np.cross(u,(r*np.sin(l)).sum(0)))
    tang=[unit(y-x) for x,y in zip(pts,pts[1:])]
    ln=0
    for j,p in enumerate(pts[1:-1]):
        t=unit(tang[j]+tang[j+1])
        if j==0:t=unit(.42*d+.58*t)
        u=rotate(d,t)@u;d=t
        y=np.cross(d,u)
        rad=path[j][3]
        b=ring(n,lambda th,i:p+rad*(cos(th)*u+sin(th)*y))
        m=ln+np.linalg.norm(pts[j]-p)
        strip(a,b,k,ln,m,seam=0);ln=m;a=b
    tip(a,pts[-1],k,ln,ln+np.linalg.norm(pts[-2]-pts[-1]),seam=0)
def hair(g):
    for j,(h,w,d) in enumerate([(1156,164,166),(1182,115,122)]):
        def pt(t,i):
            i=i if i<12 else i-22
            t=(i*pi/14 if abs(i)<=7 else copysign(pi/2+(abs(i)-7)*pi/8,i))
            return w*sin(t),-d*cos(t)+12,h-32*sin(t)**2+9*sin(3*t+j)
        g.append(ring(22,pt))
        cut=[i%22 for x,y,n,m,path in locks if y<=j+11<y+m for i in range(x,x+n)]
        strip(g[-2],g[-1],sz('cap',223,52),j,j+1,cut)
    for j,(x,y,w,h,path) in enumerate(locks):
        curl(patch(g,x,y,w,h),path,sz('curl'+str(j),103,76),6 if j in (0,1,6,7,9,10) else 5)
    # top cowlick
    r=g[-1]
    rr=oval(1195,76,82,10,'head',6)
    strip(r,rr,'cap',2,3)
    curl(rr,[(18,-7,1218,38),(3,-9,1247,32),(-23,-11,1256,25),(-56,-12,1255,15),(-86,-12,1239)],sz('curl16',131,81),7)
def folded(name,xy,tri,coords,bone,res):
    # two painted folded faces, and the closed thickness of the fold
    wall=[]
    for side in [-1,1]:
        key=sz(name+str(side),*res)
        q=[v(coords(i,x,y,side),bone) for i,(x,y) in enumerate(xy)]
        wall.append(q)
        for ids in tri:
            F.append((key,[q[j] for j in ids],[xy[j] for j in ids]))
    strip(*wall,sz(name+'edge',int(res[0]*1.78),14),0,1,seam=0)
def birds():
    # beak, neck, raised wing and tail
    xy=[(325,70),(350,53),(376,82),(401,54),(449,27),(431,103),(402,117),(416,135),(370,124),(356,116),(348,69)]
    triangles=[(0,1,10),(1,2,10),(10,2,9),(9,2,8),(8,2,3),(8,3,4),(8,4,5),(8,5,6),(8,6,7)]
    def pos(i,u,t,s):
        x=(u-287)*1.28;z=1280-(t-11)*1.28
        y=-188.55+.45*(x-80)+.23*(z-1141)
        y+=[0,4,0,6,12,-29,-18,1,-11,0,-5][i]
        return x,y+8*s,z
    folded('stamp',xy,triangles,pos,'head',(119,110))
    for j in range(2):
        xy=[(0,12),(30,22),(47,0),(43,46),(20,45)]
        def pt(i,u,t,s):
            x=-12-u if not j else -121+u
            z=501-t if not j else 516-t
            y=(98.5 if not j else 90)-(abs(x)-60)*(.37 if abs(x)>60 else -.1)
            return (x+(0 if j==0 else 1),y+s*6+(46-t)*(.52 if j else .28)+[6,1,8,0,0][i],z)
        folded('letter'+str(j)+'_',xy,[(0,1,4),(1,3,4),(1,2,3)],pt,wt('hips','spine',.07),(47,49))
def arrange():
    # split by connected UV edges, even where the small locks interrupt a chart
    from collections import defaultdict
    edges={};adj=defaultdict(list)
    for i,(k,f,u) in enumerate(F):
        for j in range(3):
            e=tuple(sorted([(f[t],u[t]) for t in (j-1,j)]))
            if (k,e) in edges:
                l=edges[k,e];adj[l].append(i);adj[i].append(l)
            else:edges[k,e]=i
    pieces=[];seen=set()
    for i,(k,f,u) in enumerate(F):
        if i in seen:continue
        ids=[i];seen.add(i)
        for m in ids:
            for j in adj[m]:
                if j not in seen:seen.add(j);ids.append(j)
        coords=np.array([F[j][2] for j in ids],float)
        lo=coords.min((0,1));size=coords.max((0,1))-lo
        assert (size>0).all()
        pieces.append((k,ids,(coords-lo)/size,size))
    canvas=1024
    def pack(scale):
        dims=[]
        for i,(k,ids,uv,size) in enumerate(pieces):
            w,h=charts[k]
            if k=='cap':w*=size[0];h*=size[1]/3
            w,h=max(12,round(w*scale)),max(12,round(h*scale))
            dims.append((max(w,h),min(w,h),w,h,i))
        free=[(0,0,canvas,canvas)]
        result=[]
        for _,_,w,h,i in sorted(dims,reverse=True):
            options=[]
            for x,y,a,b in free:
                for turn,dx,dy in [(False,w+10,h+10),(True,h+10,w+10)]:
                    if dx<=a and dy<=b:
                        options.append((min(a-dx,b-dy),max(a-dx,b-dy),x,y,turn,dx,dy))
            if not options:return
            _,_,x,y,t,dx,dy=min(options)
            result.append((i,x+5,y+5,dx-10,dy-10,t))
            l=[]
            for p,q,a,b in free:
                if p>=x+dx or q>=y+dy or p+a<=x or q+b<=y:
                    l.append((p,q,a,b));continue
                if p<x:l.append((p,q,x-p,b))
                if q<y:l.append((p,q,a,y-q))
                if p+a>x+dx:l.append((x+dx,q,p+a-x-dx,b))
                if q+b>y+dy:l.append((p,y+dy,a,q+b-y-dy))
            free=[r for r in set(l) if not any(r!=s and r[0]>=s[0] and r[1]>=s[1] and r[0]+r[2]<=s[0]+s[2] and r[1]+r[3]<=s[1]+s[3] for s in l)]
        return result
    for factor in range(118,79,-1):
        result=pack(factor/100)
        if result:break
    assert result
    out=np.zeros((len(F),3,2));boxes=[]
    for i,x,y,w,h,t in result:
        k,ids,uv,size=pieces[i]
        if t:uv=uv[...,::-1]
        out[ids]=uv*[w,h]+[x,y]
        boxes.append((np.array([x,y]),np.array([x+w,y+h])))
    gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(boxes) for c,d in boxes[:i])
    print(len(pieces),'UV pieces',factor,'%',gap,'pixels apart')
    assert gap>=8
    return out
def build(arm):
    hair(head(neck(trunk())));birds()
    old=sorted(set(j for k,f,u in F for j in f))
    lookup={j:i for i,j in enumerate(old)}
    top=max(old,key=lambda i:P[i][2]);P[top][2]=1280
    vs=np.array([P[i] for i in old])*.001
    fs=[[lookup[j] for j in f] for k,f,u in F]
    # Regularize the tight inside bends of the locks
    edges=np.unique(np.sort(np.array([[i,j] for f in fs for i,j in zip(f,f[1:]+f[:1])]),axis=1),axis=0)
    i,j=edges.T
    for _ in range(10):
        d=vs[i]-vs[j];L=np.linalg.norm(d,axis=1)
        push=d*np.maximum(.01012/L-1,0)[:,None]*.48
        np.add.at(vs,i,push);np.add.at(vs,j,-push)
    print('smallest edge mm',round(L.min()*1000,3))
    uv=arrange()
    me=bpy.data.meshes.new('body');me.from_pydata(vs,[],fs)
    body=bpy.data.objects.new('body',me);bpy.context.scene.collection.objects.link(body)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    print('Manifold; volume',bm.calc_volume(signed=True))
    bm.to_mesh(me);bm.free()
    me.uv_layers.new(name='Paint')
    lab=me.attributes.new('cloth','INT','FACE')
    info=[]
    for i,p in enumerate(me.polygons):
        assert sorted(p.vertices)==sorted(fs[i])
        ind=[fs[i].index(j) for j in p.vertices]
        lab.data[i].value=list(charts).index(F[i][0])
        info.append([F[i][2][j] for j in ind])
        p.use_smooth=True
        for l,j in zip(p.loop_indices,ind):
            me.uv_layers.active.data[l].uv=(uv[i,j,0]/1024,1-uv[i,j,1]/1024)
    for b in arm.data.bones:body.vertex_groups.new(name=b.name)
    for j,i in enumerate(old):
        for name,w in W[i].items():
            if w>0:body.vertex_groups[name].add([j],w,'REPLACE')
    me.update()
    return body,np.array(info)
def attitude(body):
    # A small eager chin lift and sideways tilt around the unchanged head joint.
    from mathutils import Matrix
    pivot=Vector((0,-.008,.8584))
    turn=Matrix.Rotation(-.052,3,'Y') @ Matrix.Rotation(-.047,3,'X')
    idx=body.vertex_groups['head'].index
    verts=[v for v in body.data.vertices if any(g.group==idx and g.weight>.99 for g in v.groups)]
    for v in verts:v.co=pivot+turn@(v.co-pivot)
    dz=1.28-max(v.co.z for v in verts)
    for v in verts:v.co.z+=dz
    body.data.update()
