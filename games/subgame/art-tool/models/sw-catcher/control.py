"""World space IK controls. Staggered cubic keys are sampled down to the deform skeleton."""
from math import sin,cos,radians,pi,sqrt
import numpy as np
def vec(*t):return np.array(t,float)
X,Y,Z=np.eye(3)
I=np.eye(3);O=0*X
def unit(a):return a/max(1e-9,np.linalg.norm(a))
def rx(a):
    c,s=cos(radians(a)),sin(radians(a));return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c,s=cos(radians(a)),sin(radians(a));return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a));return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def frame(a,b):
    a=unit(a);c=unit(np.cross(a,b));return np.stack([a,np.cross(c,a),c],axis=1)
def swing(a,b):
    a=unit(a);b=unit(b)
    x,y,z=np.cross(a,b)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+K+K@K/max(1e-9,1+np.dot(a,b))
def curve(t,keys,duration):
    t=t%duration
    k=np.array([(keys[-2][0]-duration,*keys[-2][1:]),*keys,(duration+keys[1][0],*keys[1][1:])],float)
    j=np.searchsorted(k[:,0],t,side='right')-1
    dt=k[j+1,0]-k[j,0];u=(t-k[j,0])/dt
    def tangent(i):
        a=(k[i,1:]-k[i-1,1:])/(k[i,0]-k[i-1,0])
        b=(k[i+1,1:]-k[i,1:])/(k[i+1,0]-k[i,0])
        return np.where(a*b>0,2*a*b/np.where(abs(a+b)>1.e-8,a+b,1),0)
    return k[j,1:]+(k[j+1,1:]-k[j,1:])*(u*u*(3-2*u))+u*(1-u)*dt*((1-u)*tangent(j)-u*tangent(j+1))
B={}
def bone(name,parent,a,b):B[name]=(parent,vec(*a)*.001,vec(*b)*.001)
bone('root',None,(0,0,0),(0,-160,0))
bone('hips','root',(0,0,1000),(0,0,1160))
bone('spine','hips',(0,0,1160),(0,0,1360))
bone('chest','spine',(0,0,1360),(0,0,1600))
bone('neck1','chest',(0,0,1600),(0,4,1703))
bone('neck2','neck1',(0,4,1703),(0,30,1792))
bone('head','neck2',(0,30,1792),(0,155,1860))
bone('jaw','head',(0,-12,1845),(0,-105,1935))
bone('hair1','head',(0,194,1795),(0,244,1470))
bone('hair2','hair1',(0,244,1470),(0,250,1080))
bone('apron','hips',(0,-140,1145),(0,-230,608))
bone('skirtB','hips',(0,136,1090),(0,183,460))
sides=[(1,'L'),(-1,'R')]
for s,k in sides:
    sh=(244*s,2,1490);el=(397*s,48,1083);wr=(609*s,-160,439)
    ng=(590*s,-227,193)
    bone('shoulder'+k,'chest',(45*s,0,1508),sh)
    bone('arm'+k,'shoulder'+k,sh,el);bone('fore'+k,'arm'+k,el,wr)
    bone('hand'+k,'fore'+k,wr,ng)
    bone('thumb'+k,'hand'+k,(680*s,-252,318),(708*s,-409,192))
    bone('fingers'+k,'hand'+k,ng,(558*s,-335,38))
    knee=(224*s,-151,530);ank=(300*s,6,87);toe=(346*s,-143,30)
    bone('leg'+k,'hips',(123*s,0,1000),knee);bone('shin'+k,'leg'+k,knee,ank)
    bone('foot'+k,'shin'+k,ank,toe);bone('toe'+k,'foot'+k,toe,(365*s,-207,24))
def limb(a,b,pole,upper,lower):
    l,h=np.linalg.norm(upper),np.linalg.norm(lower)
    d=b-a;D=unit(d)
    r=np.clip(np.linalg.norm(d),abs(l-h)+.013,l+h-.0001)
    along=(r*r+l*l-h*h)/(2*r)
    p=unit(pole-D*(pole@D))
    elbow=a+D*along+p*sqrt(max(0,l*l-along*along))
    return elbow,a+r*D
