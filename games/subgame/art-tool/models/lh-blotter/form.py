"""Control cages for the porcelain automaton and the ink rocker. Dimensions in mm."""
import numpy as np
from math import pi,sin,cos,sqrt,atan2
from collections import defaultdict
V=[];W=[]; F=[];charts={}; lookup={}
def pt(p,w):
    key=tuple(np.round(p,4))
    if key not in lookup:
        lookup[key]=len(V)
        V.append(np.asarray(p,dtype=float))
        W.append({w:1.0} if isinstance(w,str) else dict(w))
    return lookup[key]
def row(points,w):return [pt(p,w) for p in points]
def makechart(name,w,h):
    charts[name]=(w,h)
    return name
def polygon(ch,mat,ix,uv):
    assert len(set(ix))==len(ix), (ch,ix)
    F.append((ch,mat,ix,np.asarray(uv,dtype=float)))
def dist(a,b):return np.linalg.norm(V[a]-V[b])
def lengths(path):
    return np.cumsum([0]+[dist(a,b) for a,b in zip(path,path[1:])])
def norm(u):
    return np.asarray(u)/u[-1]
def grid(name,rows,size,tag,closed=False,holes=[],u=None,v=None):
    # Rectangular chart around a band, with apertures for socketed details.
    makechart(name,*size)
    if closed:rows=[r+r[:1] for r in rows]
    if u is None:u=norm(np.mean([lengths(l) for l in rows],axis=0))
    if v is None:v=norm(np.mean([lengths(l) for l in zip(*rows)],axis=0))
    for i in range(len(rows)-1):
        for j in range(len(rows[0])-1):
            if any(x<=j<X and y<=i<Y for x,y,X,Y in holes):continue
            xy=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
            polygon(name,tag(i,j) if callable(tag) else tag,[rows[a][b] for a,b in xy],[(u[b],v[a]) for a,b in xy])
    def edge(x,y,X,Y):
        return rows[y][x:X]+[r[X] for r in rows[y:Y]]+rows[Y][X:x:-1]+[r[x] for r in rows[Y:y:-1]]
    return [edge(*h) for h in holes]
def project(name,size,rings,tag,func,end=True,start=None):
    makechart(name,*size)
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(len(a)):
            ix=[a[j-1],a[j],b[j],b[j-1]]
            polygon(name,tag(i,j) if callable(tag) else tag,ix,[func(V[k]) for k in ix])
    if end:
        a=rings[-1]
        t=tag(len(rings)-1,0) if callable(tag) else tag
        if start is None:polygon(name,t,a,[func(V[k]) for k in a])
        else:
            for j in range(len(a)):
                ix=[a[j-1],a[j],start];polygon(name,t,ix,[func(V[k]) for k in ix])
def anglepath(edge,center,A,B,start=None):
    dots=[V[k]-center for k in edge]
    t=np.unwrap([atan2(d@B,d@A) for d in dots])
    step=np.sign(t[-1]-t[0])*2*pi/len(edge)
    p=np.arange(len(edge))*step
    return p+(np.mean(t-p) if start is None else start)
def circular(edge,center,A,B,profile,w):
    center,A,B=map(np.array,(center,A,B))
    D=np.cross(A,B)
    t=anglepath(edge,center,A,B)
    rings=[row([center+A*(r*cos(a))+B*(r*sin(a))+D*h for a in t],w if not callable(w) else w(i)) for i,(h,r) in enumerate(profile)]
    return rings
def rect(rx,rz,r,mid=1):
    # clockwise from bottom edge at left
    a=[]
    for i in range(4):
        xx=[-1,-1,1,1][i];zz=[-1,1,1,-1][i]
        for t in np.linspace(-pi/2-i*pi/2,-pi-i*pi/2,4):
            a.append((xx*(rx-r)+r*cos(t),zz*(rz-r)+r*sin(t)))
        if i%2==0:a.append((xx*rx,0))
        else:a.extend([(x*(1 if i==1 else -1),zz*rz) for x in np.linspace(-rx+r,rx-r,mid+2)[1:-1]])
    return a
