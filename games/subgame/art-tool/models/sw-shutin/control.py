"""Control space is Blender world in metres. Curves in frames. The armature is baked from
analytic pole-target limb controllers, using rigid bone frames and a telescoping tuck."""
import numpy as np
from math import sin,cos,pi,radians,sqrt,atan2
from sys import path
import os
path.insert(0,os.path.abspath('refs'))
from rig import curve
def v(*a):return np.array(a,dtype=float)
X,Y,Z=np.eye(3)
I=np.eye(3); O=0*X
def unit(a):return a/np.linalg.norm(a)
def mix(a,b,f):return a+(b-a)*f
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def axes(d,up):
    l=unit(d);k=unit(np.cross(l,up))
    return np.stack((l,np.cross(k,l),k),1)
def ik(a,b,pole,l,m):
    d=unit(b-a);r=np.clip(np.linalg.norm(b-a),abs(l-m)+.00001,l+m-.00001)
    h=(l*l-m*m+r*r)/(2*r)
    return a+h*d+unit(pole-d*(pole@d))*sqrt(max(0,l*l-h*h)),a+r*d
S={'L':1,'R':-1}
B=.54
P=Z*B
bones={};rest={}
def bone(n,parent,p,q,ref=Y):
    bones[n]=parent,p,q
    rest[n]=p,axes(q-p,ref)
def armrest(k):
    s=S[k];a=v(s*.254,.018,1.505)+P
    b=(v(.183,-.178,1.415) if s==1 else v(-.14,-.167,.656))+P
    # elbows in the channels between the skirt and the coats
    pole=v(s*.29,-.05,-.94) if s==1 else v(-1,-.24,-.16)
    e,b=ik(a,b,pole,.493,.454)
    d=unit(v(-s,.022,.08 if s==1 else -.67))
    return a,e,b,d
def legrest(k):
    s=S[k]
    return v(s*.18,.00,B+.012),v(s*.213,-.149,.309),v(s*.197,.025,.115)
bone('root',None,O,-Y*.14,Z)
bone('hips','root',P+.092*Z,P+.195*Z)
bone('case','hips',P,P+.4*Z)
for k,s in S.items():
    bone('door'+k,'case',v(.509*s,-.28,.12)+P,v(.509*s,-.28,1.968)+P)
bone('clothes','case',P+1.935*Z,P+1.23*Z)
for n,parent,p,q in [('spine','case',(0,.045,.45),(0,.036,1.12)),('chest','spine',(0,.036,1.12),(0,.015,1.585)),('neck','chest',(0,.015,1.585),(0,-.043,1.68)),('head','neck',(0,-.043,1.68),(0,-.043,1.946))]:
    bone(n,parent,v(*p)+P,v(*q)+P)
for k,s in S.items():
    a,e,w,d=armrest(k);r=unit(np.cross(e-a,w-e))
    bone('arm'+k,'chest',a,e,np.cross(r,e-a))
    bone('fore'+k,'arm'+k,e,w,np.cross(r,w-e))
    bone('hand'+k,'fore'+k,w,w+.2*d,Z)
    a,e,w=legrest(k)
    bone('leg'+k,'hips',a,e,-Y)
    bone('shin'+k,'leg'+k,e,w,-Y)
    bone('foot'+k,'shin'+k,w,w+v(s*.025,-.206,-.075),Z)
lengths={'wait':150,'idle':90,'walk':39}
if __name__=='__main__':
    for k in S:print(k,armrest(k))
def swing(a,b):
    a=unit(a);b=unit(b);x,y,z=np.cross(a,b)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+K+K@K/(1+a@b)
