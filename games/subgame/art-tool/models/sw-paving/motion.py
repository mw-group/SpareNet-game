"""Space-switching slab and palm controls. Analytic two-link IK, all units mm."""
from form import *
import sys,os
sys.path.insert(0,os.path.abspath('refs'))
from rig import curve
lengths={'lies':60,'stoops':90,'trudge':48}
bones={}
def joint(n,parent,p,q):
    bones[n]=(parent,p,q)
def rest(n):return bones[n][1]
joint('root',None,O,D*160)
joint('hips','root',V(0,-118,902),V(0,-63,1070))
joint('spine','hips',V(0,-63,1070),V(0,23,1270))
joint('chest','spine',V(0,23,1270),V(0,145,1480))
joint('neck','chest',V(0,236,1480),V(-6,445,1490))
joint('head','neck',V(-6,445,1490),V(-6,470,1680))
for k,s in sides.items():
    joint('leg'+k,'hips',hip(s),knee(s))
    joint('shin'+k,'leg'+k,knee(s),ankle(s))
    joint('foot'+k,'shin'+k,ankle(s),ankle(s)+V(102*s,288,-88))
    joint('shoulder'+k,'chest',V(s*64,46,1424),shoulder(s))
    joint('arm'+k,'shoulder'+k,shoulder(s),elbow(s))
    joint('fore'+k,'arm'+k,elbow(s),wrist(s))
    joint('hand'+k,'fore'+k,wrist(s),wrist(s)+slabR@V(s*62,0,161))
joint('slab','chest',slabC,slabC+slabR@(160*D))
def axes(t,pole):
    a=unit(t);c=unit(np.cross(a,pole))
    return np.stack([a,np.cross(c,a),c],axis=1)
def proj(t,x):
    a=unit(t)
    return x-a*(x@a)
def ik(a,b,c,h,t,pole):
    # Transport the bend plane to keep flexion and pronation separate
    L=norm(b-a);M=norm(c-b)
    r=unit(t-h);d=min(norm(t-h),L+M-.15)
    d=max(d,abs(L-M)+5)
    e=h+r*d
    x=(L*L-M*M+d*d)/(2*d)
    mid=h+r*x+unit(proj(r,pole))*sqrt(max(0,L*L-x*x))
    rot1=axes(mid-h,t-h)@axes(b-a,c-a).T
    rot2=axes(e-mid,t-h)@axes(c-b,c-a).T
    return mid,e,rot1,rot2,norm(t-e)

class Pose:
    def __init__(self,hip,R=I,S=I,T=I,N=I,F=I):
        self.p={'root':O,'hips':hip};self.r={'root':I,'hips':R}
        self.errors={}
        for n,M in zip(['spine','chest','neck','head'],[S,T,N,F]):self.attach(n,M)
    def set(self,n,p,r):
        self.p[n]=p;self.r[n]=r
    def point(self,n,a):return self.p[n]+self.r[n]@(a-rest(n))
    def attach(self,n,r):
        self.set(n,self.point(bones[n][0],rest(n)),r)
    def leg(self,k,t,R,pole):
        l='leg'+k;m='shin'+k;n='foot'+k
        a=rest(l);b=rest(m);c=rest(n)
        h=self.point('hips',a)
        mid,e,r1,r2,error=ik(a,b,c,h,t,pole)
        self.set(l,h,r1);self.set(m,mid,r2);self.set(n,e,R)
        self.errors[l]=error
    def carry(self,center=None,orient=None,raiseArm=0,reach=0,poles=None,shift=O):
        T=self.r['chest']
        if center is None:center=self.point('chest',slabC)
        if orient is None:orient=T@slabR
        rot=orient@slabR.T
        self.set('slab',center,rot)
        for k,s in sides.items():
            sh='shoulder'+k;u='arm'+k;f='fore'+k;hand='hand'+k
            sr=T@yaw(-s*reach)@tilt(-s*raiseArm)
            self.attach(sh,sr)
            a,b,c=shoulder(s),elbow(s),wrist(s)
            A=self.point(sh,a)
            target=self.point('slab',c)+shift
            pole=T@(b-(a+c)/2) if poles is None else poles(s)
            if shift[2]>40:target+=88*s*X
            if raiseArm==26:
                # The clavicles rotate independently until the arms reach extension
                lo,hi=-6,42
                for _ in range(20):
                    up=(hi+lo)*.5
                    sr=T@yaw(-s*reach)@tilt(-s*up)
                    self.attach(sh,sr)
                    A=self.point(sh,a)
                    if norm(target-A)>norm(b-a)+norm(c-b)-2:lo=up
                    else:hi=up
            M,E,r1,r2,error=ik(a,b,c,A,target,pole)
            self.set(u,A,r1);self.set(f,M,r2);self.set(hand,target,rot)
            self.errors[u]=error
    def skin(self,m):
        mats={n:np.column_stack([r,self.p[n]-r@rest(n)]) for n,r in self.r.items()}
        if not hasattr(m,'wmat'):
            m.wmat=np.array([[wt.get(n,0) for n in bones] for wt in m.w])
        tr=(m.wmat@np.array([mats[n] for n in bones]).reshape(len(bones),12)).reshape(-1,3,4)
        return (tr[:,:,:3]@m.v[:,:,None])[:,:,0]+tr[:,:,3]

