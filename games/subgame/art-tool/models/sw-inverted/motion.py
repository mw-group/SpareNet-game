"""IK controls. Blender coordinates, metres. Actor looks to -Y."""
import numpy as np
from math import sin,cos,pi,sqrt,radians
from refs.rig import curve
def V(*a):return np.array(a,float)
X,Y,Z=I=np.eye(3)
O=X*0
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ry(a):
    return rz(90)@rx(a)@rz(-90)
def norm(a):return np.linalg.norm(a)
def unit(a):return a/max(norm(a),1e-10)
def frame(d,h): # local x tangent, z pole
    x=unit(d);y=unit(np.cross(h,x))
    return np.array([x,y,np.cross(x,y)]).T
def mix(a,b,t):return a*(1-t)+b*t
def smooth(t):
    x=min(max(t,0),1)
    return x*x*(3-2*x)
sides={'L':1,'R':-1}
lengths={'clings':108,'crawls':30,'clasps':72}
parents={'root':None,'hips':'root','spine':'hips','chest':'spine','neck':'chest','head':'neck','hair1':'head','hair2':'head','gownF':'hips','gownB':'hips'}
for k in sides:
    for chain in [['chest','shoulder','arm','fore','hand','fingers'],['hips','leg','shin','foot','toes']]:
        for i,n in enumerate(chain[1:]):parents[n+k]=chain[i]+(k if i else '')
AH,BH=.358,.344
AL,BL=.487,.442
H=.987
heights={'hips':H,'spine':1.139,'chest':1.326,'neck':1.586,'head':1.689}
class Pose:
    def __init__(self):
        self.p={'root':O}
        self.r={'root':I}
        self.err={}
    def put(self,n,p,r):
        self.p[n]=p; self.r[n]=r
    def pt(self,n,x=0,y=0,z=0):
        return self.p[n]+self.r[n]@V(x,y,z)
    def trunk(self,h,a,b,c,d,e):
        self.put('hips',h,a)
        for n,r in zip(['spine','chest','neck','head'],[b,c,d,e]):
            p=parents[n];self.put(n,self.pt(p,0,0,heights[n]-heights[p]),r)
        for k,s in sides.items():
            self.put('shoulder'+k,self.pt('chest',s*.034,0,.196),c)
    def chain(self,k,arm,wrist,d,normal,hint,lift=0,reach=0,curl=0):
        s=sides[k]
        if arm:
            n,m,w,j=[x+k for x in ['arm','fore','hand','fingers']]
            l,b=AH,BH
            clav='shoulder'+k
            self.r[clav]=self.r['chest']@rz(-s*reach)@ry(-s*lift)
            A=self.pt(clav,.139*s,0,.014)
        else:
            n,m,w,j=[x+k for x in ['leg','shin','foot','toes']]
            l,b=AL,BL
            A=self.pt('hips',.081*s)
        # Two-link reach with bend plane controlled independently of palm.
        axis=unit(wrist-A);side=unit(hint-axis*(hint@axis))
        dist=np.clip(norm(wrist-A),abs(l-b)+.026,l+b-.00015)
        self.err[n]=abs(norm(wrist-A)-dist)
        x=(l*l-b*b+dist*dist)/(2*dist)
        E=A+x*axis+sqrt(max(0,l*l-x*x))*side
        B=A+axis*dist
        pole=np.cross(axis,side)
        self.put(n,A,frame(E-A,pole))
        self.put(m,E,frame(B-E,pole))
        R=frame(d,normal)
        self.put(w,B,R)
        self.put(j,self.pt(w,.106 if arm else .148,0,.023),R@ry(curl))
    def wind(self,air=0,lag=0,mode='ceiling'):
        # Crest and two bias-cut hem panels held against the overhead plane
        a=self.pt('head',0,.007,.204)
        b=self.pt('hips',0,0,-.079)
        for i,n in enumerate(['hair1','hair2']):
            if mode=='ceiling':
                self.put(n,a if not i else a*V(1,1,0)-Z*.178,rz(air*(.34 if not i else 1)))
            elif mode=='post':
                self.put(n,a-Y*.052,rz(-28)@ry(-18+air*i)@rx(-74)@ry(-20))
            else:
                self.put(n,a+Y*.085-Z*.095,ry(-43*i)@rx(-135)@rz(4))
        for i,n in enumerate(['gownF','gownB']):
            if mode=='ceiling':
                self.put(n,b*V(1,1,0)-Z*.206,rz(lag+(-1 if i else 1)*air*.044))
            elif mode=='post':
                self.put(n,b-Y*.126-Z*.12,rz(-16)@rx(113+lag))
            else:
                self.put(n,b+Z*.05+Y*.16,rx(36)@rz(8))
