"""Solve the seated controls on the keeper skeleton. Distances in metres, angles in degrees."""
from keeper import *

def key(t,table):
    # Hermite segments. Each pose gives frame, value and the arriving/leaving
    # velocities. The two sides of the tangent are independent, in units/frame.
    if t<=table[0][0]:return table[0][1]
    for (a,x,_,m),(b,y,n,_) in zip(table,table[1:]):
        if t<=b:
            u=(t-a)/(b-a)
            return x+(y-x)*u*u*(3-2*u)+(b-a)*u*(1-u)*((1-u)*m-u*n)
    return table[-1][1]

air=[(2,0,0,0),(20,.41,.036,.036),(42,1,0,0),(51,.976,-.006,-.006),
     (77,.47,-.025,-.025),(114,-.19,0,0),(125,-.177,.002,.002),
     (145,-.065,.007,.007),(164,0,0,0)]
sink=[(39,0,0,0),(61,.14,.013,.013),(88,.74,.021,.021),
      (107,1,0,0),(121,.958,-.006,-.006),(144,.34,-.029,-.029),
      (162,-.016,0,0),(172,0,0,0)]
def pose(t=0):
    def breath(delay):return key(t-delay,air)
    def bow(delay):return key(t-delay,sink)
    d={}
    def at(n,r,p=None):
        if p is None:
            a=parent[n]
            p=d[a][0]+d[a][1]@(rest[n]-rest[a])
        d[n]=p,r
        return p
    def joint(n,r=None,p=None):
        return at(n,d[parent[n]][1] if r is None else r*S,p)

    # Sit bones fixed, small pelvic rock, lengthen the breastbone on the inhale.
    at('root',I,O)
    joint('hips',tilt(30-.48*breath(0)),v(0,.045,.106))
    joint('spine',tilt(-2.5+1.27*breath(2)-.45*bow(0)))
    joint('chest',tilt(-.9+1.92*breath(4)-.84*bow(2)))
    joint('neck',turn(-.58)@tilt(-23+1.65*breath(6)-8.9*bow(4)))
    joint('head',turn(-.85+.78*bow(6))@tilt(-33+1.24*breath(8)-9.6*bow(6))@bank(.9+.75*bow(6)))
    joint('belt')
    joint('back')
    joint('cape1',tilt(-4+1.6*breath(7)-.78*bow(5)))
    # Front and back skirt panels turn about the seat. Compress along each
    # panel's local thickness axis only. Leave the rear hem in floor contact.
    def fold(n,angle,depth,p):
        r=ref[n]
        joint(n,tilt(angle)@r@np.diag([1,1,depth])@r.T,p)
    fold('skirtF',88,.47,v(0,.015+.0009*breath(8),.207))
    fold('skirtB',96.69,.55,v(0,-.043,.0226))
    joint('cape2',tilt(87.86),v(0,-.139,.007))
    # Use the original grip registration in the package frame, including
    # the duster. The gloved hands bear against the two thighs at different rolls.
    load=v(0,.217+.0007*breath(12),.2969+.00021*breath(12))
    orient=turn(-4)@tilt(9.5-.084*breath(12))@bank(-8.5)
    for k,s in sides.items():
        U,E,H='arm'+k,'fore'+k,'hand'+k
        joint('shoulder'+k,turn((5-1.18*breath(6))*s)@bank(s*(5.7-2.9*breath(6)+.56*bow(4))))
        A=joint(U)
        delta,local=(v(.014,.001,-.0477),bank(24)) if s>0 else (O,I)
        W=load+orient@(v(.147*s,-.026,-.026)+delta)
        pole=v(((.526 if s<0 else .39)+.012*breath(8))*s,-1,-.5)
        elbow=ik(A,W,pole,.315*S,.267*S)
        for n,m,a in [(U,E,elbow-A),(E,H,W-elbow)]:
            r=along(stand[m][0]-stand[n][0],a)@stand[n][1]
            if n=='foreL':
                # The napkin is sewn to the forearm in this skin. Solve roll
                # about the ulna so its long corner just brushes the floor.
                cloth=(body.P[body.tags=='linen']-rest[n])@r.T
                lo,hi=30,54
                for _ in range(25):
                    roll=(lo+hi)*.5
                    if np.min(cloth@rot(a,roll)[2])+elbow[2]<.0014+.00054*breath(11):lo=roll
                    else:hi=roll
                r=rot(a,roll)@r
            at(n,r)
        at(H,orient@local@stand[H][1])
        joint('grip'+k);joint('fingers'+k)
        # Heel IK. Slightly different turnout on the two sides.
        U,E,F='leg'+k,'shin'+k,'foot'+k
        A=joint(U)
        foot=bank(s*(29+6*s))@turn(s*5)@tilt(78-2*s)
        off=(body.P[(body.W[:,names.index(F)]+body.W[:,names.index('toe'+k)])>.999]-rest[F])@foot.T*S
        target=v(s*(.115+.010*s),.881-.0008*s,-off[:,2].min()+.0003)
        knee=ik(A,target,v(s*.38,0,1),norm(rest[E]-rest[U])*S,norm(rest[F]-rest[E])*S)
        for n,m,b in [(U,E,knee-A),(E,F,target-knee)]:
            approx=bank(s*(22+5*s))@tilt(90)
            joint(n,along(approx@(rest[m]-rest[n]),b)@approx)
        joint(F,foot)
        joint('toe'+k)
    return d
