"""World-space pose controls. Millimetres, Blender basis.
IK goals describe the palms in contact with the knees, with swivel controlled
by a moving elbow pole. Joint matrices are converted to parent-local TRS at bake.
"""
import numpy as np
from math import radians,cos,sin,sqrt
from form import D,O
v=lambda *x:np.array(x,float)
X,Y,Z=np.eye(3);I=np.eye(3);origin=0*X
def rx(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(t):
    a=radians(t);c=cos(a);s=sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def unit(q):return q/max(1e-8,np.linalg.norm(q))
def basis(axis,hint):
    b=unit(axis);a=unit(np.cross(b,hint))
    return np.column_stack([a,b,np.cross(a,b)])
def pulse(t,keys,period=120):
    # Irregular timing, clamped cubic tangents at extrema and a periodic seam.
    t%=period
    curve=[(keys[-1][0]-period,keys[-1][1]),*keys,(period,keys[0][1]),(period+keys[1][0],keys[1][1])]
    i=1
    while curve[i+1][0]<t:i+=1
    a,b,c,d=curve[i-1:i+3]
    def slope(a,b,c):
        s=(b[1]-a[1])/(b[0]-a[0]);r=(c[1]-b[1])/(c[0]-b[0])
        return 0 if s*r<=0 else 2*s*r/(s+r)
    dt=c[0]-b[0];u=(t-b[0])/dt
    return b[1]+u*u*(3-2*u)*(c[1]-b[1])+u*(1-u)*dt*((1-u)*slope(a,b,c)-u*slope(b,c,d))
bones={}
def bone(n,parent,head,tail,hint=-Y):
    head=np.asarray(head,float);tail=np.asarray(tail,float)
    bones[n]=(parent,head,tail,basis(tail-head,hint))
bone('root',None,origin,-Y*110,Z)
bone('hips','root',[0,3,369],[0,0,480])
bone('spine','hips',[0,0,480],[0,0,624])
bone('chest','spine',[0,0,624],[0,-14,804])
bone('neck1','chest',[0,-14,804],[0,-32,970])
bone('neck2','neck1',[0,-32,970],[0,-34,1137])
bone('neck3','neck2',[0,-34,1137],[0,-56,1300])
bone('head','neck3',[0,-56,1300],[0,-72,1500])
bone('horn','head',O,O+260*D,Z)
bone('bell','horn',O+260*D,O+400*D,Z)
sides={'L':1,'R':-1}
for k,s in sides.items():
    a=v(152*s,-14,728);e=v(185*s,-64,507);w=v(82*s,-288,485)
    bone('arm'+k,'chest',a,e);bone('fore'+k,'arm'+k,e,w,Z);bone('hand'+k,'fore'+k,w,[61*s,-391,448],Z)
    if k=='R':bone('fingersR','handR',[-42,-398,447],[-36,-431,365])
    h=v(77*s,3,369);knee=v(s*66,-343,365);foot=v(s*54,-325,77)
    bone('leg'+k,'hips',h,knee,Z);bone('shin'+k,'leg'+k,knee,foot);bone('foot'+k,'shin'+k,foot,[s*66,-501,35],Z)
bone('coat','hips',[0,82,408],[0,114,99])
def arc(a,e,b):
    d=unit(b-a);pole=e-a-d*(d@(e-a))
    return np.linalg.norm(e-a),np.linalg.norm(b-e),pole
def solve(a,b,pole,l,r):
    x=unit(b-a)
    y=unit(pole-(x@pole)*x)
    d=np.clip(np.linalg.norm(b-a),abs(l-r)+.01,l+r-.01)
    h=(l*l-r*r+d*d)/(2*d)
    e=a+h*x+sqrt(max(0,l*l-h*h))*y
    w=a+x*d
    n=np.cross(x,y)
    return e,w,basis(e-a,n),basis(w-e,n)
class Pose:
    def __init__(self):
        self.parts={'root':(origin,I,1.)}
    def attach(self,n,rot=None,scale=1.,extra=None):
        parent,a,_,_=bones[n];p,r,s=self.parts[parent]
        self.parts[n]=p+s*r@(a-bones[parent][1])+(origin if extra is None else extra),r if rot is None else rot,scale
    def elbow(self,k,target,twist=0):
        s=sides[k];a,e,w=['arm'+k,'fore'+k,'hand'+k]
        A,E,W=[bones[n][1] for n in (a,e,w)]
        l,r,pole=arc(A,E,W)
        _,_,u0,f0=solve(A,W,pole,l,r)
        self.attach(a);start=self.parts[a][0]
        el,end,u,f=solve(start,target,pole+X*s*twist,l,r)
        self.parts[a]=start,u@u0.T,1.
        self.parts[e]=el,f@f0.T,1.
        self.parts[w]=end,I,1.
    def matrices(self):
        arr=[]
        for n,(p,a,b,axes) in bones.items():
            h,q,s=self.parts[n]
            arr.append(np.column_stack((s*q,h-s*q@a)))
        return np.array(arr)
    def skin(self,m):
        if not hasattr(m,'weights'):
            m.weights=np.array([[groups.get(n,0.) for n in bones] for groups in m.w])
        pal=(m.weights@self.matrices().reshape(len(bones),12)).reshape(-1,3,4)
        return (pal[:,:,:3]@m.p[:,:,None])[:,:,0]+pal[:,:,3]
def idle(t):
    f=Pose()
    def inhale(delay):
        return pulse(t-delay,[(0,0),(7,-.06),(29,.89),(37,1),(49,.88),(60,.932),(78,.54),(98,-.08),(109,.013)])
    def swivel(delay):
        return pulse(t-delay,[(0,0),(24,0),(33,-.08),(54,1.055),(62,.99),(71,1),(94,-.09),(105,.012),(112,0)])
    def listen(delay):
        return pulse(t-delay,[(0,0),(10,-.07),(31,1.07),(39,.95),(54,1.03),(66,.96),(86,.14),(96,-.08),(110,.009)])
    f.attach('hips')
    f.attach('spine',rz(1.1*swivel(0))@rx(-1.4*inhale(0)))
    f.attach('chest',rz(2.7*swivel(2))@rx(-2.7*inhale(2)),1+.045*inhale(2))
    for idx,n in enumerate(('neck1','neck2','neck3','head','horn','bell')):
        d=5+idx*2
        q=swivel(d);p=listen(d);b=inhale(d)
        f.attach(n,rz(q*(4,7,11,14.5,15,15)[idx])@ry(q*(-1,-2,-3,-4,-4,-4)[idx])@rx(-(4,7,11,15,17,17.3)[idx]*p),
                1+b*(.018,.015,.008,0,0,.042)[idx])
    f.attach('coat',rx(.52*inhale(3)))
    for k,s in sides.items():
        for part in ('leg','shin','foot'):f.attach(part+k)
        beat=pulse(t-2,[(0,0),(14,0),(24,1),(29,0)],30)
        target=bones['hand'+k][1]+Z*(.8*inhale(8)+float(k=='R')*.6*beat)
        f.elbow(k,target,5*inhale(4)+1.8*s*swivel(6))
        if k=='R':
            f.parts['handR']=target,rx(-.64*beat),1
            tap=pulse(t-4,[(0,0),(13,0),(21,.57),(24,1),(27,.81),(29,0)],30)
            f.attach('fingersR',rx(-15*tap))
    return f
def test_pose(mode,body):
    f=Pose()
    if mode=='sky':
        f.attach('hips');f.attach('spine',rx(-4));f.attach('chest',rx(-7),1.5)
        for n,ang,s in zip(['neck1','neck2','neck3','head','horn','bell'],[2,-9,-46,-93,-112,-112],[1.2,1.22,1.2,1,1,1.6]):
            f.attach(n,rx(ang),s)
        f.attach('coat')
        for k,s in sides.items():
            f.elbow(k,v(106*s,-309,522),47)
            for part in ('leg','shin','foot'):f.attach(part+k)
        f.attach('fingersR')
    elif mode=='knees':
        f.attach('hips');f.attach('spine',rx(6));f.attach('chest',rx(9))
        for n,ang,s in zip(['neck1','neck2','neck3','head','horn','bell'],[2,68,111,85,68,68],[1,.94,1,1,1,1]):
            f.attach(n,rx(ang),s)
        f.attach('coat')
        for k,s in sides.items():
            f.elbow(k,v(s*219,-238,348),55)
            for part in ('leg','shin','foot'):f.attach(part+k)
        f.attach('fingersR')
    elif mode=='fall':
        q=ry(90);f.parts['hips']=v(705,0,264),q,1
        for n in list(bones)[2:]:
            add={'spine':ry(3),'chest':ry(5)@rx(8),'neck1':ry(7)@rx(14),'neck2':ry(1)@rx(8),'neck3':ry(-12)@rx(-4),
                'head':ry(-8)@rx(-6),'armR':rx(-13),'armL':ry(-7)@rx(-12),'shinR':rx(-13),'shinL':rx(-10)}
            if n in ('armR','armL','shinL','shinR'):f.attach(n,f.parts[bones[n][0]][1]@add[n])
            else:f.attach(n,q@add[n] if n in add else None)
        dz=f.skin(body)[:,2].min()
        for n in list(bones)[1:]:
            p,r,s=f.parts[n];f.parts[n]=p-dz*Z,r,s
    return f
