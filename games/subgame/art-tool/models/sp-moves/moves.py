from stage import *
from types import SimpleNamespace
from math import tau
# All timings in frames. Curves have monotonic tangents, with a flat
# tangent at reversals and duplicated holds to set up the gags.
def K(f,*pairs):
    if f<=pairs[0][0]:return pairs[0][1]
    if f>=pairs[-1][0]:return pairs[-1][1]
    i=next(i for i,r in enumerate(pairs) if r[0]>f)-1
    a,x=pairs[i];b,y=pairs[i+1];u=(f-a)/(b-a)
    def seg(i):
        t,v=pairs[i];t1,v1=pairs[i+1]
        return (v1-v)/(t1-t)
    def tangent(k):
        if k<=0 or k>=len(pairs)-1:return 0
        d,e=seg(k-1),seg(k)
        return 2*d*e/(d+e) if d*e>0 else 0
    return mix(x,y,u*u*(3-2*u))+(b-a)*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
def B(f,a,b,c,d=None):
    if d is None:return K(f,(a,0),(b,1),(c,0))
    return K(f,(a,0),(b,1),(c,1),(d,0))
def diff(a,b,u):
    n=max(len(a),len(b))
    return tuple(mix(x,y,u) for x,y in zip(pad(a,n),pad(b,n)))
def blend(a,b,u):
    p=Pose()
    for attr in ('shift','hip','belly','body','look','turn','jaw','tail','muzzle','tongue'):setattr(p,attr,diff(getattr(a,attr),getattr(b,attr),u))
    for attr in ('stretch','nod','center'):setattr(p,attr,mix(getattr(a,attr),getattr(b,attr),u))
    for attr in ('arm','foot','ear','eye'):
        for s in (1,-1):getattr(p,attr)[s]=diff(getattr(a,attr)[s],getattr(b,attr)[s],u)
    if a.air!=None and b.air!=None:p.air=mix(a.air,b.air,u)
    return p
def keys(f,*pairs):
    if f<=pairs[0][0]:return pairs[0][1]
    for (t,a),(u,b) in zip(pairs,pairs[1:]):
        if f<=u:return blend(a,b,K(f,(t,0),(u,1)))
    return pairs[-1][1]
def pair(common,other=None):return {1:common,-1:other if other!=None else common}
class Pose:
 def __init__(self,shift=(0,0,0),body=(0,),look=(-4,),arm=(1,21,18,10),foot=(),jaw=(.04,),eye=(0,),hip=(0,),ear=(0,),tail=(0,),turn=(0,),stretch=0,nod=0,air=None,center=.57,belly=(0,0,0),muzzle=(-42,0,14),tongue=(0,-13,-4)):
    for k,x in locals().copy().items():
        if k=='self':continue
        if k in ('arm','foot','eye','ear') and type(x)!=dict:x=pair(x)
        setattr(self,k,x)
    self.ball=None

def idle(f):
    t=tau*f/72
    p=Pose()
    s1=B(f,6,12,16,21);s2=B(f,24,29,32,37)
    j=B(f,15,19,23)+B(f,31,35,40)
    warm=B(f,40,49,55,63)
    tic=sin(5*t+.45)*(1-.79*warm)
    p.shift=(.094*(s2-s1)+.019*cos(t),0,-.071*j+.018*sin(2*t)-.011)
    p.stretch=.013*sin(2*t-.8)-.016*j
    p.hip=(0,12*(s1-s2),6*cos(2*t))
    p.body=(8+14*j,-11*s1+12*s2,11*sin(2*t))
    p.look=(-3+17*j+6*sin(2*t-.6)+13*warm,10*cos(t-.6),-16*cos(t-.4))
    p.foot=pair((.032*s1,.093*s1,.187*s1,-19*s1,11*s1,3*s1,.04*s1),(.043*s2,.103*s2,.204*s2,-24*s2,-12*s2,0,.05*s2))
    for s in (1,-1):
        p.arm[s]=(67+13*s*tic+28*warm,10,114+21*s*tic+18*warm,-46,14,11,36,4+13*warm,-13+8*warm,.18)
        p.eye[s]=(max(B(f,17,19,22),B(f,34,36,38,41),B(f,62,64,67)),.28+.52*s*cos(t),-9+8*j)
        p.ear[s]=(16*j+9*sin(2*t-.5*s),-13+12*sin(t),13*sin(2*t-1))
    p.jaw=(.12+.31*j+.10*cos(2*t)+.31*warm,.08+warm)
    p.muzzle=(-37-9*j,-14-16*warm,12,7*cos(t)+3)
    p.tongue=(0,-31,-14)
    p.belly=(.018*cos(t-1),0,-.018*j)
    p.tail=(20*sin(t),-4+13*sin(t-.6),10*sin(2*t),14*sin(t-.8),19*sin(t-1),11*cos(t),24*sin(t-1.6),6*cos(t-1.6))
    return p

