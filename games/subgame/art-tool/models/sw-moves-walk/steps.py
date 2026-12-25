"""Fencer. Stations are in 30 Hz frame time, with intermediate pose keys.
Positions and pole vectors are in the +Y-forward space of refs/rig.py.
"""
import sys
sys.path.insert(0,'refs')
from rig import *
from moves import ready,torso,wield
period={'ready':90.,'idle':120.,'walk':30.,'jog':20.4,'run':18.,'strafeL':24.,'strafeR':24.,'back':25.2,'guard':90.,'guard-walk':27.6}
travel={'walk':Y*1.6,'jog':Y*4.4,'run':Y*6.6,'strafeL':-X*2.2,'strafeR':X*2.2,'back':-Y*2,'guard-walk':Y*2.2}
cloth=['cape1','cape2','skirtF','skirtB']
bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
bone('cape2','cape1',v(0,-.16,1.05),v(0,-.18,.62))
bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))

def cycle(t,T,*keys):
    return curve(t,[*keys,(T,*keys[0][1:])],T)
def alternate(t,T,*keys):
    # Transfer from left contact to right. Second half reverses the weight shift.
    return cycle(t,T,*keys,*[(k[0]+T/2,*[-x for x in k[1:]]) for k in keys])

def roll(a,b,az):
    # Solve the ankle from a stationary heel or the articulated ball of the foot.
    R=yaw(az)
    if a<=0:
        heel=v(0,-.058,-.08)
        return .08*Z+R@(heel-pitch(a)@heel)
    return R@(v(0,.188,0)-pitch(b)@v(0,.043,-.027)-pitch(a)@v(0,.145,-.053))

def contact(f,k,A,a,b,turn,out,kind=None):
    f.leg(k,A,yaw(turn)@pitch(a),(yaw(out)@Y if np.isscalar(out) else out),kind is not None)
    f.attached('toe'+k,yaw(turn)@pitch(b))
    if not hasattr(f,'support'):f.support={}
    f.support[k]=kind
def arc(x,keys,v0,v1):
    # Free heel recovery. A moving endpoint must match the sole velocity on release.
    for j in range(len(keys)-1):
        if x<=keys[j+1][0]:break
    p=curve(x,keys)
    h=keys[j+1][0]-keys[j][0]; u=(x-keys[j][0])/h
    d=(np.array(keys[j+1][1:])-keys[j][1:])/h
    if j==0:p+=(v0-d)*h*u*(1-u)**2
    if j==len(keys)-2:p-=(v1-d)*h*u*u*(1-u)
    return p

def foot(f,k,u,T,start,vel,angles,turn,out,swing):
    end=angles[-1][0]
    def key(t):
        a,b=curve(t,angles)
        return np.r_[start-vel*t/30+roll(a,b,turn),a,b,turn]
    if u<=end:
        p=key(u); kind='toe' if p[3]>0 else 'heel' if p[3]<0 else 'flat'
    else:
        h=.0002; p0=key(end);p1=key(0)
        p=arc(u,[(end,*p0),*swing,(T,*p1)],(p0-key(end-h))/h,(key(h)-p1)/h)
        kind=None
    contact(f,k,p[:3],*p[3:],out,kind)

def sword(f,g,angles,rp=v(.57,-1,-.27),reach=0,lift=0):
    # Bank the pommel into the forearm. Do not animate the prop independently.
    a,e,bank=angles
    m=yaw(a)@pitch(-e)
    f.arm('R',g,m@Y,m@unit(v(bank,0,-1)),rp,reach,lift)

def free(f,g,pole,reach=3,lift=0):
    f.arm('L',g,Z,Y,pole,reach,lift)