def stand(f):
    for k,s in sides.items():
        f.leg(k,ankle(s),I,knee(s)-mix(hip(s),ankle(s),.54))
def stoops(t):
    def phase(dt):
        return curve(t-dt,[(0,0,0,0),(10,32,-15,1.1),(20,68,3,2.3),(26,60,5,1.6),(36,48,0,1.2),(47,-8,-6,0),(60,-76,-18,-2.6),(69,-64,0,-1.7),(78,-45,6,-1.2),(90,0,0,0)],90)
    x,z,r=phase(0);a,b,c=phase(2);p,q,h=phase(4);u,v,d=phase(7)
    f=Pose(rest('hips')+V(x,z*.4,z),yaw(-r*.7)@tilt(r),yaw(-c*.4)@tilt(-c*.38)@pitch(-b*.115),yaw(h)@pitch(-q*.099)@tilt(-1.1*h),yaw(d*1.3)@pitch(-v*.063)@tilt(-d*.81),yaw(phase(9)[2]*2.8)@pitch(-phase(9)[1]*.16)@tilt(d*.38))
    stand(f);f.carry()
    return f
def lies(t):
    # slab height is measured at the walking surface, independent of the spine
    def offset(dt):
        return curve(t-dt,[(0,0),(11,3.3),(18,4),(27,2.8),(41,-3.3),(46,-4),(55,-2.1),(60,0)],60)[0]
    z=offset(0)
    f=Pose(V(0,-376,-708+z*.3),pitch(83),pitch(68+offset(2)*.09),pitch(35+offset(4)*.07),pitch(48+offset(6)*.09),pitch(76+offset(8)*.06)@yaw(-5))
    for k,s in sides.items():
        f.leg(k,V(s*330,-1268+s*13,-643),pitch(118)@yaw(-s*13),V(s*.36,0,-1))
    f.carry(V(0,115,-45+offset(0)),I,poles=lambda s:V(s*.95,-.16,-.7))
    return f
