"""Hand-built profiles. Millimetres, Z up, the front faces -Y. UVs in texels from top left."""
import numpy as np
import math, itertools
from math import sin,cos,pi
TAU=2*pi
def unit(x):return x/np.linalg.norm(x)
class Skin:
    def __init__(self,name,origin=(0,0,0)):
        self.name=name; self.xyz=[]; self.faces=[]; self.uv=[]; self.origin=origin
    def point(self,p):
        self.xyz.append(tuple(p))
        return len(self.xyz)-1
    def face(self,f,uv):
        self.faces.append(tuple(f)); self.uv.append(tuple(uv))
    def center(self):
        p=np.array(self.xyz)
        self.xyz=list(map(tuple,p-(p.min(axis=0)+p.max(axis=0))*.5))
    def strip(self,A,B,ua,ub,rev=False):
        # Zip loops of differing density. Choose the shortest diagonal.
        i=j=0;m=len(A);n=len(B)
        while i<m or j<n:
            da=(i+1)/m if i<m else 2
            db=(j+1)/n if j<n else 2
            a=A[i%m]; b=B[j%n]; p=ua(i/m); q=ub(j/n)
            if abs(da-db)<1e-6:
                aa=A[(i+1)%m]; bb=B[(j+1)%n]
                pp=ua(da);qq=ub(db)
                if math.dist(self.xyz[a],self.xyz[bb])<math.dist(self.xyz[aa],self.xyz[b]):
                    tris=[([a,aa,bb],[p,pp,qq]),([a,bb,b],[p,qq,q])]
                else:tris=[([a,aa,b],[p,pp,q]),([aa,bb,b],[pp,qq,q])]
                i+=1;j+=1
            elif (i+.5)/m < (j+.5)/n and i<m or j==n:
                tris=[([a,A[(i+1)%m],b],[p,ua(da),q])];i+=1
            else:
                tris=[([a,B[(j+1)%n],b],[p,ub(db),q])];j+=1
            for f,uv in tris:
                if rev: f.reverse();uv.reverse()
                self.face(f,uv)
    def close(self,row,u,v,r,flip=False):
        ids=list(range(len(row)))
        if flip: ids.reverse()
        # Balanced triangulation across the flat cut, no invisible internal lid.
        def emit(i,j):
            if j-i<2:return
            k=(i+j)//2
            f=[ids[h] for h in (i,k,j)]
            self.face([row[h] for h in f],[(u+r*sin(h*TAU/len(row)),v-r*cos(h*TAU/len(row))) for h in f])
            emit(i,k);emit(k,j)
        emit(0,len(row)-1)
# z, radius, count, image y on the main unwrap. Mouth has a slight wave.
profile=[
 (-35,17.95,12,257),(-32.9,22.15,14,248),(-27.2,29.13,16,229),
 (-18.45,35.22,18,207),(-1.85,37.91,18,162),(7.8,37.19,20,137),
 (16,33.78,20,114),(24.2,28.1,18,91),(31.15,19.42,14,69),(36,11.15,12,43),
 (42.4,7.4,8,12),(51,6.78,8,479),(105,6.83,8,316),
 (110.4,8.12,8,301),(112.5,11.15,8,292),(115.15,10.48,8,280),
 (116.1,6.12,8,269),(123.6,7.15,8,280),(124.85,6.07,8,269)]
def swivel(z):
    return (.72*math.sin(.043*z)+.004*z, .32*math.sin(.062*z)-.004*z)
def glasspoint(i,t):
    z,r,n,_=profile[i]
    a=t*TAU
    dx,dy=swivel(z)
    phi=.009*sin(a*3+.038*z)+.006*sin(5*a-.022*z)
    r*=1+phi+.009*sin(2*a+1)+(.024*sin(a*3-1.2) if i>12 else 0)
    if i in [1,2,3,4,5,6,7,8,9]:
        z+=min(1,(i-1)*.22+.19)*(.46*sin(2*a+.5)+.24*cos(3*a-1.7))
    if i in range(13,17):
        z+=.96*sin(2*a+.4)+.41*sin(3*a+.5)+.13*sin(a)
    if i>=17:z+=.36*sin(a)+.21*sin(3*a)
    return np.array([dx+r*sin(a),dy-r*cos(a)*(.955 if i<=9 else .997),z])
