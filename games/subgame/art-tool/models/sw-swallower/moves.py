"""Animation in frames at 30 fps. The origin never travels. Hands and ankles
are world-space IK targets. The chest can move under planted contact points."""
from rig import *

clips={'idle':120,'walk':54,'float':108}

def reach(f,k,rot=I,bend=0,wave=I,lift=0,forward=0,flap=I,curl=(0,0,0),offset=O):
    """Place a wrist relative to the rotating collar; positive bend draws it in."""
    s=sides[k]
    a='arm'+k
    f.follow('shoulder'+k,f.r['chest']@yaw(-s*forward)@roll(-s*lift))
    f.follow(a)
    upper,fore=axis(a),axis('fore'+k)
    ray=unit(upper+fore)
    pole=unit(upper-ray*(ray@upper))
    target=f.pos[a]+rot@(upper+fore-ray*bend)+offset
    f.arm(k,target,rot@pole,rot@wave,lift,forward,flap,curl)

def idle(t):
    p=2*pi*t/120
    breath=sin(p-.29)+.161*sin(p*2-.84)
    f=Pose().body(v(.029*sin(p),.018*breath,-.029+.019*breath),
        yaw(1.26*sin(p)),pitch(-1.98*breath),yaw(-2.87*sin(p+.43))@pitch(-2.9*breath),
        yaw(-3.7*sin(p-.54))@pitch(2.1+2.58*sin(p-.94)),jaw=.88*(1+sin(p)))
    swell=sin(p-.884)+.21*sin(2*p-1.6)
    f.gut(pitch(-1.06*swell)@yaw(-.91*sin(p-.43)),pitch(-1.35*sin(p-1.3)),roll(1.21*sin(p-1.43)),
          (1+.021*swell,1+.018*sin(p-1.36),1+.013*sin(p-2.13)))
    for k,s in sides.items():
        f.leg(k,pivot('foot'+k))
        beat=(1+cos(3*p+s*.84))**3/8
        count=beat*(.58+.42*cos(p-s*.72))
        reach(f,k,roll(-s*(2+1.43*sin(p-.75)))@pitch(-2.2+1.46*sin(p-.4)),.016+.008*cos(p),
              pitch(s*2.55*sin(p-1.03))@roll(2*s),curl=(18*count,19*count+3,14*beat))
    return f

def walk(t):
    # A clocked 1.53 m step. During contact the target has zero lateral or
    # vertical velocity and dy/dt = +1.7 m/s in Blender space.
    p=t*2*pi/54
    shift=sin(p)
    hip=yaw(-18.4*cos(p))@roll(2.42*shift)
    chest=yaw(7.6*cos(p-.27))@roll(-3.6*sin(p-.46))@pitch(1.48*cos(2*p-.5))
    f=Pose().body(v(.129*shift,.012*sin(2*p),-.091-.066*cos(2*p-.464)),
        hip,yaw(-4.4*cos(p)),chest,yaw(2.76*cos(p-.34))@roll(-1.29*shift)@pitch(1.8+1.02*cos(2*p-.85)))
    # Counter the twist of the pelvic girdle. Secondary roll peaks after contact.
    f.gut(hip.T@yaw(4.8*sin(p-.57))@roll(4.81*sin(p-.59))@pitch(-6.56-1.97*cos(2*p-.64)),
          roll(3.68*sin(p-1.06))@pitch(1.43*cos(2*p-1.28)),roll(3.98*sin(p-1.58)))
    for k,s in sides.items():
        a=(t+(0 if s==1 else 27))%54
        q=max(0,(a-27)/27)
        y=.01-.765+a*(1.7/30)-3.06*(q*q*(3-2*q))
        h=sin(q*pi)**2
        ankle=v(s*(.84+.087*h),y,.235+.202*h)
        f.leg(k,ankle,pitch(-6*sin(2*pi*q)*sin(q*pi)),v(s*.59,-1,0))
        reach(f,k,roll(-s*(10.7+1.71*sin(2*p)))@pitch(8.61*s*cos(p-.31)-4),.039,
              pitch(-4*s*sin(p-.32)),lift=3+1.83*s*sin(p),forward=-2.68*s*cos(p),
              curl=(3,8+5*s*cos(p),6))
    return f

