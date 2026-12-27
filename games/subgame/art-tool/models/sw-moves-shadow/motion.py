"""Five pantomimes. Frame time, metres, right/forward/up in the rig."""
from asset import *
from moves import torso,base_hip,base_ch
clothbones()
duration={'asks':138,'asks-on':90,'goes-down':96,'waits':150,'lifts':156}
start=moves.ready(0)
def clampcurve(t,keys):
    return curve(t,[(keys[0][0]-2,*keys[0][1:]),*keys,(keys[-1][0]+2,*keys[-1][1:])])
def ramp(t,a,b):return smooth((t-a)/(b-a))
def wave(t,a,b,c):return ramp(t,a,b)*ramp(t,c,b)
def foot(f,k,target,pole=None,land=True):
    x,y,turn,tilt,h=target[:5]
    roll=target[5] if len(target)>5 else 0
    # hinge about heel, toe or outer edge of sole
    rot=yaw(turn)@pitch(tilt)@lean(roll)
    pivot=v(0,.19 if tilt>0 else -.059,-.08)
    ankle=v(x,y,.08+h+.010*ramp(tilt,34,73))+yaw(turn)@pivot-rot@pivot
    if pole is None:pole=yaw(.46*turn+.54*(21*sides[k]))@Y
    f.leg(k,ankle,rot,pole,land)
rfoot=(.157,-.25,49,0,0)
lfoot=(-.157,.20,-6,0,0)
rp=v(.87,-.93,-.16);lp=v(-1,-.45,-.96)
def handframe(k):
    return (start.rot('hand'+k)@rest['hand'+k][1])[:,:2].T
rh,rd=handframe('R');lh,ld=handframe('L')
def arm(f,k,g,H,D,pole,reach=0,lift=0,op=1,curl=16):
    # Keep the hand's long axis and thumb axis independent of elbow flexion.
    s=sides[k];H=unit(H);D=unit(D-H*(H@D))
    f.arm(k,g,unit(D+.51*H),unit(H-.51*D),pole,reach,lift,1)
    n='fingers'+k
    r=f.rot('hand'+k)
    F,P,Q=rest[n][1].T
    # Rotate about the thumb axis. Extend the weighted finger pad past the knuckles.
    H1=H*cos(radians(curl*op))-s*np.cross(H,D)*sin(radians(curl*op))
    f.move(n,f.pos('grip'+k)+op*(.045*H-.006*s*np.cross(H,D)),axes(H1,D))
    if not hasattr(f,'open'):f.open={}
    f.open[k]=op
def handkey(k):
    h,d=handframe(k)
    return (*start.pos('grip'+k),*h,*d,*(rp if k=='R' else lp),0 if k=='R' else 6,0)
def playarm(f,k,a,op=1,curl=16):
    arm(f,k,a[:3],a[3:6],a[6:9],a[9:12],a[12],a[13],op,curl)
def offer(f,k,sag=0,sit=False):
    # A shallow open V, thumb edges up, clear of the cheeks in front view.
    s=sides[k]
    brow=f.pos('head')+f.rot('head')@v(0,.106,.097)
    H=unit(v(-s*.06,1,.88 if sit else .83))
    D=v(s*.05,-.38,1)
    reach=13 if sit else 21
    lift=2 if sit else 4
    pole=v(s*(.86 if sit else .74),-.21,-1.14)
    h=brow[2]-sag
    # place the palm on the 40 degree two-link solution
    c=f.rot('chest')
    a,b=bones['shoulder'+k][1:]
    def origin(advance):
        return f.pos('chest')+c@(a-rest['chest'][0]+yaw(-s*advance)@lean(-s*lift)@(b-a))
    A=origin(reach)
    x=brow[0]+.25*s
    d2=.315**2+.267**2+2*.315*.267*cos(radians(47 if sit else 40))
    if not sit:
        # Allow the clavicles to compensate for the body's lateral weight transfer.
        # The wrists follow a common plane even as the chest turns underneath them.
        W=v(x,brow[1]+.55,h)-.092*H
        for _ in range(4):
            r=W-A
            reach+=np.clip((r@r-d2)/(2*r@(origin(reach+1)-A)),-4,4)
            A=origin(reach)
    y=A[1]+.092*H[1]+sqrt(max(.06,d2-(x-.092*H[0]-A[0])**2-(h-.092*H[2]-A[2])**2))
    return v(x,y,h,*H,*D,*pole,reach,lift)