class Pose:
    def __init__(self):
        self.p={'root':O};self.r={'root':I}
    def add(self,n,rot=None):
        p,a,b=B[n];self.p[n]=self.p[p]+self.r[p]@(a-B[p][1])
        self.r[n]=rot if rot is not None else self.r[p]
        return self.p[n]
    def trunk(self,h,hips,spine,chest,n1,n2,head,jaw=0):
        self.p['hips']=h;self.r['hips']=hips
        for n,r in zip(('spine','chest','neck1','neck2','head','jaw'),(spine,chest,n1,n2,head,head@rx(jaw))):self.add(n,r)
    def cloth(self,a=I,b=I,c=I,d=I):
        for n,r in zip(('hair1','hair2','apron','skirtB'),(a,b,c,d)):self.add(n,r)
    def solve(self,n,m,end,pole,plane=None):
        a=self.add(n)
        upper=B[n][2]-B[n][1];lower=B[m][2]-B[m][1]
        b,c=limb(a,end,pole,upper,lower)
        for name,start,old,new in [(n,a,upper,b-a),(m,b,lower,c-b)]:
            self.p[name]=start
            self.r[name]=swing(old,new) if plane is None else frame(new,plane[1])@frame(old,plane[0]).T
    def foot(self,k,point,rot=I,toe=0):
        s=1 if k=='L' else -1
        self.solve('leg'+k,'shin'+k,point,vec(s*.31,-1,0))
        self.add('foot'+k,rot);self.add('toe'+k,rot@rx(toe))
    def arm(self,k,target,orient,pole,lift=0,reach=0,curl=0,spread=0,plane=None):
        s=1 if k=='L' else -1
        self.add('shoulder'+k,self.r['chest']@rz(-reach*s)@ry(-lift*s))
        self.solve('arm'+k,'fore'+k,target,pole,plane)
        self.add('hand'+k,orient)
        self.add('thumb'+k,orient@ry(-s*spread))
        self.add('fingers'+k,orient@rx(-curl))
    def rigid(self,rot,delta):
        for n in self.p:
            if n!='root':self.p[n]=rot@self.p[n]+delta;self.r[n]=rot@self.r[n]
    def skin(self,P,W):
        pal=np.stack([np.column_stack([self.r[n],self.p[n]-self.r[n]@B[n][1]]) for n in B])
        return np.einsum('ijk,ik->ij',(W@pal.reshape(len(B),12)).reshape(-1,3,4),np.c_[P,np.ones(len(P))])
def still(t):
    return curve(t,[(0,-.54),(12,-.82),(20,-.76),(38,.18),(53,.95),(58,.85),(70,.93),(89,.12),(107,-.66),(112,-.59),(120,-.54)],120)[0]
def idle(t):
    p=Pose()
    g=still(t);v=still(t-3);q=still(t-6);n=still(t-9);u=still(t-12);h=still(t-15)
    breath=sin((t-3)*pi/30)
    p.trunk(vec(.083*g,.002+.007*breath,1-.011*g*g+.006*breath),rz(2*g)@ry(g*2.4),rz(3*v)@ry(-1.7*v),rz(4*q)@ry(-4*q)@rx(breath*1.4),ry(n*1.6)@rz(n*4),ry(u*4)@rz(u*7),ry(h*6)@rz(h*9)@rx(2+2.5*breath),1.5*breath)
    p.cloth(ry(2*still(t-17))@rx(2.8+1.7*breath),ry(-5*still(t-20))@rx(3+3*breath),ry(6*v)@rx(-1.3+.9*breath),ry(6*q)@rx(2-breath))
    for s,k in sides:
        p.foot(k,B['foot'+k][1])
        g1=still(t-9-(s+1));g2=still(t-12-(s+1));g3=still(t-15-(s+1))
        above=sin((t-4*s)*pi/30)
        w=vec(.608*s+.067*g1,-.179-.053*g2*s,.491+.019*above+.026*(1-s*g2))
        p.arm(k,w,ry(-4*g2)@rx(-6-3*above-3*g2*s),vec(.25*s,1,.1),2+1.7*q*s,2*q*s,3*above-3*g3*s,-3*g3*s)
    return p
def rhythm(t):
    return curve(t,[(0,1),(2,1.07),(7,.12),(13,-.94),(15,-1),(17,-1.07),(22,-.12),(28,.94),(30,1)],30)[0]
