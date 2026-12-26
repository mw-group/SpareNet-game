from controls import *
lengths={'waits':120,'rounds':45}
def waits(t):
    f=Pose()
    # Observe the poise, lift the wrist, sign a descending loop and let it fall.
    def c(K,delay=0):return curve(t-delay,K,120)
    sway=[(0,0),(15,-.13),(46,.69),(68,1),(101,.11),(120,0)]
    def s(d):return c(sway,d)[0]
    b=s(0)
    h=hip+v(-.019*b,.022*b,-.006-.029*b)
    f.torso(h,lean(-b*.7),pitch(1.5*s(2)),pitch(2.6*s(4))@lean(-1.8*s(4)),
            pitch(1.6*s(6))@yaw(3+4*s(6)),yaw(9+6*s(8))@pitch(-4+6*s(8))@lean(-3*s(8)))
    for k,side in sides.items():
        f.leg(k,v(.139*side,-.07+.107*side,.091),yaw(6.5*side))
    f.tails(5+5*b,1-b)
    f.arm('R',v(.422,.569+.048*s(8),1.423-.037*s(8)),pitch(4+4*s(10))@yaw(-5)@lean(-3))
    # broad oval, then a single finishing downstroke
    x,y,z=c([(0,-.407,.592,1.468),(15,-.407,.582,1.441),(36,-.391,.856,1.717),
        (50,-.284,.968,1.911),(63,-.203,.995,1.836),(76,-.311,.925,1.803),
        (88,-.19,.941,1.773),(107,-.398,.643,1.501),(120,-.407,.592,1.468)],2)
    a,g=c([(0,-21,9),(15,-17,8),(37,-52,-3),(52,-82,2),(65,-65,15),(78,-73,-6),(89,-61,19),(107,-25,11),(120,-21,9)],5)
    f.arm('L',v(x,y,z),yaw(g)@pitch(a),v(-.38,-1,-.88))
    z=c([(0,.1),(29,1.54),(67,-.48),(86,-1.46),(120,.1)],6)[0]
    f.load(z,0,1.14*sin(tau*(t-10)/120),.68*sin(tau*(t-8)/120))
    return f

def rounds(t):
    f=Pose();p=t*tau/45
    def S(d):return sin(p-tau*d/45)
    def C(d):return cos(p-tau*d/45)
    def wave(d):
        return curve(t-d,[(0,0),(4.5,.16),(12.5,1),(19,.32),(22.5,0)],22.5)[0]
    h=v(.026*S(2),-.015,1.219+.113*wave(0))
    r=yaw(-10*C(-1))@lean(-2*S(2))
    f.torso(h,r,yaw(-4*C(1))@pitch(3-2*wave(2)),yaw(3.4*C(3))@pitch(4-2.4*wave(3))@lean(1.8*S(4)),
            yaw(1.6*C(5))@pitch(1.4-1.1*wave(5)),yaw(6+2*C(7))@pitch(-6-2.8*wave(6))@lean(-2*S(7)))
    for k,s in sides.items():
        u=(t-(0 if s==1 else 22.5))%45
        if u<=22.5:
            y=.735-u/15;z=.091;tilt=0
        else:
            x=(u-22.5)/22.5
            y=-.765+1.5*(2*(3*x*x-2*x*x*x)-x)
            z,tilt=curve(u,[(21,.091,0),(22.5,.091,0),(25,.144,8),(30.5,.357,41),(34,.316,33),(39,.176,5),(42.9,.121,-6),(45,.091,0),(46,.091,0)])
        f.leg(k,v(.135*s,y,z),yaw(2.2*s)@pitch(tilt))
    # Independent front and rear coat panels travel with the knees
    f.tails(49+5*wave(4),19+15*wave(-10))
    f.arm('R',v(.429+.018*S(6),.46-.269*C(3),1.321-.094*C(3)+.02*wave(3)),
          pitch(12*C(6))@lean(-3)@yaw(-7),v(.44,-1,-.42))
    f.arm('L',v(-.404,.506+.228*C(4),1.343+.088*C(4)+.02*wave(2)),
          yaw(8)@pitch(-22-18*C(7)),v(-.41,-1,-.35))
    f.load(-3.65*C(5)+.58*S(4),4.4*C(4),2.25*S(7),1.6*C(8))
    return f
def motion(name,t):return (waits if name=='waits' else rounds)(t)

