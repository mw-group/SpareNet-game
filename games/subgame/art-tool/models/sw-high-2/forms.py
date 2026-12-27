import math, json
from pathlib import Path
from math import pi,cos,sin,sqrt,radians,atan2
import numpy as np
from mathutils import Vector
tau=pi*2
# UV coordinates are pixels from the top of the untouched atlas.
paper=(553,72,771,246)
silver=(552,342,1012,401)
grey=(674,951,1015,1009)
chalk=(565,8,1000,50)
ivory=(554,274,1006,325)
shadow=(741,769,1011,823)
metal=(10,940,346,967)
edge=(11,986,350,1014)
grain=(8,10,70,400)
weave=(353,694,534,885)
rope=(14,436,526,455)
fold=(546,627,805,687)
def quad(box):
    l,t,r,b=box
    return [(l,t),(r,t),(r,b),(l,b)]
def circ(n,phase=0):
    return [tau*i/n+phase for i in range(n)]
def sweep(n,c,a,b):
    return [Vector(c)+Vector(a)*cos(t)+Vector(b)*sin(t) for t in circ(n)]
def continuous(a,b):return list(zip(a,a[1:]+a[:1],b[1:]+b[:1],b))
class Mesh:
    def __init__(self):
        self.v=[];self.faces=[];self.panels={}
    def pt(self,p):
        self.v.append(tuple(p))
        return len(self.v)-1
    def ring(self,ps):return [self.pt(p) for p in ps]
    def face(self,q,box=paper,uv=None):
        if uv is None:
            if len(q) in (3,4): uv=quad(box)[:len(q)]
            else:
                x,y,X,Y=box
                uv=[((x+X+(X-x)*cos(t))/2,(y+Y+(Y-y)*sin(t))/2) for t in circ(len(q))]
        self.faces.append((list(q),uv))
    def band(self,a,b,box=paper,skip=(),repeat=1,across=False):
        x,y,X,Y=box
        n=len(a)
        for i,q in enumerate(continuous(a,b)):
            if i in skip:continue
            p=i%repeat/repeat;r=p+1/repeat
            if across: self.face(q,(x,y+(Y-y)*p,X,y+(Y-y)*r))
            else:self.face(q,(x+(X-x)*p,y,x+(X-x)*r,Y))
    def tube(self,a,b,box,skip=(),turn=0):
        x,y,X,Y=box
        for i,q in enumerate(continuous(a,b)):
            if i in skip:continue
            p=(i+turn)%len(a)/len(a);r=p+1/len(a)
            self.face(q,uv=[(x,y+(Y-y)*p),(x,y+(Y-y)*r),(X,y+(Y-y)*r),(X,y+(Y-y)*p)])
    def bridge(self,a,b,box):
        # Connect unequal cross sections in cyclic order.
        m,n=len(a),len(b)
        i=j=0
        x,y,X,Y=box
        while i<m or j<n:
            if (i+1)*n <= (j+1)*m:
                self.face([a[i%m],a[(i+1)%m],b[j%n]],uv=[(x,y),(x,Y),(X,(Y+y)/2)])
                i+=1
            else:
                self.face([a[i%m],b[(j+1)%n],b[j%n]],uv=[(x,(Y+y)/2),(X,Y),(X,y)])
                j+=1

def cloth(m,a,b,lo,hi,skip=(),sleeve=False):
    # Follow the pleats. The grain runs continuously toward the gathered waist.
    for i,q in enumerate(continuous(a,b)):
        if i in skip:continue
        # Preserve brush continuity from the hem to the belt and from shoulder to cuff.
        key=((1 if a[0]<=36 else 2) if not sleeve else (3 if b[0]<172 else 4),i)
        m.panels.setdefault(key,[]).append(len(m.faces))
        if sleeve:
            rows=[645,633,647,664,675,659,645]
        else:
            rows=[646,631,647,630,650,633,646,664,677,661,678,664,646]
        if sleeve and i in (0,2,3):
            # Return at the inside of the elbow. Pick up the ink edge along the seam.
            x,X=(lo-550)*1.32+568,(hi-550)*1.32+568
            l,r=(397,346) if i==0 else ((345,386) if i==2 else (386,350))
            m.face(q,uv=[(x,l),(x,r),(X,r),(X,l)])
            continue
        if not sleeve and i in (7,8,9,10):
            # Wash follows each valley through the full length of the garment.
            if i in (8,10):
                x,X=1014-1.22*(lo-545),1014-1.22*(hi-545)
                m.face(q,uv=[(x,956),(x,1005),(X,1005),(X,956)])
            else:
                x,X=578+1.54*(lo-545),578+1.54*(hi-545)
                m.face(q,uv=[(x,283),(x,324),(X,324),(X,283)])
            continue
        t=rows[i];T=rows[i+1]
        m.face(q,uv=[(lo,t),(lo,T),(hi,T),(hi,t)])
