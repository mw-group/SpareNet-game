from asset import *

# Keep pole directions alongside the solve for independent checks after baking.
class Pose(Pose):
    def __init__(self):
        super().__init__()
        self.poles={}
    def solve(self,n,m,end,pole,plane=None):
        self.poles[n]=unit(pole)
        super().solve(n,m,end,pole,plane)

def herm(t,K):
    # Shape-preserving cubic, separate accelerations into and out of every beat.
    if t<=K[0][0]:return np.array(K[0][1:],float)
    if t>=K[-1][0]:return np.array(K[-1][1:],float)
    for j in range(len(K)-1):
        if t<K[j+1][0]:break
    def tan(i):
        if i==0 or i==len(K)-1:return 0.
        x,y,z=[np.array(q,float) for q in K[i-1:i+2]]
        a=(y[1:]-x[1:])/(y[0]-x[0]);b=(z[1:]-y[1:])/(z[0]-y[0])
        return np.where(a*b>0,2*a*b/np.where(abs(a+b)>1.e-8,a+b,1),0)
    x=np.array(K[j][1:],float);y=np.array(K[j+1][1:],float)
    dt=K[j+1][0]-K[j][0];u=(t-K[j][0])/dt
    return x+(y-x)*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*tan(j)-u*tan(j+1))
def ease(t,a,b):
    u=min(max((t-a)/(b-a),0),1);return u*u*(3-2*u)
def mix(a,b,f):return a+(b-a)*f
def rotmix(a,b,f):
    if f<=0:return a
    if f>=1:return b
    import math
    r=b@a.T
    axis=vec(r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1])
    angle=math.acos(np.clip((np.trace(r)-1)*.5,-1,1))*f
    if np.linalg.norm(axis)<1.e-8:
        if np.trace(r)>1:return a
        axis=np.linalg.eigh(r)[1][:,-1]
    x,y,z=unit(axis);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return (I+sin(angle)*K+(1-cos(angle))*K@K)@a
def custom(p,f):
    # Fade from the exact reference endpoints while retaining fixed lengths.
    o=Pose()
    for b,(parent,h,_) in B.items():
        if not parent:continue
        t=f(b) if callable(f) else f
        o.add(b,rotmix(start.r[b],p.r[b],t))
        if b=='hips':o.p[b]=mix(start.p[b],p.p[b],t)
        if b in p.poles:
            s=1 if b.endswith('L') else -1
            pole=vec(.25*s,1,.1) if b.startswith('arm') else vec(.31*s,-1,0)
            o.poles[b]=unit(mix(unit(pole),p.poles[b],t))
    return o
def hand(s,ang=0,up=-90,roll=-90):
    # azimuth from forward, elevation and palm roll (zero is up)
    return rz(s*ang)@rx(-90-up)@rz(roll*s)
def boot(p,s,k,x,y,z=.087,a=0,b=0,yaw=0,pole=None,toe=0):
    if pole is None:pole=vec(s*.31,-1,0)
    p.solve('leg'+k,'shin'+k,vec(s*x,y,z),pole)
    p.add('foot'+k,rz(s*yaw)@ry(b*s)@rx(a))
    p.add('toe'+k,p.r['foot'+k]@rx(toe))
def kneeboot(p,s,k,a,dy=0,dz=0,x=.3):
    # Toe pivot passes exactly through both leading sole vertices.
    pivot=vec(0,.21126025,.087)
    offset=rx(a)@pivot-pivot
    boot(p,s,k,x,.006+offset[1]+dy,.087+offset[2]+dz,a,pole=vec(s*(.31-.0026*a),-1,-a*.009))
def arm(p,s,k,w,ori,pole,lift=0,reach=0,curl=0,spread=0,twist=.40):
    p.arm(k,w,ori,pole,lift,reach,curl,spread)
    # Share the hand's pronation with the forearm, about the solved bone direction.
    n='fore'+k
    a=B[n][2]-B[n][1];d=p.r[n]@a
    if np.dot(unit(ori@a),unit(d))>-.76:
        aligned=swing(ori@a,d)@ori
        p.r[n]=rotmix(p.r[n],aligned,twist)
def trunk(h,lean=0,yaw=0,side=0,bend=0,tilt=0,turn=0,jaw=0,pitch=None,hy=None,sway=0,ap=-3,sk=5,mane=6,tail=7,wind=0):
    p=Pose()
    if pitch is None:pitch=lean*.34
    if hy is None:hy=yaw*.32
    hip=rz(hy)@ry(side*.33)@rx(pitch)
    chest=rz(yaw)@ry(side)@rx(lean)
    spine=rz(hy*.42+yaw*.58)@ry(side*.72)@rx(.32*pitch+.68*lean)
    head=rz(turn)@ry(tilt)@rx(bend)
    p.trunk(h,hip,spine,chest,rotmix(chest,head,.32),rotmix(chest,head,.67),head,jaw)
    p.cloth(ry(wind)@rx(mane)@rz(turn*.50),ry(wind*.8)@rx(tail)@rz(turn*.15),rz(hy*.62)@ry(sway)@rx(ap),rz(hy*.5)@ry(sway*.6)@rx(sk))
    return p
def twist(p,n,a):
    x,y,z=unit(B[n][2]-B[n][1]);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    p.r[n]=p.r[n]@(I+sin(radians(a))*K+(1-cos(radians(a)))*K@K)