def idle(t):
    f=Frame()
    # The rear right leg carries most of his weight. Drop the free hip.
    def c(*k):return cycle(t,120,*k)
    h=c((0,.076,-.048,.923,9,2,-5),(21,.071,-.044,.929,8,1,-4),(47,.062,-.028,.92,5,2,-4.5),(78,.074,-.039,.915,7,3,-5.6),(102,.078,-.049,.919,9,2.6,-5.2))
    ch=c((0,11,3,-3),(26,9,0,-4),(39,6,0,-5),(55,3,1,-4),(80,9,4,-3),(101,12,4,-2.7))
    head=c((0,1,2,-1),(26,-1,-1,0),(34,-3,-.6,0),(44,-24,1,2),(49,-25,2,2),(60,-23,3,1.8),(73,2,1,-1.6),(84,3,2,-1),(105,1,3,-.6))
    h+=v(.016,.009,.015,0,0,-2.5)
    torso(f,h,ch,head)
    planted(f,'R',.14,-.038,21)
    planted(f,'L',-.094,.084,-12)
    g=c((0,.338,.045,.908),(29,.335,.064,.918),(54,.321,.084,.907),(82,.338,.051,.899),(101,.342,.042,.902))
    blade=c((0,167,-59,.05),(38,169,-58,.03),(58,164,-57,.05),(89,165,-60,.06),(110,167,-59.5,.05))
    sword(f,g+v(.004,-.016,-.021),blade,v(.31,-1,-.08),-5,-3)
    l=c((0,-.202,.143,.798),(31,-.208,.132,.803),(60,-.215,.114,.792),(87,-.207,.135,.798),(103,-.201,.143,.801))
    free(f,l+v(.017,-.01,.008),v(-.27,-1,-.08),1,-4)
    return f


def drive(f,t,T,c,upper,lower,lift=0):
    # Break down the swing in the sagittal plane. Place the hand IK target on
    # the resulting compound arc and locate the pole at the intended elbow.
    alpha,wide=cycle(t,T,*upper)
    beta,cross=cycle(t,T,*lower)
    reach=c*.82
    f.attached('shoulderL',f.rot('chest')@yaw(reach)@lean(lift))
    f.attached('armL')
    top=pitch(-alpha)@lean(wide)@-Z
    low=lean(-cross)@pitch(-beta)@Y
    low=unit(low+X*sin(radians(cross)))
    free(f,f.pos('armL')+.315*top+.359*low,top,reach,lift)

def walk(t):
    f=Frame();T=30.
    x,tw,b=alternate(t,T,(0,-.008,8.4,-1),(3,-.032,6,2),(6.6,-.049,1,4),(9,-.046,-3,2.8),(13,-.013,-8.7,.6))
    y,z,p=cycle(t,15,(0,.002,.889,4),(2.25,-.008,.879,5),(5,.001,.902,4.6),(8.15,.007,.925,3),(11.4,.006,.912,3.4),(14,.004,.895,3.8))
    c,r=alternate(t,T,(0,-8,-2),(1.8,-9.6,-2.6),(5.7,-6,-3.5),(10.8,4,-.4),(13.7,7.9,1.2))
    torso(f,v(x,y,z,tw,p,b),(c,4.7+(.55*(p-4)),r),(c*.27,1+.3*(p-4),r*.33))
    for k,s in sides.items():
        u=(t-(15 if s>0 else 0))%T
        foot(f,k,u,T,v(s*.079,.332,0),travel['walk'],
             [(0,-13,-13),(2.75,0,0),(9.3,0,0),(13.7,15,0),(15.6,25,0),(17.3,43,7),(18.05,55,18)],s*5,s*8,
             [(19.75,s*.1,-.468,.248,65,44,s*6),(21.8,s*.106,-.284,.224,44,42,s*5),
              (24.25,s*.092,.03,.136,12,12,s*3),(26.8,s*.076,.312,.127,-9,-9,s*4),
              (28.6,s*.076,.387,.124,-17,-17,s*5)])
    # Free hand and weighted sword trace different pendulums.
    drive(f,t,T,c,
        [(0,-22,12),(4,-17,13),(9,2,14),(14.2,16,13),(17,15,13),(23,-4,11),(28.7,-21,11)],
        [(0,-69,1),(3,-73,-1),(8,-61,-1),(13.9,-39,2),(16.6,-32,6),(20,-42,3),(27,-63,0)],-2)
    g=cycle(t,T,(0,.315,.258,.95),(2,.303,.28,.944),(8,.276,.218,.923),
            (14,.269,.093,.89),(17,.276,.067,.877),(22,.308,.126,.91),(27.5,.327,.217,.945))
    bl=cycle(t,T,(0,14,-29,-.02),(4,12,-27,-.02),(9,10,-29,-.03),(18.4,17,-37,-.02),(22,18,-36,-.02),(27,16,-31,-.02))
    sword(f,g+v(.007,-.042,-.055),bl,v(.54,-1,-.13),-c*.48,-3)
    return f

