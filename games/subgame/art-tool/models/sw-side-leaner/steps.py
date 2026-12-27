"""Side-step control poses for the Leaner. Time is in 30 Hz frames.
Write lateral positions in the exported +X direction. Pose.step, Pose.core
and Pose.hang use the original anatomical axes, so negate X on entry."""
from math import pi, sin, cos, radians, degrees, atan, tan
from glb import motion
from functools import lru_cache
import numpy as np
from support import v,Y,curve,smooth,yaw,pitch,lean
N=42
# lead, direction, phase at cut, lead and trailing ankle X (direction-relative)
# at release, lead down, trail up, trail down
score={'walk-left': ('L',1,33,.099,-.202,18,20,40),
       'walk-right':('R',-1,41,.152,-.183,18,20,39)}
def swingtime(name,k,t):
    lead,d,phase,a,b,catch,release,close=score[name]
    s=(t+phase)%N
    return (s,catch) if k==lead else ((s-release)%N,close-release)
def step(f,name,t,k):
    lead,d,phase,a,b,catch,release,close=score[name]
    s=(t+phase)%N
    top=(k==lead)
    span,duration=swingtime(name,k,t)
    u=min(span/duration,1.)
    # The five control values are lift at the ankle, fore/aft arc,
    # sole pitch, lateral bank and toe flex relative to the instep.
    if top:
        height,fore,angle,bank,claw=curve(u,[
            (0,0,0,0,0,0),(.12,.028,.002,2.,-.9,-1),
            (.36,.104,.047,13.,-6,-6),(.56,.131,.062,6.,-8,-2),
            (.82,.065,.027,-7.,-5,2),(.935,.017,.004,-2.,-1,1),(1,0,0,0,0,0)])
    else:
        height,fore,angle,bank,claw=curve(u,[
            (0,0,0,0,0,0),(.14,.036,-.003,4.,1,-3),
            (.36,.082,-.021,10.,6,-6),(.63,.085,-.021,7.,7,-3),
            (.84,.055,-.013,0,4,1),(.94,.013,-.002,-1,1,.7),(1,0,0,0,0,0)])
    # Delay horizontal sweep until the sole has left the floor.
    u1=max(0.,min(1.,(u-.045)/.91))
    w=u1**3*(10-15*u1+6*u1*u1)
    x=(a if top else b-release*.02)-.02*span+.84*w
    side=motion.sides[k]
    if k=='L':
        y=.173+fore*.7; turn=-6-4*sin(pi*u)**2
        height*=.88;angle*=.86
    else:
        y=-.108+fore; turn=8+6*sin(pi*u)**2
    if not top:
        height-=.011*sin(pi*u)**4
        angle*=.79
        if k=='R':
            # Let the wrapped leg skim in, almost flat, at the gather.
            height,angle,bank,claw,fore=curve(u,[
                (0,0,0,0,0,0),(.15,.036,2,1,-1,-.005),(.39,.062,5,3,-3,-.012),
                (.67,.049,2,3,-1,-.009),(.86,.037,0,1,1,-.003),(1,0,0,0,0,0)])
            y=-.113+fore
    aim=v(-d*x,y,.101+height)
    spread=(8 if k=='L' else 6) + (5*sin(pi*u)**2 if k=='L' and not top else 0)
    P=f.limb('leg'+k,'shin'+k,aim,yaw(turn+side*spread)@Y,True)
    foot=yaw(turn)@lean(d*bank)@pitch(angle)
    f.d['foot'+k]=P,foot
    f.attach('toe'+k,foot@pitch(claw))

# Control accents on the pelvis. Lateral distance along travel, depth,
# height, hip drop, trunk drop, forward compression, counterweight.
left=[
 (0,.007,.062,.854,2,17,.11),
 (5,-.076,.023,.856,-2,25,.03),
 (10,-.063,.012,.824,0,30,.16),
 (15,-.020,.015,.755,3,31,.51),
 (18,-.006,.023,.738,5,28,.91),
 (21,.002,.033,.710,5,24,1.04),
 (24,.017,.047,.723,5,17,.87),
 (29,.099,.075,.797,7,15,.52),
 (33,.153,.101,.856,6,14,.17),
 (36,.126,.103,.860,5,13,.06),
 (42,.007,.062,.854,2,17,.11)]
