"""Control-space animation, in metres. X anatomical right, Y forward, Z up.
The small pure-math pole solver and the nonuniform control curves come from the supplied rig."""
from refs.rig import X,Y,Z,O,I,v,norm,unit,axes,curve,ik,lean,pitch,yaw,smooth
import numpy as np
from math import sin,cos,pi

flip=np.diag([-1.,-1.,1.])
bones={}
def joint(n,p,a,b):
    bones[n]=(p,np.array(a),np.array(b))
joint('root',None,O,Y*.17)
for n,p,a,b in [('hips','root',.943,1.074),('spine','hips',1.074,1.265),('chest','spine',1.265,1.501),('neck','chest',1.501,1.592),('head','neck',1.592,1.79)]:
    joint(n,p,a*Z,b*Z)
sides=dict(R=1,L=-1)
for k,s in sides.items():
    H=v(.134*s,0,.943);K=v(.187*s,.029,.551);A=v(.202*s,0,.101)
    T=v(.222*s,.174,.038)
    joint('leg'+k,'hips',H,K)
    joint('shin'+k,'leg'+k,K,A)
    joint('foot'+k,'shin'+k,A,T)
    joint('toe'+k,'foot'+k,T,T+.063*Y)
    B=v(.293*s,0,1.411);E=v(.431*s,-.021,1.145)
    W=v(.517*s,.047,.877);G=v(.521*s,.061,.764)
    joint('shoulder'+k,'chest',v(.034*s,0,1.397),B)
    joint('arm'+k,'shoulder'+k,B,E)
    joint('fore'+k,'arm'+k,E,W)
    joint('hand'+k,'fore'+k,W,G)
    joint('fingers'+k,'hand'+k,G,G-.085*Z-.03*s*X)
joint('shirt','hips',1.069*Z,1.155*Z)
def D(n):return bones[n][2]-bones[n][1]
def swing(a,b):
    a=unit(a);b=unit(b);x,y,z=np.cross(a,b)
    t=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+t+t@t/(1+a@b)
def attitude(turn,down,cant):return lean(-cant)@pitch(down)@yaw(turn)
class Pose:
    def __init__(self):
        self.d={'root':(O,I)};self.errors={}
    def a(self,n):return self.d[n][0]
    def r(self,n):return self.d[n][1]
    def attach(self,n,R=None):
        p,a,b=bones[n]
        self.d[n]=(self.a(p)+self.r(p)@(a-bones[p][1]),self.r(p) if R is None else R)
        return self.a(n)
    def core(self,H,hip,spine,chest,neck,head):
        self.d['hips']=(H,attitude(*hip))
        for n,r in zip(('spine','chest','neck','head'),(spine,chest,neck,head)):
            self.attach(n,attitude(*r))
        self.attach('shirt',attitude(*(.58*v(*spine)+.42*v(*hip))))
    def limb(self,n,m,aim,pole,twist=None):
        start=self.attach(n)
        B,C,q,l=ik(start,aim,pole,norm(D(n)),norm(D(m)),limit=158)
        self.errors[n]=norm(C-aim)
        if twist is None:
            U=swing(D(n),B-start);V=swing(D(m),C-B)
        else:
            U=q@axes(D(n),Y).T;V=l@axes(D(m),Y).T
        self.d[n]=(start,U);self.d[m]=(B,V)
        return C
    def step(self,k,x,y,turn,roll=0,z=0,claw=0,spread=0):
        s=sides[k]
        R=yaw(turn)@pitch(roll)
        # roll around a line through the ball or the heel
        pivot=v(.023*s,.174,-.101) if roll>=0 else v(0,-.067,-.101)
        target=v(x,y,.101+z)+yaw(turn)@pivot-R@pivot
        P=self.limb('leg'+k,'shin'+k,target,yaw(turn+s*spread)@Y,True)
        self.d['foot'+k]=(P,R)
        self.attach('toe'+k,yaw(turn)@pitch(roll+claw))
    def hang(self,k,offset,reach,lift,hand,curl,out=.38):
        s=sides[k];sh='shoulder'+k
        self.attach(sh,self.r('chest')@yaw(-s*reach)@lean(-s*lift))
        shoulder=self.attach('arm'+k)
        pole=v(out*s,-1,-.21)
        wrist=self.limb('arm'+k,'fore'+k,shoulder+offset,pole)
        lower=self.r('fore'+k)
        self.d['hand'+k]=(wrist,lower@yaw(-s*hand)@lean(s*curl*.25))
        self.attach('fingers'+k,self.r('hand'+k)@lean(s*curl))
    def palette(self):
        return np.array([np.column_stack([flip@self.r(n)@flip,flip@(self.a(n)-self.r(n)@a)]) for n,(_,a,b) in bones.items()])
def skinning(m,ix):
    w=np.array([[m.w[i].get(b,0) for b in bones] for i in ix]);w/=w.sum(axis=1)[:,None]
    def pose(P,f):
        M=(w@f.palette().reshape(len(bones),12)).reshape(-1,3,4)
        return (M[:,:,:3]*P[:,None,:]).sum(2)+M[:,:,3]
    return w,pose

