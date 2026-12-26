"""Hand scale. Positions in the accepted rig space (+Y forward), time in frames."""
from motionio import *
from moves import torso
from functools import lru_cache
pole=File('refs/sw-moves-pole.glb')
steps=File('refs/sw-moves-walk.glb')
ref=pole.pose('pole-light1')
dur={n:ts[-1] for n,(ts,_) in steps.clips.items()}
dur['toss']=21.6
speeds={'walk':1.6*Y,'jog':4.4*Y,'run':6.6*Y,'strafeL':-2.2*X,'strafeR':2.2*X,'back':-2*Y,'guard-walk':2.2*Y}
def keys(n):
    if n in speeds:return steps.clips[n][0]
    if n=='toss':return np.round(np.r_[np.arange(0,21.6,.2),21.6],4)
    T=dur[n]
    return np.sort(np.r_[np.arange(T+1),.05,T-.05])
def polevec(a,b,c):
    axis=unit(ref.pos(c)-ref.pos(a));p=ref.pos(b)-ref.pos(a)
    return unit(p-axis*(axis@p))
pR=polevec('armR','foreR','handR')
pL=polevec('armL','foreL','gripL')
G0=ref.pos('gripR');L0=ref.pos('gripL')
D0=direction(ref)
H0=unit(direction(ref,'handR')-.51/sqrt(1+.51**2)*D0)
def left(f,G,P,reach=7,lift=0):
    f.arm('L',G,Z,Y,P,reach,lift)
def anchor(f):
    for k in sides:
        f.leg(k,ref.pos('foot'+k),ref.rot('foot'+k),polevec('leg'+k,'shin'+k,'foot'+k),True)
def poised(f,g,d,roll=0,rc=3,rise=0,p=pR):
    f.arm('R',g,d,unit(H0+roll*X),p,rc,rise)
def wind(f,h,trunk,gaze):
    hip=ref.rot('hips')@yaw(h[3])@pitch(h[4])@lean(h[5])
    c=ref.rot('chest')@yaw(trunk[0])@pitch(trunk[1])@lean(trunk[2])
    mid=mix(h[3:],trunk,.57)
    s=ref.rot('spine')@yaw(mid[0])@pitch(mid[1])@lean(mid[2])
    vec=mix(trunk,gaze,.68)
    neck=ref.rot('neck')@yaw(vec[0])@pitch(vec[1])@lean(vec[2])
    head=ref.rot('head')@yaw(gaze[0])@pitch(gaze[1])@lean(gaze[2])
    f.trunk(ref.pos('hips')+h[:3]*.001,hip,s,c,neck,head)
    anchor(f)
def ready(t):
    f=Frame()
    r=lambda a:curve(t,a,90)
    # A slow transfer to the back leg under the rising chest; trace a tiny oval
    # around a stationary mark. Solve grip depth on a sphere about the point.
    h=r([(0,0,0,0,0,0,0),(14,-13,17,-8,-1.8,.9,1),(37,0,10,10,.6,-.9,-1),
         (59,20,-23,-2,2.35,.1,-.65),(73,14,-14,-6,1.2,.6,-.1),(90,0,0,0,0,0,0)])
    c=r([(0,0,0,0),(17,-2.7,1.35,1.3),(40,1,-2,-.1),(63,2.6,.4,-1.25),(77,1.5,.8,-.5),(90,0,0,0)])
    wind(f,h,c,r([(0,0,0,0),(20,-1.6,.65,.3),(43,-1,-.65,.8),(66,1.1,.55,-.7),(90,0,0,0)]))
    left(f,L0+.001*r([(0,0,0,0),(19,-13,19,-10),(43,1,16,22),(66,17,-28,2),(81,7,-12,-4),(90,0,0,0)]),pL)
    x,z,b=r([(0,0,0,0),(20,-8,-12,-.022),(42,3,20,-.027),(65,18,-3,.026),(80,11,-6,.014),(90,0,0,0)])
    a=tip(ref)+.001*r([(0,0,0,0),(24,-4,1,-3),(48,1,4,6),(70,4,-2,-1),(90,0,0,0)])
    g=G0+.001*(x*X+z*Z)
    g[1]=a[1]-sqrt(1.7**2-(a[2]-g[2])**2-(a[0]-g[0])**2)
    poised(f,g,unit(a-g),b)
    return f