def robe(far,B=False):
    if far:return robe_far(B)
    m=Mesh()
    # local coordinates about the spine, +s across the shoulders and +h out from the chest
    def put(x,s,h):
        if not B:return (x,s,h)
        bend=.201-.399*(abs(x)/.9)**1.86
        return (x,bend-h,s+.015*sin(x*6))
    def station(x,rx,rh,zc=0,w=0,drift=0,shift=0):
        # The flutes roll over at the lip. Broad peaks alternate with pinched valleys.
        ring=[]
        for i,t in enumerate(circ(12)):
            s=rx*cos(t)+drift
            h=zc+rh*sin(t)
            h+=w*[.018,.045,-.032,.026,-.022,.052,-.007,-.042,.032,-.037,.022,-.018][i]
            xx=x+w*[.018,-.014,.041,-.035,.009,-.042,-.012,.01,-.045,.031,-.02,.01][i]+shift*sin(t)
            ring.append(put(xx,s,h))
        return m.ring(ring)
    if B:
        hem=station(-.853,.225,.125,-.013,.91,-.052,.0)
        roll=station(-.726,.153,.052,.019,.40,-.036)
        skirt=station(-.526,.278,.175,.024,.64,.005)
        hip=station(-.225,.19,.168,.022,.38,.011)
    else:
        hem=station(-.853,.299,.119,.078,1.,0,.0)
        roll=station(-.735,.235,.086,.046,.41)
        skirt=station(-.542,.26,.165,-.033,.66,-.012)
        hip=station(-.245,.177,.14,-.039,.33,.008)
    # Rope bindings form part of the same skin. Low points are spread to seat the eye.
    def waist(x):
        points=[]
        for i,t in enumerate(circ(12)):
            a=t
            if not B and i in [8,9,10,11]: a=radians([239,255,285,307][i-8])
            if B and i in [5,6,7,8]:a=radians([137,168,192,222][i-5])
            if B: points.append((x,-.157*sin(a)+.114-.116*max(0.,-cos(a))**3,.171*cos(a)))
            else:points.append((x,.136*cos(a),.127*sin(a)))
        return m.ring(points)
    l=waist(-.061);r=waist(.061)
    pa=station(.362,.19 if B else .164,.155,.023,.27)
    pb=station(.665,.216 if B else .181,.151,.016,.21,0,-.038)
    neck=station(.749,.121,.099,.042,0,0,-.036)
    lip=station(.845,.13,.118,.065,0,0,-.055)
    if B:
        # turn the empty collar toward the crossed cuffs
        for j in lip:
            x,y,z=m.v[j];m.v[j]=(x,y+.044,z)
    lining=station(.774,.078,.064,.048,0,0,-.038)
    m.face(roll,(748,700,1007,754))
    for i,q in enumerate(continuous(roll,hem)):
        m.face(q,(552+i%3*121,395,673+i%3*121,349))
    cloth(m,hem,skirt,551,643);cloth(m,skirt,hip,643,730)
    cloth(m,hip,l,730,801)
    cloth(m,r,pa,797,696)
    cloth(m,pa,pb,696,592,[11,0,5,6])
    cloth(m,pb,neck,592,552)
    m.band(neck,lip,(563,50,989,6),repeat=12)
    m.band(lip,lining,(741,699,1013,758),repeat=12)
    m.face(lining,(752,804,865,823))
    # Open rectangular slot underneath the binding, leading to a pierced rope eye.
    kk=6 if B else 9
    if B: eye(m,l[kk],l[kk+1],r[kk],r[kk+1],.30)
    else: eye(m,l[kk],l[kk+1],r[kk],r[kk+1],.25)
    u=16
    # Traverse the actual girth of the garment. The only seam is under the eye.
    for step in range(1,len(l)):
        i=(kk+step)%12
        q=continuous(l,r)[i]
        pitch=(Vector(m.v[q[1]])-Vector(m.v[q[0]])).length*475
        m.face(q,(u,534,u+pitch,592))
        u+=pitch
    assert u<535
    for side in (1,-1):
        k=0 if side==1 else 6
        # two U shaped borders on the bodice, traversed from the armpit
        port=[pa[k],pa[(k+side)%12],pb[(k+side)%12],pb[k],pb[(k-side)%12],pa[(k-side)%12]]
        if not B:
            lift=.016*side
            paths=[((.492,.236*side,.054),(-.082,-.058*side,.019),(.017,-.006*side,.106)),
                ((.291,.248*side,.093+lift),(-.003,-.052*side,.012),(.025,0,.084)),
                ((.105+.036*side,.219*side,.137+lift),(.012,-.081*side,.017),(.031,0,.102)),
                ((.177+.036*side,.225*side,.123+lift),(.007,-.046*side,.01),(.018,0,.054))]
        else:
            # A pair of oblique folds, crossing with clearance, over the front
            if side>0:
                paths=[((.52,-.139,.227),(-.114,.032,-.012),(-.007,.022,-.076)),
                  ((.358,-.167,.105),(-.083,.015,.053),(.0,.047,-.012)),
                  ((.245,-.148,-.102),(-.107,.021,.044),(.0,.063,.00)),
                  ((.298,-.154,-.031),(-.058,.015,.021),(0,.031,.00))]
            else:
                paths=[((.508,-.179,-.218),(-.113,.017,.006),(-.012,.018,.081)),
                  ((.345,-.294,-.119),(-.082,.022,-.07),(.001,.046,.034)),
                  ((.192,-.286,.113),(-.099,.015,-.062),(.0,.063,.00)),
                  ((.237,-.286,.051),(-.052,.007,-.035),(0,.039,.00))]
        prev=port
        for j,(c,a,b) in enumerate(paths):
            loop=m.ring(sweep(6,c,a,b))
            if j<3:cloth(m,prev,loop,[561,629,708][j],[629,708,799][j],sleeve=True)
            else:m.band(prev,loop,(742,699,957,757),repeat=6)
            prev=loop
        m.face(prev,(744,704,866,755))
    return m