def stride(f,run=False,carry=False):
    # Two plants per cycle, separated by true ballistic flight. The mid
    # stance passes under the hip at the same speed as the game capsule.
    period=15 if run else 24
    stance=4.5 if run else 10
    speed=(3.4 if run else 1.4)/30
    half=stance*speed*.5
    t=tau*(f-1)/period
    travel=(f-1)%(period*.5)
    b=cos(2*(t-pi*stance/period))
    flight=max(0,travel-stance)/(period*.5-stance)
    air=4*flight*(1-flight)*(.067 if run else .031)
    hip=cos(t-.53)
    p=Pose()
    p.shift=((.063 if run else .074)*cos(t-1.04),-.037 if run else -.016,air+(.002-.042*b if run else -.005-.035*b))
    p.hip=(10 if run else 6,-8*sin(t+.91),(-21 if run else -18)*hip)
    p.belly=((.052 if run else .044)*cos(t-1.92),.023*sin(2*t-1.8),-.018*cos(2*t-2.4))
    p.body=(38+6*cos(2*t-2) if run else 13+9*b,10*sin(t-.47),(27 if run else 21)*cos(t-.31))
    p.stretch=-.015*b
    p.look=(5+8*cos(2*t-2.6) if run else -8+7*cos(2*t-3),-9*cos(t-.1),-10*cos(t-.76))
    for s in (1,-1):
        a=(f-1+(period/2 if s<0 else 0))%period
        ph=a*tau/period
        if a<=stance:
            x=yaw=h=bend=z=0
            y=half-speed*a
        else:
            r=(a-stance)/(period-stance)
            sweep=sin(pi*r)
            # Lead with the knee. Trail with the heel, flick toes up,
            # then retract the foot just before contact.
            if run:
                y=K(r,(0,-half),(.14,-.35),(.39,-.185),(.64,.207),(.85,.35),(1,half))
                z=K(r,(0,0),(.21,.187),(.43,.192),(.69,.18),(.82,.137),(1,0))
                h=K(r,(0,0),(.23,54),(.42,21),(.72,-42),(.86,-23),(1,0))
                bend=.093*sin(pi*r)**1.8
            else:
                y=K(r,(0,-half),(.115,-.28),(.34,-.13),(.65,.256),(.84,.29),(1,half))
                z=K(r,(0,0),(.08,.049),(.27,.166),(.53,.205),(.75,.178),(1,0))
                h=K(r,(0,0),(.25,41),(.39,24),(.69,-41),(.86,-28),(1,0))
                bend=.108*sin(pi*r)**2
            z+=air
            x=(.09 if run else .082)*sweep**2
            yaw=s*18*sweep**2
        p.foot[s]=(x,y,z,h,yaw,0,bend)
        row=cos(ph-.29)
        p.arm[s]=(14-96*row if run else 3-78*row,
            49+21*sin(ph-.12) if run else 34+14*sin(ph),
            48-103*cos(ph-.69) if run else 34-83*cos(ph-.64),
            28+21*row-16*sin(ph) if run else 24+16*row,13,28 if run else 12,10-20*row,8+14*sin(ph),11,.24 if run else .17)
        p.ear[s]=(13+12*cos(2*t-2.12),(-25 if run else -10)+14*sin(2*t-.76),13*cos(2*t-2.75))
    if carry:
        p.arm[-1]=(-52+8*cos(t-.33),33,-72+12*cos(t-.79),-16,-124,31,-33,3,0,.20)
        p.body=(32+7*b,13*sin(t),19*cos(t-.3)-11)
        p.look=(-5+6*cos(2*t-2.6),-7-7*cos(t-.1),-16+7*cos(t))
    p.jaw=(.72+.22*sin(2*t-.7) if run else .28+.19*sin(2*t),0,.27*cos(t))
    p.muzzle=(-55+5*cos(2*t),-14,18,4*cos(t)) if run else (-45,-8,13,6*cos(t))
    p.tongue=(4,4,10) if run else (0,-24,-7)
    p.eye=pair((.15,-.59 if run else .35,19),(-.16,.15 if run else .8,14))
    p.tail=(-16+23*cos(t),5+14*cos(t-.48),19+13*sin(2*t-.3),-15+15*cos(t-.92),-19+16*cos(t-1.1),-7+11*sin(2*t-1.2),20*cos(t-1.8),7*sin(t))
    if run:p.tail=(-55+16*cos(t),5+13*cos(t-.35),8+12*sin(2*t-.45),-7+13*cos(t-1),-23+13*cos(t-1.1),-51+10*sin(2*t-1.4),3+21*cos(t-1.85),16*sin(t))
    return p

def aimshot(f):
    t=tau*f/30;w=sin(t)
    p=Pose((-.098,-.017,-.023+.016*w),(-18+3*w,-7,-21+5*w),(-5,-12+5*sin(t-.7),8+4*w),
        pair((81,35,98,31,16,-7,28,8,0,.23),(-115,68,-162,56,-47,28,-12,27,7,.24)),
        pair((.035,.195,.253+.017*w,-54,-26,13,.019),()),(.72+.05*w,.83,.38),
        pair((-.37,.17,23),(1,-.78,28)),(0,-9,-26),pair((-10+8*w,0),(23+7*w,-15,15)),
        (-37+8*w,-13,4,-12,-14+12*sin(t-.8),-27,19*sin(t-1.7),3),
        muzzle=(-47,-6,15,8),tongue=(79+6*w,99+5*w,8+3*sin(t-.7),36,28,6))
    p.belly=(.018,.03,0)
    return p