def toss(t):
    f=Frame()
    def r(a):return curve(t,a)
    # Throw in three phases. Sit back, turn from the waist, lead with the elbow.
    h=r([(0,0,0,0,0,0,0),(.7,0,0,0,0,0,0),(3,16,-30,-17,-6,0,2),
         (4.55,30,-49,-20,-12,-1,3),(6.1,17,-26,-7,-7,-.4,1),
         (8.8,-32,61,10,9,3,-2),(10.7,-42,82,-24,12,5,-3),
         (12.6,-39,69,-20,10,4,-2),(16.8,3,-2,4,-.5,-.5,.8),
         (19.3,3,-4,-2,-.4,.15,.1),(21.6,0,0,0,0,0,0)])
    c=r([(0,0,0,0),(1,0,0,0),(3.8,-15,-2,4),(5.5,-25,-5,7),
         (6.6,-18,-3,4),(9,12,5,-3),(10.6,17,8,-5),(13,12,6,-4),
         (17.3,-1,-1,.6),(19.8,-.35,.25,.4),(21.6,0,0,0)])
    wind(f,h,c,r([(0,0,0,0),(3,-4,-4,3),(6,-4,-6,4),(9,-2,-3,-1),
                  (11,-3,2,-3),(14,-3,.8,-1),(19,.4,-.5,.1),(21.6,0,0,0)]))
    L=r([(0,*L0),(.95,*L0),(2.7,-.212,.384,1.33),(4.45,-.25,.15,1.493),
         (5.85,-.204,-.034,1.563),(6.6,-.192,-.028,1.600),(7.4,-.196,.136,1.635),
         (8.3,-.197,.494,1.665),(9,-.147,.794,1.593),(9.86,-.112,.923,1.482),
         (11.25,-.079,.826,1.251),(13.1,-.064,.65,1.107),(14.8,-.088,.504,1.126),
         (17.4,-.127,.455,1.218),(19.4,-.113,.477,1.201),(21.6,*L0)])
    P=r([(0,*pL),(1,*pL),(3,-.95,-.2,-.74),(5,-.99,.1,-.42),
         (6.7,-.88,.65,-.16),(8,-.8,.52,-.53),(9.5,-.65,-.25,-.87),
         (11,-.79,-.41,-.69),(14,-.75,-.43,-.99),(18,*pL),(21.6,*pL)])
    reach,lift=r([(0,7,0),(1,7,0),(5,-5,12),(6.5,4,18),(9.2,25,15),
                  (11,21,4),(14,14,-2),(18,6.4,.6),(21.6,7,0)])
    left(f,L,P,reach,lift)
    poised(f,G0,D0)
    return f