def eye(m,a,b,c,d,depth):
    # Bottom of the belt to a pierced, tightly served tab. Its lowest edge meets the line.
    for j,x,y in [(a,-.061,-.03),(b,-.061,.03),(c,.061,-.03),(d,.061,.03)]:
        m.v[j]=(x,y,-depth+.131)
    # left and right outer and inner contours of an eye, viewed along Y
    sides=[]
    for sign,u,v in [(-1,a,c),(1,b,d)]:
        def p(x,z):return m.pt((x,.03*sign,z-depth))
        outer=[u,v,p(.059,.041),p(.025,0),p(-.025,0),p(-.059,.041)]
        inner=[p(-.024,.088),p(.024,.088),p(.024,.041),p(-.024,.041)]
        for group in [(outer[:2]+[inner[1],inner[0]]),([outer[1],outer[2],inner[2],inner[1]]),
            ([outer[2],outer[3],inner[2]]),([outer[3],outer[4],inner[3],inner[2]]),
            ([outer[4],outer[5],inner[3]]),([outer[5],u,inner[0],inner[3]])]:
            m.face(group,(95,474,138,493))
        sides.append((outer,inner))
    m.band(sides[0][0],sides[1][0],(60,493,212,512),skip=[0],repeat=6)
    m.band(sides[0][1],sides[1][1],(22,938,147,968),repeat=4)

