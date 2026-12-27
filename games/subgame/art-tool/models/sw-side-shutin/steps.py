"""World targets on the studio floor. All authored travel is subtracted
before solving the two leg chains. +X leads left, -Y is straight ahead."""
from control import Pose,S,X,Y,rx,ry,rz,v,sin,pi,rest,bones
from rig import curve

END=39
# Flying intervals. Other intervals, including shared support, are locked.
FLIGHTS={
 'walk-left':{'L':[(0,10.0,.615),(20.5,29.5,.555)],'R':[(10.75,19.5,.615),(30.25,38,.555)]},
 'walk-right':{'R':[(0,9,.555),(18.5,28.5,.615)],'L':[(9.75,17.5,.555),(29.25,38,.615)]},
 'walk':{'L':[(-8.75,10.5,1.56)],'R':[(10.75,30.,1.56)]}
}
# Start on the weight change, close to idle, just as the toe releases.
PHASE={'walk-left':.50,'walk-right':.25,'walk':0}
def stride(name):
    return X*.03 if name=='walk-left' else -X*.03 if name=='walk-right' else -Y*.04
def flying(name,k,t):
    return any(0<(t+PHASE[name]-a)%END<b-a for a,b,_ in FLIGHTS[name][k])
def action(name,t):
    if name=='walk':return advance(t%END)
    return sidle(name,(t+PHASE[name])%END,1 if name=='walk-left' else -1)

def sidle(name,t,d):
    f=Pose()
    # The short gather loads the right stocking. The first push left is the broader one.
    first=20.5 if d>0 else 18.5
    def weight(lag):
        # Smooth shoulder-to-shoulder roll. The two pushes last different
        # lengths. Endpoints here are the hanging extremes, not footfalls.
        return curve(t-lag,[
          (4.45,-1.0 if d>0 else -.77),(first*.735,1.03 if d>0 else .83),
          (first+4.2,-.74 if d>0 else -1.05),
          (39-(39-first)*.27,.84 if d>0 else 1.04),
          (43.45,-1.0 if d>0 else -.77)],39)[0]
    if d==1:
        zkeys=[(0,.49),(5,.536),(9,.494),(11.3,.458),(16,.52),(20.5,.483),(25,.511),(30.5,.464),(35,.502),(39,.49)]
        door=[(-2,6.3),(5,7.8),(11.5,16),(16,15.3),(22.5,8),(27,6.8),(31.5,8.3),(37,6.3)]
    else:
        zkeys=[(0,.492),(3.5,.504),(10.25,.473),(15,.513),(18.5,.49),(23,.544),(29.5,.461),(34.75,.531),(39,.492)]
        door=[(0,7.1),(4,6.3),(12,9.4),(18.5,7.9),(25,12.4),(30,17.1),(33,16.2),(39,7.1)]
    z=curve(t,zkeys,39)[0]
    gap=curve(t,door,39)[0]
    x=.069*d*weight(0)-.009
    lean=5.4*d*weight(1.4)-.55
    tip=3.45-.91*d*weight(3.0)
    f.lift(v(x,-.004-.009*d*weight(.9),z),ry(lean)@rx(tip),gap)
    f.put('clothes',ry(-.52*d*weight(5)))
    f.put('spine',ry(-.48*d*weight(3.1)))
    f.put('chest',ry(.57*d*weight(4.6)))
    f.put('neck',ry(-1.25*d*weight(5.7))@rx(-1.1))
    f.put('head',ry(-2.3-2.1*d*weight(7.2))@rz(-2+.8*weight(8)))
    f.grip(gap)
    f.put('armR',ry(.48*d*weight(5.3)))
    f.put('foreR',ry(-.39*d*weight(6.4)))
    f.put('handR',rx(1.15*d*weight(8.1)))
    for k,s in S.items():
        lead=d==s
        x0=s*.166
        y0=.041*s
        dx,lift,pitch,roll,yaw=0,0,0,0,0
        for start,end,span in FLIGHTS[name][k]:
            if t>=end:
                dx+=span
            elif t>start:
                u=(t-start)/(end-start)
                # Let the slipper reach before its apex. The gathering
                # foot hangs behind for longer. Both have a quiet toe-off.
                q=u+(.07 if lead else -.085)*u*(1-u)
                pct=q**3*(10+q*(-15+6*q))
                h=4*u*(1-u)
                arch=h*h/(.13+.87*h)
                lift=arch*(.095 if lead else .085)*(1+.18*(.5-u))
                roll=h*h*(-9 if lead else 7)
                pitch=h*h*((.53-u)*15 if lead else (1-u)*6)
                yaw=h*h*(11*u if lead else -8*(1-u))
                dx+=span*pct
                y0+=(-.031 if lead else .036)*h*h
                if k=='R':lift*=.89;pitch*=.8
        goal=v(x0+d*(dx-.03*t),y0,.11535+lift)
        f.leg(k,goal,rz(s*4+d*yaw)@ry(d*roll)@rx(pitch),pole=v(s*.19,-1,0),drop=.004)
    return f