clips={'idle':(72,1,idle),'walk':(24,1,stride),'run':(15,1,lambda f:stride(f,True)),'aim':(30,1,aimshot)}

def carry(f):
    t=tau*f/60; tip=cos(t-.4)
    p=Pose((.085*sin(t),-.012,-.005+.022*cos(2*t)),(-11+6*cos(t),-11*sin(t),-15+11*sin(t)),(-21+7*cos(2*t-.7),15*tip,33*sin(t-.8)),
        pair((-26+32*sin(t),39,12+31*sin(t-.5),24,5,10,-6,-3),(-61,19,-99,-47,-126,24,-32,1,-4,.16)),
        jaw=(.35+.11*cos(3*t),.67,.5),muzzle=(-43,-43+5*cos(3*t),15,6,12),tongue=(0,-36,-9),hip=(0,10*sin(t),-6),stretch=.012*sin(2*t+.25),
        tail=(18+8*cos(t),1+3*sin(t),-4,8,12*sin(t-.8),-14,14*sin(t-1.7),5*cos(t)))
    for s in (1,-1):
        p.eye[s]=(B(f,12,14,15,18)+B(f,38,40,43),.57+s*.56*tip,-11)
        p.ear[s]=(-6+11*cos(2*t-.6*s),13*sin(t-.3),11*cos(2*t-.6))
    return p

def knead(f):
    p=Pose()
    down=K(f,(0,0),(3,-.13),(8,1),(18,1),(23,.43),(26,.51),(30,.08),(34,-.05),(36,0))
    gather=K(f,(16,0),(21,1))
    end=B(f,29,36,46)
    pat=sin((f-20)*pi/3)*B(f,18,21,26,30)
    dig=sin((f-8)*pi/3.8)*B(f,5,8,16,19)
    p.shift=(.045*dig, -.058*down,-.073*down-.023*pat)
    p.hip=(22*down,5*dig,0)
    p.body=(67*down+11*pat,16*dig,-21*dig-14*end)
    p.look=(42*down-7+9*pat,-18*dig+18*end,-12*end+8*dig)
    p.stretch=-.024*down
    p.tail=(8*down,0+7*dig,-5*down,8,10*sin(f*.34),5*pat,17*sin(f*.34-1.4),4)
    lick=B(f,24,27,32,35)
    p.tongue=diff((0,-26,-8),(63*cos((f-26)*.48),112,68,-48,28*cos((f-26)*.48)),lick)
    p.muzzle=(-45-6*down,-11+10*lick,17,6*dig)
    p.scoop=K(f,(0,0),(6,0),(9,1.6),(18,1.6),(21,1),(28,1),(34,0))
    p.jaw=(.21+.65*lick,.98*lick,lick*cos((f-28)*.73))
    for s in (1,-1):
        p.eye[s]=(.15*down+B(f,4,6,9)+.87*B(f,27,29,32),.18-.55*down+end*s*.42,8)
        p.ear[s]=(9*down+5*s*dig,-12*down,5*pat)
        scoop=(85+34*s*dig,23,94+40*s*dig,-24,0,12,19,-8,-10,.07)
        clap=(76,17,111+14*pat,-26-4*pat,12,15,34,1,2,.24)
        p.arm[s]=diff(diff((10,22,27,12),scoop,sat(f/6)),clap,gather)
        p.arm[s]=diff(p.arm[s],(3,28,16,16) if s==1 else (68,39,114,6,9,26,19,3,1,.18),end)
    return p