def idle(t):
    f=Frame()
    r=lambda a:curve(t,a,120)
    # Settle over the left leg. The upper arm drops along the flank.
    h=r([(0,.064,-.035,.86,8,3,-4),(26,.055,-.026,.868,6,2,-3),
         (51,.06,-.022,.859,3,3,-3),(72,.072,-.033,.856,4,4,-5),
         (100,.069,-.036,.865,9,2,-4),(120,.064,-.035,.86,8,3,-4)])
    c=r([(0,6,5,11),(29,4,3,10),(44,-4,5,11),(60,-7,5,12),
         (76,-2,6,12),(102,7,4,10),(120,6,5,11)])
    gaze=r([(0,3,6,2),(20,1,3,1),(30,0,4,2),(39,-37,0,-2),(46,-49,-2,-3),
            (60,-47,0,-2),(67,-42,2,-2),(81,4,7,2),(88,6,6,3),(103,3,4,1),(120,3,6,2)])
    h[0]-=.127;h[2]+=.038;h[5]+=14
    c[2]+=4.
    torso(f,h,c,gaze)
    planted(f,'R',.123,.12,26);planted(f,'L',-.133,-.208,-11)
    L=r([(0,-.197,.156,.76),(32,-.211,.184,.788),(52,-.229,.148,.77),
         (78,-.19,.147,.759),(99,-.179,.166,.78),(120,-.197,.156,.76)])
    left(f,L+v(-.103,-.06,.079),v(-.37,-1,-.26),-4,-4)
    x,y,rake=r([(0,.306,.091,0),(29,.31,.097,.008),(55,.292,.122,.024),
                (76,.299,.105,.013),(104,.307,.088,-.004),(120,.306,.091,0)])
    D=unit(Z-rake*Y)
    # Take an underhand grip for the vertical carry. The grip origin never moves in the fist.
    f.arm('R',v(x-.022,y+.057,.6507),pitch(16)@-D,unit(Y+.23*X),v(.19,-1,-.13),7,-34)
    f.move('gripR',f.pos('gripR'),axes(D,-Y))
    return f
def guard(t,src=None):
    f=Frame()
    r=lambda a:curve(t,a,90)
    h=r([(0,-.018,.015,.797,24,6,-2),(16,-.034,.035,.786,22,7,-1),
         (39,-.019,.023,.81,25,5,-2),(65,.004,-.014,.799,27,6,-3),
         (79,-.004,-.009,.792,26,7,-2),(90,-.018,.015,.797,24,6,-2)])
    c=r([(0,46,7,-6),(18,44,8,-5),(42,47,5,-6),(67,49,6,-7),(82,47,8,-6),(90,46,7,-6)])
    look=r([(0,3,4,-1),(21,1,5,0),(46,4,1,0),(69,5,3,-2),(90,3,4,-1)])
    torso(f,h,c,look)
    if src:
        upper=f
        f=src
        f.trunk(f.pos('hips'),f.rot('hips'),yaw(c[0]*.63+angles(f.rot('hips'))[0]*.37)@pitch(7)@lean(-4),
                upper.rot('chest'),upper.rot('neck'),upper.rot('head'))
    else:
        planted(f,'R',.173,-.301,46);planted(f,'L',-.166,.255,-6)
    center=f.pos('chest')
    l=r([(0,-.116,.451,.265),(20,-.123,.46,.267),(47,-.108,.448,.271),
         (70,-.107,.444,.258),(90,-.116,.451,.265)])
    left(f,center+l,v(-.47,.22,-1),12,2)
    g=r([(0,.316,.024,.105),(22,.314,.034,.101),(46,.321,.026,.106),
         (72,.318,.018,.102),(90,.316,.024,.105)])
    f.arm('R',center+g,unit(v(-.081,1,.009)),unit(v(-.15,0,-1)),v(-.14,-1,.02),4,-2)
    return f
