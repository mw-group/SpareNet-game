"""Stations in frames at 30 Hz. Walk travels in place for a 2.4 m/s controller."""
from rig import *
lengths={'idle':96,'walk':48}
# The moving centre is the ankle tie. Each higher control trails it.
hang=[
 (0,-.015,-.509,.936, 1,-1), (13,.062,-.486,.899,-4,-3),
 (34,.119,-.542,.975,-6,1),(43,.099,-.567,.991,-2,4),
 (65,-.094,-.496,.912,6,-3),(78,-.103,-.475,.904,5,-4),
 (88,-.076,-.492,.927,3,-2),(96,-.015,-.509,.936,1,-1)]
tow=[
 (0,-.052,-.108,.968,3,-1),(9,-.066,-.063,1.025,5,2),
 (17,-.002,-.015,1.046,2,6),(25,.064,-.044,.948,-4,0),
 (31,.072,-.133,.908,-6,-3),(36,.053,-.135,.936,-3,-1),
 (42,.002,-.111,.955,1,1),(48,-.052,-.108,.968,3,-1)]
hop=[
 (0,0,0,1.2),(6,-.034,0,5),(12,-.05,0,9),(16,-.012,0,10),(20,.025,.083,-4),
 (23,.041,.10,-9),(26,.035,.083,-14),(30,.01,0,-20),
 (32,-.018,0,4),(35,-.026,0,2),(38,-.025,0,-3),(43,-.014,0,0),(48,0,0,1.2)]
def motion(name,t,sole):
    f=Pose();walk=name=='walk'
    path=tow if walk else hang
    def wave(delay):
        x,y,z,bank,up=curve(t-delay,path)
        return x*10,bank,up
    ax,ay,az,_,_=curve(t,path)
    a=v(ax,ay if walk else ay+.04,az)
    x,b,u=wave(2)
    # The hips and ribcage both pendulate about the tied ankles.
    lean=46+u*.95 if walk else 37+u*.75
    distance=(.827 if walk else .765)+.001*u
    h=a+v(.038*x,distance*sin(radians(lean)),distance*cos(radians(lean)))
    hip=pitch(lean-(5 if walk else 16))@roll(-b*.48)
    x1,b1,u1=wave(5);x2,b2,u2=wave(8);x3,b3,u3=wave(10);x4,b4,u4=wave(13)
    spine=roll(-b1*.78)@pitch((54 if walk else 28)+1.23*u1)@yaw(b1*.54)
    chest=roll(-b2)@pitch((64 if walk else 38)+1.4*u2)@yaw(1.22*b2)
    neck=roll(-b3)@pitch((48 if walk else 21)+u3)@yaw(b3)
    head=roll(-7-b4*.92)@yaw(-4+b4*1.6)@pitch((24 if walk else 10)+u4*2.3)
    f.trunk(h,hip,spine,chest,neck,head)
    f.legs(a,Y,pitch(6+u1*1.8 if walk else u1*1.5))
    for k,s in sides.items():
        start=f.point('chest',bones['arm'+k][1])
        delay=2 if s==1 else 0
        x5,b5,u5=wave(11+delay);x6,b6,u6=wave(14+delay)
        x7,b7,u7=wave(17+delay);x8,b8,u8=wave(20+delay)
        if walk:
            delta=v(s*(.101+.028*s*x6),.635+.011*s-.005*u5,-.119+.058*s-.021*u6)
            hand=yaw(-8*s+b7)@pitch(-34+8*s+2*u7)
            curl=17+3*u8+5*x8*s
            raise_arm=7
        else:
            delta=v(s*(.155+.034*s*x6),.502+.018*s-.008*u5,-.279+.058*s-.016*u6)
            hand=yaw(-4*s+b7)@pitch(-10+10*s+3*u7)
            curl=28+6*u8+5*x8*s
            raise_arm=4
        f.reach(k,start+delta,v(.27*s,-.58,-1),hand,curl,raise_arm,7+u5*.45)
    x5,b5,u5=wave(16);x6,b6,u6=wave(20)
    f.follow(yaw(2*b5)@pitch((-6 if walk else 0)-u5*1.6)@roll(3*x5),
             yaw(1.9*b6)@pitch(-2.6*u6)@roll(7*x6),
             pitch((-26 if walk else -12)+2.1*u1)@yaw(1.8*b1),
             pitch(3*u2+3)@yaw(2*b2))
    if walk:
        shift,jump,rock=curve(t,hop)
        R=roll(-3*x)@pitch(rock)
        point=v(.016*b/5,-.6+shift,0)
        slack=.087+.012*(1-u1)
    else:
        jump=0;R=roll(2*x1)@pitch(.49*u1)
        point=v(.009*x1,0,0)
        slack=.078-.008*u1
    point[2]=-((sole-Z*.222)@R.T)[:,2].min()+jump
    f.anchor(point,R,slack)
    return f

def trial(n,sole):
    """Five stress controls. Angles are from vertical, in profile."""
    f=Pose()
    # shin, thigh, pelvis, waist, ribcage, neck, skull
    settings=[(24,16,16,14,12,5,-2),(45,20,23,-7,-37,-48,-56),
              (90,89,90,90,90,89,87),(6,5,12,20,20,15,4),(12,-84,-47,-10,40,75,98)]
    shin,leg,hip,sp,ch,neck,head=settings[n]
    a=v(0,-.24,.965)
    if n==2:a=v(0,-.117,1.12)
    if n==4:a=v(0,.07,1.055)
    h=a+.419*(pitch(shin)+pitch(leg))@Z
    f.trunk(h,pitch(hip),pitch(sp),pitch(ch),pitch(neck),pitch(head))
    f.legs(a,pitch(.5*(leg+shin))@Y,pitch(max(0,shin-25)))
    for k,s in sides.items():
        start=f.point('chest',bones['arm'+k][1])
        delta=[(.206,.302,.754),(.57,.139,-.228),(.213,.637,-.105),(.443,.215,-.399),(.096,.529,-.258)][n]
        hand=[-122,5,-39,-2,-2][n]
        f.reach(k,start+v(delta[0]*s,*delta[1:]),v(.34*s,-.77,-.68),pitch(hand),[2,20,8,18,32][n],[38,7,26,5,8][n],0)
    f.follow(pitch([-10,16,-10,0,-9][n]),I,pitch([-19,-18,-19,-14,26][n]),I)
    f.anchor(Z*.222,I,.105)
    return f