def trudge(t):
    def swing(dt):
        return curve(t-dt,[(0,0,8),(5,41,6),(11,77,1),(16,57,-4),(22,15,-7.8),(24,0,-8),(29,-41,-6),(35,-77,-1),(40,-57,4),(46,-15,7.8),(48,0,8)],48)
    def rock(dt):
        return curve(t-dt,[(0,-59,1.3),(4,-83,3),(9,-41,1),(14,-8,-2),(17,-13,-1.6),(24,-59,1.3)],24)
    x,r=swing(0);h,ph=rock(0);a,b=swing(2);p,q=swing(4);l,m=swing(7)
    f=Pose(rest('hips')+V(x,0,h),yaw(-r)@tilt(.038*x)@pitch(ph),yaw(-b*.23)@pitch(rock(2)[1])@tilt(a*.009),yaw(q*.76)@pitch(rock(4)[1])@tilt(-p*.031),yaw(m*.69)@pitch(rock(6)[1]),yaw(swing(9)[1]*.32)@tilt(.019*l)@pitch(rock(9)[1]*.45))
    for k,s in sides.items():
        phase=(t-(0 if s==1 else 24))%48
        def plant(u):
            ang=curve(u,[(0,0),(17,0),(23,25),(26,42)])[0]
            pivot=V(115*s,347.556,-124)
            off=pivot-pitch(ang)@pivot
            return V(319,433-u*50+off[1],124+off[2],ang)
        if phase<=26:
            X0,y,z,ang=plant(phase)
        else:
            aa=plant(26)
            X0,y,z,ang=curve(phase,[(26,*aa),(28,339,aa[1]-44,484,52),(32,368,-556,431,47),(36,371,-189,299,21),(40,352,241,195,5),(44,335,465,196,-9),(46,321,493,166,-4),(48,*plant(0))])
            end=np.clip((phase-46)/2,0,1)
            X0,y,z,ang=mix(V(X0,y,z,ang),V(319,433+(48-phase)*50,124,0),end*end*(3-2*end))
        f.leg(k,V(s*X0,y,z),pitch(ang),V(.34*s,1,.04))
    f.carry()
    return f

def testpose(n):
    if n=='turn':
        f=Pose(rest('hips')-44*Z,yaw(18),yaw(48),yaw(60),yaw(55),yaw(49))
        stand(f);f.carry()
    if n=='lift':
        f=Pose(rest('hips')+20*Z,pitch(-8),pitch(-17),pitch(-24),pitch(-25),pitch(-12))
        stand(f);f.carry(V(38,-410,2748),I,26,6,lambda s:V(.6*s,.48,-.42))
    if n=='slam':
        f=Pose(V(0,304,697),pitch(8),pitch(43),pitch(57),pitch(57),pitch(54))
        f.leg('R',V(-363,-310,343),pitch(40),V(-.62,1,-1))
        f.leg('L',V(643,475,124),I,V(1.32,.4,.28))
        f.carry(V(0,1900,75),pitch(180),32,14,lambda s:V(s,.1,.55),Z*69-D*184)
    if n=='knee':
        f=Pose(V(-25,53,633.65),pitch(-8),pitch(2),pitch(8),pitch(7),pitch(13))
        f.leg('R',V(-331,-374,392),pitch(79),V(-.31,1,-1))
        f.leg('L',V(556,575,124),I,V(1,.35,.13))
        f.carry()
    return f

if __name__=='__main__':
    from PIL import Image
    from examine import view
    b,S=body(),stone();tex=np.asarray(Image.open('tmp/color.jpg'),float)
    im=Image.new('L',(1680,1400),131)
    for n,func in [('lies',lies),('stoops',stoops),('trudge',trudge)]:
        ps=[func(t) for t in range(lengths[n])]
        print(n,'max reach error',np.max([list(f.errors.values()) for f in ps],0))
        if n=='lies': print('prone',ps[0].skin(b).max(0),ps[0].skin(b)[np.array([not any(a.startswith('hand') for a in w) for w in b.w])].max(0))
    for i in range(20):
        if i<4:n=['lift','slam','turn','knee'][i];f=testpose(n);a=47
        elif i==4:f=lies(0);a=76;n='lie'
        elif i<10:n='idle';a=[0,-45,178,112,90][i-5];f=stoops((i-5)*20)
        else:n='walk';a=64;f=trudge((i-10)*4.8)
        v=f.skin(b);w=f.skin(S)
        print(i,n,'low',round(v[:,2].min()),'error',np.round(list(f.errors.values()),1),'arm',f.p['armL'].round(),'elbow',f.p['foreL'].round())
        im.paste(view([(b,v),(S,w)],a,6,(336,350),tex=tex,aa=2),((i%5)*336,i//5*350))
    im.save('tmp/moves.png')
