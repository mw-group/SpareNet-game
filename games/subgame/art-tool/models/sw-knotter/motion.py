"""Control rig, world handles in metres. The surface is bound in its folded pose.
Use the reference's C1 looping station interpolator and analytic two-link solver."""
from form import *
from refs.rig import curve,ik
I=np.eye(3)
def pitch(a):return rot(X,a)
def turn(a):return rot(Z,a)
def bank(a):return rot(Y,a)
def euler(a=0,b=0,c=0):return turn(a)@pitch(b)@bank(c)
def swing(a,b):
    ax=np.cross(a,b)
    return rot(ax,np.degrees(atan2(np.linalg.norm(ax),np.dot(a,b))))
def distance(n):
    _,a,b=bones[n];return np.linalg.norm(b-a)
def tip(n):
    return bones[n][2]
def joint(n):
    return bones[n][1]
def deformed(m,p):
    if not hasattr(m,'wi'):
        m.wi=np.zeros((len(m.p),len(bones)))
        for j,grp in enumerate(m.w):
            for n,w in grp.items():m.wi[j,list(bones).index(n)]=w
    xforms=np.array([np.column_stack([p.r(n),p.pos(n)-p.r(n)@joint(n)]) for n in bones])
    matrix=(m.wi@xforms.reshape(len(bones),12)).reshape(-1,3,4)
    return (matrix[:,:,:3]@m.p[:,:,None])[:,:,0]+matrix[:,:,3]
class Pose:
    def __init__(self):
        self.d={'root':(v(0,0,0),I)}
        self.err={}
    def pos(self,n):return self.d[n][0]
    def r(self,n):return self.d[n][1]
    def child(self,n,R=None):
        p,a,b=bones[n]
        self.d[n]=(self.pos(p)+self.r(p)@(a-joint(p)),self.r(p) if R is None else R)
        return self.pos(n)
    def body(self,h,hip=I,spine=I,chest=I,neck=I,head=I,ball=I):
        self.d['hips']=(h,hip)
        for n,R in [('spine',spine),('chest',chest),('neck',neck),('head',head),('ball',ball)]:self.child(n,R)
    def chain(self,n,q,target,pole):
        a=self.child(n)
        mid,end,_,_=ik(a,target,pole,distance(n),distance(q),168)
        self.err[n]=float(np.linalg.norm(end-target))
        for name,start,stop in [(n,a,mid),(q,mid,end)]:
            self.d[name]=(start,swing(tip(name)-joint(name),stop-start))
    def leg(self,k,target=None,R=I,pole=None):
        n,q,b=[a+k for a in ('leg','shin','foot')]
        if target is None:target=joint(b)
        if pole is None:pole=joint(q)-joint(n)
        self.chain(n,q,target,pole)
        self.child(b,R)
    def arm(self,k,wrist,r,pole=None,lift=0,reach=0,digits=(0,0,0),ends=(0,0,0)):
        s=sides[k]
        self.child('shoulder'+k,self.r('chest')@turn(-s*reach)@bank(-s*lift))
        if pole is None:pole=joint('fore'+k)-joint('arm'+k)
        self.chain('arm'+k,'fore'+k,wrist,pole)
        self.child('hand'+k,r)
        if k=='R':self.child('gripR')
        for name,curl,fold in zip(('thumb','fingA','fingB'),digits,ends):
            a,b=name+k,name+'2'+k
            axis=basis(tip(a)-joint(a),X)[:,0]
            R=r@rot(axis,curl)
            self.child(a,R)
            self.child(b,R@rot(axis,fold))
    def rotate(self,m,R):
        for n in self.d:
            if n!='root':self.d[n]=(R@(self.pos(n)-H)+H,R@self.r(n))
        shift=Z*(-deformed(m,self)[:,2].min())
        for n in self.d:
            if n!='root':self.d[n]=(self.pos(n)+shift,self.r(n))