def bottle():
    s=Skin('flask')
    rows=[[s.point(glasspoint(i,j/q[2])) for j in range(q[2])] for i,q in enumerate(profile)]
    for i in range(len(rows)-1):
        x,w=(6,500) if i<=9 else ((6,145) if i<16 else (164,146))
        y1=506 if i==10 else 307 if i==16 else profile[i][3]
        y2=profile[i+1][3]
        s.strip(rows[i],rows[i+1],lambda t:(x+w*t,y1),lambda t:(x+w*t,y2))
    s.close(rows[0],456,318,47,True)
    s.close(rows[-1],358,305,35)
    return s

def layer():
    # The glass is opaque. Offset a curved painted bank to refract the deposit onto its wall.
    # The straight lower wall and matching subdivisions keep the two edges
    # registered. Uneven grains break up the level of the top edge.
    s=Skin('salt',(0,0,-18.45))
    loops=[]
    for i in (3,4):
        row=[]
        for j in range(18):
            t=j/18;a=TAU*t
            p=glasspoint(i,t)
            if i==4:
                delta=1.78+.78*cos(3*a+.6)+.72*sin(7*a)
                p[:2]+=(glasspoint(3,t)[:2]-p[:2])*delta/16.6
                p[2]-=delta
            else:p[2]=-18.45
            p[:2]+=.34*np.array([sin(a),-cos(a)])
            row.append(s.point(p))
        loops.append(row)
    s.strip(*loops,lambda t:(164+t*342,435),lambda t:(164+t*342,377))
    return s

def binding(index):
    s=Skin('knot'+str(index+1))
    mid=101.85-index*5.64
    angle=math.radians([42,77,51,110,28,104,69,104,45,82][index])
    direction=[1,1,-1,1,1,-1,1,-1,1,1][index]
    half=[1.67,1.54,1.59,1.66,1.52][index%5]
    skew=[-1.36,.79,.49,-.85,1.04,-.79,.85,-1.11,.56,1.15][index]
    dx,dy=np.array(swivel(51))+(np.array(swivel(105))-swivel(51))*((mid-51)/54)
    def anchor(a,d,h,k=0):
        return np.array([dx+d*sin(a)+k*cos(a),dy-d*cos(a)+k*sin(a),mid+h])
    hoops=[]
    for j in range(10):
        t=j/8
        a=angle+direction*TAU*t
        z=skew*(t-.5)+.26*sin(2*a+index)
        fat=half*(1+.08*sin(j*3+index))
        r=7.82+.095*cos(j+index)
        if j==0:r=7.72;a+=direction*.19;fat*=.78
        if j==7:r=8.25;fat=half*1.1
        if j==8:r=10.43;fat=2.46;z=skew*.20;a-=direction*.20
        if j==9:r=12.47;fat=1.32;z=.22*skew;a=angle+direction*.27
        hoops.append([s.point(anchor(a,r-.12,z-fat)),s.point(anchor(a,r-.08,z+fat))])
    tail=[18.1,16.6,18,15.4,17.6,16.1,18.1,15.6,16.3,17][index]
    k=[4.5,2.65,-4.0,4.5,4,-5,4,-3.8,5.5,3.45][index]
    dz=[1.84,-1.65,.1,-1.22,1.42,.21,-.83,1.82,.32,-1.85][index]
    hoops.append([s.point(anchor(angle,tail-.91,dz-1.37,k-.85)),s.point(anchor(angle,tail+1.07,dz+1.42,k+.9))])
    xs=[164+j*30 for j in range(8)]+[410,441,506]
    for j in range(10):
        low,high=hoops[j]; low2,high2=hoops[j+1]
        f=[low,low2,high2,high]
        uv=[(xs[j],504),(xs[j+1],504),(xs[j+1],449),(xs[j],449)]
        if direction<0:f.reverse();uv.reverse()
        s.face(f,uv)
    return s