def throw(f):
    if f==0:return aimshot(0)
    p=aimshot(0)
    load=B(f,0,4,7)
    whip=K(f,(4,0),(7,.26),(10,1),(12,1),(20,0))
    tw=K(f,(0,0),(8,0),(10,29),(13,167),(16,308),(18,360))
    p.turn=(0,0,tw)
    p.shift=(K(f,(0,-.098),(4,-.121),(9,0),(12,.044),(18,0)),K(f,(0,-.017),(4,-.071),(9,.06),(14,0)),
        K(f,(0,-.023),(4,-.089),(10,.053),(14,.006),(18,-.098),(21,-.011)))
    settle=B(f,14,21,26)
    p.body=(K(f,(0,-18),(4,-31),(8,-3),(10,34),(15,18),(19,14),(21,3)), -7-15*load+28*whip,-21-16*load+41*whip-11*B(f,7,9,11)+18*settle)
    p.hip=(6*whip,-9+6*whip,-26-6*load+42*whip+24*settle)
    p.belly=(.018-.046*whip,.03-.064*whip,-.023*load)
    p.stretch=-.026*load+.026*whip-.038*B(f,14,18,21)
    p.look=(-5-13*load+21*whip,-13.93-13*load+24*whip,8-21*B(f,7,11,12,16)+12*B(f,13,16,19))
    sweep=K(f,(0,-115),(3,-78),(6,-131),(8,-192),(9,-251),(11,-321),(15,-398),(21,-354))
    p.arm[-1]=(sweep,68-44*B(f,8,9.7,12,17)-39*B(f,16,21,32),K(f,(0,-162),(3,-109),(6,-144),(8,-207),(9,-257),(11,-308),(15,-411),(21,-337)),
                K(f,(0,56),(5,50),(7,65),(8,64),(9,7),(11,-24),(15,59),(21,18)),-47+72*whip,28-38*B(f,8,10,15,21),-12+43*whip,27-16*whip-19*B(f,12,20,32),7,.24*(1-B(f,12,19,32)))
    p.arm[1]=diff(p.arm[1],(-78,57,-99,36,18,1,-32,11,3,.17),B(f,4,10,13,21))
    p.arm[1]=diff(p.arm[1],(2,21,28,14),B(f,15,21,32))
    # Hop clear while the body spins, then absorb weight on two feet.
    leg=K(f,(0,1),(4,1.04),(8,0))
    hang=B(f,9,13,14,18)
    p.foot[1]=(.035*leg+.092*hang,.195*leg+.13*hang,.253*leg+.11*hang,-54*leg-26*hang,-26*leg,13*leg,.019*leg)
    p.foot[-1]=(.12*hang,-.164*hang,.179*hang,46*hang)
    p.air=K(f,(0,0),(8,0),(13,.194),(18,0))
    p.eye=pair(diff(p.eye[1],(1,-.65,25),B(f,8,10,12,15)),diff(p.eye[-1],(-.42,.62,8),B(f,9,14,26)))
    p.jaw=(.72-.52*load+.37*whip-.53*settle,.83*(1-whip),.38-.54*whip)
    p.tongue=diff(p.tongue,(0,-20,-7),K(f,(0,0),(4,1)))
    p.muzzle=diff(p.muzzle,(-57,-17,21),B(f,3,10,16,21))
    p.tail=diff(p.tail,(-59,8,18,-26,23,-6,28,-13),B(f,5,13,14,21))
    p.ear=pair((-10+31*whip,-34*whip,19*whip),(23+7*whip,-15-11*whip,15-whip))
    return p

def star():
    # Spent. The hands and knees have flown out into a five-pointed star.
    return Pose((0,0,0),(0,),(3,6,-7),(-137,62,-145,62,-22,-9,-17,16,4,.22),
        (.194,-.179,.022,-19,25,-7,.014),(.07,),(1,-.28,-29),ear=(26,-12,21),
        tail=(59,-9,3,-46,-11,8,8),turn=(-91,),air=0,center=.5,muzzle=(-61,-4,24))

def faceplant():
    return Pose((0,-.046,0),(16,),(-3,5,6),pair((3,87,16,77,-13,-6,0,8,0,.22),(-11,73,5,74,-22,-6,0,8,0,.17)),
        pair((.085,.085,.005,28,23),(.026,.062,.03,41,-8)),(.04,),(1,-.7,-16),
        ear=(28,-9,17),tail=(-16,-7,17,7,-17,-9,24,0),turn=(114,),air=0,center=.62,muzzle=(-61,7,23))

def recover(f,front=False):
    tuck=Pose((0,-.05,-.091),(37,), (28,7), (85,24,111,-9,0,22,32,7,3,.18),(.016,.134,.144,-26,8,0,.055),(.42,),(1,),hip=(19,),turn=(-26,),air=0,tail=(43,-8,0,-27),stretch=-.045,muzzle=(-56,6,17))
    lift=Pose((0,0,-.018), (31,),(-23,8), (40,43,56,21,0,0,18,6,0,.21),(),(.85,),(-.41,.74),turn=(16,),air=.075,tail=(3,1,-6,-5,0,8),muzzle=(-50,-19,17))
    squat=Pose((0,-.021,-.095),(37,),(14,),(-63,74,-74,48,22,8,-16,10,0,.16),jaw=(.36,),eye=(1,),hip=(12,),stretch=-.046,air=0,muzzle=(-57,6,16))
    pop=Pose((0,0,.039),(-19,),(-14,-12),(24,61,39,40,10,5,7,7,5,.16),jaw=(.81,),eye=(-.38,.81),stretch=.029,air=0,muzzle=(-52,-19,15))
    if front:
        coil=Pose((0,0,-.05),(14,),(-22,), (86,28,91,-4,12,7,31,0),(.05,.12,.063,19),(.18,),(1,),turn=(87,),air=0,tail=(17,-11,8,12),muzzle=(-61,8,24))
        p=keys(f,(0,faceplant()),(6,coil),(12,lift),(16,squat),(22,pop),(30,Pose(air=0)))
    else:
        rock=Pose((0,0,0),(24,),(27,), (101,72,126,57,5,14,25),(.106,.279,.203,-61,7,0,.073),(.31,),(1,),hip=(6,),turn=(-114,),air=0,tail=(53,9,2,-46,-13,-4),muzzle=(-58,3,21))
        p=keys(f,(0,star()),(7,rock),(13,tuck),(17,squat),(23,pop),(30,Pose(air=0)))
        p.air+=.056*B(f,12,15,17)+.015*B(f,8,10,12)
        if f<7:
            p.arm=pair(diff((223,62,215,62,-22,-9,-17,16,4,.22),rock.arm[1],K(f,(0,0),(7,1))))
    for s in (1,-1):
        p.ear[s]=diff(p.ear[s],(22*B(f,5,14,20),-29*B(f,10,17,23),14*B(f,12,19,24)),B(f,5,11,23,30))
    if f==0:return faceplant() if front else star()
    return p