def racing(t,fast):
    f=Frame();name='run' if fast else 'jog';T=period[name];H=T/2
    if fast:
        x,tw,b=alternate(t,T,(0,-.022,12,2),(1.8,-.031,6,4),(4.2,-.013,-4,2.4),(6.95,.011,-14,-.7))
        z,p=cycle(t,H,(0,.866,18.5),(1.93,.811,20.6),(3.25,.828,19.4),(4.85,.875,17.2),(6.9,.907,16.1),(8,.898,17.2))
        c,r=alternate(t,T,(0,-14,-4),(1,-15,-5),(4.3,-4,-1.5),(7.8,13,3.3))
        torso(f,v(x,0,z,tw,p-2,b),(c,18+.72*(p-18),r),(c*.22,4+.4*(p-18),r*.24))
    else:
        x,tw,b=alternate(t,T,(0,-.021,8.3,1.3),(2.4,-.034,5,3.2),(5,-.021,-2,2),(8,.008,-9,-.3))
        z,p=cycle(t,H,(0,.86,11),(2.6,.839,13.4),(4.3,.842,12.9),(6.8,.866,10),(8.55,.887,9.7))
        c,r=alternate(t,T,(0,-9,-2.6),(1,-11,-3.2),(4.8,-2,-2.7),(8.3,9,1.2))
        torso(f,v(x,0,z,tw,p-2,b),(c,11+.55*(p-11),r),(c*.17,1+.34*(p-11),r*.27))
    for k,s in sides.items():
        u=(t-(H if s>0 else 0))%T
        fold=smooth((u/H-.32)/.49)*smooth((1.46-u/H)/.43)
        pole=v(s*(.098-.056*fold),1,-.87*fold)
        if fast:
            foot(f,k,u,T,v(s*.059,.347,0),travel[name],
                 [(0,12,4),(1.25,2,0),(2.15,8,0),(3.4,26,0),(4.2,48,12),(4.65,61,26)],s*1.5,pole,
                 [(6.1,s*.104,-.686,.433,91,74,s*3),(8.45,s*.108,-.509,.654,114,114,s*3),
                  (9.55,s*.108,-.282,.609,105,105,s*1),(11.5,s*.105,.024,.479,65,65,s*1),
                  (13.4,s*.091,.345,.329,18,18,s*2),(15.4,s*.065,.569,.279,-10,-10,s*2),
                  (16.6,s*.06,.526,.219,-4,-4,s*2)])
        else:
            foot(f,k,u,T,v(s*.069,.349,0),travel[name],
                 [(0,9,3),(1.55,0,0),(2.8,0,0),(4.65,14,0),(6.2,39,3),(7.,57,20)],s*3,pole,
                 [(8.75,s*.104,-.614,.39,82,69,s*4),(10.8,s*.102,-.501,.452,87,87,s*4),
                  (12,s*.101,-.301,.441,73,73,s*3),(14.3,s*.09,.088,.244,31,31,s*1),
                  (16.8,s*.073,.423,.193,-4,-4,s*2),(18.6,s*.068,.466,.161,-9,-9,s*3)])
    if fast:
        drive(f,t,T,c,
             [(0,-67,12),(2,-44,13),(4.6,2,14),(7.7,44,15),(8.65,45,14),(10,38,13),(13,-14,12),(16.9,-69,12)],
             [(0,-55,1),(1.35,-57,1),(4.1,-17,4),(7.3,34,13),(9.5,58,28),(10.4,55,27),(13,14,11),(16,-41,3)],3)
        # Keep the load below the shoulder even in the full backswing.
        elev,wide=cycle(t,T,(0,-52,22),(2,-58,21),(6,-79,18),(8.4,-85,19),
                        (10.1,-83,21),(13.4,-67,22),(16.3,-51,22))
        fore,side=cycle(t,T,(0,26,6),(1.2,29,6),(4,13,6),(8,-3,4),(10.6,-6,3),
                        (12,-5,3),(15,9,4),(17,20,5))
        bl=cycle(t,T,(0,168,-23,.08),(3,169,-16,.14),(6.8,171,-12,.16),(11.7,173,-21,.06),(15.5,169,-26,.02))
    else:
        drive(f,t,T,c,
             [(0,-52,11),(2.8,-34,12),(6.5,8,13),(9.2,26,13),(10.3,25,13),(13,10,13),(17,-38,11),(19.5,-53,11)],
             [(0,-45,1),(1.6,-48,2),(5,-14,7),(9,28,13),(11.3,35,17),(14,17,12),(17,-22,4)],1)
        g=cycle(t,T,(0,.312,-.105,.976),(2.2,.302,-.13,.929),(6.4,.301,-.265,.99),
                (10.5,.282,-.332,1.022),(12.7,.293,-.329,.996),(16.4,.324,-.192,.966))
        bl=cycle(t,T,(0,168,-26,.08),(3.7,170,-19,.09),(8,173,-17,.15),(12.2,172,-22,.08),(16.9,169,-29,.02))
    if fast:
        reach=-12-c*.42
        f.attached('shoulderR',f.rot('chest')@yaw(-reach)@lean(3))
        f.attached('armR')
        top=pitch(-elev)@lean(-wide)@-Z
        lower=pitch(-fore)@lean(-side)@-Z
        M=yaw(bl[0])@pitch(-bl[1])
        palm=M@unit(unit(v(bl[2],0,-1))+.51*Y)
        g=f.pos('armR')+.315*top+.267*lower+.092*palm
        sword(f,g,bl,top,reach,-3)
    else:
        g+=cycle(t,T,(0,-.008,.129,-.119),(3,-.007,.106,-.093),(9,.009,.04,-.082),(13,.01,.05,-.092),(18,-.002,.11,-.125))
        sword(f,g,bl-v(1,4,0),v(.36,-1,-.26),-11-c*.51,-3)
    return f