def stride(n,t):
    src=steps.pose(n,t)
    total=dur[n]
    u=t/total
    def r(a,lag=0):return curve(u-lag,a,1)
    if n=='guard-walk':return guard(u*90,src)
    x,y,z=src.pos('hips')
    f=src
    if n in ['back','strafeL','strafeR']:
        low=n=='back'
        side=0 if low else -1 if n=='strafeL' else 1
        a,b,c=angles(src.rot('chest'))
        h,tilt,rock=angles(src.rot('hips'))
        ch=(44 if low else 45-3*side)+.84*(a-(30 if low else 30-3*side))
        f.trunk(f.pos('hips'),f.rot('hips'),yaw(mix(h,ch,.62))@pitch(.6*tilt+2)@lean(.4*rock-2),
            yaw(ch)@pitch(b-3)@lean(c-3),yaw(19+side*2)@pitch(3)@lean(-3),
            yaw(4+side*2+.22*(a-32))@pitch(1+.23*(tilt-7))@lean(-1+.16*rock))
        dx,dy,dz,bank=r([(0,0,-.006,.004,0),(.14,-.016,.012,-.013,-.033),(.33,-.01,.023,.008,-.048),
            (.53,.004,.014,.012,.006),(.71,.019,-.019,-.01,.046),(.86,.011,-.025,.013,.032),(1,0,-.006,.004,0)],.045)
        g=v(.306+.62*x+dx-side*.009,-.04+dy+y,.965+.44*(z-.796)+dz)
        a=unit(v(.012*side,1.62,1.25)-g)
        poised(f,g,a,bank)
        left(f,v(-.127+x-dx+.013*side,.484+y-dy*.65,1.184+z-.795+dz*.61),pL)
        return f
    # Oppose the driving thigh. The left hand rises as the right foot reaches.
    a,b,c=angles(src.rot('chest'))
    h,tilt,rock=angles(src.rot('hips'))
    walk=n=='walk';fast=n=='run'
    bias= -5 if walk else (8 if fast else 4)
    chest=bias+a*(.83 if walk else .75)
    rise=b+(4.2 if fast else -.5)
    f.trunk(f.pos('hips'),f.rot('hips'),yaw(mix(h,chest,.55))@pitch(mix(tilt,rise,.63))@lean(.33*rock+.67*c),
            yaw(chest)@pitch(rise)@lean(.78*c-1),yaw(chest*.52)@pitch(.54*rise)@lean(.4*c-1),
            yaw(chest*.18)@pitch(rise*.22-1)@lean(.16*c-1))
    if walk:
        L=r([(0,-.221,-.214,.862),(.065,-.23,-.234,.846),(.24,-.253,.042,.794),
             (.463,-.162,.389,.979),(.54,-.142,.414,.998),(.66,-.176,.305,.894),
             (.81,-.199,.043,.806),(1,-.221,-.214,.862)])
        L[0]-=.047*smooth((.22-abs(L[1]-.032))/.16)
        left(f,L,v(-.22,-1,-.27),-2,-2)
        g=r([(0,.291,.326,1.12),(.132,.28,.333,1.117),(.32,.285,.298,1.155),
             (.535,.301,.263,1.102),(.693,.326,.269,1.14),(.82,.317,.29,1.159),(1,.291,.326,1.12)])
        rake,roll=r([(0,40,.22),(.195,38,.15),(.418,41,.11),(.642,43,.18),(.814,40,.26),(1,40,.22)])
        d=unit(v(-.086,-cos(radians(rake)),sin(radians(rake))))
        g+=v(.007,.073,.101)
        f.arm('R',g,-d,unit(v(roll,.6,.84)),v(.31,-1,-.65),9,2)
        f.move('gripR',f.pos('gripR'),axes(d,unit(v(roll,.6,.84))))
    else:
        # Upper arm swings through vertical; forearm folds as the elbow comes
        # forward. Construct wrist arc in the plane of the swing before IK.
        drive,bend_,rc,cross=r([(0,-49,86,-13,.1),(.058,-53,84,-14,.08),
            (.165,-43,82,-9,.12),(.31,-12,91,5,.22),(.465,15,104,14,.44),
            (.537,19,107,16,.49),(.647,12,104,12,.39),(.817,-22,89,-4,.13),
            (.922,-39,85,-10,.08),(1,-49,86,-13,.1)])
        if fast:
            drive=drive*1.31-2
            bend_+=16
        else:
            drive=drive*1.03
            bend_+=9
        f.attached('shoulderL',f.rot('chest')@yaw(rc)@lean(1))
        f.attached('armL')
        A=f.pos('armL')
        up=unit(pitch(-drive)@-Z-.33*X)
        fore=unit(pitch(-drive-bend_)@-Z+.90*cross*X)
        L=A+.315*up+.359*fore
        left(f,L,up,rc,1)
        dx,dy,dz=r([(0,0,.074,.006),(.075,-.002,.083,-.012),(.19,.008,.053,-.011),
             (.31,.017,-.004,.009),(.454,.009,-.069,.026),(.571,.01,-.085,.002),
             (.708,.018,-.051,.008),(.823,.015,.015,.027),(.93,.001,.059,.019),(1,0,.074,.006)])
        rake,swivel,roll=r([(0,-6,-.025,-.16),(.168,-5,.007,-.19),(.36,-4,.019,-.23),
                  (.61,-4.7,-.018,-.17),(.843,-6.8,-.047,-.13),(1,-6,-.025,-.16)],.052)
        if fast:
            g=v(.298+.48*x+dx,-.163+dy,.905+dz+.75*(z-.872))
            rake-=1.9
        else:
            g=v(.302+.48*x+dx,.006+dy,.829+dz+.65*(z-.862))
        d=unit(v(swivel,1,sin(radians(rake))))
        f.arm('R',g,d,unit(v(roll,0,-1)),v(.41,-1,-.19),(-14 if fast else -4)+rc*-.43,-3)
    return f
