"""Full scale patterns. Dimensions are in the unpitched roof frame.
All the maps below are windows on the supplied colour plate, in JPEG pixels.
"""
from math import sin,cos,radians
from collections import defaultdict, Counter
import numpy as np
from pathlib import Path
import json,struct
V=np.array

# x,y,width,height,rotation. The window is inset in an individual stone.
rocks=[
(22,681,115,105,4),(286,687,111,95,-4),(176,702,89,86,3),
(431,58,109,63,0),(571,69,125,54,1),(728,61,96,62,-2),
(434,143,82,55,1),(536,142,97,55,0),(655,148,121,49,1),
(437,222,109,51,0),(568,222,115,49,-1),(706,220,112,53,0),
(430,298,74,47,2),(522,298,96,45,-2),(636,296,85,48,0),(748,296,76,47,0),
(10,690,130,95,-6),(288,674,110,111,2),(198,688,80,90,5),
(467,470,92,92,-4),(733,472,111,103,0),(594,476,108,94,2),
(591,365,96,45,2),(437,371,106,40,0),(718,372,92,38,-2),
(874,307,60,39,0),(852,243,148,39,0),
(68,612,119,34,0),(202,610,144,37,0)]
def r(i,angle=0):return (*rocks[i][:4],rocks[i][4]+angle)
DARK=(552,424,170,21,0)
INK=(460,429,95,14,0)
SHALE=(43,776,166,23,0)
TAR=(574,381,240,33,0)
WOOD=(63,610,290,38,0)
WANE=(147,631,155,15,0)
LIP=(437,16,88,18,0)
RIMS=[(584,357,102,13,0), (430,289,71,9,0), (62,792,104,14,0),
      (729,221,85,13,0), (587,388,92,14,0), (443,219,88,12,0), (684,136,85,10,0)]
def norm(x):return x/max(np.linalg.norm(x),1e-14)
def normal(poly):
    p=V(poly,float)
    return norm(np.cross(p[1]-p[0],p[2]-p[0]))
def uvfit(points,rect,axis=None):
    x,y,w,h,ang=rect
    p=V(points,float)
    v=p-p.mean(0)
    n=norm(np.cross(v,np.roll(v,-1,axis=0)).sum(0))
    if axis is None:
        d=np.roll(p,-1,axis=0)-p
        axis=d[np.argmax((d*d).sum(1))]
    elif isinstance(axis,str):axis=V(dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))[axis],float)
    ex=norm(np.cross(np.cross(n,axis),n))
    ey=np.cross(ex,n)
    a=radians(ang)
    q=v@V([cos(a)*ex-sin(a)*ey, sin(a)*ex+cos(a)*ey]).T
    q-=(q.min(0)+q.max(0))/2
    q*=np.min(V([w,h])/np.maximum(np.ptp(q,axis=0),1e-9))
    return q+[x+w/2,y+h/2]

