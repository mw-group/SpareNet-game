"""Puppet controls. Millimetres, Blender world axes. Rotations are relative to bind,
in world space. A two-link solver on each side drives the elbows from the palms."""
import numpy as np
from math import sin, cos, radians, sqrt, pi
def v(*p):return np.array(p,float)
I=np.eye(3)
X,Y,Z=I
O=0*X
def unit(a):return a/max(1e-10,np.linalg.norm(a))
def rot(a,d):
    x,y,z=unit(a);c=cos(radians(d));s=sin(radians(d))
    return c*I+(1-c)*np.outer([x,y,z],[x,y,z])+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def frame(u,up):
    u=unit(u);q=unit(np.cross(u,up));return np.stack([u,np.cross(q,u),q],1)
def bend(a,b,pole,L,M):
    e=b-a;d=np.linalg.norm(e);u=e/d
    h=(L*L-M*M+d*d)/(2*d)
    if d>L+M:raise ValueError(('overreach',d,b))
    w=unit(pole-u*(u@pole))
    mid=a+h*u+sqrt(L*L-h*h)*w
    normal=np.cross(u,w)
    return mid,frame(mid-a,normal),frame(b-mid,normal)
sides={'L':1,'R':-1}
bones={}
def bone(n,parent,p,q):
    bones[n]=parent,p,q
bone('root',None,O,-150*Y)
bone('hips','root',v(0,30,128),v(-9,-105,163))
bone('spine','hips',bones['hips'][2],v(-14,-253,241))
bone('chest','spine',bones['spine'][2],v(0,-477,313))
bone('neck','chest',bones['chest'][2],v(-6,-546,298))
bone('head','neck',bones['neck'][2],v(-25,-680,209))
bind={}
L,M=453.,465.
for k,s in sides.items():
    A=v(s*185-5,-373+16*s,302-14*s)
    B=v(347,-613,49) if s==1 else v(-392,-893,34)
    pole=v(s,.42 if s>0 else .061,.044 if s>0 else .81)
    E,U,F=bend(A,B,pole,L,M)
    bind[k]=pole,U,F
    bone('shoulder'+k,'chest',v(s*22,-385,310),A)
    bone('arm'+k,'shoulder'+k,A,E)
    bone('fore'+k,'arm'+k,E,B)
    bone('hand'+k,'fore'+k,B,B+v(-s*45,-95,-14))
    H=v(s*86,33,125)
    K=v(172,393,76) if s>0 else v(-112,420,71)
    D=v(178,762,69) if s>0 else v(-207,781,79)
    bone('leg'+k,'hips',H,K)
    bone('shin'+k,'leg'+k,K,D)
    bone('foot'+k,'shin'+k,D,D+v(90,131,-47) if s>0 else D+v(-35,161,-57))
def curve(t,keys):
    """Non-uniform, monotone tangent Hermite loop."""
    f=np.array(keys,float);T=f[-1,0];t=t%T
    f=np.concatenate((f[-2:-1],f,f[1:2]))
    f[0,0]-=T;f[-1,0]+=T
    j=f[:,0].searchsorted(t,side='right')-1
    h=np.diff(f[:,0]);d=np.diff(f[:,1:],axis=0)/h[:,None]
    def m(i):
        a,b=d[i-1:i+1];return np.where(a*b<=0,0,2*a*b/np.where(abs(a+b)<1e-10,1,a+b))
    a=(t-f[j,0])/h[j]
    return (1-a*a*(3-2*a))*f[j,1:]+a*a*(3-2*a)*f[j+1,1:]+a*(1-a)*h[j]*((1-a)*m(j)-a*m(j+1))
dur={'lies':90,'crawls':33}
class Rig:
    def __init__(self):
        self.d={'root':(O,I)}
    def link(self,n,r=None):
        p,a,_=bones[n];P,R=self.d[p]
        self.d[n]=(P+R@(a-bones[p][1]),R if r is None else r)
        return self.d[n][0]
    def arm(self,k,B,r,pole,elbow=None):
        A=self.link('arm'+k)
        if elbow is not None:
            # two circles at the elbow level, select the outside intersection
            h=B-A;h[2]=0
            d=np.linalg.norm(h);s=sides[k]
            x=(L**2-(elbow-A[2])**2-M**2+(elbow-B[2])**2+d*d)/(2*d)
            y=sqrt(max(0,L**2-(elbow-A[2])**2-x*x))
            pole=unit(h)*x+s*np.cross(Z,unit(h))*y+Z*(elbow-A[2])
        E,U,F=bend(A,B,pole,L,M)
        self.d['arm'+k]=A,U@bind[k][1].T
        self.d['fore'+k]=E,F@bind[k][2].T
        self.d['hand'+k]=B,r
    def palette(self):
        return np.array([np.column_stack([self.d[n][1],self.d[n][0]-self.d[n][1]@bones[n][1]]) for n in bones])