@lru_cache(maxsize=4096)
def control(n,t):
    if n in speeds:return stride(n,t)
    return globals()[n](t)

def drape(n,t,f):
    # Cloth is animated in world space. The chest turns inside the upper cape,
    # the hem follows a further two frames later. The skirts also react to knees.
    def past(lag):
        u=t-lag
        return control(n,round(max(0,u) if n=='toss' else u%dur[n],5))
    a=past(2);b=past(4);k=past(3)
    ch=angles(f.rot('chest'));hip=angles(f.rot('hips'))
    s=speeds.get(n,O)
    drag=max(0,s[1]); side=s[0]
    c1,c2=angles(a.rot('chest')),angles(b.rot('chest'))
    da=f.pos('chest')-a.pos('chest');db=f.pos('chest')-b.pos('chest')
    yaw1=mix(ch[0],c1[0],.76);yaw2=mix(ch[0],c2[0],.85)
    slack=1 if n not in ('toss','ready') else 0
    basepitch=ch[1]*.76+c1[1]*.24
    p=9.74+(basepitch-2.5)*.86+2.3*drag+slack*4.5+42*da[1]-32*da[2]
    q=8.37+(c2[1]-2.5)*.52+4.1*drag+slack*4.5+38*db[1]-21*db[2]
    cape=yaw(yaw1)@pitch(p)@lean(5.8*side+59*da[0])
    hem=yaw(yaw2)@pitch(q)@lean(8.6*side+56*db[0])
    # The skirt hem must clear the sweeping thigh, including during transfer.
    lead=angles(k.rot('hips'))
    if n in speeds:
        front,back=[angles(f.rot(j))[1] for j in ('skirtF','skirtB')]
        front-=5;back+=5
    elif n=='idle':
        front=-28-.6*lead[1];back=9+.6*lead[1]
    elif n=='guard':
        front=-43-.6*lead[1];back=14+.6*lead[1]
    else:
        front=-39.21-(lead[1]-3.4)*.6-80*(f.pos('hips')-k.pos('hips'))[1]
        back=14.83+(lead[1]-3.4)*.45+65*(f.pos('hips')-k.pos('hips'))[1]
    swing=hip[0]*.57+lead[0]*.43
    fwd=yaw(swing)@pitch(front)@lean(3*side+54*(f.pos('hips')-k.pos('hips'))[0])
    rear=yaw(swing)@pitch(back)@lean(4*side+61*(f.pos('hips')-k.pos('hips'))[0])
    weight=smooth((dur[n]-t)/4.8)*smooth(t/2) if n=='toss' else 1
    for (j,*_),rot in zip(cloth,(cape,hem,fwd,rear)):
        if n=='toss' and weight<1:
            r=mix(ref.rot(j),rot,weight)
            rot=axes(r[:,0],r[:,1])
        f.attached(j,rot)