def cycle(t,keys,T):return curve(t,[*keys,(T,*keys[0][1:])],T)
def knots(m,t):
    # reach, cross, take the loose end, draw it tight, unpick, count one
    p=Pose()
    breath=[(0,0,0,0,0),(15,7,-8,2.2,-4),(31,0,5,-1,3),(47,-8,10,-2.5,6),(60,-2,-8,2,-2),(74,2,14,-2,-1),(82,1,6,-1,.5)]
    def core(d):return cycle(t-d,breath,90)
    def back(d,f):
        _,_,bend,rock=core(d);return euler(rock*f,bend*f,rock*f*.34)
    x,h,_,_=core(0)
    look=[(0,-4,4,2),(19,5,8,-2),(36,-4,3,4),(49,7,6,1),(60,6,7,-1),(71,-5,-19,-6),(76,-6,-16,-5),(84,-4,1,1)]
    def eyes(d,f):return euler(*(cycle(t-d,look,90)*f))
    p.body(H+mm(x,0,h),back(0,.31),back(2,.68),back(4,1),eyes(5,.45),eyes(7,1),back(7,.9))
    for k,s in sides.items():
        p.leg(k,pole=v(.378*s,-1,1.16))
        # Wrist stations; distal sections anticipate the palms.
        keys=[(0,370,-536,379,14,14,2,1,5),
          (12,296,-600,449,50,29,20,12,21),
          (20,274,-610,404,61,32,34,37,42),
          (31,305,-588,355,45,17,10,25,17),
          (44,449,-524,428,18,30,-18,5,33),
          (51,437,-534,417,23,26,-13,9,23),
          (63,295,-607,423,55,31,17,22,28),
          (74,336,-582,411,40,23,13,13,30),
          (82,366,-550,389,25,17,6,2,9)]
        def reach(d):return cycle(t-d-(0 if k=='R' else 4),keys,90)
        x,y,z=reach(0)[:3]
        yaw,tilt,roll=reach(2)[3:6]
        gap=cycle(t,[(0,5),(13,98),(23,102),(31,126),(44,0),(53,-70),(64,-112),(71,-96),(80,-66),(85,-20),(87,-5)],90)[0]
        high=-s*gap
        up=cycle(t,[(0,0),(14,44),(27,65),(35,51),(47,0),(57,49),(68,76),(77,34),(85,0)],90)[0]
        wrist=mm((x+37)*s,y,z+high+51+up)
        bend,close=reach(-2)[6:]
        lag,clench=reach(-4)[6:]
        # pointing count held while the chin rises
        point=cycle(t,[(0,0),(63,0),(76,1),(80,1),(88,0)],90)[0] if k=='R' else 0.
        p.arm(k,wrist,euler(-s*yaw,-tilt-7,-s*roll),
            pole=v(s*1.07,.0,-.60),lift=1.5,reach=5,
            digits=(bend*.6,bend-13*point,close*.83),ends=(.66*lag,.8*clench-16*point,clench))
    return p
