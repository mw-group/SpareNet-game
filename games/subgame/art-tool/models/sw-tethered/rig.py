"""Puppet controls. Metres, Z up and Y toward the audience. Rotations are
absolute changes from the upright sculpt, independent of the export pose."""
import numpy as np
from math import sin,cos,pi,radians,sqrt
def v(*p):return np.array(p,float)
X,Y,Z=np.eye(3); O=0*Z; I=np.eye(3)
def length(p):return np.linalg.norm(p)
def unit(p):return p/max(length(p),1e-10)
def mix(a,b,t):return a+(b-a)*t
def sat(t):return min(1.,max(0.,t))
def ease(t):
    t=sat(t);return t*t*(3-2*t)
def rot(axis,angle):
    x,y,z=unit(axis); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    a=radians(angle)
    return I+sin(a)*K+(1-cos(a))*K@K
def pitch(a):return rot(X,-a)
def yaw(a):return rot(Z,-a)
def roll(a):return rot(Y,a)
def turn(a,b):
    a=unit(a);b=unit(b);k=np.cross(a,b)
    x,y,z=k;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+K+K@K/max(1e-7,1+a@b)
def basis(d,h):
    x=unit(d);z=unit(np.cross(x,h))
    return np.stack((x,np.cross(z,x),z),1)
def curve(t,keys):
    """Periodic nonuniform Hermite handles with stopped extrema."""
    t=t%keys[-1][0]; period=keys[-1][0]
    a=np.array([(keys[-2][0]-period,*keys[-2][1:]),*keys,(period+keys[1][0],*keys[1][1:])],float)
    j=np.searchsorted(a[:,0],t,side='right')-1
    def slope(i):
        l=(a[i,1:]-a[i-1,1:])/(a[i,0]-a[i-1,0])
        r=(a[i+1,1:]-a[i,1:])/(a[i+1,0]-a[i,0])
        return np.where(l*r<=0,0,2*l*r/np.where(abs(l+r)>1e-8,l+r,1))
    h=a[j+1,0]-a[j,0];u=(t-a[j,0])/h
    return mix(a[j,1:],a[j+1,1:],ease(u))+h*u*(1-u)*((1-u)*slope(j)-u*slope(j+1))
sides={'L':1,'R':-1}
bones={}
def joint(n,p,a,b):bones[n]=(p,a,b)
def handframe(s):
    d=unit(v(.40*s,.66,-.74)); b=unit(np.cross(d,v(-.48*s,.81,.65)))*s
    return d,b,np.cross(b,d)*s
def define():
    joint('root',None,O,Y*.14)
    for n,p,z,t in [('hips','root',.84,1.02),('spine','hips',1.02,1.23),('chest','spine',1.23,1.47),('neck','chest',1.47,1.57),('head','neck',1.57,1.80)]:
        joint(n,p,z*Z,t*Z)
    for k,s in sides.items():
        H=v(.083*s,0,.84); K=v(.069*s,.014,.42); B=v(.039*s,0,0)
        joint('leg'+k,'hips',H,K)
        joint('shin'+k,'leg'+k,K,B)
        joint('foot'+k,'shin'+k,B,B+v(.012*s,.05,-.19))
        A=v(.16*s,.0,1.408); E=A+v(.078*s,.116,-.310)
        W=E+v(.023*s,.297,-.119); d=handframe(s)[0]; G=W+.114*d
        joint('shoulder'+k,'chest',v(.038*s,0,1.405),A)
        joint('arm'+k,'shoulder'+k,A,E)
        joint('fore'+k,'arm'+k,E,W)
        joint('hand'+k,'fore'+k,W,G)
        joint('fingers'+k,'hand'+k,G,G+.119*d)
    joint('hair1','head',v(0,-.054,1.725),v(.01,-.204,1.946))
    joint('hair2','hair1',bones['hair1'][2],v(.058,-.48,2.06))
    joint('shift1','hips',v(0,-.115,.784),v(0,-.35,.678))
    joint('shift2','shift1',bones['shift1'][2],v(.04,-.66,.768))
    joint('stone','root',Z*.222,Z*.447)
    for j in range(5):joint('cord'+str(j+1),'hips' if j==0 else 'cord'+str(j),-Z*.14*j,-Z*.14*(j+1))
define()

def ik(start,target,pole,a,b):
    axis=unit(target-start)
    d=np.clip(length(target-start),abs(a-b)+.0001,a+b-.000025)
    l=(a*a-b*b+d*d)/(2*d)
    mid=start+l*axis+sqrt(max(0,a*a-l*l))*unit(pole-axis*(pole@axis))
    return mid,start+d*axis

