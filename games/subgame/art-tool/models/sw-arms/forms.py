"""Patterns laid out in millimetres in the grip's coordinate system.
Loops share vertices, including the two lifting eyes, lashings and ferrules.
All the seams are explicit so that every face corresponds to the brushwork.
"""
from math import sin, cos, pi
import numpy as np
TAU=pi*2
# Atlas boxes in pixels, top left convention. Long axes go from left to right.
areas={'bell':(5,5,507,139), 'sole':(5,149,169,270),'crown':(179,149,299,270),
       'bow':(309,149,507,226), 'chain1':(309,236,369,270),'chain2':(379,236,439,270),'chain3':(449,236,507,270),
       'oak':(5,280,507,344), 'iron':(5,354,507,407), 'blade':(5,417,198,507),
       'pinL':(208,417,282,457),'pinR':(292,417,366,457),
       'smallbow':(376,417,507,457), 'lanyard':(208,467,401,507),
       'end1':(411,467,451,507)}
def uv(name,s,t):
    x,y,X,Y=areas[name]
    return (x+(X-x)*s,y+(Y-y)*t)
def unit(q): return q/np.linalg.norm(q)
class Surface:
    def __init__(self,name):
        self.name=name
        self.P=[];self.F=[];self.T=[]
    def v(self,x,y,z):
        self.P.append(np.array([x,y,z]))
        return len(self.P)-1
    def face(self,f,tex):
        assert len(f)==len(tex)
        # triangulate twisted quads along the more natural diagonal
        if len(f)==4:
            def cost(i):
                a,b,c,d=[self.P[f[(j+i)%4]] for j in range(4)]
                l=np.linalg.norm(a-c)
                u=np.cross(b-a,c-a);v=np.cross(c-a,d-a)
                return l*(1.4-np.dot(unit(u),unit(v)))**.36
            if cost(1)<cost(0): f=f[1:]+f[:1];tex=tex[1:]+tex[:1]
            for idx in [[0,1,2],[2,3,0]]:
                self.face([f[i] for i in idx],[tex[i] for i in idx])
        else:
            self.F.append(tuple(f));self.T.append(tex)
    def path(self,key,loops,S=None,skip=()):
        n=len(loops[0])
        if S is None:
            centers=np.array([np.mean([self.P[i] for i in L],axis=0) for L in loops])
            S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
            S=S/S[-1]
        for k,(L,R) in enumerate(zip(loops,loops[1:])):
            for i in range(n):
                if (k,i) in skip: continue
                j=(i+1)%n
                h=(i+1)/n;g=i/n
                self.face([L[i],L[j],R[j],R[i]],[uv(key,s,t) for s,t in [(S[k],g),(S[k],h),(S[k+1],h),(S[k+1],g)]])
    def sweep(self,points,N=5,twist=0,across=(0,1,0),closed=False):
        # points = x y z radius (and optional depth)
        p=np.asarray([q[:3] for q in points])
        rows=[]
        for i,q in enumerate(points):
            a=unit(p[(i+1)%len(p) if closed else min(i+1,len(p)-1)]-p[i-1 if i or closed else 0])
            b=unit(np.cross(across,a))
            c=np.cross(a,b)
            rows.append([self.v(*(p[i]+q[3]*cos(w)*b+q[-1]*sin(w)*c)) for w in [TAU*j/N+twist for j in range(N)]])
        return rows
    def disk(self,L,key):
        n=len(L)
        p=[uv(key,.5+.495*cos(TAU*i/n),.5+.495*sin(TAU*i/n)) for i in range(n)]
        for i in range(1,n-1):
            self.face([L[j] for j in [0,i,i+1]],[p[j] for j in [0,i,i+1]])
    def cap_at(self,L,k,t,scale=1,cy=.5):
        v=self.v(*np.mean([self.P[i] for i in L],axis=0))
        for i in range(len(L)):
            a=TAU*i/len(L); b=TAU*(i+1)/len(L)
            self.face([v,L[i],L[(i+1)%len(L)]],[uv(k,t,cy),uv(k,t+.03*cos(a)*scale,cy+.18*sin(a)*scale),uv(k,t+.03*cos(b)*scale,cy+.18*sin(b)*scale)])
def roundrow(ob,z,r,dx=0,dy=0,ry=None):
    return [ob.v(dx-r*cos(t),dy-(ry or r)*sin(t),z) for t in [TAU*i/8 for i in range(8)]]
