"""Carrier posing API. All targets are in Blender metres. X left, -Y forward.
A Pose stores world positions and rotations relative to the sculpt (identity
means rest). Use torso first, then wrist and ankle targets. Pole vectors are
directions from the line of the two-bone chain, not positions.
"""
import numpy as np
from math import sin,cos,radians,sqrt,pi
def v(*x): return np.array(x,float)
X,Y,Z=np.eye(3)
I=np.eye(3)
O=v(0,0,0)
def length(a): return np.linalg.norm(a)
def unit(a):return a/max(1.e-12,length(a))
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def frame(a,pole):
    x=unit(a);z=unit(np.cross(a,pole))
    return np.stack([x,np.cross(z,x),z],axis=1)
def mix(a,b,t):return a+t*(b-a)
def smooth(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
sides={'L':1,'R':-1}
bones={}
def bone(name,parent,p,q):
    bones[name]=(parent,v(*p)*.001,v(*q)*.001)
bone('root',None,(0,0,0),(0,-160,0))
bone('hips','root',(0,245,812),(0,166,995))
bone('spine','hips',(0,166,995),(0,-121,1140))
bone('chest','spine',(0,-121,1140),(0,-621,1200))
bone('neck','chest',(0,-621,1200),(0,-862,1160))
bone('head','neck',(0,-862,1160),(0,-997,980))
bone('jaw','head',(0,-979,951),(0,-1108,816))
for k,s in sides.items():
    a=(s*522,-400,1250);e=(s*845,-281,880);w=(s*921,-551,358)
    bone('shoulder'+k,'chest',(s*103,-352,1230),a)
    bone('arm'+k,'shoulder'+k,a,e)
    bone('fore'+k,'arm'+k,e,w)
    bone('hand'+k,'fore'+k,w,(s*921,-551,70))
    h=(s*204,245,810);b=(s*431,-48,444);d=(s*355,238,141)
    bone('leg'+k,'hips',h,b)
    bone('shin'+k,'leg'+k,b,d)
    bone('foot'+k,'shin'+k,d,(s*397,4,51))
    bone('toe'+k,'foot'+k,(s*397,4,51),(s*430,-154,42))
bone('lead','chest',(0,-156,1540),(0,-156,1930))
for k,s in sides.items():
    bone('hair'+str(1 if s==1 else 2),'head',(s*152,-1010,985),(s*145,-976,479))
bone('rags','hips',(0,-183,717),(0,-243,412))
def rest(name):return bones[name][1]
def pole_of(n,m):
    a,b,c=rest(n),rest(m),bones[m][2]
    d=unit(c-a)
    return unit(b-a-d*((b-a)@d))

class Pose:
    def __init__(self):
        self.world={n:(p,I) for n,(_,p,q) in bones.items()}
        self.error={}
        self.plant=set()
    def pos(self,n):return self.world[n][0]
    def rot(self,n):return self.world[n][1]
    def point(self,n,p):return self.pos(n)+self.rot(n)@(p-rest(n))
    def attach(self,n,R=None):
        par=bones[n][0]
        self.world[n]=(self.point(par,rest(n)),self.rot(par) if R is None else R)
    def torso(self,offset=O,hips=I,spine=I,chest=I,neck=I,head=I,load=I,hair=I,cloth=I,jaw=I):
        self.world['hips']=(rest('hips')+offset,hips)
        for name,r in [('spine',spine),('chest',chest),('neck',neck),('head',head),
                       ('jaw',head@jaw),('lead',chest@load),('hair1',head@hair),
                       ('hair2',head@hair),('rags',hips@cloth)]:
            self.attach(name,r)
    def _solve(self,n,m,end,target,R,pole):
        self.attach(n)
        a=self.pos(n)
        p,q,r=rest(n),rest(m),rest(end)
        l1,l2=length(q-p),length(r-q)
        axis=unit(target-a)
        d=np.clip(length(target-a),abs(l1-l2)+.005,l1+l2-.0002)
        b=a+d*axis
        bend=pole_of(n,m)
        if pole is None:pole=bend
        side=unit(pole-axis*(axis@pole))
        u=(l1*l1-l2*l2+d*d)/(2*d)
        mid=a+u*axis+sqrt(max(0,l1*l1-u*u))*side
        self.world[n]=(a,frame(mid-a,side)@frame(q-p,bend).T)
        self.world[m]=(mid,frame(b-mid,side)@frame(r-q,bend).T)
        self.world[end]=(b,R)
        self.error[end]=length(target-b)
    def arm(self,k,wrist,block=I,pole=None,shrug=I):
        self.attach('shoulder'+k,self.rot('chest')@shrug)
        self._solve('arm'+k,'fore'+k,'hand'+k,wrist,block,pole)
    def leg(self,k,ankle,foot=I,pole=None,plant=False,toe=I):
        self._solve('leg'+k,'shin'+k,'foot'+k,ankle,foot,pole)
        self.attach('toe'+k,foot@toe)
        if plant:self.plant.add(k)
    def offset(self,t):
        for n,(p,r) in self.world.items():
            if n!='root':self.world[n]=(p+t,r)
    def palette(self):
        return np.array([np.column_stack((self.rot(n),self.pos(n)-self.rot(n)@rest(n))) for n in bones])