def hold(t):
    # One slow transfer, then recover the height of the hands with a delayed inhale.
    f=Frame()
    w=wave(t,0,51,90); up=wave(t,3,29,69); sag=wave(t,5,50,84)
    torso(f,v(-.095+.061*w,.161-.013*w,.917+.005*up-.005*sag,-1+3*w,0,-1+2.5*w),
          (1-3*w,-2-1.1*up+1.6*sag,1.8-3.1*w),(0,-12+2.4*wave(t,16,53,88),.8-2.5*w))
    foot(f,'L',lfoot);foot(f,'R',(.013,.139,8,0,0))
    for k,s in sides.items():playarm(f,k,offer(f,k,.024*sag),1,14+5*sag)
    return f
def asks(t):
    if 36<=t<=126:return hold(t-36)
    f=Frame()
    # The rear foot gathers. The lead sole stays fixed even on the quick recovery.
    def r(*k):return clampcurve(t,k)
    h= r((0,*base_hip),(4,-.04,.036,.825,18,8,-3),(10,-.121,.135,.861,10,6,-2),
         (16,-.117,.176,.9,3,3,-1),(23,-.092,.17,.922,-2,1,-1),(32,-.095,.161,.917,-1,0,-1),
         (126,-.095,.161,.917,-1,0,-1),(130,-.123,.134,.897,5,3,-3),(135,-.051,.021,.822,17,7,-3),(138,*base_hip))
    c=r((0,*base_ch),(6,29,12,-5),(14,7,11,2),(20,-3,7,3),(31,1,-2.8,1.8),(36,1,-2,1.8),
        (126,1,-2,1.8),(131,11,6,-1),(136,32,9,-4),(138,*base_ch))
    head=r((0,4,1,-2),(7,3,6,0),(16,-2,13,3),(23,-1,3,2),(33,0,-12.8,.8),(36,0,-12,.8),
          (126,0,-12,.8),(132,2,0,-1),(136,4,3,-2),(138,4,1,-2))
    torso(f,h,c,head)
    foot(f,'L',lfoot)
    target=r((0,*rfoot),(4,*rfoot),(6,.142,-.213,43,12,.022),(11,.044,.008,20,16,.059),
             (15,.012,.128,9,6,.021),(17,.013,.139,8,0,0),(127,.013,.139,8,0,0),
             (130,.039,.084,20,9,.049),(133,.134,-.173,41,14,.034),(135,*rfoot),(138,*rfoot))
    foot(f,'R',target,land=t<=4 or 17<=t<=127 or t>=135)
    for k,s in sides.items():
        base=handkey(k)
        end=offer(holdpose,k)
        if k=='R':
            lo=(.214,.276,.778,.03,.32,-1, .09,1,.38, .77,-.98,-.41, 2,-7)
            mid=(.279,.68,1.148, .08,1,.14, .13,.03,1, 1,-.6,-.9, 9,0)
            a=r((0,*base),(6,.322,.166,.844,-.05,.27,-1, .19,1,.35, .83,-1,-.26,0,-5),
               (14,*lo),(18,.227,.414,.81,.14,.6,-.85, .09,.8,.71, .78,-.9,-.62,4,-6),
               (24,*mid),(31,.186,.764,1.582,-.1,1,.67, .1,-.31,1, .96,-.24,-1,14,6),
               (36,*end),(126,*end),(130,.32,.68,1.327,.03,1,.13, .05,-.1,1,1,-.31,-.99,10,2),
               (135,.398,.25,.921,-.14,.54,-1,.12,1,.38,.9,-.93,-.32,0,-3),(138,*base))
        else:
            lo=(-.39,.393,.83,-.03,.5,-1, -.14,1,.48,-.88,-1,-.59,3,-6)
            a=r((0,*base),(7,-.348,.414,1.053,.06,.92,-.24,-.1,.47,.91,-1,-.75,-.85,4,-3),
               (15,*lo),(20,-.42,.556,.922,-.08,.85,-.51,-.1,.56,.8,-.88,-.91,-.79,6,-5),
               (25,-.424,.708,1.238,-.03,1,.18,-.11,-.09,1,-1,-.52,-.93,9,0),
               (32,-.35,.762,1.619,.11,1,.71,-.1,-.38,1,-.96,-.23,-1,14,6),
               (36,*end),(126,*end),(131,-.391,.675,1.392,.05,1,.3,-.12,-.27,1,-1,-.38,-1,9,2),
               (136,-.289,.44,1.16,.2,1,.08,.46,-.29,.89,-1,-.49,-.9,6,0),(138,*base))
        playarm(f,k,a,ramp(t,0,6)*ramp(t,138,134),14)
    return f
