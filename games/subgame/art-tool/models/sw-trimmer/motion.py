"""Analytic control rig in the coordinate system used by the traveller."""
import sys, os
import numpy as np
from math import *
sys.path.insert(0,os.path.abspath("refs"))
from rig import v, X,Y,Z,I,O,norm,unit,axes,pitch,yaw,lean,mix,sat,smooth,curve,ik,sides
bones={}
def joint(n,p,a,b):
    bones[n]=(p,np.array(a)*.001,np.array(b)*.001)
joint('root',None,O,140*Y)
joint('hips','root',(0,-45,747),(0,-18,863))
joint('spine','hips',(0,-18,863),(0,22,978))
joint('chest','spine',(0,22,978),(0,107,1126))
joint('neck','chest',(0,107,1126),(0,225,1169))
joint('head','neck',(0,225,1169),(0,290,1300))
def plane(D,right):
    return axes(D,right)@axes(-Z,X).T
def hub(k):
    return plane(delta('fore'+k),X)
def delta(n):return bones[n][2]-bones[n][1]
for k,s in sides.items():
    H=(s*52,-45,747); K=(s*69,62,423); B=(s*62,-45,71)
    joint('leg'+k,'hips',H,K)
    joint('shin'+k,'leg'+k,K,B)
    joint('foot'+k,'shin'+k,B,(s*62,108,22))
    A=(s*119,69,1080); E=(s*267,-84,928);W=(s*290,84,752)
    joint('shoulder'+k,'chest',(s*26,62,1086),A)
    joint('arm'+k,'shoulder'+k,A,E)
    joint('fore'+k,'arm'+k,E,W)
    for n,h in [('cut',1),('edge',-1)]:
        joint(n+k,'fore'+k,W,W+600*(hub(k)@lean(-s*h*15)@-Z))
names=list(bones)
def start(n):return bones[n][1]
def minimal(a,b):
    a=unit(a); b=unit(b)
    v0=np.cross(a,b)
    m=np.cross(I,v0)
    return I+m+m@m/(1+np.dot(a,b))
class Pose:
    def __init__(self,h= None,hip=I,spine=I,chest=I,neck=I,head=I):
        self.d={'root':(O,I),'hips':(start('hips') if h is None else h,hip)}
        self.error={}
        for n,r in zip(('spine','chest','neck','head'),(spine,chest,neck,head)):
            self.attach(n,r)
    def at(self,n):return self.d[n][0]
    def rot(self,n):return self.d[n][1]
    def attach(self,n,r=None):
        p=bones[n][0]
        self.d[n]=(self.at(p)+self.rot(p)@(start(n)-start(p)),self.rot(p) if r is None else r)
    def chain(self,n,m,end,pole,ref,cap=151):
        self.attach(n); A=self.at(n)
        C,B,r1,r2=ik(A,end,pole,norm(delta(n)),norm(delta(m)),cap)
        self.d[n]=(A,r1@axes(delta(n),ref).T)
        self.d[m]=(C,r2@axes(delta(m),ref).T)
        self.error[n]=norm(B-end)
        return B
    def leg(self,k,a,r,pole):
        ankle=self.chain('leg'+k,'shin'+k,a,pole,Y,156)
        self.d['foot'+k]=(ankle,r)
    def plant(self,k,x,y,turn,bend=0,z=0):
        pivot=v(0,.149 if bend>0 else -.048,-.071)
        r=yaw(turn)@pitch(bend)
        self.leg(k,v(x,y,.071+z)+yaw(turn)@pivot-r@pivot,r,yaw(.55*turn+7*sides[k])@Y)
    def scissors(self,k,W,direction,right,op,stagger=0):
        s=sides[k]
        F='fore'+k
        d=unit(W-self.at(F))
        H=plane(d,right)
        self.d[F]=(self.at(F),H@hub(k).T)
        if np.isscalar(direction):
            B=H@lean(-s*direction)
        else:
            N=H@Y
            B=plane(direction-N*(N@direction),H@X)
        for n,h in [('cut',1),('edge',-1)]:
            self.d[n+k]=(W,B@lean(-s*(h*(op-15)+stagger))@hub(k).T)
    def arm(self,k,goal,pole,direction,right,op,reach=0,rise=0,stagger=0):
        s=sides[k]; self.attach('shoulder'+k,self.rot('chest')@yaw(-s*reach)@lean(-s*rise))
        W=self.chain('arm'+k,'fore'+k,goal,pole,-Y)
        self.scissors(k,W,direction,right,op,stagger)
        n='arm'+k
        self.d[n]=(self.at(n),minimal(delta(n),self.at('fore'+k)-self.at(n)))
    def shift(self,r,d):
        for n in names[1:]:
            self.d[n]=(r@self.at(n)+d,r@self.rot(n))
        return self
    def matrices(self):
        return np.array([np.column_stack((self.rot(n),self.at(n)-self.rot(n)@start(n))) for n in names])
    def tip(self,n):
        return self.at(n)+self.rot(n)@delta(n)
