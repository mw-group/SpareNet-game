"""Pose score. The rig's own right-handed rotations in X, forward, up.
Times are 30 Hz frames. Each track has its own breakdowns and extrema."""
from rig import *
import moves
from sculpt import stone
from functools import lru_cache

lengths=dict(stonefall=90,ropewhirl=45,hurt=18,open=66,killed=48,rise=30,die=90,notice=27)
sole=stone()
idle=moves.motion('idle',0,sole.P[:sole.rock])
rock0=idle.pos('stone')
rockR=idle.mat('stone')
h0=idle.pos('hips')
def S(t,*rows):
    # Broken handles, zero-speed extremities. Local slopes are limited
    # independently so that small secondary motions don't ring at a hold.
    if t<=rows[0][0]:return np.array(rows[0][1:],float)
    if t>=rows[-1][0]:return np.array(rows[-1][1:],float)
    a=np.asarray(rows,dtype=float)
    j=np.searchsorted(a[:,0],t,side='right')-1
    def handle(i):
        if i<=0 or i+1==len(a):return 0
        l=(a[i,1:]-a[i-1,1:])/(a[i,0]-a[i-1,0])
        r=(a[i+1,1:]-a[i,1:])/(a[i+1,0]-a[i,0])
        return np.where(l*r<=0,0,(2*l*r)/np.where(abs(l+r)>1e-7,l+r,1))
    h=a[j+1,0]-a[j,0];u=(t-a[j,0])/h
    return mix(a[j,1:],a[j+1,1:],ease(u))+h*u*(1-u)*((1-u)*handle(j)-u*handle(j+1))
def blend(a,b,u):
    if u>=1:return b
    if u<=0:return a
    r=b@a.T
    k=v(r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1])
    return rot(k,np.degrees(np.arctan2(length(k),r.trace()-1))*u)@a
def seg(t,l,r):return ease((t-l)/(r-l))
def root_frame(f,n,D,target,pole):
    # Run the supplied two-link IK in the moving plane, avoiding an
    # antipodal swing of the upper arm as it crosses overhead.
    k=n[-1]; a='leg' in n
    lower=('shin' if a else 'fore')+k;end=('foot' if a else 'hand')+k
    parent,A,B=bones[n]; origin=f.point(parent,A)
    q=Pose();q.d[parent]=(bones[parent][1],I)
    q.solve(n,lower,end,A+D.T@(target-origin),D.T@pole)
    for part in (n,lower):
        f.attach(part,D@q.mat(part))

# pelvis X, forward, height, heading, sway, leg axis, knee half-angle, foot
home=(*h0,0,-.7,36.2,24,-2)
# sagittal angles hips / spine / chest / neck / face, twist, rib & head bank
sp0=(20,26,35,19,3,3,-3,-11)
# arms: elevation, opening from forward, span, wrist elevation, finger curl
a0=(-26,17,.588,-22,12)
# plume root and end, side drift, train root and end, train drift
silk0=(6,11,-8,-15,-3,3)
# rock centre (height off ground), pitch and side tilt, bow of lead
ground=(*rock0[:2],0,0,0,.068)
low=(.0,-.33,.74,5,-4,86,10,47)
prone=(90,96,92,82,75,2,0,-9)
reach=(-10,25,.642,-29,9)
silklow=(-12,-16,4,-29,-12,-7)
planted=(0,1.35,0,0,0,.16)