class Pose:
    def __init__(self):
        self.d={n:(p,I) for n,(_,p,q) in bones.items()}
    def put(self,n,r=I,delta=O):
        parent,p,_=bones[n];a,Q=self.d[parent]
        self.d[n]=a+Q@(p-rest[parent][0])+delta,Q@r
    def x(self,n,p):
        a,r=self.d[n]
        return a+r@(p-rest[n][0])
    def lift(self,at=P,box=I,door=0,right=0,tuck=0):
        self.put('hips',I,at-P+tuck*Z)
        self.put('case',box,-tuck*Z)
        self.put('doorL',rz(door)); self.put('doorR',rz(-right))
        for n in ['clothes','spine','chest','neck','head']:self.put(n)
    def reach(self,k,goal,elbow,fingers,thumb):
        a,e,w,d=armrest(k);n='arm'+k;f='fore'+k;g='hand'+k
        aa=self.x('chest',a)
        ee,ww=ik(aa,self.x('case',P+goal),self.d['case'][1]@elbow,.493,.454)
        r=unit(np.cross(ee-aa,ww-ee))
        self.d[n]=aa,axes(ee-aa,np.cross(r,ee-aa))@rest[n][1].T
        self.d[f]=ee,axes(ww-ee,np.cross(r,ww-ee))@rest[f][1].T
        if k=='R':
            r0=self.d['chest'][1]
            self.d[n]=aa,swing(r0@(e-a),ee-aa)@r0
            self.d[f]=ww-(ww-ee),swing(r0@(w-e),ww-ee)@r0
        self.d[g]=ww,self.d['case'][1]@axes(fingers,thumb)@rest[g][1].T
    def grip(self,angle):
        self.reach('L',v(.173,-.212-.0009*(angle-6),1.398),v(.29,-.05,-.94),v(-1,-.385,.016),Z)
        for n in ['armR','foreR','handR']:self.put(n)
    def leg(self,k,goal,orient=I,scale=1,pole=None,drop=0):
        n='leg'+k;f='shin'+k;g='foot'+k
        a,e,w=legrest(k)
        aa=self.x('hips',a)-drop*Z
        ee,ww=ik(aa,goal,pole if pole is not None else v(S[k]*.13,-1,0),np.linalg.norm(e-a)*scale,np.linalg.norm(w-e)*scale)
        for b,p,q in [(n,aa,ee),(f,ee,ww)]:
            rot=self.d['hips'][1]
            if drop>.095 or abs(rot[2,2])<.9:
                M=swing(rot@rest[b][1][:,0],q-p)@rot
            else:M=axes(q-p,-Y)@rest[b][1].T
            self.d[b]=p,scale*M
        self.d[g]=ww,orient*scale
def example(n,t=0):
    f=Pose()
    if n=='open' or n=='strike':
        f.lift(door=130,right=130)
        deep=n=='strike'
        f.put('spine',rx(18 if deep else 8))
        f.put('chest',rx(13 if deep else 9))
        f.put('neck',rx(-13 if deep else -4))
        f.put('head',rx(-11 if deep else -9)@ry(-9)@rz(-4))
        for k,s in S.items():
            f.reach(k,v(s*(.53 if deep else .517),-1.68 if deep else -.917,1.28 if deep else 1.144+(.052*s)),v(s*.69,.06,-.4) if deep else v(s*.17,.06,-1),v(s*(.24 if deep else .67),-1,.095 if deep else .024),v(s*.44,-.07,1))
    elif n=='gap':
        f.lift(door=7.6)
        f.grip(7.6)
    return f
def deformed(m,f):
    return np.asarray([sum(w*f.x(n,p) for n,w in wts.items()) for p,wts in zip(m.V,m.W)])