class Skin:
    def __init__(self):
        self.tri=[]
        self.part='stone'
    def face(self,poly,rect=DARK,axis=None,uv=None,diag=0):
        poly=[tuple(np.round(p,7)) for p in poly]
        if len(poly)<3:return
        if uv is None:uv=uvfit(poly,rect,axis)
        uv=list(uv)
        poly=poly[diag:]+poly[:diag]
        uv=uv[diag:]+uv[:diag]
        for i in range(2,len(poly)):
            pts=(poly[0],poly[i-1],poly[i])
            assert np.linalg.norm(normal(pts))>.99,pts
            self.tri.append((pts,V([uv[0],uv[i-1],uv[i]]),self.part))
    def ribbon(self,b,t,rect,axis='x'):
        # Two left-to-right chains. Advance to the nearest diagonal.
        pts=list(b)+list(reversed(t))
        uv=uvfit(pts,rect,axis)
        a=0;c=0
        while a<len(b)-1 or c<len(t)-1:
            if c==len(t)-1 or (a<len(b)-1 and np.linalg.norm(V(b[a+1])-t[c])<np.linalg.norm(V(b[a])-t[c+1])):
                self.face([b[a],b[a+1],t[c]],uv=uv[[a,a+1,-1-c]])
                a+=1
            else:
                self.face([b[a],t[c+1],t[c]],uv=uv[[a,-2-c,-1-c]])
                c+=1
    def finish(self):
        # Orient entire connected shell from signed volume, also verify edge incidence.
        edges=defaultdict(list)
        for i,(f,uv,g) in enumerate(self.tri):
            for a,b in zip(f,f[1:]+f[:1]):
                edges[tuple(sorted((a,b)))].append((i,a<b))
        adj=defaultdict(list)
        for e,m in edges.items():
            assert len(m)==2,(e,m)
            (a,i),(b,j)=m
            adj[a].append((b,i==j));adj[b].append((a,i==j))
        parity={0:False}
        queue=[0]
        for a in queue:
            for b,flag in adj[a]:
                v=flag^parity[a]
                if b not in parity:
                    parity[b]=v;queue.append(b)
                assert parity[b]==v
        assert len(parity)==len(self.tri)
        vol=sum(np.linalg.det(V(f))*(-1 if parity[i] else 1) for i,(f,u,g) in enumerate(self.tri))/6
        self.tri=[(f[::-1],uv[::-1],g) if parity[i]!=(vol<0) else (f,uv,g) for i,(f,uv,g) in enumerate(self.tri)]
        return self

# Triangulate a dark or wood deck in plan. Only clip actual positive corners.
def deck(s,poly,tex,axis='x'):
    p=V(poly,float)
    uv=uvfit(poly,tex,axis)
    ids=list(range(len(p)))
    def cross(a,b,c):
        u=p[b]-p[a];v=p[c]-p[a]
        return u[0]*v[1]-u[1]*v[0]
    if sum(cross(0,i-1,i) for i in ids[2:])<0:ids.reverse()
    while len(ids)>2:
        ears=[]
        for i,b in enumerate(ids):
            a=ids[i-1];c=ids[(i+1)%len(ids)]
            if cross(a,b,c)<1e-7:continue
            if any(min(cross(a,b,d),cross(b,c,d),cross(c,a,d))>=-1e-8 for d in ids if d not in (a,b,c)):continue
            ears.append((np.linalg.norm(p[a]-p[c]),i,a,b,c))
        assert ears, p[ids]
        _,i,a,b,c=min(ears)
        s.face(p[[a,b,c]],uv=uv[[a,b,c]])
        ids.pop(i)