def stonefall(t):
    p=S(t,(0,*home),(3,-.055,-.031,1.47,-4,-2,37,28,-3),
        (8,-.12,.10,2.12,-10,-6,21,18,-6),(13,-.06,.18,2.91,-6,-7,14,22,0),
        (15,-.04,.17,2.9526,-6,-6,15,23,0),(24,-.02,.148,2.963,-7,-7,17,24,2),
        (26,-.02,-.026,2.86,-7,-8,32,23,8),(27.5,-.06,-.31,2.674,-6,-6,62,16,30),
        (29,-.09,-.47,2.02,0,-4,89,6,52),(30,-.075,-.32,.855,3,-3,94,4,53),
        (32,.018,-.228,.631,4,-2,90,5,47),(36,.058,-.262,.702,7,-3,83,9,44),
        (40.5,*low),(47,-.056,-.424,.68,-4,4,91,7,48),
        (56,-.19,-.42,.86,-12,9,78,14,30),(62,-.16,-.4,.78,-6,6,83,17,34),
        (69,.063,-.24,1.01,7,2,67,19,25),(72,.135,-.105,1.052,10,0,63,16,26),
        (78,.12,.20,1.29,9,-4,51,11,18),(84,.009,.091,1.614,-3,-5,33,20,3),(90,*home))
    b=S(t,(0,*sp0),(4,26,34,45,32,17,-5,-9,-9),
        (10,9,1,-8,1,12,-10,-9,-5),(15,6,-18,-40,-49,-56,-4,-9,-3),
        (24,4,-20,-43,-52,-60,-5,-7,-1),(26,25,1,-27,-44,-52,-8,-8,4),
        (27.8,56,42,20,-4,-17,-5,-10,1),(29,83,81,73,59,41,0,-11,-6),
        (30,93,94,94,89,83,1,-9,-8),(32.8,95,99,104,105,109,7,-6,-13),
        (37,87,88,88,90,92,6,-3,-13),(41,*prone),
        (49,95,99,97,92,86,-4,3,-2),(57,77,65,61,48,37,-18,10,0),
        (64,83,86,92,86,72,-5,4,-6),(72,64,57,51,31,26,11,2,-15),
        (80,34,35,48,47,40,11,-7,-19),(85,15,17,29,21,17,6,-7,-15),(90,*sp0))
    a=[(0,*a0),(5,-39,39,.565,-53,30),(9,16,60,.631,-19,20),
        (13.15,60,64,.649,81,3),(24,62,65,.653,84,5),(26,61,58,.651,79,6),
        (28,35,32,.65,65,2),(30,5,27,.654,12,5),(33,-12,38,.643,-36,10),
        (38,-5,36,.632,-33,12),(41,*reach),(50,-21,37,.628,-42,25),
        (58,-27,42,.554,-60,35),(65,-15,38,.591,-17,15),(72,-32,48,.59,-57,21),
        (80,-50,33,.607,-65,21),(87,-25,19,.567,-38,23),(90,*a0)]
    silk=S(t,(0,*silk0),(6,-14,-17,-13,-27,-17,-8),(12,10,-12,4,-22,1,-9),
        (15,16,12,9,-9,6,6),(25,18,16,12,-7,8,8),
        (28,-12,-19,5,-38,-20,5),(31,-21,-29,-8,-45,-22,-7),
        (36,7,4,-15,-15,6,-14),(44,*silklow),(55,4,8,-14,-26,4,-6),
        (65,-13,-20,13,-34,-19,9),(76,6,14,5,-38,-8,12),
        (84,-10,-14,-8,-32,-13,-5),(90,*silk0))
    r=S(t,(0,*ground),(3,*ground),(6,.49,-.11,.30,12,-15,.17),
        (9,.96,-.63,1.53,55,32,.16),(12,.92,-.97,3.05,112,34,.14),
        (15,.96,-1.24,3.86,145,25,.115),(24,.935,-1.28,3.902,148,23,.12),
        (25.5,.84,-1.13,3.85,137,26,.10),(27,1.18,-.55,3.27,84,-30,.16),
        (28,1.15,.35,2.59,9,-47,.28),(29,.662,1.025,1.56,-36,-43,.27),
        (30,0,1.35,0,0,0,.135),(34,0,1.35,0,0,0,.09),(43,*planted),
        (57,0,1.35,0,0,0,.21),(72,0,1.35,0,0,0,.123),
        (75,.018,1.26,0,0,0,.09),(81,-.04,.47,0,0,0,.063),(87,*ground),(90,*ground))
    if 29<t<30:r[2]=1.56-(t-29)*(1.08+.48*(t-29))
    return p,b,a,silk,r

