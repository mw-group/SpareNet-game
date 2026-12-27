"""Sweeper • world space control stations, in frames. Positive X is the sweeper's left."""
from asset import *
import functools
@functools.lru_cache(None)
def tangents(keys):
    a=np.array(keys,float);x=a[::2];y=a[1::2]
    k=np.diff(y)/np.diff(x)
    m=np.zeros(len(x));p=k[1:];q=k[:-1];ok=p*q>0
    m[1:-1][ok]=2*p[ok]*q[ok]/(p[ok]+q[ok])
    return x,y,m
def curve(t,*keys):
    x,y,m=tangents(keys)
    if t<=x[0]:return y[0]
    if t>=x[-1]:return y[-1]
    i=x.searchsorted(t)-1
    h=x[i+1]-x[i];s=(t-x[i])/h
    return mix(y[i],y[i+1],smooth(s))+s*(1-s)*h*((1-s)*m[i]-s*m[i+1])
def ease(t,a,b):return smooth((t-a)/(b-a))
def arc(t,a,b):return sin(pi*max(0,min(1,(t-a)/(b-a))))**2
def feet(t,s):
    # Four contacts, each cancelling exactly 1.15 m of game advance.
    step=6.75;first=31.5;last=58.5
    front=-.395;back=front+1.15
    behind=1.075
    start=front if s>0 else behind
    if t<first:
        a,b=(17,24) if s>0 else (11,21)
        w=ease(t,a+.5,b-.5)
        return v(s*.131*w,start*w,.148*arc(t,a,b))
    if t<=last:
        u=(t-first)/step;i=min(3,int(u));f=u-i
        if (i%2==0)==(s>0):return v(s*.131,front+1.15*f,0)
        # Continue through the toe-off and touch with the support derivative.
        a=behind if i==0 else back
        # Ease the weight off before the foot swings forward.
        u=f*f*f*(10+f*(-15+6*f))
        y=a+1.15*f-(a+1.15-front)*u
        return v(s*(.131+.042*sin(pi*f)**2),y,.126*sin(pi*f)**1.45)
    a,b=(68,81) if s>0 else (59,69)
    w=1-ease(t,a+.5,b-.5)
    return v(s*.131*w,(front if s>0 else back)*w,.134*arc(t,a,b))