def edge(b=False):
    s=Skin()
    F=s.face
    # Front outlines, in pairs. Index jumps pick out split/notched edges.
    if not b:
        toe=[(-2,-.514,.038),(-1.365,-.616,.046),
             (-.906,-.462,.024),(-.106,-.498,.043),
             (-.058,-.75,.046),(.665,-.683,.024),
             (1.207,-.481,.035),(2,-.514,.038)]
        gaps=[1,5]
        bed=[(-2,-.164,.032),(-1.306,-.122,.021),(-.99,-.081,.05),(-.095,-.133,.034),(.704,-.154,.025),(1.125,-.118,.032),(2,-.164,.032)]
        lip=[(-2,-.164,.094),(-.99,-.081,.12),(.704,-.154,.094),(2,-.164,.094)]
        rear=[(-2,.35,.018),(-1.023,.35,.017),(.6,.35,.012),(2,.35,.018)]
        rafter=[(-1.71,-.345,-.312,0),(-.588,-.215,-.145,.025),(.276,-.372,-.352,-.016),(1.55,-.302,-.356,0)]
    else:
        toe=[(-2,-.514,.038),(-1.305,-.442,.024),
             (-1.254,-.705,.046),(-.426,-.75,.034),(.276,-.593,.022),(1.077,-.452,.043),
             (1.135,-.712,.027),(2,-.514,.038)]
        gaps=[3]
        bed=[(-2,-.164,.032),(-1.286,-.199,.04),(-.515,-.265,.026),(.265,-.213,.017),(1.195,-.179,.041),(2,-.164,.032)]
        lip=[(-2,-.164,.094),(-1.28,-.197,.093),(-.515,-.265,.084),(.265,-.213,.072),(2,-.164,.094)]
        rear=[(-2,.35,.018),(-.609,.35,.014),(.454,.35,.023),(2,.35,.018)]
        rafter=[(-1.305,-.374,-.31,0),(-.026,-.184,-.22,.142),(1.22,-.36,-.332,-.023)]
    low=[(x,y,-.02) for x,y,z in toe]
    tbeam=[(-2,-.386,-.02)]+[(toe[j][0],-.386,-.02) for i in gaps for j in (i,i+1)]+[(2,-.386,-.02)]
    under=[(-2,-.386,-.10),(2,-.386,-.10)]
    back=[(-2,.35,-.10),(2,.35,-.10)]
    if b:
        # The lath splits just past the seat on the left. A few inches
        # are still held by the next slate on the right.
        root=(-.424,-.386,-.1)
        shoulder=(.269,-.386,-.1)
        under=[under[0],root,shoulder,under[-1]]
    s.part='rafter' 
    # The heads are housed into the soffit. A broad axe cut sweeps back to the hidden root.
    holes=[]
    for j,(x,y1,y2,skew) in enumerate(rafter):
        a=(x-.09,y1,-.1); d=(x+.09,y2,-.1)
        # A long return into the wall and a sawn shoulder below it.
        exterior=-1 if j==0 else 1
        e=(x+skew+exterior*.052,.32,-.10)
        l=(x-.087,y1+.023,-.3+.006*(j%2))
        h=(x+.081,y2-.011,-.292-.008*(j%2))
        k=(x+skew*.7+exterior*.045,.072,-.288)
        if j==1 and not b:
            l=(x-.077,y1+.104,-.275)
            h=(x+.069,y2+.025,-.243)
            tooth=(x-.016,-.31,-.298)
            k=(x,.065,-.271)
            F([d,a,tooth],r(27),'x')
            F([l,a,tooth],r(28),'z')
            F([h,d,tooth],r(27),'z')
            F([k,l,tooth,h],r(27),'y')
        else:
            F([a,d,h,l],(70+67*j,609,49,40,-6+6*j),'x')
            F([l,h,k],r(27+j%2,180),'y')
        F([a,l,k,e],r(28-j%2),'y')
        F([d,h,k,e],r(27+j%2),'y')
        holes.append((a,d,e))
    s.part='soffit'
    for i in range(len(holes)+1):
        a,l=(under[0],back[0]) if i==0 else holes[i-1][1:]
        h,c=(under[-1],back[1]) if i==len(holes) else (holes[i][0],holes[i][2])
        F([a,h,c,l],r(22+i%3,180 if i%2 else 0),'x')
    deck(s,under+[v for hole in holes[::-1] for v in hole[1::-1]],DARK)
    deck(s,[v for hole in holes for v in hole[2:]]+back[::-1],INK)
    s.part='lath'
    if b:
        a,c=tbeam[1:3]
        # A full thickness, oblique fracture. Tip hangs 150 mm.
        q=(.051,-.486,-.17)
        h=(.105,-.487,-.25)
        m=(.145,-.386,-.095)
        F([under[0],root,a,tbeam[0]],(60,610,205,20,0),'x')
        F([a,root,h,q],(181,620,141,23,-2))
        F([q,h,m],r(27),'z')
        F([root,h,m],(154,634,144,14,3))
        F([root,m,shoulder],INK)
        F([a,m,q],(71,610,180,17,0))
        F([m,shoulder,c,a],DARK,'x',diag=1)
        F([c,shoulder,under[-1],tbeam[-1]],(143,618,199,22,0),'x')
    else:
        s.ribbon(under,tbeam,(60,610,291,31,0))
    s.part='lower'
    for k in range(0,len(toe),2):
        j=k//2
        i=[0,2,3,5][j] if not b else [0,1,3,4][j]
        mat=r(([1,8,0,11] if not b else [4,2,6,17])[j],[-1,177,4,182][j])
        rim=RIMS[([3,1,4,2] if not b else [4,2,5,1])[j]]
        if (k==4 and not b) or (k==2 and b):
            p=toe[k+1]
            v=(p[0]-.158,p[1]-.036 if not b else p[1],p[2]+.016)
            toe[k+1]=(p[0],p[1]+.134,p[2])
            low[k+1]=(p[0]-.019,p[1]+.083,-.02)
            F([toe[k],v,toe[k+1],bed[i+1],bed[i]],mat,'x',diag=4)
            F([low[k],low[k+1],v,toe[k]],rim,'x')
            F([low[k+1],toe[k+1],v],RIMS[5])
        else:
            F([toe[k],toe[k+1],bed[i+1],bed[i]],mat,'x')
            F([low[k],low[k+1],toe[k+1],toe[k]],rim,'x')
        if k and k-1 not in gaps:
            F([low[k-1],low[k],toe[k],toe[k-1]],r(24))
            F([toe[k-1],toe[k],bed[i]],INK)
    s.part='reveal'
    for j,k in enumerate(gaps):
        i=2 if b else (1 if j==0 else 4)
        a,c=tbeam[1+j*2:3+j*2]
        F([low[k],a,bed[i],toe[k]],r(23),'y',diag=1)
        F([low[k+1],c,bed[i+1],toe[k+1]],r(22),'y',diag=1)
        if b:
            F([a,c,bed[i+1],bed[i]],r(22),'x')
        else:
            F([a,c,bed[i+1],bed[i]],r(24-j),'x')
    s.part='soffit'
    for j,(l,h) in enumerate(zip([0]+[i+1 for i in gaps],gaps+[len(low)-1])):
        deck(s,low[l:h+1]+[tbeam[j*2+1],tbeam[j*2]],r(22+j%3,180))
    s.part='step'
    if not b:
        F([bed[0],bed[1],lip[1],lip[0]],RIMS[5],'x')
        F([bed[1],bed[2],lip[1]],(70,610,139,26,0),'x')
        s.ribbon(bed[2:5],lip[1:3],RIMS[0])
        F([bed[4],bed[5],lip[2]],(177,618,146,28,0),'x')
        F([bed[5],bed[6],lip[3],lip[2]],RIMS[2],'x')
        s.part='upper'
        for i,tex in enumerate((r(14,178),r(11,3),r(8,184))):
            s.ribbon(lip[i:i+2],rear[i:i+2],tex)
    else:
        s.ribbon(bed[:2],lip[:2],RIMS[4])
        s.ribbon(bed[1:3],lip[1:3],RIMS[3])
        s.ribbon(bed[2:4],lip[2:4],(99,610,183,26,0))
        s.ribbon(bed[4:],lip[3:],RIMS[4])
        F([bed[3],bed[4],lip[3]],r(23),'x')
        s.part='upper'
        a=(-.588,-.014,.057);c=(.394,.038,.054)
        e=(-.588,-.014,.12);f=(.394,.038,.1)
        F([lip[0],lip[1],lip[2],a,rear[1],rear[0]],r(3,179),'x',diag=1)
        F([lip[2],lip[3],c,a],r(8),'x')
        F([lip[3],lip[4],rear[3],rear[2],c],r(11,-4),'x',diag=1)
        F([a,c,f,e],RIMS[5],'x')
        F([a,e,rear[1]],r(23),'y')
        F([c,f,rear[2]],r(22),'y')
        F([e,f,rear[2],rear[1]],r(14,180),'x')
    s.part='end'
    for i in (0,-1):
        F([under[i],tbeam[i],bed[i],back[i]],TAR,'y')
        F([tbeam[i],low[i],toe[i],bed[i]],r(24),'y')
        F([bed[i],lip[i],rear[i],back[i]],r(23),'y',diag=1)
    s.ribbon(back,rear,DARK)
    return s.finish()