# Endpoints shared between cuts
def at(a,t):return tuple(S(t,*a))
f135=stonefall(40.5)
def whirl(t):
    p0,b0,a,s0,r0=f135
    p=S(t,(0,*p0),(3,-.14,-.39,.945,-22,-10,65,13,21),
       (6,-.05,.19,1.167,-42,-14,48,24,6),(12,-.035,.215,1.188,-45,-16,46,25,4),
       (13.5,.0,.23,1.16,-38,-13,52,21,10),(16,.0,.18,1.04,-12,-6,76,10,36),
       (18.5,0,.14,1.015,0,0,88,5,48),(21,0,.187,1.065,1,3,86,6,41),
       (23.4,0,.31,1.16,6,7,77,11,29),(26,.15,.45,1.255,29,13,58,18,16),
       (30,.325,.34,1.39,37,17,46,16,6),(36,.14,.083,1.63,14,5,31,19,1),
       (41,-.052,-.066,1.535,-4,-5,37,25,-1),(45,*home))
    b=S(t,(0,*b0),(3,56,67,74,66,60,-42,-16,-21),
       (6,37,36,47,42,31,-74,-32,-24),(12,35,34,44,40,27,-78,-35,-21),
       (14,46,44,51,43,26,-67,-31,-15),(17,79,79,84,76,57,-24,-11,-7),
       (20,88,90,91,87,77,-13,-10,0),(24,65,70,81,85,75,-19,-8,-5),
       (29,36,39,54,50,49,21,18,19),(34,22,21,34,30,17,23,16,3),
       (41,22,28,38,21,11,1,-5,-14),(45,*sp0))
    arms=[(0,*at(a,40.5)),(3,-20,54,.559,-26,17),(5.05,-6,49,.612,-17,26),
       (12,-4,49,.619,-16,29),(15,-2,69,.622,-17,13),
       (18.5,5,43,.65,0,4),(23,-3,41,.651,-25,6),(27,-33,60,.624,-54,20),
       (34,-48,45,.575,-61,28),(41,-32,20,.57,-35,19),(45,*a0)]
    silk=S(t,(0,*s0),(6,-6,-14,14,-21,-8,17),(12,-3,-11,17,-18,-5,19),
        (18,-13,-12,-17,-26,-8,19),(24,-14,-20,-24,-31,-15,21),
        (32,-6,-13,-8,-18,-15,-12),(40,11,10,5,-11,2,-10),(45,*silk0))
    r=S(t,(0,*r0),(2,1.02,.69,.29,-30,-56,.11),(4,1.16,-.28,.62,38,-57,.18),
       (6,1.055,-.69,.813,64,-48,.12),(12,1.08,-.719,.824,63,-47,.123),
       (13.5,0,-1.03,.806,87,0,.10),(16,0,-2.16,.806,89,0,.08),
       (18.5,0,-2.30,.806,90,0,.047),(21,0,-2.22,.806,90,0,.052),
       (23.4,0,-1.78,.806,90,0,.076),(25,.125,-.89,.636,52,-9,.091),
       (26,.11,-.43,.19,18,-6,.099),(27,*ground),(45,*ground))
    return p,b,arms,silk,r

