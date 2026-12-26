"""Frame controls in Blender world coordinates. Angles in degrees, timing in frames."""
from math import sin,cos,radians,pi,sqrt
import numpy as np
def V(*a):return np.array(a,float)
X,Y,Z=I=np.eye(3)
O=V(0,0,0)
def unit(a):return a/max(1e-10,np.linalg.norm(a))
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def rx(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c=cos(radians(a));s=sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def axes(z,x):
    z=unit(z);y=unit(np.cross(z,x));return np.stack((np.cross(y,z),y,z),axis=1)
def curve(t,keys,N=None):
    if N:
        t=t%N
        keys=[(keys[-2][0]-N,*keys[-2][1:]),*keys,(N+keys[1][0],*keys[1][1:])]
    a=np.array(keys,float)
    if t<=a[0,0]:return a[0,1:]
    if t>=a[-1,0]:return a[-1,1:]
    j=a[:,0].searchsorted(t)-1
    slope=np.diff(a[:,1:],axis=0)/np.diff(a[:,0,None],axis=0)
    def tangent(i):
        if i==0 or i==len(a)-1:return slope[i-1 if i else 0]
        u,v=slope[i-1],slope[i]
        return np.where(u*v>0,2*u*v/np.where(abs(u+v)>1e-8,u+v,1),0)
    h=a[j+1,0]-a[j,0];r=(t-a[j,0])/h
    return mix(a[j,1:],a[j+1,1:],smooth(r))+r*(1-r)*h*((1-r)*tangent(j)-r*tangent(j+1))

sides={'R':-1,'L':1}
lengths={'carries':90,'carries2':90,'walks':42,'walks2':54}
class Shape:
    def __init__(self,b):
        self.b=b;self.n='b-' if b else 'a-'
        self.th,self.ca,self.hw=(.59,.56,.118) if b else (.565,.535,.136)
        self.h=.095+self.th+self.ca
        self.sh,self.sw,self.uu,self.ff,self.hand=(.735,.253,.416,.37,.256) if b else (.682,.297,.506,.458,.394)
        self.neck=self.sh+.056
        self.head=self.neck+.12
        self.finger=self.hand*.46
        self.open=27
A,B=Shape(False),Shape(True)
# Each control frame gives the origin and world rotation relative to bind.
parents={};bind={};tails={}
def bone(n,parent,p,t):
    parents[n]=parent; bind[n]=p;tails[n]=t
bone('root',None,O,.12*Z)
for c in [A,B]:
    n=c.n
    bone(n+'root','root',O,.1*Y)
    for k,p,z,q in [('hips','root',0,.184),('spine','hips',.184,.411),('chest','spine',.411,c.neck),('neck','chest',c.neck,c.head),('head','neck',c.head,c.head+.255)]:
        bone(n+k,n+p,(c.h+z)*Z,(c.h+q)*Z)
    for k,s in sides.items():
        hip=V(s*c.hw,0,c.h);kn=hip-c.th*Z;an=kn-c.ca*Z
        u=V(s*c.sw,0,c.h+c.sh)
        d=ry(-s*c.open)@-Z
        e=u+d*c.uu;w=e+d*c.ff;g=w+d*c.finger
        for name,p,a,b in [('leg','hips',hip,kn),('shin','leg',kn,an),('foot','shin',an,an-.214*Y-.067*Z),('arm','chest',u,e),('fore','arm',e,w),('hand','fore',w,g),('fingers','hand',g,w+d*c.hand)]:
            bone(n+name+k,n+p+(k if name not in ('leg','arm') else ''),a,b)
handles=('a-loopR','a-loopL','b-loopL','b-loopR')
for j in range(4):
    p=V(0,0,1.5);bone(handles[j],('a-chest','b-chest')[j//2],p,p+.1*Z)

class Controls(dict):
    def __init__(self):
        super().__init__(root=(O,I));self.error={}
    def pt(self,n,offset=O):return self[n][0]+self[n][1]@offset
    def joint(self,n,r):
        p=parents[n]
        self[n]=self.pt(p,bind[n]-bind[p]),r
    def torso(self,c,h,r,s,t,u,v):
        n=c.n
        self[n+'root']=(h-c.h*Z,I)
        for name,rot in zip(('hips','spine','chest','neck','head'),(r,s,t,u,v)):
            self.joint(n+name,rot)
    def limb(self,c,k,arm,goal,hint,r,curl=0,stretch=0):
        # Two-link spherical IK, bend plane transported along each link.
        n=c.n;u,l,e=[n+i+k for i in (('arm','fore','hand') if arm else ('leg','shin','foot'))]
        self.joint(u,I);a=self.pt(u)
        v=goal-a;d=np.linalg.norm(v);axis=unit(v)
        h=unit(hint-axis*hint.dot(axis))
        L,M=(c.uu,c.ff) if arm else (c.th,c.ca)
        fac=1+min(stretch,max(0,d/(L+M)+.0005-1))
        L*=fac;M*=fac
        d=min(max(d,abs(L-M)+.007),L+M-.0003)
        b=a+d*axis
        x=(L**2-M**2+d*d)/(2*d)
        mid=a+axis*x+h*sqrt(max(0,L**2-x*x))
        side=unit(np.cross(axis,h))*(-1 if not arm else 1)
        if arm:side=unit(.91*X+.09*side)
        rest=ry(-sides[k]*c.open) if arm else I
        for name,p,q in [(u,a,mid),(l,mid,b)]:
            rot=axes(p-q,side)
            self[name]=p,rot@rest.T
        self[e]=b,r@rest.T
        self.error[e]=np.linalg.norm(b-goal)
        if arm:self.joint(n+'fingers'+k,r@rx(curl)@rest.T)
    def apply(self,c,rot,around=O,delta=O):
        for n,(p,r) in self.items():
            if n.startswith(c.n): self[n]=(rot@(p-around)+around+delta,rot@r)
    def belt(self,under,over,loose=False):
        f=under.n+'chest';b=over.n+'chest'
        # Four frame handles define a taut loop at the two rib cages.
        for j in range(4):
            s=(-1,1,1,-1)[j];rear=j>1
            n=b if rear else f
            rot=self[n][1]
            self[handles[j]]=(self.pt(n,V(s*(.02 if over==A and rear else .005),(.003 if over==A else -.016) if rear else -.023,-.036 if rear else .135)),rot)
    def palette(self):
        return np.stack([np.column_stack((r,p-r@bind[n])) for n in bind for p,r in (self[n],)])

def sole(f,c,k,x,y,z,tilt,yaw,pole):
    r=rz(yaw)@rx(tilt)
    pivot=V(0,-.245 if tilt>0 else .085,-.095)
    ankle=V(x,y,z+.095)+(rz(yaw)-r)@pivot
    f.limb(c,k,False,ankle,pole,r)
def evaluate(name,t,special=None):
    inv=name.endswith('2');walk=name.startswith('walk')
    c,m=(B,A) if inv else (A,B)
    n=c.n;u=m.n;N=lengths[name]
    f=Controls();t=t%N
    p=2*pi*t/N
    def breath(lag):return sin(2*p-.102*lag)
    def hitch(lag):
        return curve(t-lag,[(0,0),(27,0),(36,-.57),(43,1),(49,.31),(56,.53),(68,.12),(85,0),(90,0)],90)[0]
    def jig(lag):
        return (.5-.5*cos(p))**2*(sin(12*p-.85*lag)+.28*sin(21*p-1.45*lag))
    if walk:
        def step(lag):
            return curve(t-lag,[(0,0),(N*.091,-.75),(N*.326,1),(N*.454,.31),(N*.5,0)],N*.5)[0]
        # Hip swings towards advancing foot. Upper body bears across it.
        wave=lambda lag:cos(2*pi*(t-lag)/N)
        lift=step(0)
        side=.054*sin(p+.13);turn=-22*wave(0)
        z=c.h-(.248 if inv else .272)+.102*lift
        bend=(61 if inv else 54)-step(2)*3.7
        lean=3.2*sin(p-.4)
        twist=6*wave(3)
        shrug=.017*step(4)
        droop=4*step(5)
    else:
        side=.035*sin(p+.45);turn=-6+3*sin(p)
        z=c.h-(.183 if inv else .1258825)+.017*breath(0)+(.013*jig(0) if inv else .061*hitch(0))
        lean=1.7*sin(p-.48)+1
        bend=(61 if inv else 54)+1.6*breath(2)+(1.2*jig(3) if inv else -6*hitch(2))
        twist=-2+2*sin(p-.28)
        shrug=.009*breath(5)+(.008*jig(6) if inv else .066*hitch(4))
        droop=2*breath(7)+(.9*jig(7) if inv else -4*hitch(6))
    h=V(side,.094,z)
    hip=rz(turn)@rx(17)@ry(-lean*.5)
    chest=rz(twist)@ry(lean)@rx(bend)
    f.torso(c,h,hip,rz(turn*.4+twist*.6)@ry(.5*lean)@rx(bend*.74),chest,
            rz(twist)@ry(lean)@rx(bend+9),rz(twist*.55+4)@ry(lean-3)@rx(19+droop))
    for k,s in sides.items():
        if walk:
            a=(t-(0 if s==1 else N*.5))%N
            v=2.1 if not inv else 1.6
            stance=N*.5
            y=.094-v*(stance*.5-a)/30
            if a<=stance:
                tilt=curve(a,[(0,-14),(.155*stance,0),(.79*stance,0),(stance,32)])[0]
                up=0;dx=0
            else:
                q=a/stance-1;span=v*stance/60
                y,up,tilt,dx=curve(q,[(0,-span,0,32,0),(.085,-span-.047,.07,51,.013),(.29,-.554,.168,66,.052),(.49,-.081,.173,32,.051),(.734,.546,.122,-10,.028),(.921,span+.04,.048,-20,.008),(1,span,0,-14,0)])
                y=.094-y
            sole(f,c,k,s*(.161+dx),y,up,tilt,5*s,V(.19*s,-1,0))
        else:
            sole(f,c,k,s*.192,.046-s*.135,0,0,s*(13-4*s),V(s*.33+(.096*jig(2) if inv else 0),-1,0))
        pr=n+'arm'+k
        f.joint(pr,I)
        swing=(.19 if inv else .207)*s*wave(4) if walk else .042*sin(p+.4*s)+s*.044
        reach=.97*(c.uu+c.ff)
        delta=V(s*(.144+.038*s),swing-.204,-sqrt(reach**2-(swing-.204)**2-.02))
        if not walk and not inv:delta+=V(.027*s,.026,.039)*hitch(5)
        f.limb(c,k,True,f.pt(pr)+delta,V(s*.33,1,.04),
               rz(s*46)@ry(-s*6)@rx(4+28*swing+droop),20+(5*breath(9) if not walk else s*7*wave(7)))
    # Rider measured from carrier's thorax, including the lift at the scapulae.
    sh=f.pt(n+'neck')
    tilt=rz(twist)@ry(lean)
    mh=sh+tilt@V(.036 if not inv else -.052,.652 if not inv else .692,-.293+shrug)
    mb=bend-22
    mc=tilt@ry(9 if not inv else -10)@rx(mb+24)
    f.torso(m,mh,tilt@rx(13),tilt@ry(9 if not inv else -11)@rx(mb),mc,tilt@ry(52 if not inv else -60)@rx(49),
            rz(twist+(10 if not inv else -9))@ry((-52 if not inv else 42)+lean+droop*.55)@rx(14+droop*.65))
    for k,s in sides.items():
        f.joint(u+'arm'+k,I)
        top=f.pt(u+'arm'+k)
        target=sh+tilt@V(s*.259,-.276,-.202+.022*s+shrug*.94)
        if inv:target+=tilt@V(.012*s,-.102,-.215)
        angle=8+droop+3*s
        curl=14+(26*hitch(9) if not walk and not inv else 3*breath(9))
        f.limb(m,k,True,target,tilt@V(.48*s,-1,1.45),tilt@rz((17+8*s)*s)@rx(angle),curl)
        f.joint(u+'leg'+k,I)
        swing=.058*sin(p+.9*s) if walk else .018*breath(6)
        target=h+tilt@V((.445+.034*s)*s,.207+swing,-.363+shrug*.4+.058*s)
        pole=tilt@V(.41*s,-1,-.19)
        if special=='fly':
            target=f.pt(u+'leg'+k)+unit(V(.26*s,1,-.08))*(m.th+m.ca-.004)
            pole=tilt@V(.2*s,-.05,-1)
        f.limb(m,k,False,target,pole,tilt@rz(s*24)@rx(52+droop+12*s+76*swing))
    f.belt(c,m)
    return f
if __name__=='__main__':
    for name,N in lengths.items():
        f=evaluate(name,0)
        for a,(p,r) in f.items():
            if not a.endswith('R'):print(a,np.around(p,3))
        er=[evaluate(name,t).error for t in np.arange(0,N,.5)]
        print(name,{k:round(float(max(d[k] for d in er)),4) for k in er[0]})