def stand():
    f=Pose(v(0,-.044,.74806),yaw(-5),lean(-3),yaw(5)@lean(3),yaw(-4)@lean(-7),yaw(-9)@pitch(2)@lean(23))
    for k,s in sides.items():
        f.plant(k,s*.069,-.045+s*.098,17*s)
        f.arm(k,v(.278*s,.061+s*.088,.723-s*.023),v(1.24*s,-.57,.19),v(s*.113,.112+s*.048,-1),yaw(s*11)@X,20 if s>0 else 4,rise=s*6)
    return f

def snips(t):
    # First the balance, then the stoop, then the little measuring movements.
    def r(lag,a):return curve(t-lag,a,48)
    sway,lift,tw,stoop=r(0,[(0,-.006,.742,-4,1),(7,.018,.751,-11,-2),(12,.026,.719,-14,6),
        (16,.018,.728,-10,5),(21,.008,.735,-3,3),(29,-.024,.749,7,0),(34,-.03,.718,12,6),
        (38,-.023,.727,10,5),(44,-.011,.74,0,1),(48,-.006,.742,-4,1)])
    b,c=r(2,[(0,1,0),(7,-8,-3),(12,-15,9),(15,-11,4),(21,-6,2),(30,12,-2),
        (34,16,8),(37,12,4),(44,4,1),(48,1,0)])
    glance,nod,cant=r(0,[(0,-3,3,16),(3,18,6,7),(5,14,4,9),(10,15,3,8),
       (13,11,14,12),(16,13,9,11),(20,12,9,10),(23,-17,7,-15),(25,-13,5,-11),
       (31,-15,4,-10),(35,-12,14,-14),(38,-13,10,-10),(41,-12,9,-10),(45,-6,2,19),(48,-3,3,16)])
    f=Pose(v(sway,-.04,lift),yaw(tw*.5)@pitch(stoop),yaw((tw+b)*.45)@pitch(.6*c),
      yaw(b)@pitch(c)@lean(.18*b),yaw(.55*glance)@pitch(.36*nod-1)@lean(.48*cant),
      yaw(glance)@pitch(nod)@lean(cant))
    for k,s in sides.items():
        f.plant(k,.085*s,-.049+s*.094,s*14)
        lag=0 if s>0 else 22
        reach,rise=r(lag,[(0,7,3),(7,4,10),(11,19,16),(15,14,11),(21,11,4),(29,4,-3),
                    (35,3,-6),(41,7,1),(48,7,3)])
        x,y,z=r(lag+2,[(0,.203,.309,.876),(6,.233,.287,.913),(11,.221,.415,.84),
            (14,.225,.374,.865),(20,.201,.331,.864),(28,.216,.285,.829),
            (34,.216,.247,.793),(40,.211,.268,.829),(48,.203,.309,.876)])
        opening,sweep=r(lag+4,[(0,10,8),(4,23,14),(7,26,11),(9,-.75,0),
                   (11,2.7,4),(13,.24,2),(18,2.1,4),(28,6,7),(34,9,9),(42,7,5),(48,10,8)])
        f.arm(k,v(s*x,y+.033,z-.023),v(s*1.21,-.25,1.08),v(s*.12,.22,-1),yaw(-s*14)@X+Z*(.18*s),
            opening,reach,rise,sweep-5)
    return f