def fall(f,front=False):
    rest=faceplant() if front else star()
    if f>=26:return rest
    scream=dict(jaw=(1.35,),eye=(-.68,.86,-9),muzzle=(-55,-28,21),tongue=(0,7,10))
    if front:
        trip=Pose((-.043,0,-.056),(24,13),(3,5,-5),(-58,74,-91,59,0,-9,-21,14,6,.17),pair((),(.068,-.152,.161,35)),turn=(0,),air=0,**scream)
        fly=Pose((0,0,.025),(-18,),(-33,-12),(64,81,95,67,9,-7,11,17,0,.24),pair((.088,-.214,.124,46),(.13,-.126,.198,34)),ear=(4,-31,9),turn=(53,),tail=(13,-23,-19,2,8,-11),air=.19,**scream)
        bump=Pose((0,0,-.021),(3,),(4,),(-29,71,-38,51,8,0,-16,4,6,.17),pair((.094,-.168,.021,12),(.047,-.264,.071,37)),(.18,),(1,-1,17),ear=(36,19,22),turn=(133,),tail=(-21,12,18,-14,-17,13,-18),air=0,stretch=-.052,muzzle=(-58,14,21))
        rebound=Pose((0,0,.007),(14,),(-11,3), (28,77,55,65,3,-6,0,11,3,.21),pair((.115,-.142,.044,38),(.087,-.121,.012,25)),(.52,),(1,-.52,-28),ear=(17,-25,13),turn=(111,),tail=(12,-7,20,9,2,-15,-15),air=.086,muzzle=(-53,-10,14))
        p=keys(f,(0,Pose(air=0)),(3,trip),(6,trip),(10,fly),(15,bump),(19,rebound),(26,rest))
        p.turn=(K(f,(0,0),(6,0),(10,54),(15,130),(17,134),(21,107),(26,114)),)
        p.air=K(f,(0,0),(6,0),(10,.17),(12,.142),(15,0),(19,.089),(23,0))
        p.advance=K(f,(0,0),(6,0),(10,.104),(16,.065),(24,0))
    else:
        shock=Pose((0,-.04,-.077),(-25,),(-6,8),(75,72,141,52,17,-7,15,17,7,.23),air=0,stretch=-.028,**scream)
        fly=Pose((0,0,.009),(12,),(29,8),(62,81,126,60,19,-9,13,11,0,.22),pair((.109,.258,.191,-59,11),(.078,.306,.139,-42,24)),ear=(18,28,5),turn=(-61,),tail=(51,-9,3,-32,-8),air=.18,**scream)
        sit=Pose((0,0,-.046),(38,),(45,7),(-4,72,27,72,18,-7,9,14,3,.2),(.102,.241,.083,-48,12),(.28,),(1,-.4,17),hip=(29,),turn=(-55,),tail=(64,-13,8,-51,-16,2),air=0,stretch=-.048,muzzle=(-62,6,22))
        topple=Pose((0,0,-.03),(7,),(9,5),(-78,82,-117,74,-21,-7,-11,12,2,.21),pair((.13,.197,.142,-49,21),(.09,.27,.107,-39,9)),(.32,),(1,-.74,19),ear=(29,15,23),turn=(-110,),tail=(61,-9,3,-48,-11,4,8),air=0,muzzle=(-58,10,21))
        recoil=Pose((0,0,.023),(0,),(8,-8),(-119,70,-126,69,-18,-7,-17,15,7,.23),(.16,.118,.065,-35,17),(.66,),(1,-.46,-17),turn=(-83,),tail=(57,5,2,-55,-11,3,6),air=.089,muzzle=(-55,-9,16))
        p=keys(f,(0,Pose(air=0)),(3,shock),(5,shock),(10,fly),(14,sit),(15,sit),(19,topple),(22,recoil),(26,rest))
        p.turn=(K(f,(0,0),(5,0),(10,-61),(14,-54),(15,-55),(19,-108),(23,-84),(26,-91)),)
        p.air=K(f,(0,0),(5,0),(9,.18),(14,0),(19,0),(22,.083),(26,0))
        p.advance=K(f,(0,0),(5,0),(12,-.103),(20,-.041),(26,0))
    return p

