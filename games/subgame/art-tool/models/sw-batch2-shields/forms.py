"""Shield patterns, in mm. x toward elbow, y up, z out from palm (glTF)."""
import math
import numpy as np
from math import pi,sin,cos,hypot
from collections import defaultdict

def pairs(l):
    return zip(l,l[1:]+l[:1])
def area(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
def d2(a,b):
    return (a[0]-b[0])**2+(a[1]-b[1])**2
def hits(a,b,c,d):
    return area(a,b,c)*area(a,b,d)<0 and area(c,d,a)*area(c,d,b)<0
def tessellate(v,outline,holes):
    # Bridge cutouts, triangulate, then relax the free diagonals.
    def wind(loop,positive=True):
        a=sum(area((0,0),v[i],v[j]) for i,j in pairs(loop))
        return loop[:] if (a>0)==positive else loop[::-1]
    path=wind(outline)
    holes=[wind(h,False) for h in holes]
    constrained={tuple(sorted(e)) for l in [path]+holes for e in pairs(l)}
    while holes:
        options=sorted((d2(v[a],v[b]),i,j,k) for i,a in enumerate(path)
                       for k,h in enumerate(holes) for j,b in enumerate(h))
        for _,i,j,k in options:
            a,b=path[i],holes[k][j]
            if not any(hits(v[a],v[b],v[s],v[t]) for l in [path]+holes for s,t in pairs(l)):
                h=holes.pop(k)
                path=path[:i+1]+h[j:]+h[:j+1]+path[i:]
                break
        else: raise ValueError('bridge')
    ts=[]
    while len(path)>3:
        ears=[]
        for i,b in enumerate(path):
            a,c=path[i-1],path[(i+1)%len(path)]
            A,B,C=v[a],v[b],v[c]
            if area(A,B,C)<.01:continue
            if any(min(area(A,B,v[p]),area(B,C,v[p]),area(C,A,v[p]))>=-.00001
                   for p in path if p not in (a,b,c)): continue
            ears.append((d2(A,C),i,(a,b,c)))
        assert ears, [v[a] for a in path]
        _,k,t=min(ears)
        ts.append(t)
        path.pop(k)
    ts.append(tuple(path))
    return relax(ts,v,constrained)

def relax(ts,v,constrained):
    for it in range(150):
        edges={}
        for i,t in enumerate(ts):
            for a,b,c in [t,t[1:]+t[:1],t[2:]+t[:2]]:
                edges[a,b]=i,c
        for (a,b),(i,c) in edges.items():
            if (b,a) not in edges or tuple(sorted((a,b))) in constrained:continue
            j,d=edges[b,a]
            A,B,C,D=(v[k] for k in (a,b,c,d))
            if min(area(C,D,B),area(D,C,A))<.01: continue
            if (d2(A,C)+d2(B,C)-d2(A,B))/area(A,B,C)+(d2(A,D)+d2(B,D)-d2(A,B))/area(B,A,D)<-1e-5:
                ts[i],ts[j]=(c,d,b),(d,c,a)
                break
        else:break
    return ts

class Pattern:
    def __init__(self,name):
        self.name=name
        self.xyz=[]
        self.tri=[]
        self.anchors=[]
    def points(self,pts):
        i=len(self.xyz)
        self.xyz.extend(pts)
        return list(range(i,len(self.xyz)))
    def poly(self,ids,uvs,key,coords=None):
        if coords is None:coords=[(0.,0.)]*len(ids)
        for i in range(1,len(ids)-1):
            m=[0,i,i+1]
            if len(set(ids[j] for j in m))<3:continue
            self.tri.append(([ids[j] for j in m],np.array([uvs[j] for j in m]),key,np.array([coords[j] for j in m])))
    def cap(self,outline,mapper,key,holes=[]):
        for t in tessellate(self.xyz,outline,holes):self.poly(t,list(map(mapper,t)),key)
    def connect(self,a,b,mapper,key):
        for i,j in pairs(list(range(len(a)))):
            q=[a[i],a[j],b[j],b[i]]
            self.poly(q,list(map(mapper,q)),key,[(0,0),(0,0),(1,0),(1,0)])
    def strip(self,a,b,box,key,start=0,end=None,half=False):
        if end is None:end=len(a)
        order=list(range(start,end+1))
        ids=[i%len(a) for i in order]
        dist=np.cumsum([0]+[math.sqrt(d2(self.xyz[a[i]],self.xyz[a[j]])) for i,j in zip(ids,ids[1:])])
        x,y,w,h=box
        for t,(i,j) in enumerate(zip(ids,ids[1:])):
            s0,s1=dist[t:t+2]/dist[-1]
            st=[(s0,0),(s1,0),(s1,1),(s0,1)]
            uv=[(x+w*s,y+h*r) for s,r in st]
            self.poly([a[i],a[j],b[j],b[i]],uv,key,st)
    def orient(self,closed=True):
        edges=defaultdict(list)
        for i,(ids,*_) in enumerate(self.tri):
            for a,b in pairs(ids):edges[min(a,b),max(a,b)].append((i,a<b))
        adj=defaultdict(list)
        for e,l in edges.items():
            if not closed and len(l)==1:continue
            assert len(l)==2,(e,l)
            (i,s),(j,t)=l
            adj[i].append((j,s==t))
            adj[j].append((i,s==t))
        k=next(i for i,t in enumerate(self.tri) if t[2] in ('lead','face','print'))
        flips={k:area(*[self.xyz[p] for p in self.tri[k][0]])<0}
        queue=[k]
        for i in queue:
            for j,swap in adj[i]:
                test=swap!=flips[i]
                if j in flips:assert flips[j]==test
                else:flips[j]=test;queue.append(j)
        assert len(flips)==len(self.tri)
        for i,b in flips.items():
            if b:
                ids,uv,key,attr=self.tri[i]
                self.tri[i]=(ids[::-1],uv[::-1],key,attr[::-1])
        shortest=min(math.dist(self.xyz[i],self.xyz[j]) for i,j in edges)
        print(self.name,len(self.xyz),'points',len(self.tri),'triangles',round(shortest,2),'mm shortest edge')
        return self

def harness(m,stone):
    # Continuous bridges over holes in the reverse surface. Open at both feet.
    back=lambda x,y: (77-10*((x/315)**2+(y/354)**2)) if stone else 70
    holes=[]
    for index in range(3 if stone else 2):
        grip=index==0
        X=([0,94,172] if stone else [0,120])[index]
        lean=[0,-.026,.009][index] if stone else [0,-.028][index]
        dY=[0,-5,8][index] if stone else [0,-6][index]
        if grip:
            profile=[(-101,None,-90),(-90,30,-51),(-60,1,-9),(58,-1,7),(88,26,49),(101,None,90)]
            angles=[(cos(k*pi/3),sin(k*pi/3)) for k in range(6)]
            units=[i/6 for i in range(7)]
            box=(6,376,153,129) if stone else (6,390,169,116)
        else:
            profile=[(-89,None,-90),(-80,5,-68),(-53,-42,-36),(-4,-62,-4),(45,-49,31),(79,-5,66),(89,None,90)]
            profile=[(a,b*.835 if b is not None and b<0 else b,c) for a,b,c in profile]
            angles=[(1,1),(1,-1),(-1,-1),(-1,1)]
            units=[0,.103,.5,.603,1]
            box=(179+169*(index-1),376,157,129) if stone else (187,390,188,116)
        rings=[]
        lengths=[0]
        for k,(y,z,ang) in enumerate(profile):
            a=math.radians(ang)
            x=X+lean*y
            y+=dY
            root=z is None
            if root:z=back(x,y)
            if k:lengths.append(lengths[-1]+hypot(y-prev[0],z-prev[1]))
            prev=y,z
            wide=([23,22,18.8,19.5,21,23] if grip else [29.5,29,27,26.5,27.5,29,29.5])[k]
            deep=wide if grip else 8.25
            ring=[]
            for side,rise in angles:
                px=x+side*wide
                py=y+rise*deep*sin(a)-side*wide*lean
                pz=back(px,py) if root else z-rise*deep*cos(a)
                ring.append((px,py,pz))
            rings.append(m.points(ring))
            if root:
                holes.append(rings[-1])
                m.anchors.append((x,y,1 if y>0 else -1,grip))
        x0,y0,w,h=box
        for k,(r,s) in enumerate(zip(rings,rings[1:])):
            v0,v1=np.array(lengths[k:k+2])/lengths[-1]
            for i,j in pairs(list(range(len(r)))):
                u0,u1=units[i:i+2]
                p=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                m.poly([r[i],r[j],s[j],s[i]],[(x0+v*w,y0+u*h) for u,v in p],'hemp' if grip else 'hide'+str(index),p)
    return holes

def slab():
    m=Pattern('slab')
    # Two independent flake boundaries. The fracture on the face runs into the
    # re-entrant at the top right. Offsets describe the arrises, not decals.
    contour=[
    #  x y       bevel to road    bevel to reverse    z front side, z back side
    (292,390, -35,-35, -19,-19, 126,78),

    ( 47,380,  12,-22, -15,-33, 134,79),
    (-67,387,  11,-21,   1,-16, 138,82),
    (-221,386, 14,-25,  21,-38, 135,83),
    (-258,338, 23,-17,  50,-28, 140,77),
    (-336,306, 24,-21,  23,-45, 125,85),
    (-349,248, 19,-7,   17, -7, 139,76),
    (-342, 84, 28, 2,   27, 32, 131,77),
    (-350, 36, 17,-2,   15, -7, 140,78),
    (-346,-192,25, 7,   33,  9, 134,87),
    (-329,-353,16,28,   32, 28, 135,80),
    (-274,-390,11,22,   22, 36, 128,84),
    ( -48,-381,17,15,  -15, 26, 139,78),
    (  97,-388, 0,32,   11, 32, 127,79),
    ( 219,-378,-22,41, -23, 23, 123,81),
    ( 334,-293,-36,12, -13, 21, 132,77),
    ( 350, -83,-18, 6, -26,  4, 139,78),
    ( 338, -28,-32, 6, -25, 4, 128,79),
    ( 349, 197,-16,-3, -24,  3, 140,86),
    ( 340, 331,-24,-11,-48,-16, 123,80)]
    F,A,B,R=[],[],[],[]
    for i,(x,y,dx,dy,ex,ey,p,q) in enumerate(contour):
        F.append((x+dx,y+dy,153-abs(3*sin(i*2))))
        A.append((x,y,p))
        B.append((np.clip(x+7*sin(i*4)-6*np.sign(x),-350,350),np.clip(y+7*cos(i*3)-6*np.sign(y),-390,390),q))
        R.append((x+ex,y+ey,63+abs(2*sin(i*1.79))))
    f,a,b,r=map(m.points,(F,A,B,R))
    front=lambda i:(128+.349*m.xyz[i][0],143-.349*m.xyz[i][1])
    reverse=lambda i:(384-.349*m.xyz[i][0],143-.349*m.xyz[i][1])
    c=m.points([(-121,-94,142),(100,98,142)])
    m.cap(f,front,'face')
    refine(m,c,front,'face')
    m.connect(a,f,front,'bevelF')
    m.connect(b,r,reverse,'bevelR')
    holes=harness(m,True)
    c=m.points([(-115,92,75),(-134,-117,74)])
    # Interior support points on the hollow back, connected below.
    m.cap(r,reverse,'back',holes)
    refine(m,c,reverse,'back')
    m.strip(a,b,(6,290,500,33),'rock0',0,10)
    m.strip(a,b,(6,333,500,33),'rock1',10,len(a))
    return m.orient()

def refine(m,points,mapper,key):
    for i in points:
        for j,(t,_,k,_) in enumerate(m.tri):
            if k==key and all(area(m.xyz[a],m.xyz[b],m.xyz[i])>0 for a,b in pairs(t)):
                m.tri.pop(j)
                for a,b in pairs(t):
                    q=[a,b,i]
                    m.poly(q,list(map(mapper,q)),key)
                break
        else:raise ValueError('refine')
    old=[tuple(ids) for ids,uv,k,st in m.tri if k==key]
    m.tri=[t for t in m.tri if t[2]!=key]
    for t in relax(old,m.xyz,set()):m.poly(t,list(map(mapper,t)),key)
def mold():
    m=Pattern('mold')
    # Mouth of the two-part casting tool. The centre four stations of
    # the top edge make a real recessed trapezoidal gate.
    outline=[(196,258),(64,260),(30,260),(-30,260),(-64,260),(-192,258),
        (-228,230),(-230,85),(-282,60),(-301,33),(-301,-30),(-283,-56),(-230,-80),
        (-227,-231),(-199,-260),(203,-258),(230,-227),(229,-80),
        (284,-56),(301,-29),(301,35),(280,63),(230,85),(229,229)]
    F=[];A=[];B=[]
    for i,(x,y) in enumerate(outline):
        gate=1<=i<=4
        ear=i in (8,9,10,11,18,19,20,21)
        root=i in (7,12,17,22)
        s=np.sign(x);t=np.sign(y)
        dx,dy=((-11*s,-9*t) if ear else (-14*s,-10*t))
        if root:dx,dy=-13*s,-8*t
        if i in (6,13,16,23):dy=-4*t
        if i in (0,5,14,15):dx=-5*s;dy=-14*t
        A.append((x,y,115 if i in (2,3) else (160 if gate else (140 if ear else 145))))
        B.append((x-s*(2 if ear else 1),y-1*t,80 if ear else 70))
        if not gate:F.append((x+dx,y+dy,154 if ear else 160))
    a,b=m.points(A),m.points(B)
    f=m.points(F);f[1:1]=a[1:5]
    mouth=[(161,178),(40,178),(16,178),(-16,178),(-40,178),(-178,178),
          (-178,-160),(-159,-178),(110,-178),(144,-169),(169,-145),(178,-111),(178,161)]
    i=m.points([(x,y,115 if j in (2,3) else 160) for j,(x,y) in enumerate(mouth)])
    j=m.points([(x*.911,y*.911,100) for x,y in mouth])
    front=lambda n:(142.5+.455*m.xyz[n][0],125-.455*m.xyz[n][1])
    reverse=lambda n:(400-.350*m.xyz[n][0],101-.350*m.xyz[n][1])
    floor=lambda n:(142.5+.425*m.xyz[n][0],125-.425*m.xyz[n][1])
    m.cap(j,floor,'lead')
    m.strip(i,j,(6,350,500,29),'well')
    # Explicit paired rails keep the pouring trough continuous and planar.
    for n in range(1,4):
        q=[f[n],f[n+1],i[n+1],i[n]]
        m.poly(q,list(map(front,q)),['lipE','gate','lipW'][n-1])
    m.connect(a,f,front,'bevelF')
    pinsF=[];pinsR=[]
    for idx,s in enumerate((-1,1)):
        hole=[(s*254+27*cos(k*pi/4),2+27*sin(k*pi/4)) for k in range(8)]
        c=m.points([(x,y,154 if abs(x)>261 else 160) for x,y in hole])
        d=m.points([(x,y,79 if abs(x)>261 else 70) for x,y in hole])
        m.strip(c,d,(293+111*idx,203,101,41),'bore'+str(idx))
        pinsF.append(c);pinsR.append(d)
    frontpath=f[4:]+f[:2]+[i[1]]+i[:1]+i[:3:-1]
    m.cap(frontpath,front,'face',pinsF)
    m.cap(b,reverse,'back',pinsR+harness(m,False))
    m.strip(a,b,(6,254,500,38),'iron0',0,12)
    m.strip(a,b,(6,302,500,38),'iron1',12,len(a))
    return m.orient()

def impression():
    m=Pattern('print')
    def ring(inner):
        for i in range(9):
            a=i*2*pi/9
            t=(1+.095*sin(a*3)+.056*cos(a*4))*(.54 if inner else 1)
            yield (-12+73*t*cos(a)-13*t*sin(a),-12+41*t*sin(a)+32*t*cos(a),
                   117.9+2.4*sin(a*3) if inner else 107.5)
    p,q=m.points(ring(False)),m.points(ring(True))
    c=m.points([(-14,-14,107.1)])[0]
    uv=lambda i:(445+.692*(m.xyz[i][0]+12),448-.92*(m.xyz[i][1]+12))
    m.connect(p,q,uv,'print')
    for i,j in pairs(q):
        t=[i,j,c]
        m.poly(t,list(map(uv,t)),'print',[(1,0),(1,0),(2,0)])
    return m.orient(False)
def patterns():
    return [[mold(),impression()],[slab()]]
if __name__=='__main__':patterns()
