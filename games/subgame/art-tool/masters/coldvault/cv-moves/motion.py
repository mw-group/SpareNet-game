# duration in ticks, loop flag, signed in-engine displacement per second
spec={}
def add(name,n,loop=False,vel=(0,0,0)):spec[name]=(n,loop,V(vel))
add('idle',96,True)
for gait,speed,forward,lateral in [('walk',1.9,24,16),('run',5,16,16),('crouch',1.5,22,16)]:
    if gait=='crouch':add(gait,90,True)
    for postfix,d in zip('fblr',[F,-F,X,-X]):add(gait+'-'+postfix,forward if postfix in 'fb' else lateral,True,d*speed)
add('jump',10.5);add('air',24,True);add('land',9);add('ladder',36,True,Z*.5)
for prop in ['rifle','pistol','knife']:
    add(prop+'-hold',60,True)
    if prop=='knife':add('knife-cut',13.5)
    else:
        add(prop+'-fire',4.5)
        add(prop+'-reload',72 if prop=='rifle' else 57)
add('throw',18)
add('carry-low',16,True);add('draw',15)
add('aim-up',0);add('aim-down',0)
add('work',60,True)
add('hit-front',10.5);add('hit-back',10.5)
for a,n in zip(['front','back','side','crouch'],[43,46,42,38]):add('out-'+a,n)
add('glad',75,True);add('lost',75,True)
add('stand-1',120,True);add('stand-2',120,True)

def gait(p,name,t):
    n,loop,vel=spec[name]
    group,way=name.split('-')
    run=group=='run';crouch=group=='crouch';lateral=way in 'lr'
    drift=(1 if way=='l' else -1) if lateral else 0
    rev=-1 if way=='b' else 1
    axis=X*drift if lateral else F
    stride=vel.length*n/30
    t=(t*rev)%1
    wave=sin(tau*t);sway=cos(tau*t);step=cos(2*tau*t)
    shuffle=lateral and not run
    stance=(.3125 if run else (.51 if crouch else .46)) if lateral else (.3125 if run else (.59 if crouch else .54))
    width=(.307 if crouch else .318) if shuffle else (.131 if crouch else (.092 if run else .108))
    orientation=drift*(61 if run else 12)
    # Weight passes over each planted leg. Keep facing downrange through lateral travel.
    swayaxis=rz(orientation)@X
    hips=swayaxis*sway*(.025 if run else .043)+F*(-.112 if crouch else -.02)
    if shuffle:hips+=X*.025*sway
    if run:hips+=axis*(-.012 if rev>0 else -.047)
    yaw=orientation+(4 if shuffle else 10 if run else 7)*wave
    bank=(-3 if run else -2.4)*sway
    lean=9 if run else (12 if crouch else 4)
    pitch=(18 if rev==1 else 10) if run else (31 if crouch else 11)
    if shuffle:
        h=(.584 if crouch else .793)+(.016 if crouch else .028)*step-.025*drift*-wave
    elif run:h=.818-.045*cos(tau*2*(t-.025))
    elif crouch:h=.604+.021*step
    else:h=.821+.044*cos(tau*2*(t-.023))
    feet={};angles={}
    for s in side:
        u=(t+(0 if s==1 else .5)+.5)%1-.5
        a=stance*.5
        x=-stride*u
        hi=0;roll=0;lift=0;off=0
        attack=0 if shuffle else (6 if crouch else (15 if run else 15))
        departure=(4 if crouch else 7) if shuffle else (49 if run else 21 if crouch else 32)
        contact=abs(u)<=a+.000001
        if not contact:
            k=((u-a)%1)/(1-stance)
            # follow-through and catch with continuous horizontal velocity
            x=stride*(stance*(smooth(k)-.5)-(1-stance)*k*(1-k)*(1-2*k)*(1 if not shuffle else .68))
            arc=sin(pi*k)
            if shuffle:
                lift=(.067 if crouch else .095)*arc**1.55
                off=.009*arc
                roll=departure*(1-ease(.03,.93,k))
            elif run:
                lift=arc**1.45*(.183+.05*sin(tau*k))*(1 if rev>0 else .70)
                roll=curve(k,(0,departure),(.23,66),(.48,43),(.79,2),(.93,-attack-1),(1,-attack))[0]
                off=.042*arc
                x+=.061*arc**2
                if k>.5:
                    x-=stride*(1-stance)*k*(1-k)*(2*k-1)*.91*(1-(2*k-1)**4)
                    lift+=.052*sin(pi*(k-.5)*2)**2
            else:
                lift=arc**1.55*(.061 if crouch else .095)
                roll=curve(k,(0,departure),(.21,departure+6),(.53,13),(.85,-attack),(1,-attack))[0]
                off=(.053 if crouch else .034)*arc
                x+=.024*arc**2
        else:
            roll=-attack*(1-ease(-a,-a*.31,u))+departure*ease(.18*a,a,u)
            p.contacts[s]='toe' if roll>.001 else 'heel' if roll<-.001 else 'flat'
        basepos=swayaxis*s*(width+off)
        if shuffle:basepos=pt(s*(width+off),-.055+s*drift*.091,0)
        if not lateral and crouch:basepos+=F*(-.045)
        if run:basepos-=axis*.079
        center=axis*x+basepos
        shoe=orientation+(1 if run else 4)*s
        feet[s]=ankle(s,center.x,-center.y,lift,roll,shoe)
        angles[s]=orientation+(17 if crouch else 6)*s
    # Pelvis reach envelope, with a smooth knee near full extension
    for s in side:
        pivot=hips+rot(lean,yaw,bank)@(r['leg1'+side[s]]-r['hips'])
        diff=feet[s][0]-pivot
        cap=diff.z+sqrt(max(0,.762**2-diff.x**2-diff.y**2))
        h=(h+cap-sqrt((h-cap)**2+.00021))/2
    hips.z=h
    coatYaw=drift*(23 if run else 6)-(8 if run else 4.3)*wave
    trunk(p,hips,(lean,yaw,bank),(pitch+1.7*step,coatYaw,drift*(7 if run else 5)+sway*2),
          (4+step*.65,drift*(6 if run else 3)+wave*1.4,drift*3))
    legs(p,feet,angles)
    for s in side:
        # Opposite elbow leads the knee. The base layer can be played even unarmed.
        val=s*sin(tau*(t-.055))
        if run:
            shoulder(p,s,10*val,4)
            tag=side[s]
            q=rz(drift*32-7*wave)
            p.set('arm1'+tag,q@ry(s*4)@rx(4-42*val))
            p.set('arm2'+tag,q@ry(s*21)@rx(-57-41*val))
            p.set('hand'+tag,q@rx(-73-38*val))
            fingers(p,s,.66)
        else:
            loose(p,s,(11 if shuffle else 22)*val+(8 if crouch else 0),35+10*val if not crouch else 51+12*val,3,.52)