def idle(t):
    f=Pose()
    # sink, brace, drive against the stop, small recoil, an extra push, release
    keys=[(0,.10,.12),(12,.02,.28),(23,-.12,-.04),(29,-.05,-.15),(38,1.04,.53),(42,.87,.72),(51,.94,.73),(59,.83,.56),(73,.19,.04),(80,.03,-.02),(90,.10,.12)]
    def q(delay):return curve(t-delay,keys,90)
    a,b=q(0);u,d=q(2);j,h=q(4);r,g=q(6);e,w=q(9)
    f.core(v(-.155-.018*a,.105+.042*a,.851+.016*b-.014*a),
           (-3-3*a,5+1.5*a,6-1.5*b),(-4-5*u,13+3*u,15+d),
           (-5-6*j,15+4*j,16+h),(-2-3*r,24+4*r,25+3*r),
           (2-e,10+5*e+2*w,16+4*e-2*w))
    f.step('L',-.245,.186,-6,0,claw=.7+1.45*u,spread=8)
    f.step('R',.199,-.122,8,0,claw=1+1.1*b,spread=6)
    for k,s in sides.items():
        z=q(8+(s<0)*2)[0];l=q(10+(s<0)*2)[0];p=q(13)[0]
        if s>0:
            f.hang(k,v(.301+.014*z,.082-.054*l,-.458+.009*z),5+5*r,2+5*r,12+7*l,6+9*p,.99)
        else:
            f.hang(k,v(-.108-.018*z,.010+.116*l,-.551+.037*z),-4-2*r,6+1.5*r,-5-8*l,1-6*p,.42)
    return f

def walk(t):
    f=Pose()
    def drop(d):return curve(t-d,[(0,0.,.03),(3,-.021,-.18),(6,-.012,.01),(12,.029,.74),(15,.024,1.02),(18,0.,.03)],18)
    def wave(d):return curve(t-d,[(0,0.,.82),(3,.61,1.),(8,1.,.46),(14,.68,-.35),(18,0.,-.82),(21,-.61,-1.),(26,-1.,-.46),(32,-.68,.35),(36,0.,.82)],36)
    a,b=wave(0);u,d=wave(2);j,h=wave(4);r,g=wave(6);e,w=wave(9)
    z,p=drop(0);l,m=drop(2);o,n=drop(5);_,q=drop(8)
    # Preserve the translational tangent at the repeat before solving contacts
    if t in (1,35):
        sign=1 if t==1 else -1
        z,p=drop(t)+sign*.5*(drop(t-1)-drop(t+1))
        a,b=v(0,.82)+sign*.5*(wave(t-1)-wave(t+1))
    f.core(v(-.113+.045*a,.021+.016*p,.824+z),
           (-9*b,7+3*p,4-3*a),(-6-d,15+2*m,17-2*u),
           (-10+6*h,18+2.6*n,18+2.5*j),(-6+4*g,24+2*q,21+4*r),
           (-3+2*w,11+2*q,13+2*e))
    for k,s in sides.items():
        r0=(t-(0 if s>0 else 18))%36
        # stance in the moving frame. Zero velocity in world space
        y=.404-r0*(1.3/30)
        x=s*.177
        if r0<=18:
            f.step(k,x,y,2*s,0,spread=8)
        else:
            Y0=.404-18*1.3/30
            offset,raise_,roll,dx,toe=curve(r0,[(18,Y0,0,0,0,0),(20,-.438,.008,15,.006,-12),(23,-.42,.047,34,.019,-19),(26,-.178,.085,24,.032,-10),(30,.251,.087,0,.035,-4),(33,.444,.047,-10,.016,1),(36,.404,0,0,0,0)])
            alpha=smooth((r0-18)/1.55)*smooth((36-r0)/1.58)
            y=(y if r0<26 else y+1.56)*(1-alpha)+offset*alpha
            f.step(k,x+dx*s,y,s*2,roll,raise_,toe,8)
        r1=wave(5)[1]*s; ea=wave(7)[1]*s;wr=wave(9)[1]*s;finger=wave(12)[1]*s
        back=.078 if s>0 else -.021
        off=v(.327+.018*ea,.058-.186*ea,-.429+.023*abs(ea)) if s>0 else v(-.136,-back-.165*ea,-.537+.039*abs(ea)+.014*ea)
        f.hang(k,off,(6 if s>0 else -3)-5*r1,5+3*n,9+12*wr,7-6*finger,1.08 if s>0 else .39)
    return f

def tests():
    poses={}
    for name in ('Driving','Seated','Wide','Prone'):
        f=Pose();seated=name=='Seated';run=name=='Driving';wide=name=='Wide';flat=name=='Prone'
        if run:f.core(v(0,0,.808),(-4,11,4),(-10,32,7),(-18,46,11),(-17,42,12),(-3,20,6))
        elif seated:f.core(.259*Z,(0,-25,0),(0,-5,0),(0,2,0),(0,9,1),(0,7,6))
        elif flat:f.core(.258*Z,(0,90,0),(0,90,0),(0,84,0),(25,85,2),(55,84,0))
        else:f.core(.917*Z,(0,0,0),(0,1,0),(0,2,0),(0,7,1),(0,3,8))
        for k,s in sides.items():
            if run:
                if s>0:f.step(k,.209,-.735,6,55,.044,-23,9)
                else:f.step(k,-.181,.427,-4,-7,.048,0,3)
                off=v(.166,.376,-.243) if s>0 else v(-.15,-.419,-.311)
                f.hang(k,off,12*s,4,9,12)
            elif seated or flat:
                for n,a in [('leg',-78 if seated else 85),('shin',-80 if seated else 84),('foot',-86 if seated else 145),('toe',-86 if seated else 145)]:
                    f.attach(n+k,yaw(4*s)@pitch(a) if seated else pitch(a)@lean(-3*s))
                f.hang(k,v(.267*s,.146,-.455) if seated else v(.385*s,-.342,.028),9,-2,7,5)
            elif wide:
                f.step(k,s*.225,0,s*7)
                f.hang(k,v(.578*s,.002,.031),0,18,0,0,.09)
        poses[name]=f
    return poses