def pose(n,t):
    if n=='ready':return ready(t)
    if n=='idle':return idle(t)
    if n=='walk':return walk(t)
    if n in ['jog','run']:return racing(t,n=='run')
    if n in ['strafeL','strafeR']:return strafe(t,1 if n=='strafeR' else -1)
    if n=='back':return back(t)
    if n in ('guard','guard-walk'):return guard(t,n=='guard-walk')
    raise KeyError(n)

def sentry(f,t,T):
    # Left fist leads the measure. Right hand responds to load, then the tip.
    h=f.pos('hips')
    l=cycle(t,T,(0,-.243,.458,.373),(.22*T,-.25,.423,.369),
            (.44*T,-.234,.451,.391),(.64*T,-.218,.474,.38),(.91*T,-.249,.46,.36))
    g=cycle(t,T,(0,.355,.207,.16),(.18*T,.37,.177,.154),
        (.41*T,.347,.186,.143),(.67*T,.337,.21,.176),(.85*T,.345,.231,.171))
    bl=cycle(t,T,(0,-5,-7,-.19),(.27*T,-3,-9,-.24),(.54*T,-6,-5,-.22),(.8*T,-7,-6,-.16))
    wield(f,h+g,bl,h+l,rp=v(.88,-1,-.28))

def strafe(t,d):
    f=Frame();T=24.
    # Reach wide, absorb laterally, then gather while the hips glide past.
    x,y,z,a,p,b=cycle(t,T,(0,.01,.002,.759,11,7,0),(2.8,.036,-.008,.736,13,8,3.5),
       (6.8,.019,-.014,.76,15,7,2),(9.4,-.006,-.006,.784,17,6,-1),
       (11.8,-.019,.002,.8,16,5,-2),(15,-.026,.008,.775,12,6,-3.1),
       (17.8,-.031,.01,.747,9,8,-2),(21,-.02,.008,.752,9,7,-1))
    ch,r=cycle(t,T,(0,30,1),(3.4,29,-1.6),(9,34,-2.6),(14,36,0),(18.5,31,1.7),(21,30,1.6))
    torso(f,v(x*d,y,z,a+(1-d)*2,p,b*d),(ch-d*3,9+.5*(p-6),-3+r*d),(d*4+.44*(ch-31),2+.31*(p-6),-1+.4*r*d))
    for k,s in sides.items():
        y0=-.169*s
        vel=2.2*d*X
        if s==d:
            turn=s*(24 if s>0 else 18)
            foot(f,k,t%T,T,v(.498*d,y0,0),vel,
                [(0,12,5),(2,0,0),(5,0,0),(7.4,15,0),(8.6,28,4)],turn,s*20,
                [(10.3,-.091*d,y0+.018,.183,27,15,turn*.64),
                 (12, .045*d,y0+.017,.199,22,20,turn*.54),
                 (15.6,.343*d,y0+.011,.177,14,14,turn*.71),
                 (19.4,.555*d,y0-.004,.159,5,5,turn*.94),
                 (22,.59*d,y0+.011,.141,5,5,turn)])
        else:
            turn=s*(30 if s>0 else 12)
            foot(f,k,(t-15.4)%T,T,v(.115*d,y0,0),vel,
                [(0,20,5),(2.6,0,0),(6.3,0,0),(8.8,13,0),(9.45,20,4)],turn,s*21,
                [(11.4,-.582*d,y0+.022,.148,19,14,turn),
                 (15.5,-.407*d,y0+.026,.17,12,12,turn*.77),
                 (18.5,-.272*d,y0+.018,.193,16,16,turn*.57),
                 (21.75,.045*d,y0+.033,.2,25,20,turn*.76),
                 (23,.151*d,y0+.032,.165,25,14,turn*.9)])
    sentry(f,t,T)
    return f