holdpose=hold(0)

# The seated pelvis, leg folds and the two raised hands are shared by the dissolve and loop.
seat=(.022,-.161,.099,-13,-24,1)
seatc=(3,17,-2)
seatlook=(-2,2,-3)
seatR=(.072,.281,3,-19,0)
seatL=(-.326,.308,-32,-13,0)
def sitfeet(f,t):
    def r(*keys):return clampcurve(t,keys)
    # Left foot stays down while the right folds forward. Set the second heel after the post.
    right=r((0,*rfoot),(30,*rfoot),(34,.155,-.211,45,15,.014),
            (40,.142,.094,24,17,.083),(46,.072,.281,3,0,0),
            (52,.072,.281,3,0,0),(65,*seatR))
    left=r((0,*lfoot),(52,*lfoot),(56,-.221,.25,-17,-6,.055),(60,-.314,.301,-30,-11,.024),(63,*seatL))
    foot(f,'R',right,r((0,*(yaw(.46*49+.54*21)@Y)),(30,.56,.83,0),(40,.55,1,.2),(47,.18,1,.45),
             (54,-.14,.86,.93),(61,-.63,.45,.86),(68,-.66,.45,.89)),t<=30 or t>=46)
    foot(f,'L',left,r((0,*(yaw(-.46*6-.54*21)@Y)),(25,-.24,.97,0),(40,-.52,1,.21),(52,-.66,.95,.67),
             (58,-.83,.63,.81),(68,-.97,.38,.58)),t<=52 or t>=63)
def waits(t):
    f=Frame()
    b=wave(t,5,56,132)
    bow=wave(t,21,85,146)
    torso(f,v(*seat),v(3,17-2.2*b+2*bow,-2-.8*b),v(-2+4*bow,2+16*bow,-3-2*bow))
    sitfeet(f,96)
    for k,s in sides.items():
        a=offer(sitpose,k,0,True)
        a[1]-=.007*b;a[2]+=.008*b-.012*wave(t,28,95,149)
        playarm(f,k,a,1,18)
    return f
