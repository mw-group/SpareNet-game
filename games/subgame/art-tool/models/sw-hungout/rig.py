"""Sheet controls. World space is Blender XYZ. The solver outputs deformations in
joint space before applying each bone's bind rotation."""
import numpy as np
from math import sin,cos,radians,sqrt
from cloth import sm
I=np.eye(3); O=np.zeros(3); X,Y,Z=I
def vec(*q):return np.array(q,float)
def unit(d):return d/max(np.linalg.norm(d),1.e-10)
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def basis(v,n):
    a=unit(v);c=unit(np.cross(a,n))
    return np.stack([a,np.cross(c,a),c],1)
def guide(t,keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if t<=b:return v+(w-v)*sm((t-a)/(b-a))
    return w
def breath(t,lag):
    return guide(t-lag,[(0,0),(37,1),(55,.88),(100,-.44),(127,0)])
def close(t):
    return guide(t,[(34,0),(73,1),(90,.958),(96,.958),(132,0)])
bones={}
def link(n,p,a,b):bones[n]=(p,np.asarray(a,float),np.asarray(b,float))
line=Z*2.30
link('root',None,O,Z*.15)
link('all','root',line,line+Z*.15)
for k,s in zip('LR',[1,-1]):
    a=line+X*(.172 if s==1 else -.165)
    link('peg'+k,'all',a,a+vec(s*.04,0,.15))
link('chest','all',line,Z*1.855)
link('belly','chest',Z*1.855,Z*1.345)
link('thigh','belly',Z*1.345,Z*.886)
link('low','thigh',Z*.886,Z*.365)
link('neck','chest',Z*2.204,Z*2.304)
link('head','neck',Z*2.304,Z*2.473)
for k,s in zip('LR',[1,-1]):
    A=vec(.162*s,0,2.056)
    E=vec(.222*s,0,1.609)
    W=vec(.249*s,0,1.184+.029*(k=='L'))
    link('arm'+k,'chest',A,E)
    link('fore'+k,'arm'+k,E,W)
    link('hand'+k,'fore'+k,W,W-Z*.14)
    A=vec(.1*s,0,.886)
    B=vec(.112*s,0,.35+.05*(k=='L'))
    link('leg'+k,'low',A,B)
    link('foot'+k,'leg'+k,B,B+vec(.045*s,0,-.198))
class Pose:
    def __init__(self):
        self.R={};self.P={};self.S={};self.tg={}
        self.put('root',I,O)
    def put(self,n,r=None,a=None,scale=None):
        parent,p,_=bones[n]
        if a is None:a=self.P[parent]+self.R[parent]@(p-bones[parent][1])
        self.P[n]=a
        self.R[n]=self.R[parent] if r is None else r
        self.S[n]=I if scale is None else np.diag(scale)
    def sheet(self,swing=I,pivot=line,offset=O,bend=(I,I,I,I),neck=I,head=I,pegs=(I,I)):
        self.put('all',swing,pivot+swing@(line-pivot)+offset)
        for k,r in zip('LR',pegs):self.put('peg'+k,swing@r)
        for n,r in zip(('chest','belly','thigh','low'),bend):self.put(n,swing@r)
        self.put('neck',swing@neck)
        self.put('head',swing@head)
    def arm(self,k,goal,pole,hand=None,scale=None):
        # Two-link IK, with roll chosen by the outward normal of the bend plane.
        u='arm'+k;f='fore'+k;h='hand'+k
        A,E=bones[u][1:];W=bones[f][2]
        self.put(u);a=self.P[u]
        d=goal-a;z=unit(d)
        l=np.linalg.norm(E-A);m=np.linalg.norm(W-E)
        r=np.clip(np.linalg.norm(d),abs(m-l)+.00005,m+l-.000003)
        t=(l*l-m*m+r*r)/(2*r)
        lateral=unit(pole-z*(pole@z))
        b=a+t*z+sqrt(max(0,l*l-t*t))*lateral
        w=a+r*z
        s=1 if k=='L' else -1
        B=basis(b-a,lateral)@basis(E-A,X*s).T
        F=basis(w-b,lateral)@basis(W-E,X*s).T
        self.put(u,B,a)
        self.put(f,F,b)
        self.put(h,F if hand is None else hand,w,scale)
        self.tg[k]=(goal,pole)
    def reach(self,k,rot,fore=0,hand=None,scale=None):
        # Controls are the wrist target, elbow pole, and the separate hand fold.
        n='arm'+k
        self.put(n)
        A,E=bones[n][1:];W=bones['fore'+k][2]
        sign=1 if k=='L' else -1
        self.arm(k,self.P[n]+rot@(E-A+ry(sign*fore)@(W-E)),rot@(sign*X),hand,scale)
    def legs(self,k,r,foot):
        self.put('leg'+k,r)
        self.put('foot'+k,foot)
    def deform(self,m):
        mats=[]
        for n,(parent,p,tail) in bones.items():
            r=self.R[n]@self.S[n]
            mats.append(np.column_stack((r,self.P[n]-r@p)))
        if not hasattr(m,'wg'):
            m.wg=np.array([[w.get(n,0) for n in bones] for w in m.W])
        T=np.einsum('vn,nij->vij',m.wg,np.array(mats))
        return np.einsum('vij,vj->vi',T[:,:,:3],m.P)+T[:,:,3]
def hangs(frame):
    f=Pose()
    def wave(l):return breath(frame,l)
    c,b,t,l=[wave(x) for x in (1,4,8,12)]
    f.sheet(bend=[rx(-2.8*c)@ry(.32*c),rx(-3.7*b)@ry(-.64*b),rx(1.3*t)@ry(-.96*t)@rz(1.4*t),rx(4.7*l)@ry(-.7*l)@rz(2.1*l)],
            neck=rx(-1.5*wave(4))@ry(1.7*wave(4)),head=rx(-4*wave(7))@ry(3.5*wave(7)))
    for k,s in zip('LR',[1,-1]):
        lag=1+(s==1)
        a,d,h=[wave(x+lag) for x in (3,6,9)]
        lift=rx(-1.85*a)@ry(-s*.74*a)
        fold=close(frame) if k=='L' else 0.
        f.reach(k,lift,.45*d,rx(3.2*h+110*fold)@ry(.68*h)@rz(-9*fold),(1-.37*fold,1,1-.17*fold))
        leg=wave(14+lag);toe=wave(17+lag)
        f.legs(k,rx((2.4+s*1.5)*leg)@ry((-1.02-.34*s)*leg)@rz(1.9*leg),
               rx((-2.3+s*1.7)*toe)@ry(-2.6*toe)@rz(3*toe))
    return f

def testposes():
    poses={}
    p=Pose()
    p.sheet(bend=[rx(26),rx(81),rx(122),rx(92)],neck=rx(9),head=rx(-6))
    for k,s in zip('LR',[1,-1]):
        p.reach(k,rx(22)@ry(-s*69),17,rx(13)@ry(-s*33))
        p.legs(k,rx(72)@ry(-s*8),rx(27)@ry(-s*14))
    poses['sail']=p
    p=Pose()
    p.sheet(bend=[rx(-1),rx(2),rx(1),rx(-5)],neck=rx(5),head=rx(1))
    for k,s in zip('LR',[1,-1]):
        n='arm'+k
        p.arm(k,vec(s*.065,.377,1.445+s*.084),vec(1.45*s,.75,-.12),
              rz(s*12)@ry(s*75))
        p.legs(k,rz(19*s)@rx(5),rz(28*s)@rx(12))
    poses['wrap']=p
    p=Pose()
    p.sheet(bend=[I,ry(-5),ry(-3),ry(5)],neck=ry(2),head=ry(7))
    p.reach('L',ry(-82),0,ry(-87))
    p.reach('R',rx(-11)@ry(17),19,ry(-4))
    for k in 'LR':p.legs(k,ry(4),ry(9))
    poses['reach']=p
    p=Pose()
    g=ry(-29)@rz(-6)
    p.sheet(g,bones['pegL'][1],bend=[ry(4),ry(20),ry(33),ry(38)],neck=ry(0),head=ry(-8))
    for k,s in zip('LR',[1,-1]):
        p.reach(k,g@ry(17-4*s),max(-2,s*8),ry(-3))
        p.legs(k,g@ry(27-3*s),ry(-9))
    poses['slant']=p
    p=Pose()
    p.sheet(rx(90),line,vec(0,-1.11,-2.24958264),[rx(2)@ry(-8),rx(-5)@ry(13),rx(7)@ry(-11),rx(-9)@ry(21)],rx(3)@ry(-6),rx(-4)@ry(-16))
    for k,s in zip('LR',[1,-1]):
        r=rx(91)@ry(-s*(46+s*17))
        p.reach(k,r,61 if s>0 else 34,rx(83)@ry(27*s))
        p.legs(k,rx(89)@ry(-s*(23-s*14)),rx(84)@ry(8*s))
    poses['fall']=p
    return poses