def maul():
    m=Surface('sw-maul')
    shaft=[(-250,21,-2,0),(-236,26,-2,0),(-198,23,-2,0),(-112,20,0,0),(104,20,0,0),
           (223,18,2,0),(478,21,6,3),(788,22,4,2),(968,24,0,0),(983,34,0,0),(1056,45,0,0),(1085,62,0,0),(1100,57,0,0)]
    wood=[roundrow(m,*q) for q in shaft]
    m.path('oak',wood,[(q[0]+250)/1350 for q in shaft]);m.disk(wood[0],'end1')
    # Rounded square with a slightly bashed-in corner. Variable heights along
    # the skirt and a little extra relief under the paired diagonal hitches.
    quarter=[(-1,0),(-.975,-.62),(-.787,-.946),(-.422,-1),(0,-1)]
    side=quarter+[(-a,b) for a,b in quarter[-2::-1]]
    outline=side+[(a,-b) for a,b in side[-2:0:-1]]
    cols=[]
    lip=[0,1,-6,0,2,-1,11,-2,-5,5,1,0,-2,-4,5,1]
    dent=[0,-4,0,-4,0,-1,-11,-13,-1,0,-1,-5,-2,0,0,-6]
    for i,(a,b) in enumerate(outline):
        dist=min(i%8,8-i%8)
        s=.19*dist-.08;l=.19*(8-dist)-.08
        ts=[0,.089,.174,.232,.646,.906,1.]
        for c in ([s,l] if s!=l else [s]):
            for t in [c,c-.108,c+.108]:
                if .025<t<.976 and min(abs(t-v) for v in ts)>.052: ts.append(t)
        col=[]
        for t in sorted(ts):
            r=np.interp(t,[0,.089,.174,.232,.646,.906,1],[.89,1,.993,.944,.884,.787,.644])
            z=np.interp(t,[0,.089,.174,.232,.646,.906,1],[1102,1125,1153,1167,1306,1372,1393])
            relief=max(0,1.0-min(abs(t-s),abs(t-l))/.128)
            r+=relief*.091
            if dist==0 and t<.22: r+=.042
            dx=(dent[i]*max(0,1-abs(t-.115)*3.8))
            z+=lip[i]*max(0,1-t*1.8)+sin(i*2.64+t*5)*1.3
            x=(r*211+dx)*a; y=(r*148+dx)*b
            if t>.90: z+=relief*6
            col.append((t,m.v(x,y,z)))
        cols.append(col)
    # Ladder strips with local extra loops supporting the binding.
    for i,L in enumerate(cols):
        R=cols[(i+1)%16]
        a=b=0
        while a<len(L)-1 or b<len(R)-1:
            A=L[a+1][0] if a+1<len(L) else 3
            B=R[b+1][0] if b+1<len(R) else 3
            row=[(L[a],i),(R[b],i+1)]
            if B<=A+.029: b+=1;row.append((R[b],i+1))
            if A<=B+.029: a+=1;row.append((L[a],i))
            m.face([p for ((t,p),j) in row],[uv('bell',j/16,1-t) for ((t,p),j) in row])
    low=[c[0][1] for c in cols]; high=[c[-1][1] for c in cols]
    def planar(k,ids):
        r,d=(410,305) if k=='sole' else (292,215)
        m.face(ids,[uv(k,.5+m.P[i][0]/r,.5-m.P[i][1]/d) for i in ids])
    for i in range(8):
        a,b=wood[-1][i],wood[-1][(i+1)%8]
        c,d,e=low[i*2],low[i*2+1],low[(i*2+2)%16]
        planar('sole',[a,c,d]);planar('sole',[a,d,e,b])
    # Flared root of the eye is the crown of the bell, no plugged ends.
    mid=[m.v(0,y,1391) for y in (-44,0,44)]
    rings=[]
    for sign in [-1,1]:
        base=[]
        for j in range(8):
            th=TAU*j/8
            base.append(m.v(sign*(53+34*cos(th)),-42*sin(th),1394+2*cos(th)))
        border=([high[(8-i)%16] for i in range(-1,5)] if sign==1 else [high[i%16] for i in range(-1,5)])
        border=border[1:]+mid+([high[i] for i in (12,11,10,9)] if sign==1 else [high[i] for i in (12,13,14,15)])
        for j,(u,v) in enumerate(zip([0,1,3,5,6,7,9,11],[1,3,5,6,7,9,11,12])):
            a,b=base[j],base[(j+1)%8]
            if v-u==2:
                planar('crown',[a,border[u],border[u+1]])
                u+=1
            planar('crown',[a,border[u],border[v%12],b])
        rings.append(base)
    bow=[rings[0]]
    for ang in np.linspace(-.26,pi+.26,11):
        row=[]
        for j in range(8):
            th=TAU*j/8
            r=61+(29+2.3*sin(ang*6.1+th))*cos(th)
            row.append(m.v(-r*cos(ang)+2*sin(ang),-32*sin(th),1429+r*sin(ang)))
        bow.append(row)
    m.path('bow',bow+[rings[1]])
    return m