sitpose=Frame()
torso(sitpose,v(*seat),v(*seatc),v(*seatlook))
def down(t):
    if t>=96:return waits(0)
    f=Frame()
    def r(*keys):return clampcurve(t,keys)
    h=r((0,*base_hip),(9,-.004,-.02,.845,17,5,-1),(24,-.034,.003,.83,10,5,0),
        (30,-.081,.048,.797,7,6,0),(37,-.121,.081,.688,2,8,1),(43,-.101,.036,.574,0,6,0),
        (49,-.039,-.023,.416,-4,0,2),(55,.015,-.095,.208,-9,-9,4),
        (61,.025,-.151,.113,-13,-21,2),(65,*seat))
    c=r((0,*base_ch),(10,25,11,-2),(22,6,13,-1),(32,2,16,3),(41,9,22,9),
        (47,18,9,19),(54,22,-6,25),(60,15,-11,19),(65,8,2,10),
        (72,2,20,0),(81,1,23,-4),(92,*seatc))
    head=r((0,4,1,-2),(7,7,10,-4),(15,17,23,-5),(26,-12,27,-1),(32,-13,28,-1),
        (42,15,27,4),(51,24,22,9),(61,5,22,6),(73,-4,36,1),(82,-4,24,-3),(94,*seatlook))
    torso(f,h,c,head);sitfeet(f,t)
    # Supination, a small inventory of the empty hands, then the right palm becomes a prop.
    for k,s in sides.items():
        end=offer(sitpose,k,0,True)
        if s==1:
            prop=(.448,-.176,.0348,.9,.51,-.06,-.53,1,.04,.36,-1,-.05,-5,-4)
            a=r((0,*handkey(k)),(7,.385,.304,1.046,.12,.75,-.5,.52,.65,.62,.82,-.78,-.91,1,-2),
                (16,.396,.446,1.232,.17,.99,.42,1,-.05,.28,.57,-.56,-1.3,6,0),
                (24,.361,.482,1.288,.09,1,.56,1,-.11,.07,.42,-.52,-1.49,8,0),
                (30,.318,.481,1.25,.06,1,.41,1,-.04,.12,.48,-.64,-1.38,8,-1),
                (39,.331,.324,.876,.17,.81,-.66,.63,.72,.47,1,-.85,-.66,2,-2),
                (46,.446,.007,.464,.41,.1,-1,.21,1,.18,.81,-1,-.2,-4,-4),
                (51,.455,-.153,.17,.74,.32,-.68,-.25,1,-.04,.51,-1,-.13,-5,-4),
                (55,*prop),(67,*prop),
                (73,.442,.077,.176,.44,.72,-.6,-.24,.88,.66,.85,-1,-.48,0,-4),
                (79,.388,.293,.407,.22,1,-.22,-.03,.46,1,1,-.78,-.92,5,-2),
                (86,.307,.425,.719,-.05,1,.47,.05,-.41,1,.94,-.26,-1,10,2),(94,*end))
        else:
            a=r((0,*handkey(k)),(8,-.302,.45,1.187,.08,.98,.2,-.06,-.12,1,-.78,-.64,-1.08,7,0),
                (17,-.39,.46,1.269,-.11,1,.38,-.95,-.15,.27,-.61,-.63,-1.36,7,0),
                (26,-.408,.476,1.318,-.11,1,.58,-1,-.08,.05,-.39,-.57,-1.51,9,1),
                (33,-.42,.491,1.227,-.04,1,.45,-1,-.1,.23,-.48,-.66,-1.28,9,0),
                (42,-.42,.565,.981,-.1,1,.03,-.69,.17,.92,-1,-.51,-.96,10,0),
                (51,-.388,.444,.779,-.31,1,-.18,-.73,.13,.87,-1,-.5,-.93,10,1),
                (59,-.359,.299,.633,-.22,.93,-.44,-.72,.16,.91,-1,-.42,-.94,7,-2),
                (68,-.435,.291,.543,.12,1,-.38,-.47,.45,.82,-.95,-.49,-.55,5,-5),
                (74,-.432,.304,.532,.13,.96,-.39,-.37,.42,.95,-1,-.44,-.54,6,-4),
                (84,-.287,.419,.735,.17,1,.49,-.11,-.34,1,-.97,-.28,-1,10,1),(92,*end))
        playarm(f,k,a,ramp(t,0,7),18-14*wave(t,47,61,76) if s>0 else 18)
    return f

idle=(0,-.009,.934,3,2,-1)
idlec=(-2,1,1)
idelook=(0,0,0)
freeR=(.119,-.064,11,0,0)
freeL=(-.119,.036,-8,0,0)
def liftlegs(f,t):
    def r(*keys):return clampcurve(t,keys)
    # Leave a broad channel for the seated person's legs. Land on the forefoot and load the heel.
    left=r((0,*freeL),(8,*freeL),(13,-.177,.137,-17,11,.052),(17,-.241,.215,-22,4,.011),
           (19,-.244,.218,-22,0,0),(70,-.244,.218,-22,0,0),(75,-.244,.218,-22,16,0),
           (81,-.244,.218,-22,0,0),(139,-.244,.218,-22,0,0),(144,-.218,.16,-19,10,.036),
           (148,-.136,.046,-10,5,.009),(150,*freeL))
    right=r((0,*freeR),(17,*freeR),(21,.138,-.204,10,25,.045),(26,.166,-.56,6,52,.063),
            (29,.165,-.666,5,66,0),(63,.165,-.666,5,66,0),
            (65.5,.165,-.666,5,71,0),(69,.162,-.413,6,52,.086),(72,.133,-.127,10,29,.054),
            (74,*freeR[:3],19,0),(76,*freeR[:3],16,0),(81,*freeR))
    foot(f,'L',left,r((0,*(yaw(-15)@Y)),(17,-.42,1,.05),(31,-.60,1,.22),(63,-.60,1,.22),
          (74,-.49,1,.1),(84,-.47,1,0),(111,-.47,1,0),(138,-.68,1,.1),(151,*(yaw(-15)@Y))),t<=8 or 19<=t<=139 or t>=150)
    foot(f,'R',right,r((0,*(yaw(16.4)@Y)),(16,.21,1,0),(29,.023,1,-.1),(63,.023,1,-.1),
          (70,.18,1,-.08),(76,.25,1,0),(111,.22,1,0),(136,-.18,1,0),(153,*(yaw(16.4)@Y))),t<=17 or 29<=t<=65.5 or t>=74)