def big(f):
    if f>=39:return faceplant()
    # The snowball is a game attachment. Animate its centre between the palms.
    stoop=Pose((0,-.035,-.097),(28,),(6,), (84,10,98,-13,0,14,34,-4,2,.24),jaw=(.31,),eye=(.26,-.7,19),hip=(16,),stretch=-.033,muzzle=(-56,8,22),air=0)
    brace=Pose((0,0,-.036),(-28,),(-17,), (62,17,97,-5,20,12,28,7,2,.24),jaw=(.81,),eye=(1,),hip=(-8,),stretch=-.011,muzzle=(-61,6,21),air=0)
    launch=Pose((0,.014,.015),(9,),(-12,), (114,17,122,-7,16,-4,36,19,6,.24),jaw=(1.23,),eye=(-.56,.72),hip=(8,),stretch=.04,air=.086,muzzle=(-55,-26,19))
    if f<=24:
        p=keys(f,(0,stoop),(4,stoop),(13,brace),(20,brace),(24,launch))
        wob=sin((f-8)*.61)*B(f,6,11,19,24)
        p.body=(p.body[0]-8*B(f,15,20,23),18*wob,7*wob)
        p.shift=(.077*wob,*p.shift[1:])
        p.look=(p.look[0],-23*wob,-22*wob)
        p.eye=pair((p.eye[1][0]*(1-B(f,12,15,17,19)),.47),(p.eye[-1][0],-.18))
        p.tail=(26*wob,6,11,9,-17*wob,0,26*wob)
        p.ear=pair((23*abs(wob),-21*wob,14*wob),(18*abs(wob),18*wob,11*wob))
        p.ball=(.186*wob,K(f,(0,.780),(4,.780),(9,.719),(14,.578),(20,.582),(24,.790)),K(f,(0,.373),(4,.373),(14,.781),(20,.748),(24,.92)))
    else:
        p=keys(f,(24,launch),(28,fall(11,True)),(33,fall(17,True)),(39,faceplant()))
        p.air=K(f,(24,.086),(27,.169),(33,0),(36,.039),(39,0))
    return p

clips.update({'knead':(36,0,knead),'carry':(60,1,carry),'carry-run':(15,1,lambda f:stride(f,True,True)),
'throw':(21,0,throw),'throw-big':(39,0,big),'fall-back':(33,0,fall),'fall-front':(33,0,lambda f:fall(f,True)),
'up':(30,0,recover),'up-front':(30,0,lambda f:recover(f,True))})

def hit(f):
    # Hold the squash, then fling the snow off with a single broad reversal.
    smack=B(f,0,2,7,11)
    crumple=B(f,0,3,7,12)
    shake=K(f,(0,0),(3,-23),(7,-18),(10,49),(13,-32),(15,0))
    p=Pose()
    p.shift=(.046*sin(f*.53)*B(f,2,6,10,15),-.086*smack,-.087*crumple)
    p.stretch=-.048*crumple
    p.nod=-.039*crumple
    p.belly=(.019*crumple,.049*B(f,1,4,7,11),0)
    p.body=(-37*smack+24*B(f,7,11,15),15*smack,.61*shake)
    p.look=(-4+13*smack+18*B(f,7,10,12,15),-.51*shake,shake)
    p.arm=pair(diff((1,21,18,10),(72,77,125,69,-26,-11,16,16,9,.23),B(f,0,3,7,14)),diff((1,21,18,10),(96,61,147,46,29,-11,18,19,14,.23),B(f,1,4,9,15)))
    p.jaw=(.05+.28*smack+.59*B(f,8,12,15),0,-.63*smack)
    p.muzzle=(-44-19*smack,17*smack,24,8*smack)
    p.tongue=(0,-26,-6)
    p.eye=pair((B(f,0,2,10,14),.34-1.48*smack,23*smack),(B(f,0,2,12,15),.64-1.5*smack,29*smack))
    p.tail=(29*smack,9*smack,-19*smack,-14*smack,shake*.41,-6,25*smack)
    for s in (1,-1):
        p.ear[s]=(26*B(f,2,5,10,15)+.47*s*shake,-37*B(f,0,4,7,11)+19*B(f,8,11,15),13*crumple)
    return p

def dizzy(f):
    t=tau*f/60
    # Each crossing gets a long, utterly precarious balance on one paw,
    # then a catch and a much shorter step back to the midline.
    def sway(frame):
        u=frame%60
        return B(u,0,9,16,30)-B(u,30,39,46,60)
    tip=sway(f)
    lag=sway(f-3)
    catch=B(f%30,14,20,22,28)
    p=Pose((-.069*tip-.062*catch*tip,-.021+.039*catch,-.02-.066*catch-.035*(1-tip**2)),
        (5+15*cos(t)+10*catch,-43*tip,17*cos(t*2-.37)),
        (-2+16*cos(t-.2),-41*lag+6*sin(t-.6),-14*sin(t+.23)+12*cos(t)),
        jaw=(1.07+.083*sin(t*2),.54,.49*sin(t+.4)),
        hip=(6,16*tip,-17*cos(2*t)),stretch=-.019-.031*catch,
        belly=(.049*lag,.019*cos(t-.5),.011*cos(2*t-.34)),
        muzzle=(-70,-4,26,4*cos(t)),
        tongue=(-107*lag-60*cos(t),172+11*cos(2*t-.7),4+18*cos(t),29+13*cos(2*t-.66),-30*lag-14*cos(t),12*sin(t)),
        tail=(-51-44*lag,-6+12*sin(t),18+8*cos(t),-25-26*sway(f-5),15*sin(2*t-1),-13,23*sin(2*t-1.7)))
    for s in (1,-1):
        u=(f+(0 if s==1 else 30))%60
        cross=B(u,1,12,21,29)
        lift=B(u,0,8,14,19)+.63*B(u,21,25,30)
        p.foot[s]=(-.241*cross,.284*cross+.039*lift,.188*lift,-22*lift,-37*s*cross,4*s*lift,.052*lift)
        high=s*lag
        p.arm[s]=(66+54*high,92-13*high,81+68*high,93-18*high,-24,1,4,17+2*high,-16,.22)
        p.eye[s]=(.345+.087*s*cos(t+.4)+.39*B(f,23,26,30),.19+.17*s*sin(t),-38)
        p.ear[s]=(27+19*s*sin(t-.6),18*sin(2*t),19+9*s*sin(t-.95))
    return p