def lead(f,center,cuff,r,R,slack,alpha,name,t,orbit):
    f.d['stone']=(r,R)
    a=center+cuff@v(.104,.005,.018);b=r+R@v(.003,0,.246)
    c=cuff@pitch(-17)
    A=a+cuff@v(.023,.017324,-.06372);B=r+R@v(.003,0,.290)
    dist=length(A-B)
    ux=c@X
    away=unit(B-A)
    # Ease out of the rigid collar and onto the lashing, even if the load
    # has crossed over the head. Reserve one link for each end bend.
    u=max(.07,dist*.165)
    q1=A+u*unit(-c@Z+ux*(.49+.69*max(0,away@(c@Z)))+.32*away)
    q4=B+u*unit(R@Z-.39*away)
    q2,q3=[mix(q1,q4,k)+slack*ux*.71 for k in (.31,.69)]
    if name in ('stonefall','ropewhirl'):
        fall=t if name=='stonefall' else 40.5
        prone=seg(fall,29,30)*seg(fall,82,71)*(1 if name=='stonefall' else seg(t,3,0))
        if name=='stonefall':
            route=seg(t,6,12)*seg(t,30.1,29.1)
            out=route*S(t,(15,.26),(25,.25),(28,.29),(29,.66),(30,.73))[0]*X
            q2+=out;q3+=out*.84
        if name=='stonefall':
            dive=seg(t,28.9,29.6)*seg(t,30,29.65)
            q3-=.91*Z*dive
            bypass=seg(t,26,27)*seg(t,28.75,28)
            q3-=bypass*v(.236,.252,.094)
            q4+=bypass*v(-.051,.024,.064)
        if prone>0:
            taut=seg(fall,29,30)*seg(fall,31.5,30)
            q1=mix(q1,A+v(.066,-.04,-.245),prone)
            q2=mix(q2,mix(A,B,.359)*v(1,1,0)+v(.135,0,.139+.312*taut),prone)
            q3=mix(q3,mix(A,B,.785)*v(1,1,0)+v(.043,0,.091+.344*taut),prone)
            q4=mix(q4,B+v(.023,-.215,.029),prone)
    if name in ('open','killed','rise'):
        weight={'open':seg(t,5,10),'rise':seg(t,18,10),'killed':1}[name]
        a1=A+v(.117,.045,-.012)
        a2=mix(A,B,.35)*v(1,1,0)+v(.23,.08,.128)
        a3=mix(A,B,.74)*v(1,1,0)+v(.05,.136,.212)
        a4=B+v(-.051,.175,.042)
        if name=='open':
            entering=seg(t,22,16)
            a1=mix(a1,A+v(.126,.027,-.109),entering)
            a2=mix(a2,v(.36,.186,.522),entering)
            a3=mix(a3,v(.37,-.09,.505),entering)
            a4=mix(a4,v(.186,-.164,.578),entering)
        if name=='rise':
            pull=seg(t,1,10)
            a1+=pull*v(-.025,-.092,-.136)
            a2+=pull*v(-.139,-.07,.196)
            a3+=pull*v(.024,-.02,.177)
            a4+=pull*v(.127,-.051,0)
        q1,q2,q3,q4=[mix(x,y,weight) for x,y in zip((q1,q2,q3,q4),(a1,a2,a3,a4))]
    if name=='die':
        q1=mix(q1,A+v(.074,-.02,-.008),seg(t,18,21))
        q2=mix(q2,v(.355,-.306,.236),seg(t,18,23))
        q3=mix(q3,v(.257,-.224,.416),seg(t,18,23))
        q4=mix(q4,v(.127,-.104,.506),seg(t,18,23))
    if name=='stonefall':
        high=seg(t,8,13)*seg(t,28,25)
        q1=mix(q1,A+v(.214,-.117,-.06),high)
        q2=mix(q2,mix(A,B,.298)+v(.267,0,-.043),high)
        q3=mix(q3,mix(A,B,.59)+v(.173,0,-.027),high)
        q4=mix(q4,mix(A,B,.81)+v(.069,0,-.017),high)
    if name in ('hurt','notice'):
        pull=seg(t,2,6)*seg(t,11,8) if name=='hurt' else seg(t,7,12)*seg(t,19,14)
        q1,q2,q3,q4=[mix(x,mix(A,B,j*.2),pull*.82) for j,x in enumerate((q1,q2,q3,q4),1)]
    # Rigid end rings must emerge on the outer half of their tangent plane.
    q1-=max(0,(q1-A)@(c@Z)+.018)*c@Z
    q4+=max(0,(B-q4)@(R@Z)+.026)*R@Z
    if name=='ropewhirl':
        wind=seg(t,10,13)*seg(t,17,14)
        q1=mix(q1,A+orbit@v(.172,-.009,-.122),wind)
        q2=mix(q2,mix(A,B,.40)+orbit@v(.264,0,-.044),wind)
        drop=seg(t,24,26)*seg(t,28,26.6)
        q2=mix(q2,A+v(.067,-.09,-.12),drop)
        q3=mix(q3,mix(A,B,.5)+v(.029,-.053,0),drop)
        q4=mix(q4,B+v(-.026,.018,.093),drop)
    q=[A,q1,q2,q3,q4,B]
    f.d['cord1']=a,cuff
    last=c
    orientations=[]
    for j in range(1,5):
        d=unit(unit(q[j]-q[j-1])+unit(q[j+1]-q[j]))
        last=turn(-last@Z,d)@last
        orientations.append(last)
    dif=R.T@turn(-last@Z,-R@Z)@last
    spin=-np.degrees(np.arctan2(dif[1,0],dif[0,0]))
    if name=='stonefall' and 7.8<t<27.4 and spin<-95:spin+=360
    if name=='die' and t>22 and spin>0:spin-=360
    if name=='open' and 10<t<21 and spin<-114:spin+=360

    for j,last in enumerate(orientations,1):
        orient=last@rot(Z,[-8.7,9.8,26.2,17.2][j-1]+spin*j/5)
        f.d['cord'+str(j+1)]=(mix(idle.pos('cord'+str(j+1)),q[j],alpha),
                      blend(idle.mat('cord'+str(j+1)),orient,alpha))
    f.path=np.array(q);f.spin=spin
def get(name,t):
    if name=='stonefall':return stonefall(t)
    if name=='ropewhirl':return whirl(t)
    return quiet(name,t)
