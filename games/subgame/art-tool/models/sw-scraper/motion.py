"""Analytic IK controls. Frame time at 30 Hz, lengths in design mm."""
from shape import *
from math import acos
I=np.eye(3);O=V(0,0,0)
norm=np.linalg.norm
def yaw(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def nod(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def bank(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rot(a=0,b=0,c=0):return yaw(a)@nod(b)@bank(c)
def orient(d,h):
    d=unit(d);z=unit(np.cross(d,h))
    return np.column_stack([d,np.cross(z,d),z])
def swing(a,b):
    a=unit(a);b=unit(b);x,y,z=np.cross(a,b)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+K+K@K/max(1+a@b,1e-7)
def anim(t,keys,loop=0):
    if loop:
        t%=loop
        keys=[(keys[-1][0]-loop,*keys[-1][1:]),*keys,(loop,*keys[0][1:]),(loop+keys[1][0],*keys[1][1:])]
    a=np.array(keys,float)
    idx=min(len(a)-2,max(0,a[:,0].searchsorted(t)-1))
    ds=np.diff(a[:,1:],axis=0)/np.diff(a[:,0,None],axis=0)
    def vel(j):
        if j==0 or j==len(a)-1:return ds[0 if j==0 else -1]
        p,q=ds[j-1],ds[j]
        return np.where(p*q>0,2*p*q/np.where(abs(p+q)<1e-8,1,p+q),0.)
    dt=a[idx+1,0]-a[idx,0];u=np.clip((t-a[idx,0])/dt,0,1)
    return lerp(a[idx,1:],a[idx+1,1:],u*u*(3-2*u))+dt*u*(1-u)*((1-u)*vel(idx)-u*vel(idx+1))
bones={}
def bone(n,parent,p,q):bones[n]=(parent,p,q)
bone('root',None,O,Y*152)
bone('hips','root',hips,V(0,0,630))
bone('spine','hips',V(0,0,630),V(0,68,764))
bone('chest','spine',V(0,68,764),V(0,186,899))
bone('neck','chest',V(0,186,899),V(0,293,821))
bone('head','neck',V(0,293,821),V(-9,468,787))
bone('sack','chest',V(0,-49,987),V(0,-292,796))
bone('sack2','sack',V(0,-292,796),V(-6,-392,490))
bone('leak','sack',V(-310,-472,438),V(-310,-472,353))
for k,s in sides.items():
    H,K,A=legpts(s);S,E,B=armpts(s)
    bone('leg'+k,'hips',H,K)
    bone('shin'+k,'leg'+k,K,A)
    bone('foot'+k,'shin'+k,A,A+V(s*22,172,-61))
    bone('shoulder'+k,'chest',V(45*s,129,869),S)
    bone('arm'+k,'shoulder'+k,S,E)
    bone('fore'+k,'arm'+k,E,B)
    bone('blade'+k,'fore'+k,B,B+tool(s)[2]*tool(s)[3])
lengths={'scrapes':66,'stalks':18,'steps':36}
class Pose:
    def __init__(self):
        self.r={'root':I};self.p={'root':O};self.errors={}
    def add(self,n,R=None):
        par,p,q=bones[n];G=self.r[par]
        self.r[n]=G if R is None else R
        self.p[n]=self.p[par]+G@(p-bones[par][1])
    def torso(self,h=hips,hip=O,ch=O,head=O,drag=O,sag=O):
        self.r['hips']=rot(*hip);self.p['hips']=np.array(h)
        self.add('spine',rot(*lerp(np.array(hip),np.array(ch),.54)))
        self.add('chest',rot(*ch))
        self.add('neck',rot(*lerp(np.array(ch),np.array(head),.47)))
        self.add('head',rot(*head))
        self.add('sack',self.r['chest']@rot(*drag))
        self.add('sack2',self.r['sack']@rot(*sag))
        self.add('leak')
        self.p['leak']=self.pt('sack2',bones['leak'][1])
        self.r['leak']=self.r['sack2']
        return self
    def pt(self,n,p):return self.p[n]+self.r[n]@(p-bones[n][1])
    def ik(self,n,m,target,pole):
        self.add(n)
        a=self.p[n]
        _,a0,c0=bones[n];b0=bones[m][2]
        l1=norm(c0-a0);l2=norm(b0-c0)
        D=unit(target-a);length=norm(target-a)
        d=np.clip(length,abs(l1-l2)+32,l1+l2-.75)
        self.errors[n]=round(float(length-d),3)
        v=unit(pole-D*(D@pole))
        j=(l1*l1-l2*l2+d*d)/(2*d)
        C=a+D*j+v*sqrt(max(0,l1*l1-j*j))
        b=a+D*d
        self.r[n]=swing(c0-a0,C-a)
        self.add(m,swing(b0-c0,b-C))
    def leg(self,k,y,z=0,tilt=0,x=150,angle=0,pole=.64):
        s=sides[k]
        F=yaw(s*angle)@nod(tilt)
        # foot rolls about the lower boundary and recovers with toe clearance
        P=V(0,224 if tilt>0 else -90,-84)
        self.ik('leg'+k,'shin'+k,V(s*x,y,z+84)+yaw(s*angle)@P-F@P,V(s*pole,1,0))
        self.add('foot'+k,F)
    def stand(self):
        for k,s in sides.items():self.leg(k,-20+24*s)
    def arm(self,k,W,R,pro=0,up=0,pole=None):
        s=sides[k]
        self.add('shoulder'+k,self.r['chest']@yaw(-pro*s)@bank(-up*s))
        if pole is None:pole=V(.93*s,-1,-.26)
        self.ik('arm'+k,'fore'+k,W,pole)
        self.add('blade'+k,R)
    def shift(self,v):
        for n in self.p:
            if n!='root':self.p[n]=self.p[n]+v
    def skin(self,obj):
        p=np.zeros_like(obj.p)
        if not hasattr(obj,'weights'):
            obj.weights={}
            for j,w in enumerate(obj.w):
                for n,g in w.items():obj.weights.setdefault(n,[]).append((j,g))
            obj.weights={n:(np.array(j,dtype=int),np.array(g)) for n,rows in obj.weights.items() for j,g in [zip(*rows)]}
        for n,(j,g) in obj.weights.items():
            p[j]+=((obj.p[j]-bones[n][1])@self.r[n].T+self.p[n])*g[:,None]
        return p
def steel(s,a,e,roll=0):
    # a is bearing from straight forward, e is elevation from down
    W,H,D,L=tool(s)
    return yaw(a)@nod(-e)@yaw(roll)@orient(-Z,X)@orient(D,W*s).T
def scrape(t):
    def q(rows,delay=0):return anim(t-delay,rows,66)
    x,z,twist,press,lean=q([(0,-18,527,-6,1,-2),(9,10,493,-11,6,4),(23,29,478,-18,9,6),(32,22,501,-15,6,3),
                            (45,34,476,-19,9,7),(53,26,495,-14,7,4),(61,-13,531,-5,0,-1)])
    h=q([(0,-7,1,-8),(14,0,8,1),(27,-5,4,4),(37,-16,-2,-1),(49,-23,-7,-6),(60,-11,-3,-10)],3)
    drag=q([(0,1,-.6,-1),(14,3,1,0),(25,2,.5,-1),(37,0,1,1),(50,2,1,-2),(61,-1,0,-1)],2)
    f=Pose().torso(V(x,-44,z),V(-twist*.19,press*.35,-lean*.45),V(twist,press,lean),h,drag,drag*.52)
    f.stand()
    # two deliberate bites. Return with the edge tipped off the pavement.
    X0,Y0,E,A,H=q([(0,419,490,26,8,21),(9,264,710,37,0,0),(23,339,475,27,0,0),
      (29,303,536,31,1,25),(35,258,713,37,0,0),(48,343,469,26,0,0),
      (54,362,430,23,4,16),(61,437,464,21,9,34)],1)
    B=steel(1,A,E)
    D=B@tool(1)[2]
    f.arm('L',V(X0,Y0,H+4)-420*D,B,4+press*.54,1)
    xx,yy,zz,a=q([(0,-397,188,413,21),(14,-448,134,393,10),(26,-439,143,374,7),(34,-412,166,393,12),(49,-464,114,361,9),(61,-410,170,419,21)],2)
    f.arm('R',V(xx,yy,zz),steel(-1,-22,a),-4,0)
    return f
def travel(t,run):
    period=18 if run else 36
    step=period/2;freq=2*pi/period
    def drive(rows,d=0):return anim((t-d)*18/period,rows,18)
    def bob(rows,d=0):return anim((t-d)*18/period,rows,9)
    s=1 if run else .71
    shift,turn,tilt=drive([(0,8,-9,-1),(2.6,30,-5,-4),(5,26,4,-3),(8,-1,11,1),(11.6,-30,5,4),(14,-25,-4,3),(17,1,-11,-1)])
    if run:
        z,p=bob([(0,493,3),(2.8,471,6),(5.55,501,4),(7.4,528,1)])
    else:z,p=bob([(0,510,1),(3.2,492,3),(6.3,509,2),(8.2,518,.5)])
    chest=drive([(0,10),(2,8),(6,-6),(8,-11),(11,-8),(15,6),(17,11)],1)[0]*s
    look=drive([(0,-10,-3,-3),(4.5,-6,1,-2),(8,0,2,1),(12,2,.5,0),(16,-7,-3,-3)],2)
    lag=drive([(0,1.8,0),(4,-1,1.7),(8,-2.3,.1),(12,0,-1.8),(16,2,-.4)],2)*s
    tail=drive([(0,1,-.9),(5,-1,1.2),(9,-1,.9),(14,1,-1.2)],3)*s
    f=Pose().torso(V(shift,-42,z),V(turn*s,p*.26,tilt),V(chest,p,-.47*tilt),look,V(lag[0],.4,lag[1]),V(tail[0],.25,tail[1]))
    for k,side in sides.items():
        u=(t-(step if side<0 else 0))%period
        duration=5.6 if run else 15.6
        speed=110 if run else 40
        reach=257 if run else 266
        # plant is affine for its whole length including both end velocities
        if u<=duration:f.leg(k,reach-u*speed,0,0,155,0,.7)
        else:
            h=(u-duration)/(period-duration)
            far=reach-speed*duration
            y,elev,tilt,spread=anim(h,[(0,far,0,0,0),(.10,far-(76 if run else 46),29,10,9),
                      (.29,-382 if run else -333,76,21,28),(.52,-110,66,8,29),(.75,223,60,-3,18),
                      (.89,reach+(58 if run else 29),31,-8,7),(1,reach,0,0,0)])
            # recover one-sided derivatives into and out of the planted phase
            if h<.1:y=lerp(far-(u-duration)*speed,y,(h/.1)**2)
            if h>.89:y=lerp(reach+(period-u)*speed,y,((1-h)/.11)**2)
            f.leg(k,y,elev*(1 if run else .62),tilt*(1 if run else .56),155+spread,.16*spread,.7-.11*sin(pi*h)**2)
        # low outriggers, a longer arc on the unburdened side
        a,b,c=drive([(0,-1,-.6,0),(3,-.6,-1,.5),(7,.8,.4,1),(9,1,.6,0),(12,.6,1,-.5),(16,-.8,-.4,-1)],1+(side<0))
        swing=a*side*s
        xx=side*(469+17*c*s*side)
        yy=207+(132 if run else 95)*swing
        zz=(436 if side>0 else 388)+14*b*side*s+(z-490)*.35
        R=steel(side,side*(32-11*swing),22+14*swing)
        f.arm(k,V(xx,yy,zz),R,6*swing,0)
    return f
def evaluate(name,t):
    return scrape(t) if name=='scrapes' else travel(t,name=='stalks')
def times(name):
    end=lengths[name]
    return np.unique(np.r_[np.arange(0,end+.01,.25 if name=='stalks' else .5),.02,end-.02,end])
def aim(s,d,edge):
    W,H,D,L=tool(s)
    return orient(d,edge)@orient(D,W*s).T
def extremes(objects):
    # Stress controls, deliberately kept out of the three playable clips.
    a,b,_=objects
    def ground(f):
        f.shift(-Z*min(f.skin(a)[:,2].min(),f.skin(b)[:,2].min()))
        return f
    poses=[]
    f=Pose().torso(V(0,-86,478),V(0,1,0),V(60,-6,5),V(48,-10,3),V(-13,15,0))
    f.leg('L',-246,x=212);f.leg('R',192,x=210)
    f.arm('L',V(513,-533,577),aim(1,V(.46,-1,-.12),Z),-6,4,V(.72,-.88,.33))
    f.arm('R',V(-276,492,513),steel(-1,-15,53),-4,2)
    for n in ("sack","sack2","leak"):f.p[n]+=f.r["chest"]@V(0,-23,10)
    poses.append(("Wind",ground(f),64))
    f=Pose().torso(V(9,212,486),V(-9,9,4),V(-43,19,-5),V(-30,11,-5),V(8,1,-1))
    f.leg('L',-119,x=200);f.leg('R',471,x=214)
    f.arm('L',V(99,1082,802),aim(1,V(-.09,1,.02),Z),16,13,V(.98,-.14,-.64))
    f.arm('R',V(-485,42,472),steel(-1,-70,20),-12,7)
    for n in ("sack","sack2","leak"):f.p[n]+=f.r["chest"]@V(0,-10,5)
    poses.append(("Reach",ground(f),-75))
    f=Pose().torso(V(-6,-42,461),V(1,1,-1),V(1,-12,1),V(-3,-22,-5))
    f.stand()
    f.arm('L',V(169,659,631),aim(1,V(-1,.61,0.49),V(-.65,-0.26,-1)),25,0,V(1,-.1,-1))
    f.arm('R',V(-138,595,707),aim(-1,V(1,0.42,1.568),V(.92,-0.134,-1)),34,0,V(-1.05,-.23,-1))
    poses.append(('Cross',ground(f),5))
    f=Pose().torso(V(0,0,520),V(-6,2,0),V(8,-11,6),V(1,-15,0),V(-5,3,-5))
    f.leg('L',163,x=240);f.leg('R',-231,x=229)
    for k,s in sides.items():
        f.arm(k,V((747 if s>0 else 675)*s,232,s*48+803),aim(s,V(s,.33,.28*s),-Z),-7,18,V(.3*s,-1,-.91))
    poses.append(('Part',ground(f),-2))
    f=Pose().torso(V(0,-138,755),V(-15,-4,-7),V(-34,-16,-11),V(-23,-8,-8),V(5,1,5))
    f.leg('R',-161,195,11,221);f.leg('L',193,228,-22,228)
    f.arm('L',V(545,292,1040),aim(1,V(1,.56,.48),X),6,24,V(.35,-.6,-.62))
    leak=f.p['leak']
    B=V(-272,-465,615)
    f.arm('R',B,aim(-1,leak-99*Z-B,Y),-14,2,V(-1.676,-0.503,.04))
    poses.append(('Scatter',f,-126))
    f=Pose().torso(V(0,0,255),V(0,-20,-3),V(0,-17,1),V(-10,-15,2),V(0,18,1),V(2,56,4))
    for k,s in sides.items():
        f.leg(k,-220+s*26,-247,-10,203)
        f.arm(k,V(493*s,353+3*s,379),aim(s,V(.56*s,-.29,-1),V(1,.14,.56*s)),1,2,V(.59*s,-1,.2))
    for n in f.p:
        if n!='root':
            f.r[n]=nod(74)@f.r[n]
            f.p[n]=nod(74)@f.p[n]
    poses.append(('Fallen',ground(f),69))
    for name,f,_ in poses:
        # Distribute axial turn into the bindings before the rigid ferrule.
        for k,s in sides.items():
            R=f.r['blade'+k];A=f.r['fore'+k]
            d=unit(bones['fore'+k][2]-bones['fore'+k][1])
            S=swing(R@d,A@d)@R
            if np.trace(S.T@A)<1:
                R=R@(2*np.outer(tool(s)[2],tool(s)[2])-I)
                f.r['blade'+k]=R
                S=swing(R@d,A@d)@R
            x=unit(A@X);u=unit(S@X);h=unit(A@d)
            turn=np.arctan2(h@np.cross(x,u),x@u-(x@h)*(u@h))
            M=orient(h,X)
            f.r['fore'+k]=M@nod(-np.degrees(turn)*.68)@M.T@A
        if name=='Fallen':
            for n in ['sack','sack2','leak']:f.p[n]+=V(0,3,41)
    return poses