def back(t):
    f=Frame();T=25.2
    x,a,b=alternate(t,T,(0,-.008,-9,1),(3,-.04,-6,3),(6,-.033,1,2),(10,-.013,9,0))
    y,z,p=cycle(t,T/2,(0,-.01,.789,7),(2.6,-.004,.772,8.5),(6.6,.009,.817,6),(8.5,.005,.819,5.6),(11.5,-.003,.801,6))
    c,r=alternate(t,T,(0,3,-2),(3,4,-2.5),(6.3,1,-1.4),(10.8,-2,1))
    torso(f,v(x,y,z,10+a,p,b),(30+c,9+(p-7)*.64,-3+r),(2+c*.34,1+.37*(p-7),-.5+.3*r))
    for k,s in sides.items():
        u=(t-(T/2 if s>0 else 0))%T
        start=-.452-.021*s
        turn=12*s
        foot(f,k,u,T,v(s*.136,start,0),travel['back'],
             [(0,23,5),(2.7,0,0),(11.55,0,0),(13.55,-7,-7)],turn,s*18,
             [(15.1,s*.143,.483-.021*s,.107,-10,-10,turn),
             (17.6,s*.157,.254-.021*s,.123,-3,-3,turn*.68),
             (19.8,s*.169,-.012-.021*s,.152,11,11,turn*.64),
             (22.5,s*.152,-.377-.021*s,.182,26,22,turn*.97),
             (24.1,s*.143,-.452-.021*s,.166,29,14,turn)])
    sentry(f,t+2,T)
    return f

def guard(t,advance):
    f=Frame()
    T=27.6 if advance else 90.
    # One shield carriage, including scapulae, gaze, elbow poles and sword angles.
    def c(*keys):return cycle(t*90/T,90,*keys)
    stand=c((0,-.017,.024,.789,20,8,-1),(18,-.032,.041,.78,18,9,0),(42,-.015,.023,.804,21,7,-2),(65,.01,.001,.796,23,8,-3),(80,-.002,.012,.791,21,8,-2))
    chest=c((0,40,10,-3),(22,38,11,-2),(46,42,8,-3),(70,43,9,-4))
    head=c((0,4,4,-2),(26,3,5,-2),(50,4,3,-2),(73,5,4,-2))
    if advance:
        x,tw,b=alternate(t,T,(0,-.01,10,0),(3.2,-.039,7,2.6),(7,-.042,-1,2.5),(11.6,-.013,-9,.5))
        y,z,p=cycle(t,T/2,(0,.006,.787,7),(2.6,-.004,.758,8.5),(6.3,.005,.791,7),(9.3,.009,.814,6),(11.8,.008,.803,6.5))
        stand=v(x,y,z,8+tw,p,b)
    torso(f,stand,chest,head)
    if advance:
        for k,s in sides.items():
            u=(t-(T/2 if s>0 else 0))%T
            turn=s*(5 if s<0 else 13)
            foot(f,k,u,T,v(s*.114,.404,0),travel['guard-walk'],
                 [(0,-7,-7),(2.1,0,0),(7.3,0,0),(11.2,16,0),(13.7,39,4),(14.72,54,18)],turn,s*15,
                 [(16.5,s*.149,-.576,.239,54,37,turn),(18.6,s*.159,-.375,.211,32,30,turn*.82),
                  (21.4,s*.136,.014,.148,11,11,turn*.55),(24.3,s*.12,.412,.127,-7,-7,turn*.72),
                  (26,s*.114,.479,.119,-12,-12,turn)])
    else:
        planted(f,'L',-.171,.269,-6)
        planted(f,'R',.171,-.302,43)
    pivot=f.pos('chest')
    left=c((0,-.071,.451,.258),(24,-.079,.462,.253),(47,-.064,.445,.266),(71,-.062,.433,.259))
    right=c((0,.323,-.054,-.167),(21,.331,-.025,-.176),(48,.312,-.066,-.159),(72,.329,-.078,-.163))
    bl=c((0,-5,8,-.24),(27,-6,5,-.22),(53,-4,10,-.28),(76,-3,9,-.25))
    free(f,pivot+left,v(-.34,.13,-1),19,6)
    sword(f,pivot+right,bl,v(.52,-1,-.2),-11,-2)
    return f