@lru_cache(None)
def animate(name,t):
    if name=='ropewhirl' and t<=.1:return animate('stonefall',40.5)
    if name=='killed' and t<=.1:return animate('open',66)
    if name=='rise' and t<=.1:return animate('killed',48)
    entering=name not in ('ropewhirl','killed','rise')
    leaving=name not in ('open','killed','die')
    end=lengths[name]
    if (entering and t<=.10001) or (leaving and end-t<=.10001):return idle
    span=4 if name in ('hurt','notice') else 6
    alpha=(seg(t,.1,span) if entering else 1)*(seg(end-t,.1,span) if leaving else 1)
    p,b,arms,silk,r=get(name,t)
    # The turn is authored in the co-rotating reference frame. +X is the puppet's left.
    angle=0
    if name=='ropewhirl':
        # Two tangent handles around the front crossing give the largest
        # angular step to the interval straddling the attack line.
        angle=S(t,(13.5,0),(15,27),(17,104),(18.25,164.7),(18.5,179.3),
                (18.75,194.3),(20,256),(22,335),(23.4,360))[0]
    orbit=yaw(angle)
    p=np.array(p);b=np.array(b)
    if name in ('open','killed','rise'):
        u=seg(t,13,28) if name=='open' else seg(t,43,34) if name=='killed' else 0
        p[:3]+=u*v(.153,.224,.092)
        if name=='open':
            p[:3]+=v(-.246,0,.128)*seg(t,5,11.5)*seg(t,19,12)
        p[3]+=u*22
        if name=='killed':
            p[2]+=.246*seg(t,31.5,37)*seg(t,45,37)
        if name=='rise':
            p[2]+=.20*seg(t,4,9)*seg(t,15,9)
        p[5]+=u*4
        p[6]-=u*11
        b[:5]+=u*v(-4,-27,-28,-11,8)
        b[6]-=u*2
        # Keep the centre of the embroidered V just at sword height.
        b[1]-=u*6.89
        b[7]-=u*2
    x,y,z,heading,sway,lean,bend,foot=p
    hip,sp,ch,n,d,twist,side,tilt=b
    H=orbit@p[:3]
    B=orbit@yaw(heading)
    D=B@roll(sway)
    f=Pose()
    def bone(k,R):f.attach(k,blend(idle.mat(k),R,alpha))
    def spine_pose(k):return blend(idle.mat(k[0]),k[1],alpha)
    f.poles={}
    f.trunk(H,*map(spine_pose,[('hips',D@pitch(hip)),('spine',B@roll(.62*side+.38*sway)@pitch(sp)@yaw(.47*twist)),
       ('chest',B@roll(side)@pitch(ch)@yaw(twist)),('neck',B@roll(.5*(side+tilt))@pitch(n)@yaw(.92*twist)),
       ('head',B@roll(tilt)@pitch(d)@yaw(.77*twist))]))
    legPlane=D@pitch(lean)
    target=H-legPlane@Z*(.8402*cos(radians(bend)))
    for k,s in sides.items():
        f.poles['leg'+k]=legPlane@v(.07*s,1,0)
        root_frame(f,'leg'+k,legPlane,target+D@X*(.039*s),legPlane@v(.07*s,1,0))
        for j in ['leg','shin']:bone(j+k,f.mat(j+k))
        bone('foot'+k,D@pitch(foot))
    center=.5*(f.pos('footL')+f.pos('footR'))
    cuff=blend(idle.mat('cord1'),D@pitch(.79*(lean+bend-42.5)+.21*foot),alpha)
    for k,s in sides.items():
        # Left hand listens a fraction later. During the fall fingers trail
        # the shoulder even after the target has arrested.
        delay=(.62 if s>0 else .05)*alpha
        if name=='stonefall':delay*=1-.91*seg(t,23,28)
        if name=='ropewhirl':delay*=seg(t,0,5)
        wristLag=1.22*alpha
        if name=='ropewhirl':wristLag*=.26+.74*seg(t,12,15)

        elev,spread,span0,_,_=S(t-delay,*arms)
        _,_,_,palm,curl=S(t-delay-wristLag,*arms)
        asym=4
        if name=='ropewhirl':
            wind=seg(t,0,5)*seg(t,17,12)
            asym+=34*wind
            if s<0:spread+=wind*22
        elif name=='stonefall':asym+=5*seg(t,5,14)*seg(t,29,24)
        elif name=='hurt':asym+=18*seg(t,0,5)*seg(t,14,7)
        elif name in ('killed','rise','open'):asym=3
        elev+=s*asym
        palm+=s*asym
        spread+=s*3
        if name in ('killed','rise','open'):
            span0=max(span0,.63)
            fold=seg(t,20,29) if name=='open' else seg(t,39,34) if name=='killed' else 0
            elev+=fold*(20 if s>0 else 25.5)
            spread+=fold*10
            palm+=fold*10
            if name=='killed':
                spread+=seg(t,32,39)*(39 if s<0 else 27)
            if name=='rise':
                spread+=seg(t,14,5)*(39 if s<0 else 27)
        lift=np.clip((elev+ch+8)*.27,3,40)
        lower=seg(ch,-14,-73) if name in ('open','killed','rise') else 0
        bone('shoulder'+k,f.mat('chest')@yaw(s*(-6+30*lower))@roll(-s*(lift+9*lower)))
        A=f.point('shoulder'+k,bones['arm'+k][1])
        space=B@yaw(twist*.86)
        if name=="ropewhirl":
            space=blend(space,B@roll(side*.68)@pitch(ch*.76)@yaw(twist)@pitch(-ch*.76),seg(t,0,5))
        if name=='hurt':space=B@roll(side*.82)@yaw(twist*.89)
        E=space@yaw(s*spread)@pitch(-elev)
        V=E@Y*span0
        pole=E@v(.27*s,0,-1.)
        if name in ('open','killed','rise'):
            drop=seg(elev,-27,-57)*seg(ch,-19,-54)
            pole=mix(pole,space@v(.74*s,-.74,-.05),drop)
        frame=space@pitch(-max(0,elev+25)*.69)

        f.poles['arm'+k]=mix(v(.27*s,-.58,-1.),pole,alpha)
        root_frame(f,'arm'+k,frame,A+V,pole)
        # De-roll the sleeves in the inverted and prone extremes.
        twistarm=0
        if name in ('open','killed','rise'):twistarm=55*seg(ch,-23,-82)
        if name in ('stonefall','ropewhirl'):twistarm=-26*seg(ch,46,82)
        f.attach('arm'+k,rot(f.pos('fore'+k)-f.pos('arm'+k),s*twistarm)@f.mat('arm'+k))
        for j in ['arm','fore']:bone(j+k,f.mat(j+k))
        Q=space@yaw(s*spread)@pitch(-palm-43.8)@yaw(-31*s)
        bone('hand'+k,Q)
        bone('fingers'+k,Q@rot(handframe(s)[1],s*curl))
    h1,h2,hx,s1,s2,sx=silk
    if name in ('hurt','open','killed','rise'):
        h1=min(h1,12);hx*=.67
    for j,(R,U) in enumerate([(yaw(hx*.44)@pitch(h1),roll(hx)@pitch(h2)),(yaw(sx*.5)@pitch(s1),yaw(sx)@pitch(s2))]):
        one,two=('hair1','hair2') if j==0 else ('shift1','shift2')
        if j and name in ('open','killed','rise'):
            w=seg(t,13,26) if name=='open' else 1 if name=='killed' else seg(t,21,8)
            R=blend(R,pitch(-76.5)@roll(2)@yaw(10),w)
            U=blend(U,pitch(-39)@yaw(6),w)
            if name in ('killed','rise'):
                u=seg(t,32,43) if name=='killed' else seg(t,16,6)
                R=blend(R,pitch(43)@roll(-11)@yaw(-48),u)
                U=blend(U,pitch(23)@yaw(-23),u)
                R=R@yaw(-13*sin(pi*u))
        bone(one,f.mat(bones[one][0])@R)
        bone(two,f.mat(one)@U)
    rx,ry,off,turnX,turnY,slack=r
    R=orbit@roll(turnY)@pitch(turnX)@rockR
    point=orbit@v(rx,ry,rock0[2]+off)
    if name=='die':center,cuff=release(t,center,cuff)
    lead(f,center,cuff,point,R,slack,alpha,name,t,orbit)
    return f