def robe_far(B):
    m=Mesh()
    if B:
        shape=[(-.844,-.161,-.054,.155,.244,6),(-.515,-.061,.005,.207,.297,5),(0,.028,-.024,.143,.195,5),(.437,-.143,0,.218,.301,6),(.817,-.191,0,.139,.161,5)]
    else:
        shape=[(-.85,.0,.064,.32,.168,6),(-.50,-.01,-.014,.29,.203,5),(-.003,0,-.016,.182,.17,5),(.42,0,.038,.327,.207,6),(.795,0,.05,.157,.149,5)]
    prev=None
    for x,y,z,w,h,n in shape:
        ring=m.ring([(x,y+w*cos(t),z+h*sin(t)) for t in circ(n)])
        if prev is not None:
            idx=len(m.faces)
            m.bridge(prev,ring,(548,629,701,683))
            # Thread the vertical crease through every cross-section.
            for q in range(idx,len(m.faces)):
                tri,_=m.faces[q]
                t=[]
                for p in tri:
                    loop=ring if p in ring else prev
                    t.append(tau*loop.index(p)/len(loop))
                dark=sum((cos(u) if B else -sin(u)) for u in t)>(.98 if B else .55)
                uv=[]
                for p,r in zip(tri,t):
                    ringIndex=shape.index((x,y,z,w,h,n))-(p in prev)
                    if dark:
                        uv.append(([674,789,923,808,684][ringIndex],979+26*cos(3*r+.62)))
                    else:
                        uv.append(([551,658,799,691,561][ringIndex],656+25*cos(3*r+.68)))
                common=[i for i,p in enumerate(tri) if (p in prev)==(sum(x in prev for x in tri)>1)]
                if abs(uv[common[0]][1]-uv[common[1]][1])<23:
                    for j,k in enumerate(common):
                        uv[k]=(uv[k][0],(955 if dark else 631)+j*49)
                m.faces[q]=(tri,uv)
        else:m.face(ring,grey)
        prev=ring
    m.face(prev,(739,765,992,823))
    return m
models=[('robe-a',robe,400,50),('robe-b',lambda f:robe(f,True),400,50)]

# Shared rope section at every open connection. Align one lay across each face.
def cord(z):return [(-.02,-.02,z),(.02,-.02,z),(0,.02,z)]
def line(m,a,b,dist,index=0,drift=0):
    for i,q in enumerate(continuous(a,b)):
        x=12+19*(index%3)
        y=436+19.32*((2*index+i)%10)+drift
        r=x+min(dist*356,517-x)
        m.face(q,uv=[(x,y+.2),(x,y+19),(r,y+19),(r,y+.2)])