def pole():
    m=Surface('sw-pole')
    # A single length of iron from the returning eye, through the weigh beam,
    # to the narrow diamond bevel of the ground point.
    shaft=[(-494,18),(-387,14.5),(-374,22),(-355,23),(-336,21.5),(-322,14),
           (-81,19.5),(205,20),(923,16),(1300,13.1),(1334,20),(1366,20)]
    rows=[roundrow(m,*q) for q in shaft]
    holes=[(k,i) for k in [2,3] for i in [3]]+[(10,i) for i in [7,0,3,4]]
    m.path('iron',rows,[(z+494)/1860 for z,r in shaft],holes)
    # Shallow lenticular blade bevels. Shoulders retain the old black scale.
    point=[rows[-1]]
    for z,w,d,lean in [(1387,23,11.5,0),(1461,41,9,1),(1614,24,6.8,-1)]:
        point.append([m.v(lean+w*a,d*b,z) for a,b in [(-1,0),(-.70,-.72),(.29,-1),(.77,-.62),(1,0),(.73,.59),(.25,1),(-.67,.65)]])
    tip=m.v(-3,0,1700)
    ss=[(m.P[v[0]][2]-1366)/334 for v in point]
    m.path('blade',point,ss)
    for i in range(8):
        m.face([point[-1][i],point[-1][(i+1)%8],tip],[uv('blade',ss[-1],i/8),uv('blade',ss[-1],(i+1)/8),uv('blade',1,(i+.5)/8)])
    # Cross pin is forged continuously into both sides of the bolster.
    for side,offset,key in [(-1,0,'pinL'),(1,4,'pinR')]:
        root=[rows[-2][(offset+i)%8] for i in [-1,0,1]]+[rows[-1][(offset+i)%8] for i in [1,0,-1]]
        arm=[root]
        for x,r in [(44,13),(127,11.6),(136,17.5),(150,14)]:
            arm.append([m.v(side*x,-side*r*cos(a),1350+r*sin(a)) for a in [-pi/6-i*TAU/6 for i in range(6)]])
        m.path(key,arm,[0,.185,.633,.696,.757])
        m.cap_at(arm[-1],key,.924,1.15)
    # Bottom eye: split the eight-sided shaft into two five-sided branches.
    L=rows[0]
    eye=[[L[i] for i in [0,1,2,6,7]]]
    for ang in np.linspace(-.69,pi+.69,9):
        loop=[]
        for i in range(5):
            a=TAU*i/5
            loop.append(m.v(-(37.3+10.2*cos(a))*cos(ang),-11*sin(a),-553-(37.5+10.2*cos(a))*sin(ang)))
        eye.append(loop)
    eye.append([L[i] for i in [4,3,2,6,5]])
    m.path('smallbow',eye)
    # Cord comes out of two neighbouring turns of the hitch.
    # Keep it in a gentle, asymmetric folded teardrop like an unloaded sling.
    loop=[]
    for k in [2,3]:
        loop.append([rows[k][3],rows[k][4],rows[k+1][4],rows[k+1][3]])
    path=[(34,-10,-386,9.5),(39,-12,-428,10.2),(48,-12,-475,10),(59,-11,-512,9.4),
          (75,-9,-531,9.8),(95,-7,-529,10.0),(106,-5,-512,9.8),(99,-4,-480,10.1),
          (68,-6,-412,10),(46,-7,-361,10)]
    strands=m.sweep(path,4,-pi*3/4)
    # Match each end of the returning cord with the neighbouring opening.
    def aligned(S,target):
        options=[]
        for a in [S,S[::-1]]:
            for i in range(len(S)):
                L=a[i:]+a[:i]
                options.append((sum(np.linalg.norm(m.P[j]-m.P[k])**2 for j,k in zip(L,target)),L))
        return min(options)[1]
    m.path('lanyard',[aligned(loop[0],strands[0])]+strands+[aligned(loop[1],strands[-1])])
    # Oval links, alternating planes with actual daylight between them.
    # Last is broken open. Square stock turned on the bias.
    for k in range(3):
        plane=[1.26,2.83,1.028][k]
        axis=(sin(plane),-cos(plane),0)
        path=[]
        angles=np.arange(8)*TAU/8 if k<2 else np.linspace(-2.37,2.49,7)
        for t in angles:
            y=27*sin(t)
            path.append((108+y*axis[1]+(9 if k==2 and t<-.8 else 0),-y*axis[0],1335-k*61+40*cos(t),8.9))
        R=m.sweep(path,4,0,axis,k<2)
        if k<2: m.path('chain'+str(k+1),R+[R[0]])
        else:
            m.path('chain3',R,np.linspace(.22,1,len(R)))
            m.cap_at(R[0],'chain3',.05,.70,.225)
            m.cap_at(R[-1],'chain3',.05,.70,.775)
    return m
