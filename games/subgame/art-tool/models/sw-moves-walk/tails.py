"""Inertial cloth followers in control space. Use periodic history, not a cold start."""
from steps import *
def heading(R):
    return degrees(atan2(R[0,1],R[1,1]))
def incline(d):
    return degrees(atan2(d[1],-d[2]))
def tail(f,n):
    return f.pos(n)+f.rot(n)@(bones[n][2]-bones[n][1])

def drape(n,ts,frames):
    # Sample the drive signals on a periodic lattice. The high frequency
    # component of each swing is softened before it reaches the hanging hem.
    T=period[n]
    grid=np.linspace(0,T,int(round(T*5)),endpoint=False)
    def signals(f):
        A=f.rot('chest');B=f.rot('hips')
        a=heading(A);b=heading(B)
        legs=[incline(yaw(-b)@(f.pos('shin'+k)-f.pos('leg'+k))) for k in sides]
        return [a,b,*(f.pos('chest')+A@v(0,-.13,.124)),*f.pos('hips'),max(legs),-min(legs),
                -incline(-A@Z),-incline(-B@Z)]
    motion=np.array([signals(pose(n,t)) for t in grid])
    def sample(t):
        pos=t*len(grid)/T
        i=int(np.floor(pos))
        return mix(motion[i%len(grid)],motion[(i+1)%len(grid)],pos-i)
    def felt(t):
        return (.34*sample(t)+.23*(sample(t-.8)+sample(t+.8))+.10*(sample(t-1.6)+sample(t+1.6)))
    vx,vy,_=travel.get(n,O)
    for f,t in zip(frames,ts):
        now=sample(t);near=felt(t-2.05);far=felt(t-3.85)
        a,b=now[:2]
        d=near[2:5]-now[2:5]
        e=far[2:5]-now[2:5]
        # The shoulder attachment follows the back first. Lower section trails it.
        sweep=near[0]*.60+a*.4
        cap1=near[10]+7.5+2.5*max(0,vy)+max(0,-vy)*-.75-85*d[1]+58*d[2]
        cap2=far[10]*.53+9+4.4*max(0,vy)-69*e[1]+87*e[2]
        def hang(name,az,angle,side):
            _,p,q=bones[name]
            f.attached(name,yaw(az)@pitch(incline(q-p)-angle)@lean(-side))
        hang('cape1',sweep,-cap1,-4.6*vx+98*d[0])
        hang('cape2',far[0],-cap2,-7*vx+110*e[0])
        # Lift with the leading thigh and settle after the knee has fallen.
        # The invisible bones represent the cloth centre line.
        dy=near[6]-now[6];dx=near[5]-now[5];dz=near[7]-now[7]
        front=max(7,.52*now[8]+4,.34*now[8]+.55*near[8]+3-1.5*vy+72*dy+67*dz)
        rear=max(near[11]+6,.74*now[9]+5,near[11]*.65+.74*near[9]+10+2.6*vy-82*dy+80*dz)
        hang('skirtF',b*.55+near[1]*.45,front,-2.2*vx+55*dx)
        hang('skirtB',b*.43+near[1]*.57,-rear,-3.7*vx+80*dx)