def lifts(t):
    f=Frame()
    def r(*keys):return clampcurve(t,keys)
    h=r((0,*idle),(7,.058,-.023,.915,5,5,0),(13,.017,.008,.854,9,8,-1),
        (19,-.107,.108,.742,14,11,-2),(27,-.047,.067,.526,10,15,-1),
        (33,.014,.033,.449,2,18,0),(41,.019,.034,.451,-1,23,0),(53,.019,.034,.451,-1,25,0),
        (61,.019,.034,.451,-1,22,0),(63,.017,.036,.45,-1,22,0),
        (66,-.045,.078,.531,-2,24,-2),(70,-.128,.148,.778,-3,13,-3),
        (74,-.074,.117,.959,-2,3,-1),(75.6,-.05,.096,.977,0,-2,1),
        (81,-.048,.048,.883,-1,-3,1),(87,-.056,.055,.907,-3,-1,0),
        (94,-.056,.058,.901,-4,-1,0),(110,-.055,.058,.901,-4,-1,0),
        (117,-.087,.081,.889,-14,1,-2),(128,-.135,.127,.822,-25,10,-2),
        (136,-.151,.123,.79,-26,16,-2),(140,-.128,.107,.797,-25,15,-1),
        (146,.004,.033,.865,-14,8,1),(152,.006,-.008,.938,2,2,-1),(156,*idle))
    c=r((0,*idlec),(6,-4,5,1),(14,0,14,-2),(22,11,23,-4),(31,10,33,-3),
        (38,5,46,-1),(50,1,64,1),(54,1,65,1),(61,1,59,0),(64,1,60,0),
        (68,1,44,-3),(72,2,14,-3),(76.5,1,-8,7),(82,0,8,13),(89,-1,6,15),
        (98,-2,7,15),(111,-2,7,15),(119,-24,3,2),(126,-40,10,0),(137,-40,28,-1),
        (141,-40,27,0),(147,-29,17,2),(154,-3,2,1),(156,*idlec))
    head=r((0,*idelook),(7,-2,14,0),(19,-4,26,-4),(31,3,26,-5),(42,5,34,-3),
        (53,7,42,-4),(62,4,34,-5),(67,4,36,-5),(73,7,14,0),
        (77,9,-6,5),(83,-10,12,17),(90,-15,15,18),(109,-15,16,18),
        (116,-25,13,12),(124,-42,14,6),(137,-45,29,1),(144,-44,27,1),(153,-9,5,0),(156,*idelook))
    torso(f,h,c,head);liftlegs(f,t)
    for k,s in sides.items():
        # Track the far side of the back. During the turn this point orbits the chest as a unit.
        def grip(x,y,z,hx,hy,hz,angle,depth,upper,reach,rise):
            return (s*x,y,z,-s*hx,hy,hz,s*angle,-hz,1,s*depth,-.37,-upper,reach,rise)
        free=grip(.296,.051+s*.008,.789,.05,.16,-1,.04,.52,.21,-2,-3)
        # The near arm is last to let go.
        u=t+1.22*s*wave(t,137,145,155)
        a=clampcurve(u,[(0,*free),(6,*grip(.309,.074,.777,.04,.24,-1,.04,.55,.25,-1,-2)),
          (15,*grip(.361,.186,.728,.03,.35,-1,.14,.64,.26,1,0)),
          (24,*grip(.399,.434,.592,.02,.64,-.84,.13,.77,.48,7,0)),
          (33,*grip(.417,.571,.492,.04,.84,-.57,.08,.83,.57,13,1)),
          (38,*grip(.38,.685,.478,.21,1,-.32,.15,.93,.7,17,2)),
          (45,*grip(.246,.822,.491,.68,.83,-.05,.19,1,.78,20,4)),
          (53,*grip(.062,.866,.539,1,.47,.19,.13,1.25,.71,24,6)),
          (56,*grip(.061,.865,.545,1,.42,.19,.11,1.3,.74,25,6)),
          (62,*grip(.061,.843,.575,1,.42,.2,.11,1.25,.71,26,7)),
          (65,*grip(.063,.821,.602,1,.45,.2,.11,1.25,.71,26,7)),
          (69,*grip(.079,.708,.831,1,.46,.27,.15,1.19,.76,22,6)),
          (73,*grip(.096,.525,1.237,1,.53,.35,.11,1.15,.86,18,4)),
          (76.7,*grip(.11,.416,1.449,1,.6,.43,.08,1.16,.81,16,4)),
          (81,*grip(.11,.431,1.317,1,.65,.39,.13,1.22,.86,19,1)),
          (87,*grip(.11,.43,1.339,1,.65,.39,.13,1.22,.86,19,1)),
          (97,*grip(.11,.43,1.332,1,.65,.39,.13,1.22,.86,19,1)),
          (111,*grip(.11,.43,1.332,1,.65,.39,.13,1.22,.86,19,1)),
          (120,*grip(.107,.485,1.318,1,.69,.38,.14,1.15,.94,19,2)),
          (129,*grip(.106,.56,1.254,1,.74,.29,.15,1.17,.96,20,3)),
          (138,*grip(.109,.597,1.177,1,.8,.18,.17,1.22,.86,22,5)),
          (141,*grip(.207,.534,1.132,.67,.97,.06,.13,1.13,.91,18,3)),
          (146,*grip(.443,.371,.993,.07,1,-.51,.1,.97,.6,9,0)),
          (151,*grip(.369,.145,.81,-.07,.42,-1,.1,.66,.29,2,-2)),(156,*free)])
        turn=r((0,0),(111,0),(118,-19),(127,-40),(142,-40),(149,-15),(155,0))[0]
        M=yaw(turn)
        for i in range(0,12,3):a[i:i+3]=M@a[i:i+3]
        a[2]-=.023*s*wave(t,138,146,155)
        a[:3]+=r((0,0,0,0),(8,.043,0,0),(19,-.081,.043,0),(30,0,0,0),
              (63,0,0,0),(70,-.075,0,0),(78,0,0,0),(111,0,0,0),
              (137,-.127,.081,0),(141,-.119,.08,0),(148,.003,.035,0),(156,0,0,0))
        # Offset the crossed fingertips vertically as the hands meet.
        a[2]+=-s*(.0395*ramp(t,43,52)*ramp(t,78,68)+.025*wave(t,22,34,45))+.035*wave(t,22,37,48)
        playarm(f,k,a,1,17+10*ramp(t,40,54)*ramp(t,145,138))
    return f