def spring(p,name,t):
    # t=1 jump, both ends of air and t=0 landing share the same suspension pose
    if name=='air':
        c=sin(t*tau)
        d=1-cos(t*tau)
        h=.85+.012*d;pitch=15+3*c;flex=1;lift=1;raiseArm=1+.08*c;depth=0
    elif name=='jump':
        c=d=0
        h,pitch,flex,lift,raiseArm,depth=curve(t,(0,.854,8,0,0,0,0),(.37,.674,31,0,0,-.33,1),(.71,.899,10,.14,.025,.78,0),(1,.85,15,1,1,1,0))
    else:
        c=d=0
        h,pitch,flex,lift,raiseArm,depth=curve(t,(0,.85,15,1,1,1,0),(.23,.807,19,.16,0,.65,.24),(.47,.61,34,0,0,-.18,1),(.72,.738,22,0,0,-.24,.6),(1,.854,8,0,0,0,0))
    trunk(p,pt(.013,-.033-.10*depth,h),(3+depth*11,-10,1),(pitch,-13+flex*7,-1),(2+depth*4,0,-1))
    feet={}
    for s in side:
        feet[s]=ankle(s,s*(.165+.032*flex),s*(.122+.153*flex)-.018,(.203 if s==1 else .105)*lift+.012*s*c,
                      (18 if s==1 else 41)*flex+3*c,8*s-7)
        loose(p,s,raiseArm*(-s*27+12),22+raiseArm*26,21*raiseArm+10*depth,.49,raiseArm*6)
    legs(p,feet,{1:9+flex*8,-1:-20-3*flex})
def ladder(p,t):
    sway=cos(tau*t);swing=sin(tau*t)
    trunk(p,pt(.04*sway,-.105,.793-.014*cos(2*tau*t)),(7,5*swing,-2*sway),(10,-8*swing,-3*sway),(-18,4*sway,0))
    for s in side:
        def rung(u,span):
            v=(u+.5)%1-.5
            if abs(v)<=span*.5:return -.6*v,0
            k=((v-span*.5)%1)/(1-span)
            return .6*(smooth(k)-k*(1-span)-span*.5),sin(pi*k)**2
        h,arc=rung(t+(0 if s==1 else .5),.58)
        v,free=rung(t+(.49 if s==1 else -.01),.62)
        a=pt(s*.142,.162-.164*arc,.294+h+.04*arc)
        p.solve(s,a,pt(.46*s,1,0),rx(7+21*arc),False,12*s)
        if not arc:p.contacts[s]='rung'
        grip(p,s,pt(s*.227,.30-.115*free,1.618+v),rz(-s*7)@rx(-143+25*free),22,20+24*v,(.94,-.78,-.51),.88-.52*free)