def inhale(t):
    return curve(t,[(0,0),(12,.16),(35,1),(43,.945),(64,.22),(82,-.036),(90,0)])[0]
def sway(t):
    return curve(t,[(0,-.92),(3,-1),(12,.53),(18,1),(25,.29),(33,-.92)])[0]
def pull(t):
    return curve(t,[(0,.25),(6,1),(13,.61),(21,-.6),(28,-1),(33,.25)])[0]
def plant(k,t):
    # Uniform track on iron. Quintic return with matched velocity and zero acceleration.
    s=sides[k];u=(t-(16 if s>0 else 0))%33
    hold=17 if s>0 else 16.5
    a=max(0,(u-hold)/(33-hold));lift=16*(a-a*a)**2
    ease=a*a*a*(10-15*a+6*a*a)
    z=49 if s>0 else 34
    p=v(s*((453 if s>0 else 428)+lift*45),(-1075 if s>0 else -1110)+1300/30*(u-33*ease),z+(112 if s>0 else 126)*lift)
    r=rot(Z,-s*lift*23)@rot(X,27*lift*(1-1.9*a))
    return p,r,lift
def pose(name,t=0):
    rig=Rig();D=rig.d;H=bones['hips'][1]
    R=rot
    if name=='lies':
        f=inhale
        D['hips']=H+v(-6,2,3)*f(t),R(X,-1*f(t))
        rig.link('spine',R(X,-3.8*f(t-2)))
        rig.link('chest',R(Y,2*f(t-5))@R(X,-2.3*f(t-5)))
        rig.link('neck',R(X,2*f(t-7)))
        rig.link('head',R(Y,-4*f(t-10))@R(X,3*f(t-10)))
    elif name=='crawls':
        D['hips']=H+v(32*sway(t),-8*pull(t),5+2*pull(t)),R(Z,-5*sway(t-1))@R(Y,1*sway(t-1))
        rig.link('spine',R(Z,5*sway(t-3))@R(X,-6*pull(t-2)))
        rig.link('chest',R(Z,-8*sway(t-5))@R(X,-3*pull(t-5))@R(Y,8*sway(t-4)))
        rig.link('neck',R(Z,8*sway(t-7))@R(X,3*pull(t-7)))
        rig.link('head',R(Y,-8*sway(t-9))@R(X,4*pull(t-8))@R(Z,-4*sway(t-9)))
    else:
        a,b,c,d,e={'brace':(-15,-27,-12,9,10),'reach':(-3,-12,-8,1,2),
            'roll':(0,4,0,2,-7),'curl':(2,28,39,50,51)}[name]
        D['hips']=H,R(X,a)
        rig.link('spine',R(X,b));rig.link('chest',R(X,c))
        rig.link('neck',R(X,d));rig.link('head',R(X,e))
    for k,s in sides.items():
        pole=bind[k][0]
        B=bones['hand'+k][1];r=I;cl=I
        thigh=shin=foot=I
        if name=='lies':
            cl=R(Z,3*s*f(t-8))@R(Y,-4*s*f(t-8))
            pole=pole+v(0,.10,.09)*f(t-11)
            thigh=R(X,-.45*f(t-2));shin=R(X,.48*f(t-4))
        elif name=='crawls':
            B,r,lift=plant(k,t)
            cl=R(Z,-9*sway(t-5))@R(Y,-6*s*lift)
            pole=v(s,.48,.4)
            thigh=R(Z,-6*sway(t-3))@R(X,-.62-.27*pull(t-2))
            shin=R(Z,-4*sway(t-6))@R(X,.18+.20*pull(t-5))
            foot=R(Z,-5*sway(t-9))@R(X,.24*pull(t-8))
        elif name=='brace':
            B=v(s*425,-809,B[2]);pole=v(s,.18,.22)
        elif name=='reach' and s<0:
            B=v(-300,-1250,211);pole=v(-1,-.04,.66);r=R(Z,-18)@R(X,-11)
            cl=R(Z,20)
        elif name=='curl':
            thigh=R(X,-56+s*3)@R(Z,s*3);shin=R(X,23-5*s);foot=R(X,22)
            B=v(154,-30,-405) if s>0 else v(-184,-286,-453)
            pole=v(.56,.46,-.3) if s>0 else v(-.85,-1,-.5)
            r=R(X,148 if s>0 else 161)@R(Z,-s*26)
        rig.link('leg'+k,thigh);rig.link('shin'+k,shin);rig.link('foot'+k,foot)
        rig.link('shoulder'+k,D['chest'][1]@cl)
        rig.arm(k,B,r,pole,315+32*s*sway(t-9)+52*lift if name=="crawls" else None)
    if name in ('roll','curl'):
        q=R(Y,174 if name=='roll' else -89)
        for n,(p,r) in list(D.items())[1:]:D[n]=q@p,q@r
    return rig