clips={'asks':asks,'asks-on':hold,'goes-down':down,'waits':waits,'lifts':lifts}

def cloth(cache,t,T):
    """Heavy panels follow their mounts. The trailing swing is limited by the back,
       upper thigh and floor, with more drag at the second cape link."""
    f=cache(t)
    def state(t):
        p=cache(max(0,t))
        def heading(n):
            a=p.rot(n)@Y;return degrees(atan2(a[0],a[1]))
        b=heading('chest');h=heading('hips')
        def slope(d,F):return degrees(atan2(F@d,-d[2]))
        
        front=yaw(h)@Y
        legs=[p.pos('shin'+k)-p.pos('leg'+k) for k in sides]
        lead=max(slope(d,front) for d in legs)
        rear=max(slope(d,-front) for d in legs)
        cb=degrees(atan2((p.rot('chest')@Z)@(yaw(b)@Y),(p.rot('chest')@Z)[2]))
        sb=degrees(atan2((p.rot('spine')@Z)@(yaw(b)@Y),(p.rot('spine')@Z)[2]))
        return v(b,h,max(cb,sb),max(0,lead),max(0,rear),*p.pos('hips'))
    now=state(t);was=state(t-3);prev=state(t-4)
    b,h,cb,lead,rear=now[:5]
    trail=(was[-3:]-now[-3:])*45
    def hang(n,turn,opening,side,drag):
        f.attached(n)
        height=f.pos(n)[2]
        d=bones[n][2]-bones[n][1];r=norm(d)
        floor=degrees(acos(np.clip((height-.021)/r,0,1)))
        a=max(opening,floor)
        restA=degrees(atan2(side*d[1],-d[2]))
        f.attached(n,yaw(turn)@lean(-drag)@pitch(side*(restA-a)))
    back1=max(7,cb+5,was[2]+10-2*trail[1])
    hang('cape1',mix(b,was[0],.42),back1,-1,trail[0])
    hang('cape2',mix(b,prev[0],.75),max(6,prev[4]+10,prev[2]*.42+13-2*trail[1],rear+3),-1,trail[0]*1.6)
    for n,side,i in [('skirtF',1,3),('skirtB',-1,4)]:
        opening=max(8,now[i]+3,was[i]+10+side*trail[1])
        if side<0:
            pelvic=f.rot('hips')@Z
            opening=max(opening,9+degrees(atan2((yaw(h)@Y)@pelvic,pelvic[2])))
        else:
            opening=mix(opening,80,ramp(opening,76,103))
        hang(n,mix(h,was[1],.4),opening,side,.56*trail[0])
        if side>0:
            # Slide the loose front fold into the space between the raised thighs.
            f.d[n]=(f.pos(n)-X*.066*ramp(f.pos('hips')[2],.27,.104),f.rot(n))
    return f