def dodge(f):
    roll=K(f,(0,0),(3,0),(5,53),(8,135),(10,190),(13,296),(16,360))
    u=B(f,0,5,12,18)
    p=Pose((0,0,-.07*u),(45*u,),(-4+61*u,),diff((2,22,16,11),(67,34,118,-11,16,23,21,4,4,.14),u),
        (.061*u,.221*u,.151*u,-38*u,9*u,0,.059*u),(.3-.25*u,),(u,-.48*u,18*u),hip=(23*u,),ear=(19*u,-26*u,21*u),muzzle=(-43-14*u,8*u,18),
        tail=diff((0,),(48,1,5,-37,-27,-8,12),u),turn=(roll,),stretch=-.048*u,nod=-.017*u,air=K(f,(0,0),(3,0),(5,.075),(7,.024),(9,.01),(11,.061),(13,.045),(16,0)),center=.53)
    p.advance=B(f,3,6,11,16)*(.183*(1-cos(D(roll)))-.158)
    feet=B(f,3,6,11,16)
    for s in (1,-1):p.foot[s]=diff((),p.foot[s],feet)
    return p

def slide(f):
    t=tau*f/30
    p=Pose((0,0,0),(-6,),(-61+6*sin(t),14*cos(t),14*sin(t)),
        jaw=(.97+.17*sin(t),),eye=(-.44,.73),muzzle=(-60,-22,21),hip=(0,0,7*cos(t)),turn=(87,5*sin(t),7*cos(t)),air=0,
        tail=(9+9*cos(t),-9+6*cos(t),10,4*sin(t),-11,7*sin(t-.7),15*sin(t-1.5)))
    for s in (1,-1):
        p.foot[s]=(.093,-.113-.084*s*sin(t),.081+.079*s*cos(t),29+26*s*cos(t),s*13)
        p.arm[s]=(15+21*s*sin(t),86-11*s*sin(t),-46+25*cos(t),78+14*s*sin(t-.68),-27,-7,4,5,11*cos(t-.8),.24)
        p.ear[s]=(12+8*s*sin(t-.6),-27,8)
    return p

def glad(f):
    # Dwell on each hip, wind the shoulders against the hips, spring into
    # a split with the head spotting the end of the pirouette.
    t=tau*f/24
    def accent(x):
        u=(x+3)%24
        return K(u,(0,-1),(6,1),(12,1),(18,-1),(24,-1))
    dance=1-B(f,39,47,64,72)
    sway=accent(f)*dance
    lag=accent(f-2.5)*dance
    gather=B(f,41,47,49,53)
    leap=B(f,49,53,59,63)
    land=B(f,60,64,66,72)
    dip=gather+land
    h=K(f,(0,0),(49,0),(53,65),(58,283),(63,360))
    p=Pose((.179*sway, .035*cos(t)*dance-.041*dip,dance*(.033*cos(2*t)-.01)-.101*dip+.049*leap),
        (5-13*cos(2*t)*dance+32*dip,-32*sway+12*leap,29*cos(t)*dance-39*gather),
        (-8+7*cos(2*t-.5)+21*dip,16*lag-19*leap,-24*cos(t-.35)*dance+32*B(f,52,58,63)),
        jaw=(1.02+.16*sin(2*t-.4)-.37*gather,),hip=(6,-21*sway,-24*cos(t)*dance),
        turn=(0,0,h),muzzle=(10+3*cos(2*t),23,-14,3*lag),tongue=(0,24,16),
        air=.368*max(0,1-((f-56)/7)**2),stretch=.046*leap-.036*dip,
        belly=(.056*lag,.028*sin(t-.9),-.018*sin(2*t-.5)),
        tail=(-12+22*cos(t)*dance-23*leap,21*sin(t-.55),15,-12*leap,18*sin(t-1.2),-7,26*sin(t-1.9)))
    for s in (1,-1):
        high=s*lag
        p.arm[s]=(49+76*high+77*leap-118*gather,92-17*high-24*leap,67+96*high+92*leap-128*gather,97-21*high-30*leap,15,-7,7,13+4*high+8*leap,11*high,.22)
        p.arm[s]=diff(p.arm[s],(21,133,163,28,-5,4,12,24,11,.23),max(0,-high))
        p.eye[s]=(B(f,14,17,22,25)+B(f,44,48,50,52)+B(f,60,63,65,68)-.23*leap-.11*B(f,3,5,9,12),.42+.36*high,-7)
        p.ear[s]=(-7+14*s*sin(t-.6)+24*land,-21*leap,13*cos(t-.6))
        step=max(0,-s*sway)**2*(1-B(f,40,46,64,69))
        step=max(0,(step-.075)/.925)
        p.foot[s]=(.078*step+.199*leap,.051*step+.142*s*leap,.157*step+(.107-.052*s)*leap,-25*step-34*s*leap,16*s*leap,0,.034*leap)
    return p