def afloat(t):
    p=t*2*pi/108
    offset=v(.096*sin(p),.076*cos(p),.422+.049*sin(p))
    hub=yaw(5*sin(p))@pitch(-3+2*cos(p))
    chest=yaw(-6.4*sin(p-.43))@pitch(-4-3*cos(p))@roll(4.3*sin(p))
    f=Pose().body(offset,hub,pitch(-4)@roll(2*sin(p)),chest,
        pitch(1+2*sin(p-.3))@yaw(-4.1*sin(p-1.02)),jaw=1.09+sin(p))
    f.gut(tails=(pitch(6*sin(p-1.2))@roll(7*cos(p)),pitch(10*sin(p-1.96))@roll(12*cos(p-1.23))))
    for k,s in sides.items():
        a=4.6*s*sin(p-.53)
        ankle=pivot('foot'+k)+offset+v(s*.04,.092+.105*sin(p-.46+s*1.11),.044+.025*sin(p+s*1.9))
        f.leg(k,ankle,pitch(21+a)@roll(s*8))
        reach(f,k,roll(-s*(18+7*sin(p-.52)))@pitch(-2+6*sin(p+s*.68)),
              .042-.022*sin(p),roll(s*(15+7*cos(p-.76)))@pitch(11*sin(p+s)),lift=5+2*cos(p),
              flap=roll(s*(8+7*sin(p-1.87)))@pitch(10*sin(p-1.18)),curl=(3+7*sin(p),4+6*sin(p-.64),3+5*sin(p-.98)))
    return f

def sample(name,frame):
    return {'idle':idle,'walk':walk,'float':afloat}[name](frame%clips[name])

def test_pose(name):
    # These are rig tests, deliberately not additional exported clips.
    if name=='flight':
        f=Pose().body()
        for k,s in sides.items():
            reach(f,k,roll(-s*151),lift=39,flap=roll(-s*7))
            f.leg(k,pivot('foot'+k),pitch(41))
        return f
    if name=='spindle':
        f=Pose().body(spine=yaw(18),chest=yaw(30),head=yaw(30)@pitch(3))
        for k,s in sides.items():
            reach(f,k,yaw(31)@roll(-s*154)@pitch(-5),.012,roll(s*14),lift=35,forward=0,flap=roll(s*2)@pitch(2),curl=(3,14,16))
            f.leg(k,v(s*.252,.078,.326),pitch(63),v(-s*.47,-1,0))
        f.gut(tails=(yaw(-8),yaw(-17)))
        return f
    if name=='lift':
        f=Pose().body(v(-.134,.015,-.064),roll(-2),roll(-3),roll(-6))
        f.leg('L',v(1.326,-.136,.65),pitch(13),v(.78,-1.,0))
        f.leg('R',pivot('footR'))
        for k,s in sides.items():reach(f,k,roll(-s*25),lift=11)
        return f
    if name=='raise':
        f=Pose().body(v(0,-.12,-.046),pitch(-5),pitch(-18),pitch(-29),pitch(-28))
        for k,s in sides.items():
            reach(f,k,roll(-s*154)@pitch(5),lift=37,forward=1)
            f.leg(k,pivot('foot'+k))
        return f
    if name=='floor':
        f=Pose().body(v(0,.032,-.288),pitch(-7),pitch(5),pitch(14),pitch(-6))
        f.gut(pitch(18.1))
        f.follow("apron",pitch(3))
        for k,s in sides.items():
            reach(f,k,roll(-s*49)@pitch(-65),lift=16,forward=14)
            f.leg(k,pivot('foot'+k),pole=v(.68*s,-1,0))
        return f
    f=Pose()
    for k,s in sides.items():reach(f,k,roll(-s*64.93)@pitch(-6),lift=25)
    return f

def skin(P,W,pose):
    return np.einsum('nij,nj->ni',np.einsum('nb,bij->nij',W,pose.matrices()),np.column_stack((P,np.ones(len(P)))))