class Pose:
    def __init__(self):self.d={'root':(O,I)}
    def pos(self,n):return self.d[n][0]
    def mat(self,n):return self.d[n][1]
    def point(self,n,q):return self.pos(n)+self.mat(n)@(q-bones[n][1])
    def attach(self,n,R):
        p,a,b=bones[n];self.d[n]=(self.point(p,a),R)
    def trunk(self,h,p,s,c,n,d):
        self.d['hips']=(h,p)
        for k,R in zip(('spine','chest','neck','head'),(s,c,n,d)):self.attach(k,R)
    def solve(self,u,f,end,target,pole,twist=0):
        p,A,E=bones[u]; W=bones[f][2]
        start=self.point(p,A)
        mid,tip=ik(start,target,pole,length(E-A),length(W-E))
        self.d[u]=(start,rot(mid-start,twist)@turn(E-A,mid-start))
        self.d[f]=(mid,turn(W-E,tip-mid))
        self.d[end]=(tip,I)
    def reach(self,k,wrist,pole,hand,curl,raise_arm=0,reach=0,twist=0):
        s=sides[k];c=self.mat('chest')
        self.attach('shoulder'+k,c@yaw(-reach*s)@roll(-raise_arm*s))
        self.solve('arm'+k,'fore'+k,'hand'+k,wrist,pole,twist*s)
        self.attach('hand'+k,hand)
        self.attach('fingers'+k,hand@rot(handframe(s)[1],s*curl))
    def legs(self,center,pole,feet):
        for k,s in sides.items():
            self.solve('leg'+k,'shin'+k,'foot'+k,center+.039*s*X,pole+.07*s*X)
            self.attach('foot'+k,feet)
    def follow(self,h1,h2,s1,s2):
        self.attach('hair1',self.mat('head')@h1);self.attach('hair2',self.mat('hair1')@h2)
        self.attach('shift1',self.mat('hips')@s1);self.attach('shift2',self.mat('shift1')@s2)
    def anchor(self,pos,R,slack=.05):
        self.d['stone']=(pos,R)
        # The ankle cuff is carried by the first control. The other four
        # guide a hanging line between the two fixed attachment points.
        center=(self.pos('footL')+self.pos('footR'))*.5
        # Seat the cuff on the bisector of the ankle and the instep.
        ankle=self.pos('shinL')+self.pos('shinR')-2*center
        toe=self.mat('footL')@Z
        angle=np.degrees(np.arctan2(ankle[1],ankle[2]))-42.5
        twist=np.degrees(np.arctan2(toe[1],toe[2]))
        cuff=pitch(.79*angle+.21*twist)
        a=center+cuff@v(.104,.005,.018); b=self.point('stone',v(.003,0,.468))
        q=[a]
        for j in range(1,5):
            t=j/5
            point=mix(a,b,t)
            point[1]=mix(a[1],b[1],ease(t))
            q.append(point+X*(sin(pi*t)*slack+.016*sin(2*pi*t))-Z*.024*sin(t*2*pi))
        q.append(b);self.path=np.array(q)
        for j in range(5):
            self.d['cord'+str(j+1)]=(q[j],cuff if not j else basis(q[j+1]-q[j-1],X)@basis(-Z,X).T)
    def skin(self,m):
        names=list(bones);idx={n:i for i,n in enumerate(names)}
        T=np.array([np.column_stack([self.mat(n),self.pos(n)-self.mat(n)@bones[n][1]]) for n in names])
        w=np.zeros((len(m.P),len(names)))
        for i,ws in enumerate(m.W):
            for n,f in ws.items():w[i,idx[n]]=f
        return np.einsum('ijk,ik->ij',(w@T.reshape(len(T),12)).reshape(-1,3,4),np.c_[m.P,np.ones(len(m.P))])

def rest():
    f=Pose()
    f.trunk(v(0,-.014,1.539),pitch(21),pitch(28),pitch(38),pitch(21),roll(-7)@pitch(9))
    f.legs(v(0,-.472,.942),Y,I)
    for k,s in sides.items():
        a=f.point('chest',bones['arm'+k][1])
        f.reach(k,a+v(.16*s,.515+.015*s,-.258+.034*s),v(.24*s,-.66,-1),pitch(-15+s*9)@yaw(1*s),6,3,6)
    f.follow(I,I,pitch(-14),I)
    f.anchor(Z*.222,I,.089)
    return f