def track(t,s):
    u=(t+(0 if s==1 else 15))%30
    # Constant world contact through frames 0..13. The return clears the ground at the toe.
    if u<=13:return vec(s*.209,-13/30+u/15,.087),0,True
    y,z,a=curve(u,[(0,-13/30,.087,0),(13,13/30,.087,0),(15,.505,.163,14),(17,.505,.255,39),(20,.318,.372,49),(23,-.068,.344,24),(26,-.399,.209,1),(28,-.489,.128,-11),(30,-13/30,.087,0)],30)
    if u>29:
        r=(u-29)**2*(3-2*(u-29))
        y=(1-r)*y+r*(-13/30+(u-30)/15)
    return vec(s*(.209+.038*sin(pi*(u-13)/17)**2),y,z),a,False
def walk(t):
    p=Pose()
    def bob(u):return curve(u,[(0,.922),(2.5,.888),(5,.921),(9.5,.97),(12.5,.927),(15,.922)],15)[0]
    v=rhythm(t);q=rhythm(t-2);n=rhythm(t-4);h=rhythm(t-6)
    z=bob(t)
    p.trunk(vec(.038*rhythm(t-7),0,z),rz(-10*v)@ry(3.2*rhythm(t-6)),rx(8)@rz(-2*q),rx(10+28*(.93-bob(t-2)))@rz(8*n)@ry(3*v),rx(7)@rz(5*h),rx(1)@rz(3*rhythm(t-8)),rx(-1+18*(.93-bob(t-4)))@ry(1.6*rhythm(t-9)),rhythm(t-11))
    p.cloth(rx(13+39*(bob(t-5)-.92))@ry(3*rhythm(t-8)),rx(19+86*(bob(t-8)-.92))@ry(6*rhythm(t-10)),rx(-15+76*(bob(t-3)-.93))@rz(-18*q),rx(19-65*(bob(t-4)-.93))@rz(-26*n))
    for s,k in sides:
        a,tilt,on=track(t,s)
        p.foot(k,a,rz(-s*9)@rx(tilt),-tilt*.28)
        drive=-s*rhythm(t-3)
        w=vec(s*(.472-.052*drive),-1.016-.094*drive,.998+.115*drive+1.25*(bob(t-3)-.918))
        p.arm(k,w,rz(-8*s)@rx(-82+8*s*rhythm(t-5)+50*(.93-bob(t-5))),vec(.81*s,.1,-1),5+drive*3,13+drive*8,4+4*s*rhythm(t-7),4+3*s*rhythm(t-8))
    return p
def trial(name):
    p=Pose();f=1 if name=='look' else 0
    p.trunk(B['hips'][1],I,I,I,rx(24*f),rx(61*f),rx(100*f))
    p.cloth(rx(76*f),rx(8*f))
    for s,k in sides:
        p.foot(k,B['foot'+k][1])
        if name in ('reach','leap'):
            # Rotate in the scapular plane, carrying the elbow pole with the arm.
            p.add('shoulder'+k,ry(-19*s))
            a=p.add('arm'+k);target=a+vec(.114*s,-.036,1.24)
            p.arm(k,target,ry(-s*178),vec(.9*s,.5,0),19,0,1,3,(-Y,-Y))
        elif name=='hug':
            # The higher wrist passes over the lower, with palms following the slope of the opposite deltoid.
            x,y,z,yaw,up,roll,pole,lift,reach,curl=(
                (.18958134,.33305436,1.51581878,.62601028,.00017774,.30451674,-.58345827,7.77861766,1.78985811,-28.8755552) if s>0 else
                (.13388627,.51501197,1.35632191,.63923918,.86733552,.5396709,.1681155,-.70602067,-13.27561944,-17.41810655))
            d=unit(vec(-s,yaw,up))
            ori=frame(d,Y+Z*roll)@frame(-Z,-Y).T
            p.arm(k,vec(-x*s,-y,z),ori,vec(pole*s,-1,-1.41),lift,reach,curl,4)
        elif name=='look':
            p.arm(k,vec(s*.21,-.799,1.437),rx(-92)@rz(7*s),vec(.52*s,0,-1),1,12,18,1)
        elif name=='prone':
            p.arm(k,vec(s*.67,-.11,.526),ry(-s*18),vec(.81*s,-.2,-.3),0,0,2,0)
    if name in ('leap','prone'):p.rigid(rx(90),vec(0,1,.394 if name=="prone" else .68))
    return p
motions={'idle':(idle,120),'walk':(walk,30)}
trials=('reach','hug','leap','look','prone')