def extreme(n,spin=0):
    f=Pose()
    def base(y,z,bodyrot,beamrot,feet,arms=(.46,1.43),hiprot=0):
        R=pitch(bodyrot)
        f.torso(v(0,y,z),pitch(hiprot),R,R,pitch(bodyrot*.68),pitch(bodyrot*.39))
        f.load(beamrot)
        for side,s in sides.items():
            foot=feet[side]
            f.leg(side,v((.111 if foot[2] else .179)*s,*foot[:2]),yaw(s*6)@pitch(foot[2]),v(s*.003,1,0))
            f.attach('shoulder'+side);f.attach('arm'+side);x0=f.a('arm'+side)
            f.arm(side,x0+v(.214*s,arms[0]-.18*s,-arms[1]),pitch(-22+20*s),v(s*.48,-1,-.3))
        f.tails(48,25)
    if n in ('lower','front70'):
        # solve in the sagittal plane for dish contact at y = 2.30
        r=56.2 if n=='lower' else -19
        d=pitch(min(14,r))@(sp-hip)+pitch(r)@(pivot-sp)+.014*Z
        z=1.302
        p=degrees(asin((z+d[2]-.844)/F)) if n=='lower' else 70
        if n=='front70':z=1.419
        y=2.3-d[1]-F*cos(radians(p))*cos(radians(tilt-10)) if n=='lower' else -.14
        base(y,z,r,p,dict(R=(y-.355,.091,0),L=(y+.232,.091,0)),(.31,.701),min(14,r))
        f.tails(44,22)
    elif n in ('rear','rear70'):
        p=-60 if n=='rear' else -70;r=-30
        d=pitch(-30)@(sp-hip)+pitch(r)@(pivot-sp)+.014*Z
        y=-1.591-d[1]-B*cos(radians(p))*cos(radians(tilt-10))
        z=.510+B*sin(radians(p))-d[2]
        base(y,z,r,p,dict(R=(y-.25,.091,0),L=(y+.691,.091,0)),(.393,.656),-30)
        f.tails(86,14)
    elif n=='kick':
        f.torso(hip,pitch(-14),pitch(-14),pitch(-14),pitch(-9),pitch(-9))
        f.leg('R',v(.12,1.295,1.452),pitch(-70),v(0,0,.98))
        f.leg('L',v(-.154,-.115,.091))
        f.tails(100,1);f.load(3)
        f.arm('R',v(.532,.222,1.522),lean(-13))
        f.arm('L',v(-.48,.694,1.838),pitch(-44))
    elif n=='kneel':
        base(-.115,.724,2,0,dict(R=(-.762,.312,87),L=(.797,.091,0)),(.44,.623),-6)
        f.tails(99,54)
    elif n=='prone':
        h=v(0,-.37,.329)
        f.torso(h,pitch(68),pitch(68),pitch(49),pitch(25),yaw(-19)@pitch(4))
        for k,s in sides.items():
            f.leg(k,v(.171*s,-1.714,.152),pitch(144),v(s*.19,.05,-1))
            f.arm(k,v(.55*s,1.088,.148),pitch(-77)@yaw(s*22),v(s,.1,-.4))
        f.tails(-84,94)
        f.load(0,17)
        f.d['beam']=(v(.393,.007,.912),f.r('beam'))
        f.attach('dish',yaw(17));f.attach('poise',yaw(17))
    elif n=='turn':
        a=59
        base(-.27,1.2-(pitch(0)@(sp-hip)+pitch(a)@(pivot-sp))[2],a,0,dict(R=(-.633,.091,0),L=(.796,.091,0)),(.41,.601),0)
        f.tails(73,13)
        for k in list(f.d)[1:]:
            f.d[k]=(yaw(spin)@f.a(k),yaw(spin)@f.r(k))
    if n in ('rear','rear70','kick','turn','kneel'):
        f.d['coatF']=f.a('coatF')+yaw(spin)@v(0,.054 if n!='turn' else .045,.06 if n!='turn' else -.08),f.r('coatF')
    if n!='prone':
        # Roll spar out to the deltoid; keep both loads plumb from the bottom of each end.
        YR=yaw(spin) if n=='turn' else I
        off= -10 if n in ('lower','turn','rear','rear70','kneel') else -4
        R=YR@yaw(off)@YR.T@f.r('beam')
        f.d['beam']=f.a('beam')+YR@v({'turn':.093,'rear70':.157}.get(n,.045),0,.014),R
        if n=='front70':
            f.d['beam']=v(.44,-.14,.831+F*sin(radians(70))),R
        f.attach('dish',YR);f.attach('poise',YR)
        for k,g in [('dish',1),('poise',-1)]:
            a=f.a(k)
            b=YR.T@R@spar@Y
            shift=v(0,0,0)
            if abs(b[2])>.32:
                shift=Y*(g*(.066 if n in ('front70','rear70') else .049) if g*b[2]>0 else g*.008)
            if n=='lower' and k=='dish':shift=v(0,2.3-a[1],.831-a[2])
            if n in ('rear','rear70') and k=='poise':shift=v(0,-1.6-a[1],.485-a[2])
            if n=='front70' and k=='dish':shift=Y*.022
            if n=='turn':shift=-Z*.014
            swing=0
            if n=='front70' and k=='poise':swing=5
            if n=='rear70' and k=='dish':swing=-5
            f.d[k]=a+YR@shift,YR@pitch(swing)
        if n=='turn':f.d['beam']=f.a('beam')-Z*.014,R
    return f
tests=['lower','rear','turn','kick','kneel','prone','front70','rear70']
