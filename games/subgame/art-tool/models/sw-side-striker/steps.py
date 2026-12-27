"""Direction in the atelier frame. R is positive, L is negative."""
from rigmath import *
clips={'trudge-left':-1,'trudge-right':1}
def shoe(p,k,d,u,stroke):
    s=sides[k];lead=s==d
    a=0 if lead else (9.75 if d>0 else 8.75)
    b=(9.15 if d>0 else 8.15) if lead else 17.55
    # Linear in-place stance, single monotone advance in the game frame.
    r=min(1,max(0,(u-a)/(b-a)))
    h=sin(pi*r)**1.55
    arc=h*(1+.10*sin(2*pi*(r-.10)))
    step=.4*smooth(r)+.6*r**3*(10-15*r+6*r*r)
    x=s*.151+d*((.60+stroke)*step-u/30-.5*stroke)
    y=(-.106 if s>0 else .111)+(.019 if s>0 else -.025)*arc
    z=(.054 if s>0 else .078)*arc*(1+stroke*1.5)
    turn=(14 if s>0 else -10)+s*4*arc
    tilt=5*h*cos(pi*r+.2)
    roll=d*6*h*cos(pi*r-.1)
    R=yaw(turn)@pitch(tilt)@lean(roll)
    pole=yaw(turn*.6+13*s)@Y
    p.leg(k,v(x,y,.097+z),R,pole)
def pose(name,t):
    d=clips[name]
    p=Pose()
    t=(t+1.5)%36
    u=t%18
    def cycle(keys,lag=0,T=18):
        return curve(t-lag,keys,T)
    def weight(lag):
        return cycle([(0,0),(4.6,-1),(9,-.2),(13.8,1),(18,0)],lag)[0]
    def drop(lag):
        return cycle([(0,0),(3,.19),(7,.68),(10.25,1),(13.25,.65),(16.8,.05),(18,0)],lag)[0]
    def long(lag):
        return cycle([(0,-.78),(3,-1),(14,.58),(19.5,1),(28,-.05),(36,-.78)],lag,36)[0]
    hipx=.042*d*weight(-.85 if d<0 else 0)+.004
    hipz=.894-.077*drop(-.95 if d<0 else 0)-.004*long(0)
    if d<0:hipz-=cycle([(0,0),(4,.005),(7,.010),(11,.006),(17,0),(36,0)],0,36)[0]
    hipy=-.029-.015*drop(0)
    bank=d*3.6*weight(2.9)+1.5
    p.body(v(hipx,hipy,hipz),3.5+3*drop(0),6.4+4*drop(1.2),8+4*drop(2.8),
        14+1.5*drop(4.2),-2.-d*1.4*weight(0),-2.+1.6*d*weight(2),-3*d*weight(0),3,-24-3.5*drop(1)-4.5*weight(2)*d,bank)
    for k in sides:shoe(p,k,d,u,.024 if t<18 else -.024)
    # Independent arc of the head below the paired grip.
    a,C=p['chest']
    g=a+C@v(-.059,.456,.12)+v(.015*d*(weight(4)-weight(1)),.006*drop(5),.025*(drop(2)-drop(5))-.008*long(5))
    # Drive the long end of the shaft in an arc, countering some of
    # the movement of the wrists. A beat is nine frames per footfall.
    enter=(.5+.5*cos((t-1.5)*tau/36))**2.5
    g+=enter*v(.011 if d<0 else -.005,.042 if d<0 else .046,.022)
    # Allow for the slow whole-cycle arc of the load in both directions.
    # Offsets put the lateral weight-transfer harmonic 4.5 frames behind the pelvis.
    elevation=73+2.2*long(7)-4.4*enter
    if d>0:
        hx=.625+.046*weight(5.107)+.029*long(-1)-.095*enter
        reach_x=(hx-g[0])/1.11
        A=degrees(asin(reach_x/sin(radians(elevation))))
    else:
        A=cycle([(0,32),(1,31.8),(8.5,40),(14.5,37),(20,38.5),
                 (27,47.5),(31,42),(36,32)],.327,36)[0]-1.2*enter
    R=lean(-A)@pitch(elevation)
    T=R@Y
    D=R@lean(-5-3*long(9))@-Z
    p.paired=True
    slide=.162+(.012 if d<0 else .005)*enter
    for k,s in sides.items():
        reach=(26 if s>0 else 29)+1.5*drop(3.4)+1.1*s*weight(3.5)*d
        reach-=enter*(2.6 if s>0 else .65)
        rise=(8 if s>0 else 1)+1.6*weight(3.5)*s*d+enter*(1.9 if s>0 else .6)
        pole=v(s*1.66,-.05+.06*weight(4.5)*s*d,
               (-.32 if s>0 else .06)-.08*drop(4.5)-enter*(.30+.07*s*d))
        p.arm(k,g+(slide*T if s<0 else O),-T,pole,reach,rise,D)
    return p