def pose_at(name,t):
    if t<=1 and name not in ('killed','rise') or t>=durations[name]-1 and name not in ('open','killed','die'):return pose('waits',0)
    C=lambda *keys:curve(t,*keys)
    # The first frame of waits includes the tail end of a small breath.
    d=pose('waits',0)
    h=1.29*Z
    hp=hy=bank=twist=lean=neck=headRoll=0.
    breathe=1.
    reach=lift=fan=aim=0.
    pin=heel;blade=shaft=I
    gown=trail=knee=down=0.
    shoe={s:O for s in (1,-1)}
    bell=side=tongue=tap=0.
    def rod(dx,dy,tw):
        return align(Z,v(dx,dy,sqrt(.705**2-dx**2-dy**2)))@yaw(tw)
    def aside(u,r,a,dx,dy,tw):
        nonlocal pin,shaft,blade
        blade=yaw(u*a)
        pin=blade@v(0,-mix(.75,r,u),.387)
        shaft=rod(dx*u,dy*u,tw*u)
    if name=='bow':
        aside(C(2,0,10.5,1,37,1,49.8,0),.86,74,-.247,-.19,37)
        def bend(lag):return curve(t,10+lag,0,18+lag*.7,.44,26+lag*.4,1,37.5+lag*.15,1,47.8+lag*.6,0)
        a=bend(0);b=bend(1);c=bend(2)
        shaft=rod(-.247*ease(t,2,10.5)*(1-ease(t,37,49.8)),-.296*ease(t,2,10.5)*(1-ease(t,37,49.8))-.14*b,37*ease(t,2,10.5)*(1-ease(t,37,49.8)))
        h=h+v(.028*a,.169*a,-.104*a)
        hp=41*a;lean=60*c;neck=53*bend(3);breathe=1-c
        twist=C(1,0,10,39,26,14,38,14,44,22,49,0)
        hy=twist*.32;aim=C(2,0,10,44,27,48,38,48,50,0)
        fan=C(3,0,13,.65,33,.70,38,.68,50,0)
        reach=twist*.25;trail=.12*bend(4)
        bell=C(11,0,18,7,30,-13,38,-4,45,6,50,0)
        tongue=C(16,0,25,5,31.5,-48.32,39,1,50,0)
    elif name=='sweep':
        # Wind up tall, slam the shoe of the tool down, lock the wedge.
        def bend(lag):return curve(t-lag,1,0,10,-15,14,-9,20,25,23,39.85,29,40,56,40,61,29,68,5,81,9,92,9,102,0)
        lean=bend(2);hp=bend(0)*.7;neck=.82*bend(3)
        press=C(8,0,23,1,30,1.02,58.5,1.06,70,.29,89,.35,103,0)
        weight=C(16,0,25,1,32,1,38.5,-1,45.5,1,52,-1,59,1,72,0)
        drag=C(58.5,0,69,1,93,1,104,0)
        hy=24*drag-4*weight
        twist=C(16,0,25,4,32,4,38,-1,45,2,52,-1,58,4,68,60,84,53,93,53,103,0)
        bank=C(59,0,69,-7,90,-4,103,0)
        h=h+v(.037*weight+.039*drag,.036*press+.094*drag,-.215*press-.027*drag)
        breathe=1-C(1,0,11,1,93,1,103,0)
        high=C(3,0,8,.61,12,1,14,.92,17,.40,18.5,.038,18.6,0)
        dist=C(2,0.75,6,.895,12,.549,18.6,1.10,58.5,1.10,69,.888,93,.888,104,.75)
        blade=yaw(105*drag)
        pin=blade@v(0,-dist,.387+1.54*high)
        if t>=93:
            pin[1]=C(93,.888*sin(radians(15)),96,.007,101,-.604,104,-.75)
        shaft=rod(-.158*drag,-.253*high+.079*press-.435*drag,64*drag)
        reach=9*press+9*drag;lift=12*high
        fan=C(3,0,12,.47,24,1.74,31,1.80,58.5,1.78,69,.29,92,.31,104,0)
        aim=drag*59.
        trail=.208*C(13,0,25,1,60,1,74,0)
        for s in shoe:shoe[s]=feet(t,s)
        bell=C(4,0,11,-6,19,8,26,-4,31,0,39,9,54,5,64,-11,77,1,96,0,104,0)
        side=C(58,0,66,8,78,0,94,0,100,-4,104,0)
        tongue=C(7,0,13,-5,21,4,28,-4,36,2,56,1,66,-7,80,0)
    elif name=='nudge':
        # Wind the whole yoke clockwise, then release the thin end across the road.
        def coil(lag):return curve(t,1+lag,0,11+lag*.7,-34,18.8+lag*.75,-34.7,21.9+lag,-13,25.5+lag,38,30+lag,33,39,29,43.45+lag*.22,0)
        twist=coil(1);hy=.57*coil(0)
        lean=C(1,0,12,-7,20,-8,28,10,38,9,44,0)
        neck=.76*lean;hp=.48*lean;bank=twist*.14
        h=h+v(.0009*coil(0),.021*lean/10,-.036*C(1,0,11,1,19,1,27,1.8,39,1.5,43,0))
        up=C(3,0,11.5,1,25,1,33,.41,39,.38,43.9,0)
        breathe=1-up
        x=C(3,0,12.6,-1.062,19.8,-1.08,21,-.934,24.6,.566,26,.88,31,1.085,39,1.085,44,0)
        y=C(3,-.75,7,-.89,12.6,-.398,19.8,-.38,21,-.56,22.8,-.802,24.6,-.617,29,-.26,39,-.22,42.7,-.774,44,-.75)
        pin=v(x,y,.387+1.12*up)
        blade=yaw(C(4,0,12.6,-32,19.8,-32,21,-20,24.6,14,30,62,39,65,44,0))
        shaft=rod(-.37*min(0,x)-.142*max(0,x),-.105*up-.215*abs(x),twist*.92+24*max(0,x))
        lift=4*up;fan=.55*up;reach=8*up;aim=twist+17*max(0,x)
        bell=C(7,0,15,-4,21,-4,28,6,38,0,44,0)
        side=C(5,0,12,-7,19,-2,24,13,31,-6,41,-3,44,0)
        tap=C(9,0,14,-6,21,0,26,8,35,-3,44,0)
    elif name=='hurt':
        def recoil(lag):return curve(t,1+lag,0,5+lag,1,8+lag,.86,16+lag/3,0)
        h=h+v(0,.068*recoil(0),-.047*recoil(1))
        hp=-6*recoil(0);lean=-14*recoil(1);neck=-33*recoil(2)
        bell=C(2,0,6,-11,11,9,17,0);tongue=C(3,0,7,-10,14,2,17,0)
        side=C(3,0,7,23.6,15,0)
        reach=11*recoil(2);fan=.14*recoil(2)
    elif name=='clang':
        shock=C(1,0,3,.93,4.25,1,7,.81,19,0)
        pin=heel+.115*shock*Y
        shaft=turn(3.9*C(1,0,3,1,6,-1.1,19,0))
        fan=.33*C(2,0,7,1,20,0);reach=-4*C(3,0,8,1,20,0)
    elif name in ('open','killed','rise'):
        def drop(lag):return curve(t-lag,3,0,21,.16,36,.62,49,.954,60,1) if name=='open' else 1-ease(t,3+lag,26+lag) if name=='rise' else 1.
        def lose(lag):return ease(t,1+lag,19+lag) if name=='open' else 1-ease(t,12+lag,29+lag) if name=='rise' else 1.
        def wound(lag):
            if name=='open':return 0
            if name=='killed':return curve(t,18+.2*lag,0,21+lag,-1,30+lag*.35,-.97,31.5+lag*.25,-.97,41+lag,1)
            return 1-ease(t,1+lag,19+lag)
        knee=drop(0);gown=drop(4);u=lose(2)
        tuck=ease(t,24,42) if name=='open' else 1-ease(t,7,21) if name=='rise' else 1
        shoe[-1]=v(0,.4*smooth((tuck-.03)/.94),.105*4*tuck*(1-tuck))
        aside(u,.82+.29*knee,90,-.164,-.316,56)
        shaft=rod((-.164-.30*knee+.064*max(0,wound(0)))*u,(-.316-.079*knee-.114*max(0,wound(0)))*u,56*u)
        lean=40*drop(2)+8*wound(1);hp=8*knee+3*wound(0);hy=6*u
        neck=34*drop(3)+10*wound(2);headRoll=-5*drop(3)-1*wound(2)
        twist=lose(0)*42-28*drop(1)+3*wound(1)
        bank=-5*knee;reach=6*u;fan=.47*lose(3)+.45*knee;aim=57*u-10*max(0,wound(0))
        h=h+v(-.064*knee,.198*knee-.023*wound(0),-.414*knee-.094*max(0,wound(0))+.061*min(0,wound(0)))
        breathe=1-knee
        if name=='open':
            side=C(4,0,16,8,31,-4,47,0)
            bell=C(12,0,32,6,53,-6,65,-2)
            tongue=C(19,0,37,5,56,-3,65,0)
        if name=='killed':
            bell=C(18,-2,23,-11,31,1,39,5,47,-4)
            tongue=C(19,0,25,-15,32,0,42,4,47,0)
        if name=='rise':
            bell=C(1,-4,14,-8,25,6,32,0)
            side=C(11,0,22,-7,32,0)
    elif name=='die':
        def fall(lag,*keys):return curve(t-lag,*keys)
        def bend(lag):return fall(lag,2,0,28,60,33,61,48,75,62,94,72,99)
        lean=bend(2);hp=C(2,0,29,40,35,39,52,20,65,33)
        neck=C(5,0,31,54,36,56,49,76,62,109,76,115.04)
        knee=C(5,0,30,.093,38,.21,53,.80,67,1)
        gown=C(7,0,33,.093,41,.21,56,.8,70,1)
        down=ease(t,36,69)
        for s in shoe:
            a=35 if s<0 else 42
            shoe[s]=v(0,.577*ease(t,a+.65,a+12.35),.075*arc(t,a,a+13))
        h=h+v(0,C(2,0,31,.17,44,.214,67,.082),-.916*knee)
        breathe=1-ease(t,3,29)
        a=C(34,0,43,18,51,57,54,90)
        blade=turn(-a)
        # Roll onto the back chamfer, keeping the low support point on the road.
        z=max(-y*sin(radians(-a))-z*cos(radians(-a)) for y,z in [(.049,-.387),(.070,-.363)])
        pin=v(.098*ease(t,34,54),C(6,-.75,30,-1.229,45,-1.816,54,-2.08),z)
        shaft=turn(-C(6,0,29,5,38,11,46,40,54,75,69,88))
        fan=C(5,0,29,.62,41,.76,56,1.27,71,1.85)
        bell=C(8,0,19,6,33,-7,41,0,53,4,58,13,62,46,68,76.82,72,85.95,76,87.98)
        tongue=C(12,0,22,4,34,-7,43,2,57,-8,72,0)
        side=0
        twist=C(48,0,66,6,75,7)
        headRoll=C(53,0,69,13,76,15)
    hip=yaw(hy)@turn(hp)@tilt(bank*.48)
    spine=yaw(hy*.34+twist*.66)@turn((lean*.90+.1*hp)-.104779*breathe)@tilt(bank*.83)
    chest=yaw(twist)@turn(lean-.323588*breathe)@tilt(bank)
    collar=yaw(.77*twist)@turn(neck-.329386*breathe)@tilt(bank+headRoll)
    def attach(n,r):
        parent,p,_=bones[n];a,b=d[parent]
        d[n]=(a+b@(p-bones[parent][1]),r)
    d['hips']=h,hip
    attach('spine',spine);attach('chest',chest);attach('collar',collar)
    br=tilt(side)@turn(bell+.35677*breathe)
    cr=tilt(side+tap)@turn(bell+tongue+.47093*breathe)
    if name=='die':
        roll=yaw(-C(58,0,68,6,78,14))
        spin=yaw(C(61,0,70,-16,78,-24))
        br=roll@br@spin;cr=roll@cr@spin
    attach('bell',br)
    attach('clapper',cr)
    # The shank hinges up inside the casting, just below the crown.
    a,r=d['clapper'];d['clapper']=a+(cr-br)@(-.080*Z)-br@Z*.006*ease(abs(tongue),22,44)+.080*(turn(.47093)-turn(.35677))@Z*breathe,r
    target=pin+shaft@(grip-heel)
    d['pole']=target,shaft;d['board']=pin,blade
    for k,s in sides.items():
        upper,low='arm'+k,'fore'+k
        shoulder=chest@yaw(-s*reach)@tilt(-s*lift)
        attach('shoulder'+k,shoulder);attach(upper,I)
        start=d[upper][0]
        a,b=bones[upper][1:]
        A=length(b-a);B=length(grip-b)
        u=unit(target-start);q=length(target-start)
        r=unit(grip-a)
        basis=yaw(aim+10*down)
        pole=basis@align(r,basis.T@u)@unit(b-a-r*((b-a)@r))
        pole+=basis@X*fan*s
        if name=='die':
            pole=mix(pole,v(s*1.45,-.08,-.598),ease(t,39,56))
        n=unit(pole-u*(pole@u))
        e=q/(A+B)*1.005-1;pad=.057
        scale=1+max(0.,e)+max(0.,pad-abs(e))**2/(4*pad)
        l=(q*q+(A*A-B*B)*scale**2)/(2*q)
        mid=start+u*l+n*sqrt(max(0,(A*scale)**2-l*l))
        d[upper]=start,align(shoulder@(b-a),mid-start)@shoulder*scale
        d[low]=mid,align(basis@(grip-b),target-mid)@basis*scale
        foot='foot'+k
        d[foot]=bones[foot][1]+shoe[s],I
    for k in 'LRFB':
        n='gown'+k;origin=bones[n][1]
        sx=1+.39*gown;sy=1+.61*gown-.36*down;sz=1-.438*gown-.159*down
        move=v(0,.118*gown,.011*down)
        if k in sides:
            s=sides[k]
            if name=='sweep':move+=shoe[s]*[.7,.99,.82]
            move-=Y*.02*down
            move-=Y*.105*s*(gown-down)
            sz+=s*.115*(gown-down)
            move+=v(s*trail*.24,trail*.12,0.)
        if k=='B':move+=Y*trail*2.26
        if k=='F':
            if name=='sweep':move+=v(0,-.49*ease(t,12,20)*(1-ease(t,72,83)),.088*ease(t,12,20)*(1-ease(t,72,83)))
            move+=v(.097*gown+.08*down,-.164*gown-.138*ease(t,58,78)*down,-.024*gown-.018*down)
            sz+=.47*gown+.014*down
        r=np.diag([sx,sy,sz])
        d[n]=r@origin+move,r
    return d