def cord():
    # Uneven tension on the old corners is intentional. A fan at each end is
    # cut from the last cross-section, sharing edges with the main rope.
    s=Skin('cord')
    xy=np.array([(15.6,10.4),(7.3,12.82),(-.12,16.45),(-7.8,18.1),(-14.2,16.9),
                 (-18.7,12.9),(-22.2,5.75),(-23.83,-2.4),(-23.3,-10.5),
                 (-20.6,-16.75),(-14.1,-19.05),(-6.2,-18.4),(.8,-15.1),(7.8,-11.63),
                 (14.52,-10.12),(21.2,-10.93)])
    z=[1.2,.6,.3,.35,.1,.4,1.4,1.65,1.05,.2,.2,.2,.55,.7,.4,.55]
    P=np.column_stack([xy,z])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    P*=118/arc[-1];arc*=118/arc[-1]
    T=[unit(P[min(j+1,15)]-P[max(0,j-1)]) for j in range(16)]
    L=[unit(np.cross([0,0,1],t)) for t in T]
    Z=[unit(np.cross(t,l)) for t,l in zip(T,L)]
    rows=[]
    for j in range(16):
        row=[]
        for i in range(6):
            a=i*TAU/6
            r=(2.16+.1*sin(j*2+.1))*(1+.13*sin(2*a-TAU*arc[j]/8.7))
            if j in (0,15):r=2.38
            row.append(s.point(P[j]+r*(cos(a)*L[j]+sin(a)*Z[j])))
        rows.append(row)
    def stripuv(k,j,t):
        x0=158 if k==0 else 7
        x1=356 if k==4 else 505
        x=x0+(x1-x0)*(arc[j]-arc[3*k])/(arc[3*k+3]-arc[3*k])
        return (x,7+k*102+t*90)
    for j in range(15):
        k=j//3
        s.strip(rows[j],rows[j+1],lambda t:stripuv(k,j,t),lambda t:stripuv(k,j+1,t))
    for end in [0,1]:
        j=15*end; sign=end*2-1
        A=rows[j]
        # Split the hexagonal last section into three closed wedges with a
        # double point at the middle. Each tuft has its own limp bend.
        def pt(u,v,w):
            return s.point(P[j]+u*sign*T[j]+v*L[j]+w*Z[j])
        for a,(inds,proj) in enumerate([([5,0,1],1),([1,2,4,5],0),([2,3,4],-1)]):
            front=a==0
            length=([9.4,11.8,9.4],[10.8,10.52,11.3])[end][a]
            bend=.62*end
            if proj:
                b=pt(length*.47,proj*4.08+bend,.25*proj+1.15)
                c=pt(length,proj*(5.34 if end else 5.86)+bend,1.22+proj*1.02)
                h,t,k=[A[i] for i in inds]
                faces=[(h,t,b),(t,k,b),(k,h,c),(h,b,c),(b,k,c)]
            else:
                b=pt(5,.87+bend,1.55)
                c=pt(4,-1.38+bend,1.19)
                d=pt(length+.55,1.96+bend,1.2)
                e=pt(length-1.34,-1.55+bend,-.43)
                h,t,k,l=[A[i] for i in inds]
                faces=[(h,t,c),(c,b,h),(t,k,c),(k,l,e),(l,b,e),(k,e,c),(c,e,b),(b,d,h),(l,h,d),(b,l,d)]
            # Project the end fans into the two unused ends of the strip.
            # Give opposite sides their own fibres in paint.
            for face in faces:
                if sign<0:face=face[::-1]
                uv=[]
                for idx in face:
                    d=np.array(s.xyz[idx])-P[j]
                    u=(148 if not end else 366)+np.dot(d,T[j])*10.95
                    v=(52 if not end else 460)+np.dot(d,L[j])*6.1+np.dot(d,Z[j])*.54
                    uv.append((u,v))
                s.face(face,uv)
    s.center()
    return s

