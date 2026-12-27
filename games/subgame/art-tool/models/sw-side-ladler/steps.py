"""Side steps on the original Ladler controls. Metres, 30 fps, left/forward/up."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent/'refs'))
from acting import *
from math import radians

lengths={'shuffle-left':48,'shuffle-right':48,'hurries-left':27,'hurries-right':27}
def stride(name):
    return (name.startswith('hurries'),1 if name.endswith('left') else -1,lengths[name])

def sweep(t,acc,brake):
    # Integrated half-cosine acceleration and deceleration, constant speed in between.
    t=sat(t)
    v=1/(1-.5*(acc+brake))
    def ramp(q,d):return .5*(q-d*sin(pi*q/d)/pi)*v
    if t<acc:return ramp(t,acc)
    if t>1-brake:return 1-ramp(1-t,brake)
    return v*(t-.5*acc)

class Walk:
    def __init__(self,name):
        self.name=name
        fast,dr,T=stride(name)
        self.fast,self.dir,self.T=fast,dr,T
        self.speed=dr*(1.8 if fast else .8)/30
        self.periods=([0,14.05 if dr>0 else 12.9,T] if fast else
                      ([0,16.65,31.25,T] if dr>0 else [0,15.6,32.75,T]))
        self.wide=[]
        self.route={k:[] for k in sides}
        self.centers=[]
        # Each successive gathering has a slightly different spacing and stagger.
        for i,t in enumerate(self.periods):
            mid=0<i<len(self.periods)-1
            radius=(.212 if fast else (.216 if i==1 else .227)) if mid else (.218 if fast else .23)
            bias= -.004 if not mid else (.006 if dr>0 else -.011)
            self.centers.append({k:v(t*self.speed+s*radius+bias,
                      -s*((.023 if fast else .012) if mid else .005),.12) for k,s in sides.items()})
        for i,(start,end) in enumerate(zip(self.periods,self.periods[1:])):
            phase=.5 +dr*(.016 if fast else .025)
            mid=start+(end-start)*phase
            self.wide.append(mid)
            for k,s in sides.items():
                a,b=(start,mid) if s==dr else (mid,end)
                pad=.26 if fast else .52
                self.route[k].append((start,end,a+pad,b-pad,self.centers[i][k],self.centers[i+1][k]))
        # Pelvis translates first, then the upper spine uncoils, then the lever.
        # Shared keys map phase to an offset into the supporting leg and compression.
        self.beats=[]
        for i,(a,m,b) in enumerate(zip(self.periods,self.wide,self.periods[1:])):
            d=m-a;e=b-m
            tall=0 if i==0 else (.42 if fast else [.0,.35,.17][i])
            next_tall=(.42 if fast else [.35,.17,0][i]) if b<T else 0
            self.beats.extend([(a,-.065,tall),(a+.46*d,-1,.25+.71*tall),
                         (a+.79*d,-.57,.74+.24*tall),(m,-.025,1),(m+.19*e,.43,1.06),
                         (m+.55*e,.97,.66+.35*next_tall),(m+.83*e,.39,.16+.81*next_tall)])
        # Ease the change of acceleration at the broken tangents. Work on the
        # control track only, never on a foot target or a solved knee.
        samples=np.array([curve(t,self.beats,self.T) for t in np.arange(0,T,1/32)])
        mask=np.exp(-.5*(np.arange(-84,85)/(32*(.67 if fast else .92)))**2)
        self.keys=sum(w*np.roll(samples,i-84,axis=0) for i,w in enumerate(mask/mask.sum()))
    def rhythm(self,t,delay=0):
        q=((t-delay)%self.T)*32
        return mix(self.keys[int(q)%len(self.keys)],self.keys[(int(q)+1)%len(self.keys)],q%1)
    def foot(self,k,t):
        t=t%self.T
        start,end,a,b,p,q=self.route[k][np.searchsorted(self.periods,t,side="right")-1]
        lead=sides[k]==self.dir
        good=k=='R'
        travel=self.speed*t*X
        if t<=a:return p-travel,I,True
        if t>=b:return q-travel,I,True
        u=(t-a)/(b-a)
        lead_in=.023 if self.fast else .049
        path=sweep((u-lead_in)/(1-2*lead_in),.32 if good else .42,.40 if lead else .33)
        pt=mix(p,q,path)-travel
        v1=u+(.055 if good else -.035)*sin(pi*u)
        arc=sin(pi*v1)**2
        if self.fast:
            lift=(.124 if good else .081)*(1 if lead else .88)
            depth=(.073 if good else -.041)
            tilt=(-12 if good else -6)
            roll=(14 if good else 8)*self.dir
        else:
            lift=(.044 if good else .034)*(1 if lead else .91)
            depth=.031 if good else -.021
            tilt=-4 if good else -2
            roll=(6 if good else 4)*self.dir
        # Pick up the sole before it travels. There is little vertical excursion
        # in a shuffle but the lateral path should still read as a separate step.
        pickup=(.44*arc+.56*(1-(1-arc)**2) if self.fast else
                .22*arc+.78*(1-(1-arc)**5))
        pt+=v(0,depth*arc,lift*pickup)
        rock=arc*(1-1.64*u)
        r=rz(-sides[k]*(6 if self.fast else 2.5)*arc)@ry(rock*roll)@rx(arc*(tilt+u*(-tilt)*.62))
        return pt,r,False
    def pose(self,t):
        t=t%self.T
        fast=self.fast;d=self.dir
        f=Pose()
        x,c=self.rhythm(t)
        s,b=self.rhythm(t,1.15)
        a,g=self.rhythm(t,2.3)
        lag,h=self.rhythm(t,3.7)
        last,sink=self.rhythm(t,5.4)
        # One draw of the breath across the whole cycle.
        r,u=curve(t,[(0,0,0),(.24*self.T,.76,.42),(.43*self.T,1,.88),(.63*self.T,.44,1),(.84*self.T,-.18,.32)],self.T)
        if not fast:
            base=v(-.003+d*.049*x,-.088+.011*c,.948-.028*c)
            hip=rz(-.45+1.4*d*x)@ry(-2.45*d*x)
            sp=rz(-1.8*d*s)@rx(1.75*b)@ry(-1.0*d*s)
            ch=rz(.60+1.3*d*a)@rx(-.25+1.45*g+.7*u)@ry(3.25*d*a-.35)
            nk=rz(.75-1.3*d*lag)@rx(-.5-1.9*h)
            hd=rz(.94-1.4*d*lag)@rx(-1.4-2.4*sink+u)@ry(-1.7*d*lag)
        else:
            base=v(-.014+.074*d*x,-.088+.037*c,.940-.154*c)
            hip=rz(4.5-3.1*r+1.9*d*x)@ry(.5-4.5*d*x)
            sp=rz(10-6.5*r-2*d*s)@rx(1-5*b)@ry(1.5*d*s)
            ch=rz(19.45-13.1*r-.35*d*a)@rx(-1.3-5.3*g)@ry(-5+2.5*d*a-4.2*u)
            nk=rz(16-8*u-1.8*d*lag)@rx(-1.25-5.4*u-1.5*h)
            hd=rz(5.25-11*u-1.6*d*lag)@rx(-4.7-4.5*u-.9*h)@ry(-6-2*d*lag+4*u)
        f.trunk(base,hip,sp,ch,nk,hd)
        for k in sides:
            foot,rot,plant=self.foot(k,t)
            f.leg(k,foot,rot,plant,pole=v(sides[k]*(.22 if fast else .185),1,0))
        for n,sign,delay in [('smockF',1,2.6),('smockB',-1,4.3)]:
            drag,down=self.rhythm(t,delay)
            f.fix(n,rz(((4-3*r) if fast else 0)+sign*d*drag*(4 if fast else 2.8))@
                  rx(sign*(8.0*down+1.8*u if fast else 3.6*down))@ry(-drag*d*(3.6 if fast else 2.8)))
        if fast:
            # Original carry pivot. The empty bowl lags the shoulder.
            lift=90+4.6*u+2.5*h
            grip=v(-.45+.065*d*lag-.28*u,.704+.024*h,1.566+.032*h+.088*u)
            # Give the steel a long arc. As the shoulder sinks under the shaft the
            # empty bowl kicks up behind it before the grip pulls it down.
            pitch=176.6-3.9*u-4.1*b+1.2*h
            bank=3-7*u+3*d*last
            carry(f,grip,22,lift,pitch,-16,bank)
            Bx=curve(t,[(0,-.746),(.23*self.T,-.751+.065*d),(.50*self.T,-.485+.057*d),
                             (.66*self.T,-.474-.048*d),(.85*self.T,-.69-.087*d)],self.T)[0]
            Q=f.p('handle2')
            lever=rx(pitch)@((L-.05)*D+ry(bank)@(B-H-L*D))
            yaw=degrees(np.arcsin((Bx-Q[0])/mag(lever[:2]))-atan2(lever[0],-lever[1]))
            carry(f,grip,22,lift,pitch,yaw+3,bank)
        else:
            # Horizontal iron. Relative movement is taken up at the shoulders.
            grip=v(-.006+.030*d*s-.008*r,.819-.008*u+.005*r,.954-.006*u)
            hand=rz(.77+.85*d*a-.80*r)@rx(.11+.16*u)
            Bx=curve(t,[(0,-.024),(.28*self.T,-.024-.023*d),
                        (.66*self.T,-.022+.017*d),(.84*self.T,-.021+.012*d)],self.T)[0]
            tip=rx(.2+.25*u)
            lever=tip@((L-.05)*D)+B-H-L*D
            yaw=degrees(np.arcsin(((grip+hand@(J-H))[0]-Bx)/lever[1]))
            f.tool(grip,hand,rz(yaw)@tip,rz(yaw))
        return f

if __name__=='__main__':
    from proof import hits
    m=body()
    for n in lengths:
        w=Walk(n)
        err=defaultdict(list);bad=[]
        for t in np.arange(0,w.T,.5):
            p=w.pose(t)
            for k,vv in p.excess.items():
                if abs(vv)>1e-5:err[k].append((round(vv*1000,2),float(t)))
            if t%2==0:
                P=posed(m,p)
                i,j=hits(m,P)
                if len(i):bad.append((float(t),len(i),Counter(zip(m.labels[i].tolist(),m.labels[j].tolist())).most_common(3)))
        print(n,'excess',[(k,len(a),max(a)) for k,a in err.items()],'intersections',bad,flush=True)