def scurries(t):
    def stride(lag,keys):return curve(t-lag,keys,15)
    def lift(lag):return curve(t-lag,[(0,.63,17),(1.85,.587,21),(3.2,.598,20),
                                          (5.4,.658,14),(6.25,.666,13),(7.5,.63,17)],7.5)
    def turn(lag):return stride(lag,[(0,-11,.014),(1.6,-7,.024),(5,9,-.003),(7.5,11,-.014),
                                     (9.1,7,-.024),(12.5,-9,.003),(15,-11,.014)])
    a,x=turn(0); z,p=lift(0)
    f=Pose(v(x,-.03,z),yaw(a)@pitch(p),yaw(.28*turn(.8)[0])@pitch(lift(1)[1]+3),
        yaw(-.93*turn(1.3)[0])@pitch(lift(1.4)[1]+7)@lean(a*.32),
        yaw(-.4*turn(2.1)[0])@pitch(lift(2.3)[1]*.56)@lean(a*.17),
        yaw(-.26*turn(3.1)[0])@pitch((lift(3.3)[1]-17)*.55-3)@lean(5+a*.19))
    for k,s in sides.items():
        lag=0 if s>0 else 7.5
        u=(t-lag)%15
        if u<=5:
            tilt=curve(u,[(0,0),(3.,0),(4.2,22),(5,50)])[0]
            f.plant(k,.074*s,.248-.12*u,0,tilt)
        else:
            # toe comes free, curls under, then reaches for the next contact
            y,h,angle=curve(u,[(5,-.352,.165,50),(6.3,-.457,.263,81),
                (8.2,-.434,.371,103),(9.7,-.234,.315,88),(11.2,.06,.216,43),
                (12.8,.327,.176,5),(13.7,.377,.136,-13),(14.45,.314,.091,-4),(15,.248,.071,0)])
            if u<5.65:
                q=v(0,.149,-.071)
                pos=v(0,.248-.12*u,.071)+q-pitch(angle)@q
                y=mix(pos[1],y,smooth((u-5)/.65))
                h=mix(pos[2]+.06*(u-5),h,smooth((u-5)/.65))
            f.leg(k,v(s*(.074+.035*smooth((h-.071)/.31)),y,h),pitch(angle),yaw(7*s)@Y)
        reach,raiseArm=stride(lag+.72,[(0,-15,3),(2,-9,2),(6.6,21,12),(8.7,18,10),(13,-7,5),(15,-15,3)])
        width,forward,height=stride(lag+1.84,[(0,.238,.179,.527),(2,.26,.264,.508),(5.7,.26,.51,.64),
             (7.95,.234,.555,.737),(10.6,.236,.398,.649),(13.8,.232,.216,.564),(15,.238,.179,.527)])
        fold=stride(lag+3.12,[(0,149),(3,145),(6,149),(8,150),(10,148),(13,146),(15,149)])[0]
        f.arm(k,v(s*width,forward,height),v(.71*s,-1,-.15),fold,X-.21*Z*s,
             .32,reach,raiseArm)
    return f
clips={'snips':(48,snips),'scurries':(15,scurries)}
def stress(which):
    if which<2:
        f=Pose(v(0,-.045,.73),I,I,pitch(3),pitch(1),lean(7))
        for k,s in sides.items():
            f.plant(k,.135*s,.026*s,15*s)
            if which==0:
                f.arm(k,v(.614*s,.104,1.04),v(.1*s,-1,-.2),0, s*Z,50,2,7)
            else:
                f.arm(k,v(.155*s,.617,1.007),v(.91*s,0,-.51),Y,X,0,30,3)
    elif which==2:
        f=Pose(v(0,-.056,.3676),pitch(30.22),pitch(44.22),pitch(39.22),pitch(16),pitch(22))
        for k,s in sides.items():
            # shin almost horizontal. Fold sole towards the back.
            f.leg(k,v(s*.091,-.363,.163),pitch(86),v(.135*s,.65,-.65))
            w=v(.32*s,.54,.572)
            f.arm(k,w,v(s*1,-.3,.63),0,X,0,18,14)
            d=unit(w-f.at('fore'+k))
            tip=unit(v(.05*s,sqrt(1-((w[2]-.0022)/.60)**2-.05**2),-(w[2]-.0022)/.60))
            right=unit(tip-d*(tip@d))
            if right[0]<0:right=-right
            if (f.rot('arm'+k)@hub(k)@X)@right<0:right=-right
            f.scissors(k,w,tip,right,0)
    else:
        f=Pose(v(0,0,.45),pitch(0),pitch(21),pitch(30),pitch(32),pitch(43))
        for k,s in sides.items():
            f.leg(k,v(.12*s,.166,.151+s*.022),pitch(58),v(.04*s,1,.54))
            if s>0:f.arm(k,v(.11,.585,.434),v(.1,.4,1),-1,X,1,38,12)
            else:f.arm(k,v(-.247,.535,.351),v(-.71,-1,-.13),2,X,1,18,2)
        f.shift(lean(90),v(-.45,0,.160))
    return f