def advance(t):
    # Enter on the passing pose, right sole supporting, like the lean of idle.
    t=(t+28.25)%39.
    f=Pose()
    def rock(lag):
        return curve(t-lag,[(0,.115),(4,.715),(10,1),(15,.74),(19.5,-.115),(23.5,-.67),(29.5,-.83),(34.5,-.69),(39,.115)],39)[0]
    z,tip=curve(t,[(0,.433,3.1),(2.5,.45,5),(8,.494,2.7),(12,.513,1.8),(16,.478,3),(19.5,.433,3.1)],19.5)
    turn=curve(t,[(0,-6.45),(3.8,-7.3),(11,.4),(19.5,6.2),(22,6.7),(28.5,.95),(33,-3.8),(39,-6.45)],39)[0]
    gap=7.55+.69*rock(6)
    settle=curve(t,[(0,.009),(10,0),(18,.014),(23.5,.023),(29,.048),(34,.033),(39,.009)],39)[0]
    f.lift(v(.055*rock(0),.002,z+.089-settle),rz(turn)@ry(4.97*rock(2)+.57*settle/.048)@rx(tip),gap)
    f.put('clothes',ry(-.52*rock(5)))
    f.put('spine',ry(-.51*rock(3)))
    f.put('chest',ry(.63*rock(5)))
    f.put('neck',ry(-1.01*rock(7)))
    f.put('head',ry(-2-1.8*rock(9))@rz(-2+.57*rock(10)))
    f.grip(gap)
    f.put('armR',ry(.48*rock(6)))
    f.put('foreR',ry(-.39*rock(7.6)))
    f.put('handR',rx(1.15*rock(9)))
    for k,s in S.items():
        u=(t-(19.5 if k=='R' else 0))%39
        # a quarter frame of double support. Center stance about the ankle line.
        u=(u+.25)%39
        if u<=19.75:
            y,z,p,w=.04*(u-9.875),.11535,0,.205
        else:
            wide=.244 if k=='L' else .255
            y,z,p,w=curve(u,[(19.75,.395,.11535,0,.205),(21.32,.437,.175,5.5,.212),
              (24.35,.369,.223,14.5,wide-.012),(28,.09,.219,12,wide),
              (31.5,-.189,.192,-4,wide-.008),(35.3,-.367,.184,-12.5,.219),
              (37.7,-.421,.157,-7,.206),(39,-.395,.11535,0,.205)],
              tangents={0:([.04,0,0,0],[.04,.014,0,0]),7:([.04,-.012,1.5,0],[.04,0,0,0])})
        swingLift=curve(u,[(0,0),(15,0),(18.8,.012),(19.75,.013),(22.6,.031),(25.8,.055),(28,.035),(31.5,0),(39,0)],39)[0]
        # Compress one pass slightly into the idle crouch.
        if k=='L' and 24.35<u<31.5:
            r=sin(pi*(u-24.35)/(31.5-24.35))**2
            z-=.016*r
            p-=2.25*r
        f.leg(k,v(s*w,y,z),rz(6*s)@rx(p),drop=.089-swingLift-settle)
    return f