def step(u,arm):
    # return stroke joined with the speed of the world at both ends
    a=8 if arm else 8.5
    u=u%15
    v=2.2/30
    if u<=a:return (u-a*.5)*v,0,0
    t=(u-a)/(15-a)
    q=v*(u-a*.5)-1.1*(t**3*(10+t*(-15+6*t)))
    h=sin(pi*t)**2
    return q,h,h*sin(2*pi*t)
def ceiling(t=0,run=False,look=False):
    f=Pose()
    def k(dt,keys):return curve(t-dt,keys,30 if run else 108)
    def beat(dt):
        if run:return k(dt,[(0,-.86,.3),(6,-.43,1),(14,.92,-.27),(21,.38,-1),(30,-.86,.3)])
        return k(dt,[(0,0,0),(23,.93,.24),(39,.74,.36),(63,-.35,1),(83,-.76,.84),(96,-.41,.18),(108,0,0)])
    x,y=beat(0);a,b=beat(2);c,e=beat(4);d,g=beat(7);l,m=beat(9)
    if run:
        p=V(.041*x,.244+.02*y,-.218-.025*x)
        f.trunk(p,rz(10*x)@rx(99)@ry(7*y),rz(1+4*a)@rx(91+3*a),rz(-11*c)@rx(81+4*e)@ry(-7*e),rz(-6*d)@rx(89),rz(-4*l)@rx(91)@rz(22+7*m))
    else:
        p=V(-.034+.023*x,.24-.018*y,-.206+.026*x)
        turn=165 if look else 27+15*m
        f.trunk(p,rz(10+3*x)@rx(101-3*x)@ry(-5),rz(2+4*a)@rx(91+4*a),rz(-10+5*b)@rx(81+2*c)@ry(5-4*e),rz(-5+2*g)@rx(87+4*d)@rz(turn*.46),rz(3+5*m)@rx(90+4*l)@rz(turn))
    for n,s in sides.items():
        for arm in [True,False]:
            lift,reach=3*s,5
            curl=0
            if run:
                u=t-(0 if s>0 else 7.5)-(8.4 if not arm else 0)
                q,h,w=step(u,arm)
                if arm:
                    P=V(s*(.57+.031*h),-.355+q,-.046-.102*h)
                    D=rz(s*(64+20*h)+16*w)@-Y
                    lift=5-26*q
                    reach=10-7*h
                else:
                    P=V(s*(.487+.076*h),.681+q,-.050-.123*h)
                    D=rz(-s*(68+12*h)+12*w)@Y
                curl=13*h
            elif arm:
                if s>0:
                    dx,dy,dz,da=k(0,[(0,0,0,0,0),(37,0,0,0,0),(51,-.016,.016,.042,6),(69,.046,-.115,.025,-11),(80,.04,-.121,0,-10),(91,.027,-.083,.006,-6),(105,0,0,0,0),(108,0,0,0,0)])
                    P=V(.603+dx,-.426+dy,-.046-dz)
                    D=rz(46+da)@-Y
                    curl=dz*340
                else:
                    P=V(-.59,-.709,-.046)
                    D=rz(-31)@-Y
                lift=9*(-s)+4*c
            else:
                P=V(.46,.86,-.050) if s>0 else V(-.508,.639,-.050)
                D=rz(-s*(62+14*(-s)))@Y
            pole=V(1.03*s,.64,-2.55) if arm else V(1.18*s,-.85,-2.51)
            f.chain(n,arm,P,D,Z,pole,lift,reach,curl)
    f.wind(5*l-17 if run else -12*m,4*d)
    if look:f.r['hair1']=ry(-96)
    return f
