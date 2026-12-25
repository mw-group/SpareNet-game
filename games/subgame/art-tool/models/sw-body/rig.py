"""Control frames in metres. +x is the fencer's right, +y is forward, +z is up."""
import numpy as np
from math import radians,cos,sin,atan2,acos,degrees,sqrt
def v(*p): return np.array(p,float)
X,Y,Z=np.eye(3)
I=np.eye(3)
O=v(0,0,0)
def norm(p): return np.linalg.norm(p)
def unit(p): return p/max(norm(p),1e-9)
def axes(a,b):
    a=unit(a); c=unit(np.cross(a,b))
    return np.array([a,np.cross(c,a),c]).T
def pitch(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def yaw(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def lean(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def mix(a,b,w): return a*(1-w)+b*w
def sat(t):return min(max(t,0.),1.)
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def angle(R): return degrees(acos(np.clip((np.trace(R)-1)*.5,-1,1)))
def curve(t,keys,loop=0):
    # Shape-preserving cubic, nonuniform spacing and separate tangents per channel
    if loop:
        t=t%loop
        keys=[(keys[-2][0]-loop,*keys[-2][1:]),*keys,(loop+keys[1][0],*keys[1][1:])]
    K=np.array(keys,float)
    if t<=K[0,0]:return K[0,1:]
    if t>=K[-1,0]:return K[-1,1:]
    j=K[:,0].searchsorted(t)-1
    delta=np.diff(K[:,1:],axis=0)/np.diff(K[:,0,None],axis=0)
    def tangent(i):
        if i==0 or i==len(K)-1: return delta[0 if i==0 else -1]
        a,b=delta[i-1],delta[i]
        return np.where(a*b<=0,0,2*a*b/np.where(abs(a+b)<1e-10,1,a+b))
    h=K[j+1,0]-K[j,0];x=(t-K[j,0])/h
    return mix(K[j,1:],K[j+1,1:],smooth(x))+x*(1-x)*h*((1-x)*tangent(j)-x*tangent(j+1))
sides={'R':1,'L':-1}
bones={}
rest={}
lengths={'ready':90,'run':19.2,'roll':21,'light':27,'heavy':42,'hurt':15}
def bone(name,parent,head,tail,ref=Y):
    bones[name]=(parent,head,tail)
    rest[name]=(head,axes(tail-head,ref))
def rest_pose():
    bone('root',None,O,.16*Y,Z)
    for n,p,z,end in [('hips','root',.96,1.102),('spine','hips',1.102,1.296),('chest','spine',1.296,1.505),('neck','chest',1.505,1.602),('head','neck',1.602,1.8)]:
        bone(n,p,z*Z,end*Z)
    for suffix,s in sides.items():
        H=.96*Z+.093*s*X
        knee=.516*Z+.086*s*X+.01152*Y
        ankle=.08*Z+.087*s*X
        toe=ankle+.145*Y-.053*Z
        bone('leg'+suffix,'hips',H,knee)
        bone('shin'+suffix,'leg'+suffix,knee,ankle)
        bone('foot'+suffix,'shin'+suffix,ankle,toe,Z)
        bone('toe'+suffix,'foot'+suffix,toe,toe+.055*Y,Z)
        A=v(s*.168,0,1.455)
        D=lean(-50*s)@-Z
        E=A+.315*(cos(radians(1.5))*D-sin(radians(1.5))*Y)
        F=cos(radians(1.5))*D+sin(radians(1.5))*Y
        W=E+.267*F
        P=unit(Y-F*F[1])
        G=W+.092*F
        bone('shoulder'+suffix,'chest',v(s*.026,0,1.424),A,Y)
        bone('arm'+suffix,'shoulder'+suffix,A,E,-Y)
        bone('fore'+suffix,'arm'+suffix,E,W,-Y)
        bone('hand'+suffix,'fore'+suffix,W,G,P)
        bone('fingers'+suffix,'hand'+suffix,G,G+.045*F,P)
        bone('grip'+suffix,'hand'+suffix,G,G+.08*unit(P+.51*F),F)
    bone('back','chest',v(0,-.112,1.386),v(0,-.112,1.466))
    bone('belt','hips',v(.14,.025,1.007),v(.14,.025,1.067))
rest_pose()
def ik(a,b,pole,l1,l2,limit=148.5):
    line=unit(b-a)
    d=np.clip(norm(b-a),sqrt(l1*l1+l2*l2+2*l1*l2*cos(radians(limit))),l1+l2-.00042)
    B=a+d*line
    out=unit(pole-line*np.dot(pole,line))
    q=(l1*l1-l2*l2+d*d)/(2*d)
    C=a+line*q+sqrt(max(0,l1*l1-q*q))*out
    def link(u):
        a=unit(u)
        c=unit(np.cross(line,out))
        return np.stack((a,np.cross(c,a),c),axis=1)
    return C,B,link(C-a),link(B-C)
class Frame:
    def __init__(self):
        self.d={'root':(O,I)}
        self.angles={}
        self.errors={}
        self.plant={}
    def pos(self,n):
        return self.d[n][0]
    def rot(self,n):
        return self.d[n][1]
    def attached(self,n,r=None):
        p,a,b=bones[n]
        self.d[n]=(self.pos(p)+self.rot(p)@(a-bones[p][1]),self.rot(p) if r is None else r)
    def move(self,n,a,orientation):
        self.d[n]=(a,orientation@rest[n][1].T)
    def trunk(self,h,hip,spine,chest,neck,head):
        self.d['hips']=(h,hip)
        for n,r in zip(['spine','chest','neck','head','back','belt'],[spine,chest,neck,head,None,None]):
            self.attached(n,r)
    def leg(self,k,ankle,foot,pole,planted=False):
        n,m='leg'+k,'shin'+k
        self.attached(n)
        A=self.pos(n)
        C,B,r1,r2=ik(A,ankle,pole,.4442,.43616)
        self.move(n,A,r1)
        self.move(m,C,r2)
        self.d['foot'+k]=(B,foot)
        self.attached('toe'+k)
        self.plant[k]=planted
        self.angles[n]=degrees(acos(np.clip(r1[:,0]@r2[:,0],-1,1)))
        self.errors[n]=norm(ankle-B)
    def arm(self,k,grip,blade,hint,pole,reach=0,lift=0,join=0):
        # hand frame and palm centre prescribe wrist. Scapular rotation precedes humerus.
        s=sides[k]
        n,m='arm'+k,'fore'+k
        D=unit(blade); H=unit(hint-D*np.dot(hint,D))
        # 27 degree rake in the palm. Align the unoccupied hand with the forearm.
        H=unit(H+.51*D)
        D=unit(D-.51*unit(hint-D*np.dot(hint,D)))
        c=self.rot('chest')
        clav='shoulder'+k
        self.attached(clav,c@yaw(-s*reach)@lean(-s*lift))
        self.attached(n)
        A=self.pos(n)
        if k=='L' and join<1:
            c,b,upper,lower=ik(A,grip,pole,.315,.359,138)
            H=unit(mix(lower[:,0],H,join))
            D=unit(mix(-lower[:,1],D,join))
        W=grip-.092*H
        C,B,r1,r2=ik(A,W,pole,.315,.267)
        self.move(n,A,r1)
        self.move(m,C,r2)
        self.move('hand'+k,B,axes(H,D))
        self.attached('grip'+k)
        self.attached('fingers'+k)
        self.angles[n]=degrees(acos(np.clip(r1[:,0]@r2[:,0],-1,1)))
        self.errors[n]=norm(W-B)
    def shift(self,dy):
        for n in self.d.keys():
            if n!='root':self.d[n]=(self.pos(n)+dy,self.rot(n))
    def palette(self,names):
        return np.array([np.column_stack((self.rot(n),self.pos(n)-self.rot(n)@rest[n][0])) for n in names])
    def tip(self):
        return self.pos('gripR')+.922*(self.rot('gripR')@rest['gripR'][1][:,0])
def planted(f,k,x,y,turn,tilt=0,z=0,on=True):
    # roll the sole about its contact edge
    rot=yaw(turn)@pitch(tilt)
    pivot=v(0,.19 if tilt>0 else -.061,-.08)
    a=v(x,y,.08+z)+yaw(turn)@pivot-rot@pivot
    pole=yaw(.46*turn+.54*(21*sides[k]))@Y
    f.leg(k,a,rot,pole,on)
