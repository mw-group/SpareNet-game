"""World-space controls, analytic two-link IK and contact tracks at 30 Hz."""
from form import *
from math import radians,acos,atan2
I=np.eye(3)
O=Z*0
def rot(axis,degrees):
    x,y,z=unit(axis);c=cos(radians(degrees));s=sin(radians(degrees))
    return c*I+(1-c)*np.outer([x,y,z],[x,y,z])+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def rx(a):return rot(X,a)
def ry(a):return rot(Y,a)
def rz(a):return rot(Z,a)
def turn(x=0,y=0,z=0):return rz(z)@ry(y)@rx(x)
def frame(d,n):
    d=unit(d);l=unit(np.cross(d,n))
    return np.array([d,np.cross(l,d),l]).T
def swing(a,b):
    a=unit(a);b=unit(b)
    w=np.cross(a,b)
    return rot(w,np.degrees(atan2(np.linalg.norm(w),a@b))) if np.linalg.norm(w)>1.e-7 else I
def follow(R,d,goal,r):
    # distribute pronation over the upper arm, radius and palm
    k=unit(d);a=unit(np.cross(k,R@-Y));b=unit(np.cross(k,goal))
    return rot(k,r*np.degrees(atan2(k@np.cross(a,b),a@b)))@R
def path(t,period,keys):
    # cyclic piecewise cubic with clamped tangents at local extrema
    t%=period
    frames=np.array(keys,float)
    f=frames[:,0];p=frames[:,1:]
    i=int(np.searchsorted(f,t,side='right')-1)
    dt=np.diff(f);slopes=np.diff(p,axis=0)/dt[:,None]
    def velocity(k):
        a=slopes[k-1];b=slopes[k%len(slopes)]
        return np.where(a*b>0,2*a*b/np.where(abs(a+b)>1.e-7,a+b,1),0)
    u=(t-f[i])/dt[i]
    return blend(p[i],p[i+1],ease(u))+u*(1-u)*dt[i]*((1-u)*velocity(i)-u*velocity(i+1))
def seg(n):return bones[n][2]-bones[n][1]
def ik(start,end,pole,upper,lower):
    a=np.linalg.norm(seg(upper));b=np.linalg.norm(seg(lower))
    line=unit(end-start);d=np.clip(np.linalg.norm(end-start),abs(a-b)+.028,a+b-.001)
    along=(a*a+d*d-b*b)/(2*d);perp=unit(pole-line*(line@pole))
    return start+along*line+sqrt(max(0,a*a-along*along))*perp,start+d*line
class Pose:
    def __init__(self,h,angles,leaf=(0,0)):
        self.p={'root':O,'hips':np.array(h)}
        self.r={'root':I,'hips':turn(*angles[0])}
        self.contact={}
        for n,a in zip(['spine','chest','neck','head'],angles[1:]):self.attach(n,turn(*a))
        self.attach('flakeA',self.r['chest']@rx(leaf[0]))
        self.attach('flakeB',self.r['chest']@ry(leaf[1]))
    def joint(self,n):
        parent,a,b=bones[n]
        return self.p[parent]+self.r[parent]@(a-bones[parent][1])
    def attach(self,n,R):
        self.p[n]=self.joint(n);self.r[n]=R
    def leg(self,k,ankle,foot,pole=-Y):
        a='leg'+k;b='shin'+k;h=self.joint(a)
        m,e=ik(h,ankle,pole,a,b)
        width=unit(np.cross(ankle-h,pole))
        if width[0]<0:width=-width
        for n,d,p in [(a,m-h,h),(b,e-m,m)]:
            self.p[n]=p;self.r[n]=frame(d,width)@frame(seg(n),X).T
        self.p['foot'+k]=e;self.r['foot'+k]=foot
    def arm(self,k,wrist,direction,palm,pole,reach=0,lift=0,twist=.61):
        s=side[k];a='arm'+k;b='fore'+k;l='hand'+k
        self.attach('shoulder'+k,self.r['chest']@rz(-reach*s)@ry(-lift*s))
        h=self.joint(a)
        m,e=ik(h,wrist,pole,a,b)
        up=swing(seg(a),m-h)
        fore=swing(m-h,e-m)@up@swing(seg(b),seg(a))
        # transport the upper frame through the elbow before applying forearm twist
        palmR=frame(direction,palm)@frame(seg(l),-Y).T
        goal=swing(direction,e-m)@palmR@-Y
        self.r[b]=follow(fore,e-m,goal,twist)
        self.r[a]=swing(e-m,m-h)@follow(fore,e-m,goal,twist*.31)@swing(seg(a),seg(b))
        self.p[a]=h;self.p[b]=m;self.p[l]=e;self.r[l]=palmR
    def transform(self,rotation=I,offset=O):
        for n in self.p:
            if n!='root':
                self.p[n]=rotation@self.p[n]+offset
                self.r[n]=rotation@self.r[n]
        return self
    def skin(self,m):
        if not hasattr(m,'indices'):
            m.indices=np.zeros((len(m.p),4),int);m.weights=np.zeros((len(m.p),4))
            for j,d in enumerate(m.w):
                for i,(n,w) in enumerate(d.items()):
                    m.indices[j,i]=list(bones).index(n);m.weights[j,i]=w
        pal=np.stack([np.column_stack((self.r[n],self.p[n]-self.r[n]@bones[n][1])) for n in bones])
        return np.einsum('ij,ijkl,il->ik',m.weights,pal[m.indices],np.column_stack((m.p,np.ones(len(m.p)))))
    def ground(self,m,dz=0):
        return self.transform(offset=Z*(dz-self.skin(m)[:,2].min()))