def motion(n,t):
    t=t%lengths[n]
    f=Pose()
    if n=='wait':
        breath=curve(t,[(0,7.97),(36,7.97),(49,7.79),(73,6.03),(83,5.93),(117,7.99),(125,8.03),(143,7.97),(150,7.97)],150)[0]
        breath+=.45;f.lift(O,door=breath,tuck=.24)
        f.grip(breath)
        f.put('head',ry(.8)@rz(-1.3))
        for k,s in S.items():
            f.leg(k,v(s*.196,.018,.084),scale=.375)
    elif n=='idle':
        def wave(lag):
            return curve(t-lag,[(0,-.85),(9,-1),(26,-.31),(48,.97),(55,1.05),(68,.33),(79,-.27),(90,-.85)],90)[0]
        w=wave(0)
        gap=7.55+.57*wave(10)
        f.lift(v(.025*w,.015*w,.483+.019*w),ry(1.75*wave(3))@rx(3.8+.82*wave(2))@rz(.99*wave(4)),gap)
        f.put('clothes',ry(-.42*wave(6)))
        f.put('spine',rx(.42*wave(2)))
        f.put('chest',rx(-.52*wave(4)))
        f.put('neck',ry(.48*wave(6)))
        f.put('head',ry(-2.8+1.64*wave(9))@rz(-4+2*wave(10)))
        f.grip(gap)
        for k,s in S.items():
            f.leg(k,v(s*.211,s*.045,.115),rz(s*4))
    elif n=='walk':
        def rock(lag):
            return curve(t-lag,[(0,.14),(4,.71),(10,1),(15,.73),(19.5,-.14),(23.5,-.71),(29.5,-1),(34.5,-.73),(39,.14)],39)[0]
        z,tip=curve(t,[(0,.45,3.1),(2.5,.454,5),(8,.494,2.7),(12,.513,1.8),(16,.483,3),(19.5,.45,3.1)],19.5)
        turn=curve(t-2,[(0,-6),(3,-7.3),(12,1),(19.5,6),(22.5,7.3),(31.5,-1),(39,-6)],39)[0]
        gap=7.55+.69*rock(6)
        f.lift(v(.058*rock(0),.01,z+.094),rz(turn)@ry(5.15*rock(2))@rx(tip),gap)
        f.put('clothes',ry(-.52*rock(5)))
        f.put('spine',ry(-.51*rock(3)))
        f.put('chest',ry(.63*rock(5)))
        f.put('neck',ry(-1.01*rock(7)))
        f.put('head',ry(-2-1.8*rock(9))@rz(-2+.57*rock(10)))
        f.grip(gap)
        for k,s in S.items():
            u=(t-(19.5 if k=='R' else 0))%39
            if u<=19.5:
                y,z,p,w=.04*(u-9.75),.115,0,.205
            else:
                y,z,p,w=curve(u,[(19.5,.39,.115,0,.205),(20.7,.419,.138,3,.219),(24,.368,.202,16,.253),(28,.095,.213,13,.266),(31.5,-.196,.193,-3,.25),(35.4,-.385,.169,-12,.223),(37.6,-.417,.14,-6,.206),(39,-.39,.115,0,.205)])
            f.leg(k,v(s*w,y,z),rz(6*s)@rx(p),drop=.094)
    return f
def pose(n,t=0):
    if n in lengths:return motion(n,t)
    if n=='kneel':
        f=example('open')
        for b,(p,r) in list(f.d.items()):
            if b!='root':f.d[b]=p-.09*Z,r
        f.leg('R',v(-.218,.286,.174),rx(134),pole=v(-.07,-1,-.11),drop=.095799)
        f.leg('L',v(.26,-.367,.115),rz(12),drop=.106)
        return f
    if n in ('prone','back'):
        f=Pose();down=n=='prone'
        q=rx(90 if down else -90)
        height=.759933 if down else .3
        f.lift(height*Z,q,130,130)
        f.d['hips']=(f.x('case',P+.092*Z),q)
        for k,s in S.items():
            if down:
                f.reach(k,v(.232*s,-.5976,.97+s*.07),v(s*.09,.45,-.12),v(s*.48,-.17,-.76),-Y)
                f.leg(k,v(s*.31,.445+s*.052,.452),rx(76+s*7),pole=v(.2*s,-.05,-.5))
            else:
                f.reach(k,v(.45*s,-.934,1.637+.143*s),v(.42*s,.28,-.4),v(.6*s,-.7,.8),Z)
                f.leg(k,v(s*.263,-.536,.385+.014*s),rx(-72),pole=v(s*.31,0,.86))
        return f
    return example(n,t)