def braid(s,pts,axis=None,k=0):
    s.face(pts,(554+k%4*2,799 if k%3 else 804,118,24,0),axis)

def hang():
    s=Skin();F=s.face
    s.part='splice'
    # The crown is also the junction of the four triangular cords. Each
    # half of the sling is cut into its own face on the underside.
    tip=(0.,0.,0.)
    # Six corners of the bound end. Three cords enter, the back
    # strand divides again into two lower stays.
    o=[(-.005,-.054,-.082),(.061,-.034,-.048),(.034,.021,-.085),
       (.012,.064,-.053),(-.028,.023,-.094),(-.064,-.018,-.058)]
    for i in range(6):
        F([o[i],o[(i+1)%6],tip],(555+12*(i%2),800,58,27,0),'x')
    braid(s,o[::2])
    def cord(start,end):
        # The rings must have the same rotational order. Select the
        # shortest connection over the three possible cyclic matches.
        delta=np.mean(end,axis=0)-np.mean(start,axis=0)
        if (normal(start)@delta)*(normal(end)@delta)<0:end=end[::-1]
        end=min([end[i:]+end[:i] for i in range(3)],key=lambda e:np.sum((V(start)-e)**2))
        for k in range(3):
            j=(k+1)%3
            poly=[start[k],start[j],end[j],end[k]]
            # Put the diagonal on the convex hull of the twisted strand.
            middle=np.mean(start+end,axis=0)
            diag=max(range(2),key=lambda n:min(abs(normal([poly[n],poly[(n+1)%4],poly[(n+2)%4]])@(poly[n]-middle)),abs(normal([poly[n],poly[(n-1)%4],poly[(n+2)%4]])@(poly[n]-middle))))
            F(poly,(554+3*k,800+4*(k%2),118,22,0),delta,diag=diag)
    l=(-.047,.073,-.345);r0=(.012,.087,-.333)
    m=(-.008,.046,-.351);j=(-.016,.071,-.391)
    cord(o[2:5],[l,m,r0])
    braid(s,[l,r0,j])
    starts={(-1,-1):[o[4],o[5],o[0]],(1,-1):o[:3],(-1,1):[l,m,j],(1,1):[r0,m,j]}
    for sx in [-1,1]:
        big=sx<0
        if big:
            A=(-.29,-.25,-.839);B=(-.118,.105,-.796)
            C=(-.173,-.179,-1.1);D=(-.257,.074,-1.06)
            L=[(-.411,-.09,-.817),(-.45,-.088,-1.013)]
            R=[(-.008,-.142,-.874),(.027,-.041,-1.036)]
        else:
            A=(.264,-.082,-.609);B=(.155,.25,-.623)
            C=(.182,-.043,-.846);D=(.26,.177,-.77)
            L=[(.056,.028,-.649),(.066,.082,-.78)]
            R=[(.45,.086,-.581),(.408,.097,-.733)]
        def pair(p):
            x,y,z=p
            return [(x-.019,y,z),(x+.019,y,z)]
        a=pair(A);b=pair(B);c=pair(C);d=pair(D)
        # A short return on top of each stone makes a three-sided cord
        # continuous with the strap that cradles the underside.
        for sy,ring in [(-1,a),(1,b)]:
            s.part='cord'
            x,y,z=A if sy<0 else B
            ring.append((x,y-sy*.036,z+.009))
            cord(starts[sx,sy],ring)
        s.part='sling'
        braid(s,[a[0],a[1],c[1],c[0]],V(c[0])-a[0])
        braid(s,[b[0],b[1],d[1],d[0]],V(d[0])-b[0],1)
        if big:
            braid(s,[c[0],c[1],d[1],d[0]],'y',2)
        else:
            # The surviving end of the binding comes off the small pocket.
            s.part='tail'
            t=(.195,-.006,-.845)
            u=(.114,-.106,-1.035);v=(.152,-.106,-1.048);w=(.133,-.074,-1.039)
            braid(s,[c[0],c[1],v,u],'z')
            braid(s,[c[1],t,w,v],'z',1)
            braid(s,[t,c[0],u,w],'z',2)
            braid(s,[u,v,w])
            braid(s,[c[0],t,d[0]],'y')
            braid(s,[t,d[0],d[1],c[1]],'y')
        s.part='weight'
        F([L[0],a[2],R[0],b[2]],r(6 if big else 14),'x')
        for i,side in enumerate((L,R)):
            l,h=side[:2]
            F([l,a[i],a[2]],r(16 if big else 0))
            F([l,b[i],b[2]],r(10 if big else 8))
            F([l,h,c[i],a[i]],r(([14,1] if big else [4,8])[i]),'x',diag=int(big or i==1))
            if len(side)==3:
                j=side[2]
                F([l,h,j],r(9 if i else 7))
                F([h,j,d[i],c[i]],r(24),'x')
                F([l,j,d[i],b[i]],r(11 if i else 1),'x',diag=1)
            else:
                F([h,d[i],c[i]],r(23),'y')
                F([l,h,d[i],b[i]],r(0 if i else 13),'x',diag=int(i==0))
    return s.finish()