def samples(n):
    from functools import lru_cache
    T=duration[n]
    fn=lru_cache(None)(clips[n])
    ts=np.arange(T+1,dtype=float)
    if n=='asks':ts=np.unique(np.r_[ts,np.arange(0,36,.5),np.arange(126,138,.25)])
    if n=='goes-down':ts=np.unique(np.r_[ts,np.arange(29,81,.5)])
    if n=='lifts':ts=np.unique(np.r_[ts,np.arange(9,36,.5),np.arange(63,84,.25),np.arange(132,155,.5)])
    fs=[cloth(fn,t,T) for t in ts]
    # Smooth the panels in world space. At the fast recovery they settle onto
    # the reference direction over the last five frames. Reconnect the cape tip.
    for b in list(bones)[-4:]:
        track=np.array([f.rot(b) for f in fs])
        if n in ('asks','lifts'): track[-1]=track[0]
        for i,(t,f) in enumerate(zip(ts,fs)):
            if n in ('asks-on','waits') or (n=='asks' and 36<=t<=126):continue
            w=np.exp(-.5*((ts-t)/1.48)**2)
            new=np.einsum('i,ijk->jk',w/w.sum(),track)
            new=mix(track[0],new,ramp(t,0,3))
            if n in ('asks','lifts'): new=mix(track[0],new,ramp(t,T,T-5))
            else:new=mix(track[-1],new,ramp(t,T,T-4))
            A,_,B=np.linalg.svd(new)
            rot=A@B
            if b=='cape2':f.attached(b,rot)
            else:f.d[b]=(f.pos(b),rot)
    # The repeated held intervals begin and end at rest. Use identical contact keys
    # on both sides of the loop to preserve first derivatives after float export.
    if n in ('asks-on','waits'):
        fs[-1]=fs[0]
        ts=np.r_[0,.25,ts[1:-1],T-.25,T];fs=[fs[0],*fs,fs[0]]
    if n=='asks':
        fs[-1]=fs[0]
        cycle=samples('asks-on')[1]
        for i in range(91):fs[ts.searchsorted(36+i)]=cycle[0 if not i else i+1]
        for t,f in [(36.25,cycle[1]),(125.75,cycle[-2])]:
            fs.insert(ts.searchsorted(t),f);ts=np.insert(ts,ts.searchsorted(t),t)
    if n=='goes-down':fs[-1]=cloth(lambda t:waits(0),0,150)
    if n=='lifts':fs[-1]=fs[0]
    return ts,fs