def head():
    H='head'
    def bezel(y,x,z,r):
        return row([(a,y,1260+b) for a,b in rect(x,z,r)],H)
    # corners 0..3,5..8,10..13,15..18; center edges 4 9 14 19
    band=[bezel(*p) for p in [(88,275,204,87),(167,281,210,91),(311,281,210,91),(394,274,203,85)]]
    face=[band[0]]+[bezel(*p) for p in [(48,262,191,77),(24,238,166,62),(21,220,148,47),(32,210,139,42),(14,197,128,38),(0,154,98,40)]]
    project('face',(318,245),face,lambda i,j:'china' if i<3 else 'gasket' if i==3 else 'screen',lambda p:(.5+p[0]/554,.5+(p[2]-1260)/412),start=pt((0,-6,1260),H))
    back=[band[-1]]+[bezel(*p) for p in [(433,255,184,68),(451,222,152,45),(457,163,109,29)]]
    project('back',(244,187),back,'rearhead',lambda p:(.5+p[0]/550,.5+(p[2]-1260)/408),start=pt((0,460,1260),H))
    lh,top,rh,btm=grid('casing',band,(576,111),'casing',True,[(3,0,5,3),(8,0,10,3),(13,0,15,3),(18,0,20,3)])
    for s,edge in [(-1,lh),(1,rh)]:
        C=np.array([s*281,239,1260]);A=np.array([0,s,0]);B=np.array([0,0,1])
        rs=circular(edge,C,A,B,[(1,110),(3,97),(41,94),(65,82),(77,58)],H)
        # radial projections include the surrounding socket. Project outer boundaries along their flat side.
        project('socket'+str(s),(108,92),[edge]+rs[:2],'casing',lambda p:((p[1]-86)/310,(p[2]-1136)/248),False)
        grid('earrim'+str(s),rs[1:4],(188,30),'gold',True)
        project('ear'+str(s),(84,84),rs[3:],'ear',lambda p:(.5+(p[1]-239)/166,.5+(p[2]-1260)/166),start=pt((s*360,239,1260),H))
    C=[0,240,1470]
    mast=circular(top,C,[1,0,0],[0,1,0],[(0,56),(21,43),(26,19),(155,17.5),(171,26),(214,55),(247,27)],H)
    project('roof',(143,110),[top,mast[0]],'casing',lambda p:(.5+p[0]/380,(p[1]-86)/310),False)
    grid('mast',mast[:4],(74,72),'chrome',True)
    grid('jewel',mast[3:],(95,48),'ruby',True)
    project('tip',(38,38),mast[-1:],'ruby',lambda p:(.5+p[0]/54,.5+(p[1]-240)/54),start=pt((0,240,1734.86328125),H))
    def neckw(i):return {'head':[1,.8,.26,0][i],'body':[0,.2,.74,1][i]}
    neck=circular(btm,[0,248,1050],[1,0,0],[0,-1,0],[(0,110),(12,94),(47,92),(58,98)],neckw)
    project('chin',(107,85),[btm,neck[0]],'casing',lambda p:(.5+p[0]/380,(p[1]-86)/310),False)
    grid('neck',neck,(176,30),'neck',True)
    return neck[-1]
def torso(neck):
    # 4 quarter-circle corners with 3 points each plus central edge points
    def ring(z,w,h,r,weight):
        ar=[]
        for i,(xx,yy) in enumerate([(-1,-1),(-1,1),(1,1),(1,-1)]):
            for t in np.linspace(-pi/2-i*pi/2,-pi-i*pi/2,3):
                ar.append((xx*(w-r)+r*cos(t),244+yy*(h-r)+r*sin(t),z))
            ar.append((xx*w,244,z) if i%2==0 else (0,244+yy*h,z))
        return row(ar,weight)
    B='body'
    r=[ring(*p) for p in [(558,150,116,53,{'cart':.86,'body':.14}),(598,166,135,55,{'cart':.35,'body':.65}),(614,196,151,58,B),(652,212,163,65,B),(792,218,169,66,B),(896,220,171,62,B),(949,211,164,60,B),(982,186,143,52,B),(992,150,120,42,B)]]
    left,right=grid('coat',r,(403,148),lambda i,j:'neck' if i<2 else 'coat',True,[(2,4,4,7),(10,4,12,7)])
    # join loops using perimeter in polar order
    join('collar',(97,80),r[-1],neck,'coat',lambda v:(.5+v[0]/306,.5+(v[1]-244)/245))
    for s,edge in [(-1,left),(1,right)]:arm(s,edge)
    return r[0]