right=[
 (0,-.156,.109,.850,5,6,.06),
 (4,-.130,.089,.854,2,-12,.17),
 (9,-.076,.054,.822,-1,-24,.39),
 (14,-.002,.022,.748,-3,-28,.67),
 (17,.011,.011,.730,-3,-26,.94),
 (21,.018,.004,.708,-2,-21,1.05),
 (24,.036,.000,.735,-1,-19,.75),
 (29,.080,.009,.810,0,-11,.38),
 (33,.052,.058,.847,2,1,.14),
 (38,-.092,.096,.850,5,15,.01),
 (42,-.156,.109,.850,5,6,.06)]
def front(cant,down,offset=0):
    # Counterturn the pitch/cant coupling. Keep the breast on the hero.
    return (-degrees(atan(tan(radians(cant))*sin(radians(down))))+offset,down,cant)
brace=[
 [(0,.10),(5,.53),(11,1),(19,.84),(24,.68),(31,.05),(36,0),(42,.10)],
 [(0,.14),(6,.71),(12,1),(19,.90),(24,.82),(31,.41),(37,.03),(39,.02),(42,.14)]]

@lru_cache(None)
def ease(strength):
    # Ease predominantly the small radii of curvature in the controls,
    # sharing the change in velocity with neighbouring frames at the cut.
    a=np.eye(N)
    D=np.roll(a,1,0)+np.roll(a,-1,0)-2*a
    W=np.linalg.inv(a+strength*(D.T@D))
    g=W@D[0]
    return W-np.outer(g,g)/(g@D[0])

@lru_cache(None)
def controls(name,delay,arms):
    lead,d,phase,*_=score[name]
    keys=brace[int(d<0)] if arms else (left if d>0 else right)
    q=np.array([curve(i+phase-delay,keys,N) for i in range(N)])
    return ease(2.2 if d>0 else 4.)@q

def pose(name,t):
    f=motion.Pose()
    lead,d,phase,*_=score[name]
    s=(t+phase)%N
    def q(delay):return controls(name,delay,False)[t%N]
    def reach(delay):return controls(name,delay,True)[t%N,0]
    x,y,z,h,c,b=q(0)
    m,l=q(2)[4:6];a,k=q(4)[4:6];r,p=q(5)[4:6];e,g=q(7)[4:6]
    f.core(v(-x*d,y,z),front(h,5+4*b,-2),
           front(m,12+5*l,-1),front(a+1,14+6*k,-1),
           front(.75*a+.25*r+10,23+6*p),front(.68*a+.21*e+2,9+2*g,1))
    f.attach('shirt',motion.attitude(*front(.34*q(6)[4]+.66*q(4)[3],8+3*q(6)[5],-1)))
    for side in 'LR':
        step(f,name,t,side)
        # Left sleeve hangs heavily from a high shoulder. The bare right
        # shoulder and crooked arm reach out independently for balance.
        heavy=side=='L'
        if d>0:
            # Brace on an imaginary wall, then let the fingers fall past the knee.
            sh,el,wr,tip=[reach(j) for j in (0,2,4,7)]
            if heavy:
                f.hang('L',v(-.116-.248*el,.016+.155*wr,-.548+.191*el),
                        -4+9*sh,6+10*sh,-5-25*wr,2-14*tip,.49)
            else:
                f.hang('R',v(.301+.070*el,.084-.21*wr,-.455+.138*el),
                        5-14*sh,2+6*sh,12+19*wr,6+17*tip,1.1)
        else:
            sh,el,wr,tip=[reach(j) for j in (0,1,3,6)]
            if heavy:
                f.hang('L',v(-.115-.311*el,.014-.107*wr,-.548+.212*el),
                       -4-12*sh,6-1*sh,-5-22*wr,2-5*tip,.61)
            else:
                f.hang('R',v(.298+.008*el,.081+.205*wr,-.453+.119*el),
                       5+10*sh,2+8*sh,12-23*wr,6-14*tip,.86)
    return f