def walks(t,m):
    def lead(lag):
        return path(t-lag,54,[(0,-.012,-7),(8,.033,-5),(14,.038,.3),(23,.009,6.6),(28,-.005,7.1),(37,-.035,4.0),(42,-.036,-.4),(50,-.018,-6.9),(54,-.012,-7)])
    def height(lag):return path(t-lag,27,[(0,.835,0),(3,.827,.9),(12,.906,-1.8),(16,.916,-2.7),(24,.862,-1.2),(27,.835,0)])[0:2]
    x,twist=lead(0);z,tilt=height(0)
    f=Pose((x,0,z),[(1,-x*73,twist),(6+height(2)[1],-x*28,lead(2)[1]*.3),
         (12+height(4)[1],lead(3)[0]*80,-.82*lead(4)[1]),(5+height(6)[1],-3+lead(5)[0]*56,-.6*lead(6)[1]),
         (9+height(8)[1]*.65,-6+lead(7)[0]*45,-.28*lead(8)[1])],(height(6)[1]*.81,height(8)[1]*.74))
    for k,s in side.items():
        u=(t-(0 if s>0 else 27))%54
        phase=(u-28)/26
        swingPhase=ease(phase)
        # A constant world-space backwards track through toe contact. Only the unweighted foot returns.
        cy=-.508+.8*u/30-1.44*swingPhase
        ang,up,wide=path(u,54,[(0,21,0,0),(5,17,0,0),(15,19,0,0),(24,28,0,0),(28,37,0,0),(34,57,.052,.012),(39,54,.097,.022),(46,26,.083,.012),(51,18,.021,.002),(54,21,0,0)])
        r=rz(5*s)@rx(ang)
        tip=v(s*(.043345 if s>0 else .036505),-.189,-.094)
        pos=v(.126*s+s*wide,cy,up)-r@tip
        f.leg(k,pos,r,v(.14*s,-1,0))
        f.contact[k]=u<=28
        def glide(lag):
            return path(u-lag,54,[(0,-.92),(7,-1),(19,.40),(28,.96),(33,1),(44,-.15),(54,-.92)])[0]
        b=glide(4);g=glide(7)
        f.arm(k,v(s*(.326+.026*b),-.396-.135*b,z+.192+.079*b+.017*s),
              v(s*(-.04+.14*g),-.71-.34*g,-.60+.31*g),v(-.85*s,-.56,.24),
              v(s*.69,.65,-.69),reach=12+glide(1)*7,lift=2*b)
    return f

def lies(t,m):
    def breath(lag):
        return path(t-lag,150,[(0,0),(21,.08),(58,1),(70,.985),(113,.17),(139,-.035),(150,0)])[0]
    def drift(lag):
        return path(t-lag,150,[(0,0),(34,0),(82,1),(93,.94),(137,0),(150,0)])[0]
    b=breath(0);c=breath(4)
    f=Pose((.101,.018,.90),[(-21,-8,-4),(-1-b,-10,-3),(17-3*c,-6,-4),(23-breath(6)*3,10,1),(17-breath(8)*2,20,2)],(3*drift(6),-2*drift(8)))
    f.leg('L',v(.194,-.078,.486+.018*drift(5)),rx(54+4*drift(8)),v(.055,-1,0))
    f.leg('R',v(-.009,-.184,.501+.021*drift(7)),rx(36+3*drift(10)),v(-.058,-1,0))
    # near palm lies horizontally under the left temple
    face=f.p['head']
    f.arm('L',v(.248,face[1]-.318,face[2]-.036),v(-.08,.65,.84),-X,v(-.09,-.05,-1),reach=18+breath(5)*2,lift=-6)
    f.arm('R',v(-.061,-.519-.014*breath(6),1.19+.018*c),v(.72,-.26,-.79),v(-1,-.21,-.73),v(-.435,.1,-1),reach=24+breath(4)*3,lift=0)
    R=ry(-90)@rz(180)
    f.transform(R,v(.89,0,0))
    return f.ground(m,.030*drift(0))