def join(name,size,a,b,mat,fun):
    makechart(name,*size)
    # convex, approximately concentric rings
    def order(r):
        uv=[np.array(fun(V[i]))-.5 for i in r]
        d=sorted([(atan2(y,x),i) for i,(x,y) in zip(r,uv)])
        return [(d[-1][0]-2*pi,d[-1][1])]+d
    A=order(a);B=order(b);i=j=0
    while i<len(a) or j<len(b):
        if j==len(b) or (i<len(a) and A[i+1][0]<B[j+1][0]):
            ix=[A[i][1],A[i+1][1],B[j][1]];i+=1
        else:
            ix=[A[i][1],B[j+1][1],B[j][1]];j+=1
        polygon(name,mat,ix,[fun(V[k]) for k in ix])
def arm(s,edge):
    bone='armR' if s>0 else 'armL'
    # Flexible bellows at shoulder, tubing tapers and follows a double curve down to the grip
    # Arm influence falls towards the grips to keep them clear of the head during cheer.
    origin=np.array([s*220,217,890]);A=np.array([0,s,0]);B=np.array([0,0,1])
    t=anglepath(edge,origin,A,B)
    rs=[edge]
    for x,y,z,r,rot,lift,f in [(221,216,888,73,0,0,.08),(243,210,891,70,-9,-4,.37),(270,200,889,58,-27,-13,.77),(294,168,870,51,-51,-24,1),(315,106,832,48,-70,-25,1),(336,37,801,51,-81,-12,1),(334,-7,794,53,-105,0,1),(312,-50,796,49,-123,4,1),(262,-103,812,47,-136,12,1),(252,-111,818,49,-139,11,1),(243,-121,818,50,-141,13,1)]:
        c=np.array([s*x,y,z]);d=rot*pi/180;g=lift*pi/180
        a=np.array([-sin(d),s*cos(d),0]);b=np.array([-s*cos(d)*sin(g),-sin(d)*sin(g),cos(g)])
        aw,cw=[(.06,0),(.24,0),(.29,0),(.33,.03),(.31,.24),(.26,.53),(.24,.65),(.22,.76),(.19,.81),(.18,.82),(.17,.83)][len(rs)-1]
        rs.append(row([c+r*(cos(u)*a+sin(u)*b) for u in t],{bone:aw,'cart':cw,'body':1-aw-cw}))
    grid('sleeve'+str(s),rs,(116,175),lambda i,j:'coat' if i==0 else 'arm' if i<10 else 'gauntlet',True)
    hand(s,rs[-1],bone)