def post(t):
    f=Pose()
    def slide(dt):return curve(t-dt,[(0,0),(12,0),(34,1),(43,1),(60,-.032),(66,0),(72,0)],72)[0]
    a,b,c=slide(0),slide(2),slide(4)
    f.trunk(V(-.008,-.326,.874-.04*a),rz(-9)@rx(8),rz(-3)@rx(-2),rz(9)@rx(-12+1*b),rz(26)@rx(8),rz(51-5*c)@rx(-11))
    for k,s in sides.items():
        h=slide(3+s)
        # Ease pressure during the slide, closing on the low hold.
        loosen=curve(t-4-s,[(0,0),(10,0),(23,1),(35,0),(72,0)],72)[0]
        f.chain(k,True,V(.191*s,.198,1.424+.176*s-.04*h),-s*X,-Y,V(1*s,.02,-.72*s),-2,-16,5.5*loosen)
        f.chain(k,False,V(.169*s,.20,.717+.175*s-.04*slide(2-s)),-s*X,-Y,V(1*s,.24,-.79),curl=0)
    f.wind(3*slide(7),-3*slide(6),'post')
    return f
def hang(hug=False):
    f=Pose()
    f.trunk(V(0,0,-.956),rx(180),rx(180),rx(180),rx(180),rx(180)@rx(-12))
    for k,s in sides.items():
        f.chain(k,False,V(.263*s,.026,-.05),Y+.65*s*X,Z,V(1*s,-.85,0))
        if hug:
            f.chain(k,True,V(.202*s,-.375,-1.964-.136*s),-s*X,Y,V(s,-.57,.18),26,-7,24)
        else:
            f.chain(k,True,V(.31*s,-.064,-2.244),-Z,-Y,V(s,.53,0),30,2)
    f.wind(mode='drop')
    return f
def flag():
    # Reverse the same shoulder-to-crown extension off a single hand.
    f=hang()
    D=ry(53)
    pivot=f.p['handR'].copy()
    for n in parents:
        if n!='root':
            f.put(n,V(.196,-.171,.99)+D@(f.p[n]-pivot),D@f.r[n])
    f.r['hair2']=ry(-60)@rx(-135)@rz(5)
    f.p['hair2']+=Y*.075-Z*.025
    f.chain('R',True,V(.196,-.171,.99),Y,-X,D@V(-1,.53,0),30,2)
    f.chain('L',True,V(.874,-.432,.439),V(.24,-.18,-1),-Y,V(1,.12,-.1),33,7,17)
    return f
def pose(n,t=0):
    if n=='clasps':return post(t)
    if n=='hang' or n=='hug':return hang(n=='hug')
    if n=='flag':return flag()
    return ceiling(t,n=='crawls',n=='turn')
bind=ceiling()
if __name__=='__main__':
    for n in [*lengths,'hang','hug','turn','flag']:
        P=[pose(n,t) for t in np.arange(0,lengths.get(n,1),.5)]
        print(n,{k:round(max(p.err[k] for p in P),3) for k in P[0].err},'crest',np.round([min(p.p['hair1'][2] for p in P),max(p.p['hair1'][2] for p in P)],3))
        if n in ('clings','clasps','hang'):print({k:tuple(p.round(3).tolist()) for k,p in P[0].p.items()})