def shuffle(m,t):
    p=Pose()
    def drift(d):return cycle(t-d,[(0,-14,0,3),(5,15,-14,2),(10,22,-5,-1.2),(14,11,1,-3),(19,-14,-12,-2),(24,-24,-5,2)],27)
    def torso(d,a):
        x,z,r=drift(d)
        return euler(a*r,a*(-z*.102),-a*x*.122)
    x,z,_=drift(0)
    p.body(H+mm(x*.60,0,z+56),torso(0,.5),torso(1,.83),torso(2,1),torso(3,.65),torso(4,.38)@pitch(-6),torso(5,.8))
    for k,s in sides.items():
        u=(t-(0 if k=='R' else 13.5))%27
        # stance lasts 13.5 frames, constant 1.7 m/s track
        speed=1.7/30
        y=-.94+speed*u
        h=a=w=0
        if u>13.5:
            b=(u-13.5)/13.5
            y-=1.53*(3*b*b-2*b*b*b)-1.12*b*b*(1-b)**2*(2*b-1)
            h=(sin(pi*b)**2)*.052
            a=9*sin(pi*2*b)*sin(pi*b)**2
            w=sin(pi*b)**2*.023
        p.leg(k,v(s*(.103+w),y,.072+h),pitch(a),v((.347+.15*max(0,-y-.55))*s,-1,.86))
        if k=='R':
            # This fan bears on the ground. Compute the exact wrist height
            # for the lowest strand, including the rotation of the second joint.
            a=drift(3)[2]
            W=v(-.547,-.482+.011*a,.33)
            def rake(w,k=k,angle=a):
                p.arm(k,w,euler(6+angle,6,-18),v(-.9,0,-.55),reach=4,digits=(2,3,5),ends=(-8,-9,-8))
            rake(W)
        else:
            a=cycle(t-3,[(0,0),(6,1),(15,.12),(20,-1)],27)[0]
            p.arm(k,v(.447,-.496-.084*a,.427+.042*a),euler(-10*a,-12+3*a,-4*a),v(.97,.01,-.65),reach=4,digits=(0,5+a*4,6),ends=(1,9,10))
    ids=np.concatenate([m.marks['cordR'+str(j)].ravel() for j in range(5)])
    for _ in range(2):
        W=W-Z*deformed(m,p)[ids,2].min()
        rake(W)
    return p
def challenge(m,mode):
    p=Pose()
    if mode in ('wheel','over'):
        a=mode=='over'
        S1=pitch(-22 if a else -14)
        h=mm(0,35,836.8 if a else 695)
        p.body(h,pitch(-11),pitch(-20),S1,pitch(-12),pitch(-14),S1)
        for k,s in sides.items():
            p.leg(k,mm(s*192,-152,72),I,v(.36*s,-1,.03))
        w=p.pos('chest')+v(-.362,-.269,.609) if a else p.pos('chest')+v(-.722,-.253,.2)
        p.arm('R',w,turn(46)@pitch(-147 if a else -55),v(-.74,-.27,.06),lift=21,reach=17,digits=(12,19,24),ends=(28,43,48))
        p.arm('L',p.pos('chest')+v(.47,-.304,-.274),pitch(9),v(.91,0,-.66),reach=8)
    elif mode in ('cast','pull'):
        pull=mode=='pull'
        r=pitch(-69 if pull else 6)
        p.body(H+Z*(.243 if pull else .023),pitch(-49 if pull else 5),r,r,pitch(-66) if pull else r,pitch(-15 if pull else -9),r)
        for k,s in sides.items():p.leg(k,mm(128*s,-811 if pull else -216,72),I,v(.37*s,-1,.92))
        if pull:
            for k,s in sides.items():
                p.arm(k,v(.241*s,-.211,.776+s*.061),euler(-s*29,-72,-s*18),v(s*.92,.08,-.72),reach=17,digits=(24,40,34),ends=(67,80,83))
        else:
            p.arm('R',v(-.504,-.465,.206),pitch(-24),v(-1,.0,-.32),reach=7,digits=(0,2,2),ends=(-8,-5,-4))
            p.arm('L',v(.553,-.433,.391),turn(43)@pitch(-23),v(.96,-.06,-.47),lift=1,reach=9)
    else:
        p.body(H)
        for k,s in sides.items():
            p.leg(k,mm(s*134,-295-43*s,91),pitch(12),v(.41*s,-1,1.1))
            p.arm(k,v(s*.428,-.542,.38),turn(-s*17)@pitch(-14),v(1.1*s,.12,-.62),reach=4,digits=(17,20,19),ends=(24,32,38))
        p.rotate(m,pitch(-109) if mode=='fallen' else bank(72.94)@pitch(-70))
    return p
modes=['wheel','over','cast','pull','fallen','curled']
tracks={'knots':(90,knots),'shuffles':(27,shuffle)}
