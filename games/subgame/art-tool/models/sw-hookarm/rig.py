"""Weigher controls. Distances here in mm. Blender space, forward = -Y.
Each pose holds joint positions and world space rotations relative to bind.
The two-link controls take world-space targets and pole directions.
"""
import numpy as np
from math import sin,cos,pi,sqrt,radians
def v(*q): return np.array(q,dtype=float)
X,Y,Z=np.eye(3)
F=-Y
I=np.eye(3)
O=0*Z
def length(a):return np.linalg.norm(a)
def unit(a):return a/max(1e-10,length(a))
def lerp(a,b,t):return a+(b-a)*t
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def rot(ax,angle):
    x,y,z=unit(ax)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+k*sin(radians(angle))+k@k*(1-cos(radians(angle)))
def yaw(d):return rot(Z,d)
def nod(d):return rot(X,d)
def lean(d):return rot(Y,d)
def turn(a,b,opposite=Y):
    a,b=unit(a),unit(b)
    z=np.cross(a,b)
    if length(z)<1e-7:return I if a@b>0 else rot(opposite,180)
    return rot(z,np.degrees(np.arccos(np.clip(a@b,-1,1))))
def solve(a,b,pole,l1,l2):
    u=unit(b-a)
    r=np.clip(length(b-a),abs(l1-l2)+.001,l1+l2)
    h=(r*r+l1*l1-l2*l2)/(2*r)
    perp=unit(pole-(u@pole)*u)
    return a+u*h+sqrt(max(l1*l1-h*h,0))*perp,a+u*r
def frame(ax,ref):
    a=unit(ax)
    c=unit(np.cross(a,ref))
    return np.stack([a,np.cross(c,a),c],axis=1)
sides={'R':-1,'L':1}
bones={}
def add(n,p,a,b):
    bones[n]=(p,a,b)
hips=1080*Z
add('root',None,O,150*F)
add('hips','root',hips,1220*Z)
add('spine','hips',1220*Z,1410*Z)
add('chest','spine',1410*Z,1675*Z)
add('neck','chest',1675*Z,v(0,-11,1800))
add('head','neck',v(0,-11,1800),1990*Z)
A=v(-182,0,1635)
W=v(-441,-335,442)
E,_=solve(A,W,v(-.39,1,0),750,850)
D=unit(W-E)
AL=v(183,0,1635)
EL=v(263,30,1293)
WL=v(292,-59,1010)
for s,k in sides.items():
    a,e,w=(A,E,W) if s=='R' else (AL,EL,WL)
    add('shoulder'+s,'chest',v(36*k,0,1615),a)
    add('arm'+s,'shoulder'+s,a,e)
    add('fore'+s,'arm'+s,e,w)
    h=v(k*92,0,1080)
    j=v(k*101,-17,575)
    f=v(k*108,0,93)
    t=v(k*121,-155,30)
    add('leg'+s,'hips',h,j)
    add('shin'+s,'leg'+s,j,f)
    add('foot'+s,'shin'+s,f,t)
    add('toe'+s,'foot'+s,t,t+64*F)
    add('apron'+('1' if s=='R' else '2'),'hips',v(95*k,-111,1105),v(110*k,-165,440))
add('handL','foreL',WL,v(298,-69,922))
add('fingerL','handL',v(314,-95,924),v(323,-120,815))
add('fingersL','handL',v(288,-62,924),v(280,-68,861))
add('cord','foreR',W-100*D,W)
add('hook','foreR',W,W-395*Z)
add('weights','chest',v(0,-154,1545),v(0,-190,1320))
def start(n):return bones[n][1]
def axis(n):return bones[n][2]-start(n)

class Pose:
    def __init__(self):
        self.p={n:start(n) for n in bones}
        self.r={n:I for n in bones}
        self.scale=1
        self.errors={}
    def attach(self,n,r=None):
        p,a,b=bones[n]
        self.p[n]=self.p[p]+self.r[p]@(a-start(p))
        self.r[n]=self.r[p] if r is None else r
    def trunk(self,h,hip,spine,chest,neck,head):
        self.p['hips'],self.r['hips']=h,hip
        for n,m in zip(('spine','chest','neck','head'),(spine,chest,neck,head)):self.attach(n,m)
        for n in ('weights','apron1','apron2'):self.attach(n)
    def chain(self,n,m,target,pole,spin=False):
        self.attach(n)
        a=self.p[n]
        b,c=solve(a,target,pole,length(axis(n)),length(axis(m)))
        self.errors[n]=length(target-c)
        self.p[m]=b
        if spin:
            for bone,d in [(n,b-a),(m,c-b)]:
                self.r[bone]=frame(d,np.cross(pole,c-a))@frame(axis(bone),np.cross(axis(n),axis(m))).T
        else:
            origin=self.r[bones[n][0]] if n=='armL' else I
            self.r[n]=turn(origin@axis(n),b-a)@origin
            self.r[m]=turn(origin@axis(m),c-b)@origin
    def leg(self,s,ankle,shoe=I,pole=F):
        self.chain('leg'+s,'shin'+s,ankle,pole)
        self.attach('foot'+s,shoe)
        self.attach('toe'+s)
    def arm(self,s,target,pole,lift=0,reach=0,twist=None):
        k=sides[s]
        self.attach('shoulder'+s,self.r['chest']@yaw(-k*reach)@lean(-k*lift))
        self.chain('arm'+s,'fore'+s,target,pole,s=='R')
        if twist is not None:
            self.r['arm'+s],self.r['fore'+s]=twist
        if s=='L':
            self.attach('handL')
            self.attach('fingerL')
            self.attach('fingersL')
        else:
            self.attach('cord')
            self.attach('hook',I)
    def swivel(self):
        # Let the leader unroll with the iron about the forearm centreline.
        # Both endpoints stay fixed.
        r=self.r['hook']
        self.r['cord']=turn(r@D,self.r['foreR']@D)@r
        return self
    def fly(self,scale):
        self.scale=float(np.clip(scale,1,60))
        self.p['hook']=self.p['cord']+self.r['cord']@(D*100*self.scale)
    def matrix(self,n):
        r=self.r[n]
        if n=='cord':r=r@(I+(self.scale-1)*np.outer(D,D))
        return np.column_stack([r,self.p[n]-r@start(n)])
    def deform(self,m):
        pal=np.array([self.matrix(n) for n in bones])
        trans=(m.weights@pal.reshape(len(bones),12)).reshape(-1,3,4)
        return np.einsum('bij,bj->bi',trans,np.column_stack([m.V,np.ones(len(m.V))]))