def knoteye(m,slack):
    # Rippling outer strand, with a five-centimetre clear bore along X for the shackle.
    n=6 if slack else 8
    ny=.086 if slack else .072
    angles=circ(n,pi/2-pi/n)
    front=[]
    for sign in [-1,1]:
        outer=[];inner=[]
        for i,t in enumerate(angles):
            x=.045+.005*cos(3*t)+.008*sin(t)
            y=ny*cos(t);z=.486+.070*sin(t)
            if i in (0,1):
                y=.045 if i==0 else -.045
                z=.548
            if i in (n//2,n//2+1):z=.42
            if not slack:x=.039-.355*y
            outer.append((sign*x,y,z))
            d=(.033 if slack else .0285)
            inner.append((sign*(.035 if slack else .033-.27*d*cos(t)),d*cos(t),.486+d*sin(t)))
        a=m.ring(outer);b=m.ring(inner)
        m.band(a,b,(37,514,217,551),repeat=n)
        front.append((a,b))
    a,c=front[0];b,d=front[1]
    m.band(a,b,(13,533,207,570),skip=[0],repeat=n)
    m.band(c,d,(35,608,114,627),repeat=n//2)
    return [a[1],b[1],b[0],a[0]]
def knot(far):
    m=Mesh()
    if far:
        b=m.ring([(-.062,-.049,.517),(.059,-.068,.471),(.003,.083,.425)])
        m.face(b,(138,476,216,509))
        c=m.ring(cord(.62));m.band(b,c,(15,438,137,495),repeat=3)
    else:
        ring=knoteye(m,False)
        for j,(w,d,z,yaw) in enumerate([(.054,.048,.564,.07),(.047,.041,.592,-.11),(.031,.032,.61,.06)]):
            a=m.ring([(x*w*(.77-.37*y)*cos(yaw)-y*d*sin(yaw),y*d*cos(yaw)+x*w*sin(yaw),z+.005*x*y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
            m.band(ring,a,(29+j*26,456,225+j*26,474),repeat=4)
            ring=a
        c=m.ring(cord(.62))
        m.bridge(ring,c,(25,474,81,492))
    end=m.ring(cord(2))
    line(m,c,end,1.367)
    return m

def slack(far):
    m=Mesh()
    if far:
        # A split-end cap on a sweep, preserving the two sides of the bend.
        p0=m.pt((-.05,.046,.422));p1=m.pt((-.047,-.061,.561))
        a=m.ring([(.080,-.093,.56),(.118,-.052,.575),(.105,-.064,.614)])
        for tri in [[p0,p1,a[0]],[p0,a[0],a[1]],[p0,a[1],p1],[p1,a[1],a[2]],[p1,a[2],a[0]]]:
            m.face(tri,(24,475,91,512))
        for j,arr in enumerate([
            [(.357,-.385,.001),(.37,-.335,.002),(.402,-.376,.04)],
            [(.496,-.24,.002),(.441,-.271,.001),(.466,-.261,.04)],
            [(-.456,.396,.001),(-.499,.333,0),(-.477,.362,.041)]]):
            b=m.ring(arr)
            if j==1:
                for i,q in enumerate(continuous(a,b)):
                    # Inner diagonal follows the return bend.
                    u,v,w,h=q
                    uv=[(14,477),(14,493),(72,493),(72,477)]
                    for k in [[0,1,3],[1,2,3]] if i!=2 else [[0,1,2],[0,2,3]]:
                        m.face([q[l] for l in k],uv=[uv[l] for l in k])
            else:line(m,a,b,[.79,.18,1.12][j],j,1.95)
            a=b
        m.face(a,(67,476,92,494))
        return m
    ring=knoteye(m,True)
    points=[(.008,-.005,.590),(.103,-.07,.59),(.223,-.191,.351),(.341,-.315,.106),
            (.389,-.361,.02),(.453,-.365,.02),(.477,-.312,.02),(.464,-.252,.02),
            (.341,-.168,.02),(-.021,.066,.02),(-.396,.31,.02),(-.477,.362,.021)]
    ps=[Vector(x) for x in points]
    # Keep the broad edge on the floor through the turn, then tease the loose end apart.
    for j,p in enumerate(ps):
        tangent=(ps[min(j+1,len(ps)-1)]-ps[j-1]).normalized() if j else Vector((.39,-.21,1)).normalized()
        side=Vector((-tangent.y,tangent.x,0)).normalized()
        up=tangent.cross(side)
        w=[.069,.034,.026,.025,.024,.023,.024,.025,.025,.026,.023,.044][j]
        r=[.054,.029,.022,.022,.02,.02,.02,.02,.02,.02,.02,.021][j]
        b=m.ring([p-side*w-up*r,p+side*w-up*r,p+up*r])
        if j==0:
            m.bridge(ring,b,(25,475,78,494))
        elif j==len(ps)-1:
            for i,q in enumerate(continuous(ring,b)):
                m.face(q,(383+50*i,896,427+50*i,946))
        else:line(m,ring,b,(p-ps[j-1]).length,j)
        ring=b
    m.face(ring,(452,916,486,946))
    return m
models.extend([('knot-taut',knot,120,14),('knot-slack',slack,120,24)])

def mat(far):
    m=Mesh()
    def rot(x,y,z,k):
        for _ in range(k):x,y=-y,x
        return x,y,z
    def square(a,z):return m.ring([rot(-a,-a,z,i) for i in range(4)])
    def basket(sq,z,rev):
        c=m.pt((-.062,.045,z))
        for j in range(4):
            ids=[sq[j-1],sq[j],c]
            density=74 if rev else 85
            uv=[(442+density*x,789+density*y) for x,y,_ in [m.v[p] for p in ids]]
            m.face(ids,uv=uv)
    if far:
        a=square(1.2,0);b=square(1.2,-.088);c=square(1.043,-.008)
        m.band(a,b,(738,703,1017,757))
        m.band(a,c,(737,699,1017,760))
        basket(c,-.022,False)
        basket(b,-.106,True)
        return m
    for top in [True,False]:
        z=0 if top else -.086
        outer=m.ring([rot(x,y,z,k) for k in range(4) for x,y in [(-1.2,-1.116),(-1.2,-1.2),(-1.116,-1.2)]])
        inner=square(1.036,z-.006)
        for k in range(4):
            a,b,c=outer[3*k:3*k+3]
            d=outer[(3*k+3)%12];p=inner[k];q=inner[(k+1)%4]
            if top:
                m.face([a,b,c],(33,437,69,475))
                m.face([a,c,p],(34,475,87,511))
            else:
                m.face([a,c,p],(50,532,106,570))
                prev=[a,b,c]
                for j in range(2):
                    h=[-.159,-.249][j]
                    u=[-1.17,-1.156][j]+(.016*sin(k*3) if j else 0)
                    v=[-1.165,-1.144][j]+(.019*cos(k*4) if j else 0)
                    w=.024 if j==0 else .032
                    inds=m.ring([rot(u+dx,v+dy,h,k) for dx,dy in [(-w,w),(-w,-w),(w,-w)]])
                    if j==0:m.band(prev,inds,(12,476,107,510),repeat=3)
                    else:line(m,prev,inds,.106,k)
                    prev=inds
                m.face(prev,(36,514,75,531))
            m.face([c,d,q,p],(737,700,1019,759) if top else (738,832,1018,885))
        basket(inner,-.023 if top else -.112,not top)
        if top:rim=outer
        else:
            for i,q in enumerate(continuous(rim,outer)):
                if i%3==2:m.face(q,(672,894,1018,928))
                else:m.face(q,(47,475,78,511))
    return m
models.append(('mat',mat,120,24))

def window(far):
    m=Mesh()
    if far:
        outer= circ(8,pi/8)
        a=m.ring([(1.51*cos(t),-.148,1.65+1.784*sin(t)) for t in outer])
        b=m.ring([(1.51*cos(t),.148,1.65+1.784*sin(t)) for t in outer])
        c=m.ring([(1.266*cos(t),-.12,1.7+1.266*sin(t)) for t in outer])
        m.band(a,b,ivory)
        m.band(a,c,chalk)
        for i,sq in enumerate([c,b]):
            for j,section in enumerate([[5,6,7,4],[4,7,0,3],[3,0,1,2]]):
                poly=[sq[t] for t in section]
                if i==0:
                    u,U=[(5,136),(276,475),(68,202)][j]
                    m.face(poly,uv=[(u if k<2 else U,207+162*m.v[t][0]) for k,t in enumerate(poly)])
                else:m.face(poly,ivory if j==1 else chalk)
        return m
    floor=1.71
    levels=[-1.173,-.901,-.608,-.568,-.187,.135,.176,.579,.92,1.173]
    # The two paper slits share their endpoints with the neighbouring boards.
    perimeter=[]
    for ii in [0,1,2,4,5,7,8,9]:
        perimeter.append(math.asin(levels[ii]/1.2))
    perimeter=perimeter+[pi-a for a in perimeter[::-1]]
    rims=[]
    def radial(n,y,w,f):return m.ring([(w*cos(t),y,f(t)) for t in n])
    for side in (-1,1):
        outside=radial(perimeter,.15*side,1.414,lambda t:1.655+1.684*sin(t))
        rims.append(outside)
        board=[]
        for i,z in enumerate(levels):
            w=sqrt(1.44-z*z)
            xs=[-w,w]
            if side<0 and 0<i<9:
                margin=.307 if i in [1,8] else .215
                xs=[-w,-w+margin,w-margin,w]
            
            board.append(m.ring([(x,.052*side,floor+z) for x in xs]))
        join=[row[-1] for row in board]+[row[0] for row in board[::-1]]
        if side==-1:
            inner=radial(perimeter,-.144,1.223,lambda t:floor+1.223*sin(t))
            m.band(outside,inner,(561,5,769,52),repeat=2)
        else: inner=outside
        ix=[0,1,2,4,5,7,8,9,10,11,12,14,15,17,18,19]
        for i,a in enumerate(ix):
            b=ix[(i+1)%16]
            ids=[inner[i],inner[(i+1)%16],join[b],join[a]]
            rect=(671+(i%3)*111,950,781+(i%3)*111,1010) if side<0 else (548+(i%3)*150,6,696+(i%3)*150,52)
            if (b-a)%20==2:
                m.face(ids[:3],rect)
                m.face([ids[0],join[a],join[a+1]],rect)
                m.face([ids[0],join[a+1],join[b]],rect)
            else:m.face(ids,rect)
        for j,(a,b) in enumerate(zip(board,board[1:])):
            if j in [2,5]:
                ps=a+b[::-1]
                m.face(ps,uv=[(664+m.v[v][0]*89,154+(m.v[v][2]-floor)*38) for v in ps])
                continue
            if side<0:
                # The two nail heads are isolated pieces of the iron painting, flush in each board.
                for r in [0,1]:
                    u=a[::1-2*r];v=b[::1-2*r]
                    ns=[u[0],v[0]]
                    if len(v)>2:ns.append(v[1])
                    if len(u)>2:ns.append(u[1])
                    # Offsets measured on the same top-left rivet. Keep a full head
                    # on the small wedges at the crown and sill as well.
                    heads={
                        0:[(38,832),(9,703),(61,727)],
                        1:[(95,739),(9,703),(24,753),(117,811)],
                        3:[(15,755),(111,776),(105,724),(9,703)],
                        4:[(62,782),(62,703),(9,704),(9,783)],
                        6:[(72,818),(60,714),(9,703),(20,807)],
                        7:[(9,703),(40,807),(110,836),(58,723)],
                        8:[(9,703),(38,832),(61,727)]}
                    m.face(ns,uv=heads[j])
                lo=a[1:-1] or a
                hi=b[1:-1] or b
                plank=lo+hi[::-1]
                x=[5,275,5,340,406,6,471,133,276][j]
                span=max(abs(m.v[v][0]) for v in plank)
                m.face(plank,uv=[(x+66*(p//2),203+190*m.v[v][0]/span) for p,v in enumerate(plank)])
            else:
                def washed(poly):
                    box=(554,51,1007,7) if j%2==0 else (559,325,1005,273)
                    col=lambda v:(790+181*m.v[v][0],box[1]+(box[3]-box[1])*(m.v[v][2]-floor-levels[j])/(levels[j+1]-levels[j]))
                    m.face(poly,uv=[col(v) for v in poly])
                if j!=3:washed(a+b[::-1])
                else:
                    A,B,C,D=a+b[::-1]
                    tips=[]
                    for k in [-1,1]:
                        q=m.ring([(k*x,.052,floor+z) for x,z in [(.394,-.456),(.19,-.469),(.183,-.3),(.417,-.318)]])
                        m.face(q,(520,943,578,925))
                        tips.append(q)
                    E,F,G,H=tips[0]
                    I,J,K,L=tips[1]
                    for poly in [[A,E,H,D],[D,H,G,K,L,C],[B,C,L,I],[A,B,I,J,F,E],[F,J,K,G]]:
                        washed(poly)
    m.band(*rims,(557,77,767,246))
    return m

models.append(('window-shut',window,220,44))

def hook(far):
    m=Mesh()
    if far:
        rim=m.ring([(.412*cos(t),.412*sin(t),0 if i%2==0 else -.044) for i,t in enumerate(circ(7))])
        m.face(rim[::2],(559,274,978,325))
        for i in (1,3,5):m.face([rim[i-1],rim[i],rim[i+1]],grey)
        base=m.ring([(-.042,-.045,-.089),(.043,-.021,-.089),(.0,.049,-.089)])
        base=base[1:]+base[:1]
        m.bridge(rim,base,(559,65,775,252))
        tip=m.pt((-.047,-.032,-.392))
        point=m.pt((.119,.007,-.352))
        m.face([base[0],base[1],tip],metal)
        m.face([base[2],base[0],tip],shadow)
        m.face([base[2],base[1],point],metal)
        m.face([base[1],tip,point],silver)
        m.face([base[2],tip,point],shadow)
        return m
    def ring(n,r,h):return m.ring([(r*cos(t),r*sin(t),h) for t in circ(n)])
    a=ring(10,.4,0);b=ring(10,.393,-.05)
    for k in a+b:m.v[k]=(m.v[k][0],m.v[k][1]*1.05146,m.v[k][2])
    m.face(a,paper)
    m.band(a,b,(569,50,961,5),repeat=3)
    c=ring(8,.262,-.069)
    m.bridge(b,c,(557,81,768,221))
    d=ring(4,.081,-.087)
    m.bridge(c,d,(668,947,895,1012))
    prev=d
    for i,(x,z,nx,nz,w) in enumerate([
        (0,-.132,1,0,.042),(-.022,-.231,.93,.35,.033),(-.032,-.316,.96,-.4,.033),(.021,-.364,.3,-.94,.036),
        (.095,-.351,-.46,-.88,.033),(.135,-.289,-1,-.07,.027)]):
        r=m.ring([(x+w*nx,y,z-w*nz) for w,y in [(w,0),(-w,w),(-w,-w)]])
        if not i:m.bridge(prev,r,edge)
        else:
            for j,q in enumerate(continuous(prev,r)):
                t=[(740,704,846,757),(8,941,71,968),(28,987,109,1013)][j]
                m.face(q,uv=quad(t)[::-1])
        prev=r
    m.face(prev,metal)
    return m
models.append(('lamphook',hook,100,20))