def crystal():
    # Cleave a rough halite habit by planes then cut back every trihedral corner.
    # Distinct setbacks on each edge leave broad, relatively flat cleavage faces.
    s=Skin('salt')
    cuts=[((1,-.1,.08),14.2),((-1,.025,-.09),14.1),
          ((.095,1,.04),11.6),((.02,-1,.09),11),
          ((.095,-.02,1),10.8),((-.04,.09,-1),10.8),
          ((-.78,-.5,.36),15.25),((.92,-.36,-.47),15.8),
          ((.47,.57,.83),15.1),((-.6,.32,-.86),15.8),
          ((-.27,.61,.75),15.08),((.43,-.38,.83),14.73),
          ((-.27,-.68,-.79),14.9),((.27,.74,-.6),14.9),((-.5,-.19,.93),13.87)]
    normals=np.array([unit(np.array(n)) for n,_ in cuts]); ds=np.array([d for _,d in cuts])
    corners=[]
    for tri in itertools.combinations(range(len(cuts)),3):
        ix=list(tri)
        if abs(np.linalg.det(normals[ix]))<.001:continue
        x=np.linalg.solve(normals[ix],ds[ix])
        if (normals@x-ds).max()<.0001: corners.append((x,tri))
    bevel={}
    for m,(p,tri) in enumerate(corners):
        for f in tri:
            neighbors=[]
            for g in tri:
                if g==f:continue
                q=next(q for q,ng in corners if f in ng and g in ng and ng!=tri)
                w=(1.13+.65*cos(g*2.3+f*4.8+m*1.2))
                neighbors.append(unit(q-p)*min(np.linalg.norm(q-p)*.315,w))
            bevel[m,f]=s.point(p+sum(neighbors))
    center=np.array(s.xyz).mean(axis=0)
    def patch(ids):
        p=np.array([s.xyz[i] for i in ids])
        c=p.mean(axis=0)
        normal=unit(np.cross(p[1]-p[0],p[2]-p[0]))
        if normal@(c-center)<0:normal=-normal
        u=unit(p[0]-c);v=np.cross(normal,u)
        order=np.argsort(np.arctan2((p-c)@v,(p-c)@u))
        ring=[ids[i] for i in order]
        while len(ring)>3:
            # Trim along a short diagonal.
            pick=min(range(len(ring)),key=lambda i:math.dist(s.xyz[ring[i-2]],s.xyz[ring[i]]))
            s.face([ring[pick-2],ring[pick-1],ring[pick]],[])
            ring.pop(pick-1)
        s.face(ring,[])
    for f in range(len(cuts)):
        ids=[bevel[m,f] for m,(p,t) in enumerate(corners) if f in t]
        if ids:patch(ids)
    for f,g in itertools.combinations(range(len(cuts)),2):
        ids=[bevel[m,h] for m,(p,t) in enumerate(corners) if f in t and g in t for h in [f,g]]
        if ids:patch(ids)
    for m,(p,t) in enumerate(corners):patch([bevel[m,f] for f in t])
    s.center()
    p=np.array(s.xyz); p*=30/np.ptp(p,axis=0).max()
    s.xyz=list(map(tuple,p))
    # UV unwrap by best projection with a close fit to each chart.
    s.charts=[[] for i in range(6)]
    for i,f in enumerate(s.faces):
        a,b,c=p[list(f)]
        n=unit(np.cross(b-a,c-a))
        k=np.argmax(abs(n));side=int(k*2+(n[k]<0))
        s.charts[side].append(i)
    for side,fl in enumerate(s.charts):
        axes=[k for k in range(3) if k!=side//2]
        flat=p[:,axes]
        q=flat[np.array([s.faces[i] for i in fl]).ravel()]
        uv=(flat-q.min(axis=0))/np.ptp(q,axis=0)*[241,155]+[8+256*(side%2),8+170*(side//2)]
        for i in fl:s.uv[i]=uv[list(s.faces[i])].tolist()
    return s
def pieces():
    return {'sw-flask':[bottle(),*(binding(i) for i in range(10)),layer()],
            'sw-flask-cord':[cord()],'sw-flask-salt':[crystal()]}