def hand(s,base,bone):
    # Curved mitt with thumb web along the slant of the rim.
    B=np.array([0,-.577,.817]);D=np.array([0,-.817,-.577])
    rs=[]
    section=[(52,37),(78,44),(96,26),(96,0),(79,-23),(64,-53),(33,-91),(-12,-110),(-49,-92),(-59,-43),(-39,-32),(14,-27),(53,-19),(58,10)]
    for i,t in enumerate([-68,-53,-18,24,57,73]):
        p=[]
        for j,(dx,d) in enumerate(section):
            if j in (8,9):
                dx += [25,22,10,-1,-8,-9][i]
                d += [0,0,0,0,1,1][i]
            if i in (0,5):
                dx,d=([(62,24),(76,27),(86,13),(84,-1),(76,-21),(51,-47),(26,-74),(-13,-95),(-33,-77),(-44,-51),(-28,-43),(12,-45),(49,-29),(62,-6)])[j]
            x=s*(sqrt(145**2-t*t)+dx)
            p.append(np.array([x,-200,821])+D*d+B*t)
        rs.append(row(p,{bone:.155,'cart':.845}))
    edge,=grid('glove'+str(s),rs,(184,72),'glove',True,[(3,1,6,3)])
    for i in (0,5):
        name=makechart('palm'+str(s)+str(i),39,51)
        for idx in [(0,1,2,13),(2,3,12,13),(3,4,5,12),(5,6,11,12),(6,7,10,11),(7,8,9,10)]:
            ix=[rs[i][k] for k in idx]
            polygon(name,'glove',ix,[(.5+(abs(V[k][0])-139)/160,.5+(V[k]-[0,-200,821])@D/220) for k in ix])
    link('wrist'+str(s),base,edge,'gauntlet',(125,20))
def link(name,a,b,mat,size):
    alts=[c[i:]+c[:i] for c in (b,b[::-1]) for i in range(len(b))]
    best=min(alts,key=lambda c:sum(dist(x,y)**2 for x,y in zip(a,c)))
    grid(name,[a,best],size,mat,True)
def kart(foot):
    # y,z at middle and at tangent on side, width at side
    prof=[
    (-811,365,-775,365,349),(-908,402,-804,395,359),(-919.921875,476,-817,449,362),(-898,518,-808,481,362),
    (-858,550,-794,504,363),(-818,594,-755,537,366),(-746,654,-697,579,367),(-636,687,-621,600,365),
    (-435,711,-440,622,363),(-319,715,-324,633,361),(-212,692,-233,636,360),(-139,685,-175,619,359),
    (-91,650,-120,581,358),(-47,573,-67,523,357),(23,541,20,488,356),(237,541,237,492,357),
    (451,541,460,499,360),(491,590,502,539,362),(525,746,555,704,364),(555,850,595,797,366),
    (610,889,626,824,366),(704,894,680,827,366),(760,863,707,804,366),(777,807,720,784,366),
    (778,687,716,673,365),(751,423,683,430,361),(720,365,663,365,351)]
    def cross(i,y,z,Y,Z,w):
        f=np.array([0,.011,.05,.14,.32,.61,1])
        xx=[0,78,161,259,w-50,w-14,w]
        if i in (1,2,3):f=np.array([0,.01,.025,.075,.40,.67,1])
        if i in (14,15,16):f=np.array([0,0,0,0,.22,.55,1])
        line=[(a,y+(Y-y)*b,z+(Z-z)*b) for a,b in zip(xx,f)]
        if i in (11,12):line=[(x,y-(1-(x/160)**2)*42,z-(1-(x/160)**2)*33) if x<160 else (x,y,z) for x,y,z in line]
        return row([(-x,y,z) for x,y,z in line[:0:-1]]+line,'cart')
    r=[cross(i,*p) for i,p in enumerate(prof)]
    # top, rolled ends and dashboard are one continuous ribbon
    le,re,socket=grid('bonnet',r[:11],(285,264),'hood',False,[(1,4,4,7),(8,4,11,7),(5,8,7,10)])
    seat,=grid('well',r[10:21],(212,276),'well',False,[(3,4,9,6)])
    grid('stern',r[20:],(280,211),'stern')
    join('seat',(133,119),seat,foot,'seat',lambda p:(.5+p[0]/520,.5+(p[1]-237)/430))
    for s,ed in [(-1,le),(1,re)]:
        # concentric bezel, brass rim, convex lens
        A=np.array([1,.12*s,-.13*s]);A/=np.linalg.norm(A)
        B=np.array([0,.71,.71]); B-=A*(A@B);B/=np.linalg.norm(B)
        C=np.array([s*255,-766,610])
        lamp=circular(ed,C,A,B,[(6,90),(22,74),(37,57)],'cart')
        project('light'+str(s),(100,99),[ed]+lamp[:2],lambda i,j:['hood','brass'][i],lambda p:(.5+(p-C)@A/235,.5+(p-C)@B/367),False)
        project('lens'+str(s),(64,64),lamp[1:],'lamp',lambda p:(.5+(p-C)@A/149,.5+(p-C)@B/149),start=pt(C+np.cross(A,B)*47,'cart'))
    # broad flanks
    sides=[]
    for s in [-1,1]:
        line=[q[0 if s<0 else -1] for q in r]
        lower=row([(s*x,y,365) for x,y in [(356,-705),(357,-530),(357,-280),(357,0),(357,280),(357,492),(355,603)]],'cart')
        sides.append([line[0]]+lower+[line[-1]])
        name=makechart('flank'+str(s),405,142)
        def sideface(ix):
            polygon(name,'side',ix,[((V[k][1]+823)/1560,(V[k][2]-364)/464) for k in ix])
        pairs=[(0,0),(2,1),(4,1),(6,1),(7,2),(8,2),(9,3),(11,3),(13,4),(14,4),(15,5),(16,5),(17,6),(25,7),(26,7)]
        sl=sides[-1]
        # stitch the lower sill to the rim
        for (m,n),(u,v) in zip(pairs,pairs[1:]):
            if m==17:
                sideface([line[17],line[25],sl[7],sl[6]])
                continue
            a=[line[m],line[m+1]]
            if v!=n and line[m+1]!=sl[v]:a.append(sl[v])
            if line[m]!=sl[n]:a.append(sl[n])
            sideface(a)
            for j in range(m+1,u):sideface([line[j],line[j+1],sl[v]])
        for a,b in [(17,25),(18,24),(19,23),(20,22)]:
            ix=list(dict.fromkeys([line[a],line[a+1],line[b-1],line[b]]))
            sideface(ix)
    border=r[0][:-1]+sides[1][:-1]+r[-1][:0:-1]+sides[0][:0:-1]
    base(border)
    wheel(socket)