def chest(f):
    boom=K(f,(0,0),(6,.47),(10,1),(13,0),(17,1),(21,0),(25,1),(30,0))
    cough=B(f,32,36,38,44)+.77*B(f,42,46,47,53)
    proud=B(f,0,7,27,36)
    p=Pose((.061*cos(f*.42)*proud,0,.041*proud-.041*boom-.092*cough),
        (-18*proud+49*cough-11*boom,13*cough,18*cos(f*.41)*proud),
        (-5-13*proud-11*boom+39*cough,-17*cough,19*cough),
        jaw=(.12+.91*proud-.22*boom+.92*cough,),muzzle=(-43+49*proud-13*cough,18*proud-18*cough,16-23*proud),tongue=(0,21*proud-10,10),eye=(min(1,cough+.12*proud),.12+.33*proud,-6),
        ear=(26*cough,-21*boom+16*cough,18*cough),stretch=.031*proud-.045*cough,
        tail=(11*proud,8*boom,-20*cough,0,13*proud,4*cough,8*boom))
    for s in (1,-1):
        strike=B(f,6,10,15)+B(f,21,25,30) if s==1 else B(f,13,17,22)
        hold=B(f,1,6,26,32)
        glove=diff((52,72,148,33,18,29,16,21,3,.17),(48,17,125,-32,2,36,26,-9,-16,.076),strike)
        p.arm[s]=diff((1,21,18,10),glove,hold)
        p.arm[s]=diff(p.arm[s],(112,9,147,-31,9,29,32,13,2,.21) if s<0 else (-39,64,31,32),B(f,30,35,47,56))
    return p

def sad(f):
    sag=B(f,0,14,68,84)
    kneel=B(f,14,27,66,80)
    thud=B(f,35,40,46,51)+B(f,56,62,69,76)
    lift=B(f,26,32,35,40)+B(f,44,51,56,62)
    p=Pose((.035*sag,-.052*kneel,-.042*sag-.103*kneel),
        (19*sag+24*kneel+11*thud-21*lift,-12*lift,-11*kneel),
        (-5+13*sag+16*kneel+18*thud-27*lift,14*sag,-17*kneel),
        jaw=(.03+.72*lift+.23*thud,),muzzle=(-61-7*sag,-4,29),tongue=(0,-26,-9),hip=(17*kneel,),ear=(55*sag,15*sag,34*sag),
        stretch=-.02*sag-.013*thud,tail=(16*sag,-9*sag,-13*sag,-6*sag,-23*sag,-24*sag,-15*sag))
    for s in (1,-1):
        p.eye[s]=(.13*sag+.87*B(f,18,24,27,33)+.87*B(f,35,39,48,53)+.87*B(f,56,60,68,74),.24,-38)
        q=f if f<48 else 93-f
        tuck=K(q,(14 if s>0 else 20,0),(20 if s>0 else 26,1))
        padup=B(q,13,17,21) if s>0 else B(q,19,23,27)
        p.foot[s]=(.016*tuck,-.157*tuck,.1365*tuck+.071*padup,54*tuck,s*9*tuck,0,.045*tuck)
        p.arm[s]=diff((1,21,18,10),(49,26,59,14,14,9,18,-8),kneel)
        if s<0:p.arm[s]=diff(diff(p.arm[s],(66,30,84,9,10,24,19,2,2,.19),thud),(113,46,144,36,6,27,19,17,6,.19),lift)
    return p

def sulk(f):
    slump=B(f,0,13,67,78)
    kick=K(f,(0,0),(15,0),(23,-.81),(30,1),(36,1),(43,0))
    tap=B(f,43,51,53,59)+B(f,55,61,63,70)
    wipe=B(f,41,50,63,72)
    rock=B(f,13,21,34,45)
    p=Pose((.103*rock,0,-.049*slump+.036*abs(kick)),
        (21*slump-39*kick+3*wipe,9*rock,-21*kick-13*wipe),
        (-3+15*slump-11*kick+12*wipe-5*tap,13*slump-27*wipe,-24*rock-19*wipe+9*tap),
        pair((4-56*kick,24+39*rock,17-74*kick,21,4,5,0,-13*slump),
        diff((1+47*kick,23+13*rock,18+69*kick,19), (133,3,145,-15-26*tap,7,12,35,37,6,.25),wipe)),
        pair((),(.065*rock*rock,.327*kick,.117*B(f,12,19,36,46)+.152*abs(kick),-56*kick,12*kick,0,.034*rock)),
        (.025+.47*rock+.19*tap,),(.17*slump+.82*wipe,.19,-39),muzzle=(-63-5*slump,-3,29),tongue=(0,-29,-8),
        ear=(61*slump-13*kick,16*slump,35*slump),tail=(9*slump,-7*slump,3*kick,-8*slump,-12*slump,-23*slump,16*kick))
    p.nod=-.032*wipe
    p.wipe=B(f,45,50,63,68)
    p.swipe=tap
    return p

clips.update({'hit':(15,0,hit),'dizzy':(60,1,dizzy),'dodge':(18,0,dodge),'slide':(30,1,slide),'glad':(72,1,glad),'glad-2':(60,1,chest),'sad':(84,1,sad),'sad-2':(78,1,sulk)})
