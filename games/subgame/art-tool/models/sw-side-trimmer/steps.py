"""Four contacts in 13.2 film frames, with timing in frames (30 fps).
The legacy rig's +X is the character's right. glTF X runs the other way.
"""
from motion import Pose, start, delta, names, bones
from rig import *

DURATION=13.2
ACTIONS={'scurries-left':-1,'scurries-right':1}
SPEED=2./30
def beats(d):
    # The left foot is set further back and has the shorter, skimming pickup.
    return (0.,3.20 if d<0 else 3.43,6.53,9.79 if d<0 else 9.96,DURATION)

def flights(k,d):
    T=beats(d)
    i=0 if sides[k]==d else 1
    return [(T[j]+.087,T[j+1]-.087) for j in [i,i+2]]

def foot(t,k,d):
    # Each lifting foot comes down exactly 440 mm further along in world space.
    s=sides[k]
    x=s*.085-d*SPEED*t
    y=-.049+s*.094
    z=0.; bend=bank=0.; turn=14*s
    for i,(a,b) in enumerate(flights(k,d)):
        if t>=b:x+=d*.44
        elif t>a:
            u=(t-a)/(b-a)
            w=.80*u**3*(10+u*(6*u-15))+.20*smooth(u)
            arc=16*u*u*(1-u)*(1-u)
            x+=d*.44*w
            h=(.076 if k=='R' else .061) + (.008 if i==0 else 0)
            z=h*arc*(1.+.50*(1.-arc))
            bend=arc*(3.5-10*(u-.5))
            bank=d*arc*(1.-22*(u-.5))
            y+=s*.017*arc
            turn+=s*arc*3
    return v(x,y,.071+z),yaw(turn)@pitch(bend)@lean(bank)

def pose(t,d):
    t=t%DURATION
    # Small lateral transfers at the hips. Counter-lean keeps the gaze steady.
    def drive(lag):
        return curve(t-lag,[(0,.00,0.),(1.82,-.008,-.8),
           (3.54,.001,.12),(5.12,.009,.8),(6.53,0,0),
           (8.32,-.008,-.8),(9.97,.001,.12),(11.57,.008,.8),
           (13.2,0,0)],DURATION)
    # One longer dip shared across both pairs of steps.
    def weight(lag):
        return curve(t-lag,[(0,.14),(1.28,.0),(4.7,.42),(7.99,1.),
                           (9.4,.88),(11.7,.38),(13.2,.14)],DURATION)[0]
    slide,tilt=drive(0)
    h=curve(t,[(0,.719),(1.7,.716),(3.5,.699),(6.4,.697),(9.6,.690),(10.1,.691),(12.3,.714),(13.2,.719)],DURATION)[0]
    f=Pose(v(-.004+d*slide,-.043,h),
         pitch(1+3*weight(0))@lean(d*(1.4+tilt)),
         pitch(1.5+5*weight(1))@lean(d*(3+2.6*weight(1)-1.5*tilt)),
         pitch(2.1+5*weight(2))@lean(d*(4.3+3.6*weight(2)-2.0*tilt)-1.0),
         pitch(-1+1.2*weight(3))@lean(6.+1.7*d),
         pitch(2.1+1.1*weight(4))@lean(15-2*weight(4)))
    for k,s in sides.items():
        a,r=foot(t,k,d)
        f.leg(k,a,r,yaw(15*s)@Y)
        # The rear elbow gathers up. The hanging hinges follow a beat later.
        sh=weight(3)
        elbow=weight(4+.5*s)
        wrist=weight(5+.5*s)
        lead=s*d
        reach=4.-1.7*s+sh*4.+lead*.8
        rise=-1+3*s+4*sh-lead*3.0
        goal=v((.238+.004*s-.006*wrist)*s+.004*d,
               .352+.009*s-.014*wrist-.007*lead,.729+.009*s+.068*wrist-.018*lead)
        pole=v(.74*s,.30+.02*lead-.21*elbow,1.22-.10*elbow)
        f.arm(k,goal,pole,v(s*(.361-.038*wrist-.008*lead+.014*s),.1,-1),
              yaw(-s*13)@X+Z*(.15*s),0.,reach,rise)
    return f