def base(border):
    # One closed pad below the shell, the chrome ends flare out into the bumpers
    def foot(t,z):
        arc=[]
        for i,s in enumerate([-1,1]):
            for x,y,dx,dy in [(-426,684,-28,-15),(-448,717,-27,-6),(-490,758,-24,6),(-509.765625,787,-25,0),(-502,831,-23,-15),(-467,859.86328125,-7,-26),(-270,859.86328125,0,-20),(0,859.86328125,0,-17),(270,859.86328125,0,-20),(467,859.86328125, -7,-26),(502,831,-23,-15),(509.765625,787,-25,0),(490,758,-24,6),(448,717,-27,-6),(426,684,-28,-15),(426,0,-28,0)]:
                arc.append((-s*(x+t*dx*np.sign(x)),s*(y+t*dy),z))
        return row(arc,'cart')
    rings=[foot(t,z) for t,z in [(.85,229.98046875),(0,254),(0,340),(.85,365)]]
    grid('pad',rings,(716,39),'pad',True)
    fun=lambda p:(.5+p[0]/1022,.5+p[1]/1722)
    arc=rings[-1]
    name=makechart('ledge',105,175)
    # Explicitly fan out to the bumper ears
    for k in (0,1):
        a=[arc[(i+16*k)%32] for i in range(17)]
        b=[border[(i+20*k)%40] for i in range(21)]
        ids=[0,0,0,0,0,1,3,6,9,11,12,12,12,12,12,16,20]
        if k:ids=[0,0,1,1,2,3,4,6,8,9,10,11,11,12,12,16,20]
        ids[-1]=20
        ids[0]=0
        # close each straight side against an intermediate bottom-rail point
        for i in range(16):
            m,n=ids[i:i+2]
            mid=(m+n+1)//2
            for j in range(m,n):
                ix=[b[j],b[j+1],a[i if j<mid else i+1]]
                polygon(name,'pad',ix,[fun(V[l]) for l in ix])
            ix=[a[i],a[i+1],b[mid]]
            polygon(name,'pad',ix,[fun(V[l]) for l in ix])
    makechart('sole',97,146)
    for k in (0,16):
        for i in range(3):
            ix=list(dict.fromkeys(rings[0][j+k] for j in [i,i+1,13-i,14-i]))
            polygon('sole','under',ix,[fun(V[l]) for l in ix])
        v=pt((0,804*(1 if k else -1),229.98046875),'cart')
        for i in range(3,12):
            ix=[v,rings[0][i+k],rings[0][(i+1 if i<11 else 3)+k]]
            polygon('sole','under',ix,[fun(V[l]) for l in ix])
    for a in [(0,14,15,31),(31,15,16,30)]:
        ix=[rings[0][j] for j in a]
        polygon('sole','under',ix,[fun(V[l]) for l in ix])