def floats(t,m):
    def drift(lag):
        return path(t-lag,120,[(0,-.37),(19,-1),(30,-.89),(69,.98),(75,1),(104,.33),(120,-.37)])[0]
    def reach(lag):
        return path(t-lag,120,[(0,0),(21,-.035),(32,0),(62,1),(69,.98),(105,.12),(120,0)])[0]
    b=drift(0)
    f=Pose((0,0,.9),[(-3+b,0,0),(-6+drift(2),1,0),(3+3*drift(4),0,0),
        (-4-4*drift(6),-3,0),(-8-6*drift(8),-7,-5+drift(8)*3)],(3*drift(6),2*drift(8)))
    for k,s in side.items():
        d=drift(4+s)
        f.leg(k,v(s*(.137+.03*d),s*.154+.054*d,.142+.024*d*s),turn(61+7*drift(7+s),5*s,s*6),v(s*.12,-1,0))
    r=reach(5)
    f.arm('L',v(.21+.094*r,-.34-.067*r,1.03+.090*r),v(.09+.32*reach(8),-.81,-.61+.28*reach(8)),v(-.6,-1,-.32),v(.38,.1,-1),reach=7+18*reach(2),lift=7*r)
    f.arm('R',v(-.257+.061*drift(7),-.407+.057*drift(5),1.134-.029*drift(5)),v(.245,-.835+.14*drift(8),-.56),v(-1,-.32,-.18),v(-.55,.47,-1),reach=18+3*drift(3))
    R=ry(-90)@rz(180+5*b)
    return f.transform(R,v(.89,0,.50+.033*b))

def stress(n,m):
    if n=='rest':return PoseRest()
    if n=='rise':
        f=Pose((0,0,.16),[(-42,-4,-9),(-9,21,-12),(20,23,-5),(16,11,-3),(10,22,-8)])
        f.leg('L',v(.345,-.555,.13),turn(29,40,8),v(.32,-1,.62))
        f.leg('R',v(-.166,-.701,.19),turn(4,-8,-20),v(-.50,-1,.9))
        f.arm('L',v(.582,.014,.119),v(.39,-.85,-.19),-Z,v(.4,.7,0),lift=1)
        f.arm('R',v(-.23,-.54,.605),v(.28,-.56,-.79),-Y,v(-.7,0,-1),reach=32)
    elif n=='still':
        f=Pose((0,0,.91),[(0,0,0),(0,0,0),(3,0,0),(2,1,2),(-9,2,18)])
        for k,s in side.items():
            f.leg(k,v(s*.176,-.018,.119+.024*s),turn(38+s*6,0,12*s),v(.13*s,-1,0))
            f.arm(k,v(s*.43,.051,.97-.032*s),v(s*.32,-.05,-1),-Y,v(.93*s,-.4,-.1),reach=-8)
        f.transform(rx(-90),v(0,-.9,0))
    else:
        h={'hold':.91,'hang':.927,'sink':.43}[n]
        f=Pose((0,0,h),[(-27 if n=="hang" else -6,0,2),(-6 if n=="hang" else 3,-4,3),(8,1,0),(2,-1,-21),(-4,2,-58)])
        for k,s in side.items():
            f.arm(k,v(.182*s,-.502,h+.423+s*.153),v(-s,.01,-.12),Y,v(s*.79,.02,-.31),reach=29,lift=8+12*s,twist=.77)
            if n=='hold':f.leg(k,v(s*.104,-.09,.119),turn(8,0,6*s),v(s*.08,-1,0))
            if n=='hang':f.leg(k,v(s*.26,-.125,.55+.021*s),turn(54,0,7*s),v(.55*s,-1,0))
            if n=='sink':f.leg(k,v(s*.235,.355,.096),turn(65,0,14*s),v(.26*s,-1,-1))
    return f.ground(m,.29 if n=='hang' else 0)
class PoseRest(Pose):
    def __init__(self):
        self.p={n:p for n,(_,p,q) in bones.items()}
        self.r={n:I for n in bones}
clips={'lies':(lies,150),'floats':(floats,120),'walks':(walks,54)}
tests=['rise','hold','hang','sink','still']