def distant_edge(b=False):
    s=Skin()
    F=s.face
    l=(-2,-.227,.11);h=(2,-.227,.11)
    a=(-2,-.417,-.10);c=(2,-.417,-.10)
    e=(-2,.35,-.053);f=(2,.35,-.053)
    t=(-.635 if b else .192,-.75,.039)
    d=(.987 if b else 1.316,-.375,-.101)
    k=(1.25 if b else 1.544,-.302,-.30)
    s.part='upper'
    F([l,t,h],r(3 if b else 1),'x')
    F([h,l,f],r(4 if b else 9,180),'x')
    F([e,l,f],r(11 if b else 14),'x')
    s.part='fascia'
    F([a,l,t],(71,773,167,34,0),'x')
    F([t,h,c],(178,625,126,22,0),'x')
    F([a,t,d],r(23),'x')
    F([c,t,d],r(24),'x')
    F([l,a,e],r(23),'y');F([h,c,f],r(23),'y')
    s.part='soffit'
    F([a,d,e],r(22),'x')
    F([d,e,f],r(23),'x')
    F([d,k,c],WOOD,'x')
    F([k,d,f],r(27),'y')
    F([k,c,f],r(28),'y')
    return s.finish()

def distant_hang():
    s=Skin();F=s.face
    # A narrow upper dart above two slung wedges. Both masses share the fold.
    t=(0,0,0)
    a=(-.172,-.106,-.836); b=(.065,.25,-.647)
    l=(-.45,-.25,-.866); h=(.45,.091,-.664)
    c=(-.221,.055,-1.1); d=(.136,-.069,-.787)
    # rear and forward planes
    F([t,a,b],(556,800,119,23,0),'z')
    F([t,b,d],(554,806,119,22,0),'z')
    F([t,d,a],(558,800,119,24,0),'z')
    F([l,a,b],r(6))
    F([l,b,c],r(8))
    F([l,c,a],r(4))
    F([a,c,d],r(11))
    F([h,b,c],r(14))
    F([h,c,d],r(3))
    F([b,h,d],r(8))
    return s.finish()
def models():
    return {'sw-roof-edge-a':edge(), 'sw-roof-edge-a-far':distant_edge(),
            'sw-roof-edge-b':edge(True), 'sw-roof-edge-b-far':distant_edge(True),
            'sw-roof-hang':hang(), 'sw-roof-hang-far':distant_hang()}