def wheel(socket):
    # Steering plane matches the old column and rake
    O=np.array([0,-200,821]);A=np.array([1,0,0]); B=np.array([0,-.577,.817]);C=np.cross(A,B)
    col=circular(socket,O,A,B,[(173,36),(150,29),(40,29),(20,43),(-21,44),(-33,34)],'cart')
    for j,r in enumerate(col):
        t=pi/8
        for k in r:
            a,b=(V[k]-O)@A,(V[k]-O)@B
            V[k]+=A*(a*(cos(t)-1)-b*sin(t))+B*(a*sin(t)+b*(cos(t)-1))
    project('dash',(70,69),[socket,col[0]],'well',lambda p:(.5+p[0]/162,.5+(p[1]+320)/235),False)
    sp=grid('column',col,(96,90),'column',True,[(i,3,i+1,4) for i in (0,4,2)])
    project('hub',(39,39),col[-1:],'column',lambda p:(.5+p[0]/70,.5+(p-O)@B/70),start=pt(O-35*C,'cart'))
    r=[]
    for t in np.linspace(0,2*pi,20,endpoint=False)+pi/20:
        d=A*cos(t)+B*sin(t)
        r.append(row([O+d*(145+24*cos(u))+C*(24*sin(u)) for u in np.linspace(0,2*pi,6,endpoint=False)],'cart'))
    r=r[2:]+r[:2]
    outs=grid('wheel',r+[r[0]],(62,291),'wheel',True,[(2,i,4,i+1) for i in (5,12,19)])
    for i,(x,y) in enumerate(zip(sp,outs)):
        # four corners at hub to six around the inside of the rim
        z=[y[j] for j in (0,2,3,5)]
        arrs=[c[j:]+c[:j] for c in (x,x[::-1]) for j in range(4)]
        a=min(arrs,key=lambda c:sum(dist(i,j)**2 for i,j in zip(c,z)))
        name=makechart('spoke'+str(i),62,37)
        for j,(m,n) in enumerate([(0,2),(2,3),(3,5),(5,6)]):
            ix=[a[j]]+[y[k%6] for k in range(m,n+1)]+[a[(j+1)%4]]
            uv=[(m/6,0)]+[(k/6,1) for k in range(m,n+1)]+[(n/6,0)]
            if n-m==2:
                for face in [(0,1,2),(0,2,4),(2,3,4)]:
                    polygon(name,'wheel',[ix[k] for k in face],[uv[k] for k in face])
            else:polygon(name,'wheel',ix,uv)
def shape():
    kart(torso(head()))
    print(len(V),'points',sum(len(a)-2 for c,m,a,u in F),'triangles',sum(w*h for w,h in charts.values()),'raw texels')
    for name in charts:
        arr=np.concatenate([u for c,m,a,u in F if name==c])
        if arr.min()<-1e-5 or arr.max()>1.00001:print('uv range',name,arr.min(),arr.max())
        lo=arr.min(0);hi=arr.max(0)
        for c,m,a,u in F:
            if name==c:
                u[:]=(u-lo)/(hi-lo)
                # Leave a gutter between the porcelain opening and luminous screen.
                if m=='screen':u[:]=(u-.5)*[.887,.838]+.5