# Three beats of the execution use the same control poses at both cuts.
offer=(.068,.281,.577,4,2,-69,26,-77)
arched=(-51,-57,-64,-69,-76,-4,-1,-8)
limp=(-66,65,.641,-79,14)
drape=(18,28,-4,42,25,-8)
fallen=(.815,.074,.331,-26,1,-91,9,-102)
supine=(-68,-95,-99,-78,-51,-6,2,-15)
still=(-13,48,.632,-17,15)
spill=(27,33,1,51,49,-3)

def quiet(n,t):
    r=list(ground)
    if n=='hurt':
        p=S(t,(0,*home),(1.5,-.017,-.024,1.542,0,0,35,24,-1),
            (4,.20,-.309,1.554,-12,14,17,14,-10),
            (6,.478,-.63,1.48,-21,32,-2,6,-21),
            (8,.496,-.594,1.446,-19,31,1,8,-26),
            (12,-.116,.192,1.358,9,-5,56,24,19),(15,-.126,.126,1.474,9,-8,50,25,13),(18,*home))
        b=S(t,(0,*sp0),(1.5,21,24,30,20,7,4,-3,-8),
            (4,7,-12,-28,-19,1,11,31,26),(6,-9,-25,-43,-51,-39,21,46,40),
            (8,-6,-14,-26,-39,-51,22,37,43),(12,35,45,48,36,18,-18,-16,-8),
            (14,31,47,66,62,51,-15,-18,-24),(18,*sp0))
        a=[(0,*a0),(2,-25,17,.572,-16,19),(5,3,46,.648,15,3),
           (8,13,65,.647,6,2),(12,-40,55,.608,-53,21),(15,-42,33,.547,-52,35),(18,*a0)]
        s=S(t,(0,*silk0),(4,22,12,-20,2,7,-17),(8,14,23,-18,14,9,-5),
            (13,-19,-17,21,-38,-13,19),(16,-14,-13,6,-32,-6,13),(18,*silk0))
        r[-1]=S(t,(0,.068),(3,.146),(6,.006),(8,.008),(12,.154),(18,.068))[0]
    elif n=='notice':
        p=S(t,(0,*home),(4,.021,-.055,1.531,2,0,34,24,-2),
            (9,.042,.118,1.642,3,-1,39,16,1),(12,.012,.228,1.771,0,0,42,6,7),
            (13,0,.209,1.689,-1,-3,42,9,5),(16,-.022,.176,1.719,-3,-3,41,14,2),
            (22,-.056,.011,1.572,-4,-2,37,22,-2),(27,*home))
        b=S(t,(0,*sp0),(3,20,28,34,9,-13,-9,0,-17),(7,20,20,20,-2,-22,-2,0,-5),
            (11,26,24,23,0,-12,0,1,1),(14,28,26,28,12,-3,1,0,0),
            (18,25,23,24,6,-6,0,-2,0),(23,21,26,35,15,2,2,-4,-7),(27,*sp0))
        a=[(0,*a0),(5,-28,18,.559,-31,23),(9,-9,16,.611,-10,9),
            (13,9,11,.655,16,0),(16,4,9,.65,5,5),(20,0,14,.625,-8,4),
            (24,-25,21,.586,-32,18),(27,*a0)]
        s=S(t,(0,*silk0),(6,16,20,-4,-12,4,0),(11,4,14,4,-21,-6,-6),
            (15,-10,-8,5,-25,-10,-4),(20,6,9,-8,-13,3,5),(27,*silk0))
        r[-1]=S(t,(0,.068),(6,.125),(12,.002),(15,.011),(21,.11),(27,.068))[0]
    elif n=='open':
        p=S(t,(0,*home),(7,-.046,.01,1.424,-3,-6,36,26,1),
            (13,.014,.249,1.366,-7,-4,13,25,-3),(19,.129,.401,1.163,-5,8,-15,29,-26),
            (25,.132,.37,.764,0,6,-51,31,-55),(30,.065,.28,.561,4,4,-70,27,-77),
            (35,.032,.274,.613,8,2,-68,24,-75),(43,.061,.274,.575,5,1,-69,26,-77),
            (48,.068,.29,.592,4,2,-68,25,-76),(53,.074,.291,.574,4,2,-69,26,-77),
            (57,.073,.288,.584,4,2,-68,25,-76),(66,*offer))
        b=S(t,(0,*sp0),(8,30,44,58,57,42,-9,-16,-21),
            (14,11,29,45,52,54,-10,-6,-16),(21,-21,-19,-5,7,20,-8,9,5),
            (27,-47,-53,-57,-51,-41,1,5,3),(32,-54,-62,-70,-78,-85,4,-1,-6),
            (38,-48,-53,-59,-66,-73,-4,-2,-12),(44,-52,-60,-66,-70,-78,-6,-1,-9),
            (47,-49,-55,-60,-68,-76,-5,-2,-9),(54,-52,-58,-66,-71,-78,-4,-1,-8),
            (56,-51,-54,-61,-69,-77,-4,-2,-8),(66,*arched))
        a=[(0,*a0),(8,-49,24,.586,-59,26),(16,-39,49,.615,-60,27),
            (23,-21,59,.614,-32,10),(29,-42,73,.632,-58,6),(35,-66,70,.597,-81,13),
            (42,-60,76,.592,-73,18),(50,-65,74,.586,-80,14),(57,-62,71,.588,-75,16),(66,*limp)]
        s=S(t,(0,*silk0),(10,-13,-9,3,-15,-2,-7),(19,15,-3,11,20,11,-11),
            (27,22,14,3,47,32,-11),(34,24,33,-14,45,23,-3),
            (43,13,21,-9,39,23,-5),(55,20,30,1,42,27,-10),(66,*drape))
    elif n=='killed':
        p=S(t,(0,*offer),(9,.072,.28,.566,4,2,-70,27,-78),(15,*offer),(18,*offer),
           (19.5,.082,.18,.605,3,0,-65,24,-75),(22,.095,.202,.585,2,-2,-67,26,-74),
           (29,.11,.214,.572,1,-2,-69,27,-75),(31.5,.112,.218,.571,1,-1,-69,27,-75),
           (34,.168,.334,.609,-3,1,-62,24,-69),(38,.422,.293,.57,-14,5,-66,19,-76),
           (43,.75,.12,.427,-22,2,-81,13,-96),(48,*fallen))
        b=S(t,(0,*arched),(8,-52,-58,-67,-73,-79,-4,-1,-9),(16,*arched),(18,*arched),
            (19.5,-50,-61,-77,-78,-71,5,4,-7),(21,-52,-57,-64,-78,-89,-8,-8,-14),
            (23,-50,-61,-72,-77,-85,-1,3,1),(25,-51,-59,-68,-73,-81,-6,-6,-11),
            (29,-52,-61,-69,-74,-83,-4,-3,-6),(31.5,-52,-61,-69,-75,-83,-4,-4,-7),
            (34,-48,-46,-43,-60,-73,-2,5,-4),(38,-49,-53,-57,-50,-48,1,11,10),
            (43,-64,-81,-78,-64,-49,-5,4,-8),(48,*supine))
        a=[(0,*limp),(18,*limp),(19.5,-43,70,.639,-56,6),(21,-49,77,.631,-56,0),
           (23,-40,68,.616,-38,15),(26,-51,64,.605,-62,21),(31.5,-55,64,.587,-64,26),
           (35,-28,53,.62,-44,11),(39,-33,61,.636,-52,6),(43,-14,56,.628,-23,9),(48,*still)]
        s=S(t,(0,*drape),(18,*drape),(21,28,26,7,47,29,-9),(25,15,32,-13,42,28,-7),
            (31,22,23,-8,44,25,-11),(36,9,11,7,39,17,-6),(42,24,23,5,49,34,1),(48,*spill))
    elif n=='rise':
        p=S(t,(0,*fallen),(4,.82,.09,.417,-26,0,-83,12,-98),
           (10,.564,.23,.922,-18,-1,-48,26,-61),(15,.22,.32,1.471,-8,-5,-9,29,-21),
           (21,-.08,.159,1.673,4,-9,36,15,3),(26,-.063,.012,1.538,4,-4,42,23,2),(30,*home))
        b=S(t,(0,*supine),(5,-65,-89,-92,-78,-57,-6,0,-16),
           (11,-42,-58,-70,-78,-71,-11,-12,-21),(16,-5,-18,-34,-45,-59,-5,-15,-19),
           (22,24,23,21,10,-8,8,-7,-18),(26,26,33,42,27,12,7,-4,-9),(30,*sp0))
        a=[(0,*still),(5,-16,49,.634,-22,19),(12,-45,68,.625,-64,17),
           (18,-56,75,.639,-75,16),(23,-29,57,.599,-61,6),(27,-19,25,.571,-27,12),(30,*a0)]
        s=S(t,(0,*spill),(7,27,32,5,55,46,-7),(14,14,21,13,19,9,6),(20,-8,-4,9,-19,-9,11),
           (25,-12,-18,-5,-31,-11,2),(30,*silk0))
    elif n=='die':
        p=S(t,(0,*home),(8,-.039,-.054,1.557,-2,-1,34,22,-4),(16,-.062,-.086,1.658,-7,-2,29,18,-8),
           (26,-.091,-.125,1.992,-13,-5,19,12,-10),(44,-.14,-.066,2.958,-17,-7,5,7,-14),
           (63,-.101,.054,4.47,-21,-5,1,8,-15),(78,.016,.08,5.85,-27,-2,4,11,-14),(90,.115,.049,7,-34,0,6,10,-11),
           (100,.15,0,7.95,-39,0,5,9,-12))
        b=S(t,(0,*sp0),(9,18,23,32,19,1,2,-4,-11),(18,12,13,19,3,-18,4,-5,-10),
           (33,4,-5,-17,-27,-42,9,-11,-12),(53,-5,-17,-28,-40,-55,7,-9,-8),
           (72,-1,-13,-25,-41,-59,2,-5,-5),(90,2,-9,-22,-38,-62,-4,-3,-2))
        a=[(0,*a0),(12,-32,22,.602,-47,17),(27,-51,50,.62,-71,13),
           (48,-35,79,.637,-58,7),(67,-18,92,.649,-34,3),(83,4,96,.645,-17,5),(95,17,98,.637,-3,7)]
        s=S(t,(0,*silk0),(14,7,9,3,-17,-8,-1),(29,-6,-8,12,-21,-14,-9),
            (48,-9,-15,9,-25,-19,-7),(73,-4,-12,7,-21,-13,4),(90,2,-6,12,-19,-9,11))
    else:raise KeyError(n)
    return p,b,a,s,r

def release(t,center,cuff):
    # The ring follows the instep off the bound toes, then topples down the flank.
    u=seg(t,7,15)
    p=center+u*v(0,.066,-.213)
    dest=S(t,(13,-.05,-.385,.675,4),(16,-.026,-.368,.586,-7),
        (19,.088,-.37,.358,-17),(21,.17,-.38,.085,-25),
        (23,.202,-.37,.13,-33),(26,.223,-.346,.08,-25),(29,.226,-.341,.08,-27))
    return mix(p,dest[:3],seg(t,12,16)),blend(cuff,pitch(dest[3]),seg(t,9,16))
