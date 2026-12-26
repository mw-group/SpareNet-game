"""The pan's control sections in metres. Z is up. UV coordinates are atlas pixels."""
from math import sin,cos,pi,tau,radians
import numpy as np
import bake as A

def uv(box,s,t):
    x,y,X,Y=box
    return (x+s*(X-x),y+t*(Y-y))
def panel(box,u0=0.,u1=1.,v0=1.,v1=0.):
    return [uv(box,s,t) for s,t in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]

class Model:
    def __init__(self):
        self.xyz=[];self.tris=[];self.st=[];self.labels=[]
    def vertex(self,p):
        self.xyz.append(tuple(map(float,p)))
        return len(self.xyz)-1
    def face(self,idx,st,out=None):
        for j in range(1,len(idx)-1):
            t=[idx[i] for i in (0,j,j+1)]
            tex=[st[i] for i in (0,j,j+1)]
            if out is not None:
                a,b,c=np.array([self.xyz[i] for i in t])
                if np.dot(np.cross(b-a,c-a),out)<0:t.reverse();tex.reverse()
            self.tris.append(tuple(t));self.st.extend(tex);self.labels.append(self.part)
    def polar(self,a):
        n=np.array((cos(a),sin(a),0.))
        w=np.array((-sin(a),cos(a),0.))
        h=np.array((0.,0.,1.))
        return n,w,h
    def wheel(self,r,z,n):
        return [self.vertex((r*cos(tau*i/n),r*sin(tau*i/n),z)) for i in range(n)]
    def dish(self,far):
        self.part='pan'
        # The profile dives under the roll by 4 m. Rings all have spokes
        # on the sector boundaries; alternate sectors reflect exactly.
        N=24 if far else 48
        top=self.wheel(150,26,N)
        edge=self.wheel(146,20,24 if far else 32)
        middle=self.wheel(79,8.4 if far else 11.85,8)
        hub=self.wheel(14,8.3,8) if not far else [self.vertex((0,0,0))]
        def project(id,k):
            x,y,z=self.xyz[id]
            theta=(k+.5)*tau/8
            dx=(y*cos(theta)-x*sin(theta))*(-1 if k%2 else 1)
            dy=x*cos(theta)+y*sin(theta)
            return A.X+A.U*dx, A.Y-A.V*dy
        def connect(inner,outer):
            n,m=len(inner),len(outer)
            for i in range(m):
                a=round(i*n/m);b=round((i+1)*n/m)
                k=i*8//m
                indices=[inner[a%n],outer[i],outer[(i+1)%m]]
                if a!=b and n>1:indices.append(inner[b%n])
                self.face(indices,[project(v,k) for v in indices],(0,0,-1))
        connect(middle,edge)
        connect(hub,middle)
        self.part='lip'
        for i in range(N):
            j=(i+1)%N
            a=round(i*len(edge)/N);b=round((i+1)*len(edge)/N)
            def s(i,n):return 1-abs((i*8/n)%2-1)
            ids=[edge[a%len(edge)],top[i],top[j]]
            st=[uv(A.lip,s(a,len(edge)),1),uv(A.lip,s(i,N),0),uv(A.lip,s(i+1,N),0)]
            if b!=a:
                ids.append(edge[b%len(edge)]); st.append(uv(A.lip,s(b,len(edge)),1))
            self.face(ids[::-1],st[::-1])
        if far:return
        self.part='boss'
        bottom=self.wheel(11.9,5.7,8)
        for i in range(8):
            j=(i+1)%8
            self.face([bottom[i],bottom[j],hub[j],hub[i]],panel(A.lip,i/8,(i+1)/8,0,1))
        self.face(bottom[::-1],[uv(A.cap,.5+.497*cos(i*tau/8),.5+.497*sin(i*tau/8)) for i in range(7,-1,-1)])
        self.eye()
    def eye(self):
        self.part='eye'
        n,w,h=self.polar(radians(-80))
        rings=[]
        for xo,zo,xi,zi in [(-6.35,5.7,-3.4,5.7),(-3.60,0,-1.98,2.06),(3.60,0,1.98,2.06),(6.35,5.7,3.4,5.7)]:
            rings.append([self.vertex(xo*w+h*zo),
                          self.vertex(xi*w+zi*h+1.56*n),
                          self.vertex(xi*w+zi*h-1.56*n)])
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            for i in range(3):
                j=(i+1)%3
                ids=[a[i],a[j],b[j],b[i]]
                p=np.array([self.xyz[v] for v in a+b])
                out=np.mean([self.xyz[v] for v in ids],axis=0)-p.mean(0)
                self.face(ids,panel([A.bar,A.metal,A.bar][i],0,1,k/3,(k+1)/3),out)
    def homes(self):
        self.part='city'
        # Neighbouring wedge-shaped courts. Open onto the unseen city above.
        homes=[(219,13,7,144,12),(226,17.8,11.6,145,19),
               (233.1,15,16,143,18),(240.1,16.3,8.8,146,11),
               (261,19,10,146,17),(268,11.1,6.9,144,13),
               (305,14,8,145,13),(107,14.2,10,145,12),(114,16,7.2,144,18)]
        for k,(angle,b,h,r,d) in enumerate(homes):
            n,t,z=self.polar(radians(angle))
            foot=[];head=[]
            for x,y in [(-b/2,0),(b/2,0),(b*.09,-d)]:
                foot.append(self.vertex(t*x+n*(r+y)+26*z))
                head.append(self.vertex(t*x*1.065+n*(r+1.25+y)+z*(26+h+.039*x*(-1 if k%2 else 1))))
            for i in range(3):
                j=(i+1)%3
                surface=(A.longhouse if b>=17 else A.house) if i==0 else A.shade
                self.face([foot[i],foot[j],head[j],head[i]],panel(surface))
        self.stair()
        self.gallery()
        self.chair()
    def gallery(self):
        self.part='balcony'
        n,t,z=self.polar(radians(256))
        # A masonry oriel corbelled out just above the rim.
        p=[(-5.4,148,26),(5.4,148,26),(8.,157,28.4),(-8.,157,28.4)]
        seat=self.vertex(148*n+z*26)
        base=[seat,seat]+[self.vertex(x*t+y*n+z*h) for x,y,h in p[2:]]
        high=[self.vertex(1.17*x*t+(y+1.)*n+z*35.5) for x,y,h in p]
        for i in [1,2,3]:
            j=(i+1)%4
            self.face([base[i],base[j],high[j],high[i]],panel(A.rail,0,1 if i==2 else .5),[0,np.array(t),n,-t][i])
        self.face(base[1:], [uv(A.wood,.5,0),uv(A.wood,1,1),uv(A.wood,0,1)],-z)
        self.face([seat,high[0],high[1]],[uv(A.wood,.5,1),uv(A.wood,0,0),uv(A.wood,1,0)],-n)
    def chair(self):
        self.part='leg'
        n,t,z=self.polar(radians(224))
        rings=[]
        for H,u,r,b in [(26,0,117,5.6),(48,-5.5,119,3.28),(56,-8.6,122,6.65)]:
            ring=[]
            for i in range(3):
                theta=i*tau/3-pi/3
                ring.append(self.vertex(n*(r+b*cos(theta))+t*(u+b*sin(theta))+z*(H+(.27*b*sin(theta) if H>26 else 0))))
            rings.append(ring)
        for k,(lo,hi) in enumerate(zip(rings,rings[1:])):
            for i in range(3):
                j=(i+1)%3
                self.face([lo[i],lo[j],hi[j],hi[i]],panel(A.turn if i!=2 else A.wood,0,1,1-k/2,.5-k/2))
    def stair(self):
        self.part='stairs'
        n,w,h=self.polar(radians(243.75))
        # Cantilevered flight. Every step has a true vertical riser and a
        # broken side contour; the sky-facing treads are culled.
        # Keep this contact on the exterior side of the face when coordinates
        # are rounded to float32 on export (50 micrometres of tolerance).
        prof=[(150*cos(pi/48)+.00005,26),(154,26),(154,22.4),(159,22.4),(159,18.8),(164.5,18.8),(164.5,14.4),(149*cos(pi/48)+.00005,24.5)]
        sides=[[self.vertex(n*r+h*z+d*w*4.84) for r,z in prof] for d in [-1,1]]
        for side,d in zip(sides,[-1,1]):
            for tri in [(0,1,7),(1,2,7),(2,6,7),(2,3,4),(2,4,6),(4,5,6)]:
                ids=[side[i] for i in tri]
                self.face(ids,[uv(A.step,(prof[i][0]-148.5)/16.,(26-prof[i][1])/11.6) for i in tri],d*w)
        a,b=sides
        for i in [1,3,5]:
            self.face([a[i+1],b[i+1],b[i],a[i]],panel(A.step,0,1,.63,.41),n)
        self.face([a[7],b[7],b[6],a[6]],panel(A.step,0,1,1,.04),-h)
    def chain(self,angle,far):
        self.part='chain'
        n,t,h=self.polar(radians(angle))
        base=142.9*n+26*h
        # The cut lengths point up toward the suspension of the scales.
        angle0=radians({90:22,210:-36,330:33}[angle])
        L=t*cos(angle0)+n*sin(angle0)
        F=n*cos(angle0)-t*sin(angle0)
        D=h-.275*n
        def cross(alt,span,depth):
            origin=base+alt*(h-.275*n)
            return [self.vertex(origin+x*span*L+y*depth*F) for x,y in [(-1,.44),(1,.44),(0,-.96)]]
        if far:
            a,b,c=cross(37,6.5,6.7)
            for z in (0,60):
                l=self.vertex(base+z*(h-.275*n)-4.0*L-1.3*F)
                r=self.vertex(base+z*(h-.275*n)+4.0*L+1.3*F)
                # End the cast iron with an edge across its thickness.
                rect=A.link if z else A.pair
                def surface(ids,st):
                    if not z:ids.reverse();st.reverse()
                    self.face(ids,st)
                surface([a,b,r,l],panel(rect))
                surface([b,c,r],[uv(rect,0,1),uv(rect,1,1),uv(rect,.5,0)])
                surface([c,a,l],[uv(rect,0,1),uv(rect,1,1),uv(rect,.5,0)])
                surface([r,c,l],[uv(A.bar,0,0),uv(A.bar,.5,1),uv(A.bar,1,0)])
            return
        # The open centre link has a true bore. The two transverse
        # returns share its metal at the welds. Twist each shank to catch
        # a slightly different view of the light.
        def pt(x,y,z):return self.vertex(base+x*L+y*F+z*D)
        def section(z,w,d):
            return [pt(x*w,y*d,z) for x,y in [(-1,1),(1,1),(1,-1),(-1,-1)]]
        low=section(18.9,3.3,6.75)
        up=section(41.1,3.3,6.75)
        # Stations around both faces of the forged eye, CCW from the foot.
        lft=[pt(-7.9,0,z) for z in (26.05,33.95)]
        rgt=[pt(7.9,0,z) for z in (26.05,33.95)]
        inn=[]
        for side in [1,-1]:
            ring=[pt(x,side*2.12,z) for x,z in [(-3.36,24.6),(3.36,24.6),(3.36,35.4),(-3.36,35.4)]]
            inn.append(ring)
            a,b=(0,1) if side>0 else (3,2)
            out=[low[a],low[b],rgt[0],rgt[1],up[b],up[a],lft[1],lft[0]]
            for k in range(4):
                j=(k+1)%4
                y=k*2
                self.face([out[y],out[y+1],ring[j],ring[k]],
                          [uv(A.bar,0,k/4),uv(A.bar,0,j/4 if j else 1),uv(A.bar,1,j/4 if j else 1),uv(A.bar,1,k/4)],F*side)
                self.face([out[y+1],out[(y+2)%8],ring[j]],
                          [uv(A.bar,0,.74),uv(A.bar,0,.99),uv(A.bar,1,.85)],F*side)
        for i,vec in enumerate((D,-L,-D,L)):
            j=(i+1)%4
            self.face([inn[0][i],inn[0][j],inn[1][j],inn[1][i]],panel(A.metal),vec)
        for side,outer,a,b in [(1,rgt,1,2),(-1,lft,0,3)]:
            self.face([outer[0],low[a],low[b]],[uv(A.bar,1,.52),uv(A.bar,0,1),uv(A.bar,0,0)],side*L)
            self.face([outer[1],up[a],up[b]],[uv(A.bar,1,.52),uv(A.bar,0,1),uv(A.bar,0,0)],side*L)
        for z,b in [(0,low),(60,up)]:
            a=[pt(-3.04,4.8,z),pt(3.04,4.8,z),pt(0,-5.7,z)]
            for i in range(4):
                j=(i+1)%4
                ids=[a[min(i,2)],a[min(j,2)],b[j],b[i]]
                st=panel(A.link if i%2 else A.shank)
                if i==2:ids=ids[1:];st=[uv(A.shank,.5,1)]+st[2:]
                if z:ids.reverse();st.reverse()
                self.face(ids,st)
    def build(self,far=False):
        self.dish(far)
        if not far:self.homes()
        for angle in (90,210,330):self.chain(angle,far)
        return self
