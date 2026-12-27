"""Control poses. Timing in frames, positions in metres, wrist planes in world space.
Uses the original two-link IK, joint rolls and articulated hand of refs/motion.py.
"""
from playback import *
from functools import lru_cache

def ease(t,a,b):return sm((t-a)/(b-a))
def basis(yaw,roll,tilt):return rz(yaw)@ry(roll)@rx(tilt)
def bind(t,a,b):return min(1.,max(0.,(t-a)/(b-a)))
def handpose(p,k):
    h=p.R('hand'+k)
    return [h]+[h.T@p.R(n+k) for n in ('fingers','fingers2','thumb')]
def handblend(a,b,u):return [rotmix(x,y,u) for x,y in zip(a,b)]
def sethand(p,k,hand):
    h,*joints=hand
    p.d['hand'+k]=p.at('hand'+k),h
    for n,r in zip(('fingers','fingers2','thumb'),joints):p.attach(n+k,h@r)
def twist(p,k):
    s=sides[k];r=restD('fore'+k);M=p.R('fore'+k)
    q=ry(s*14)@swing(r,M@r).T@M@ry(-s*14)
    return math.degrees(math.atan2(q[1,0],q[0,0]))
def pole(p,k):
    a=p.at('arm'+k);d=unit(p.at('hand'+k)-a);c=p.at('fore'+k)-a
    return unit(c-d*(c@d))
def arm(p,k,shoulder,w,elbow,hand,roll):
    p.attach('shoulder'+k,shoulder);p.attach('arm'+k)
    p.arm(k,w,elbow,I,twist=roll*sides[k])
    sethand(p,k,hand)
def press_plane(low,creep):
    # Neutral R palm normal is +X. Present the full palm and thumb pad.
    B=np.stack((-Y,-Z,X),1)
    return [rz(-6 if low else 4)@ry((11 if low else -1)-creep*1.6)@B@rz(13)@ry(-14),
            ry(3),ry(11),rx(-3 if low else 0)@ry(-25)@rz(-4)]
def attach_load(p,start,end,goal,u,vv,bounce,turn,low):
    # Heel is constrained to the chest saddle. Inertia is a rotation about this point.
    def seat(x):return x.R('chest').T@(x.at('hill')-x.at('chest'))
    heel=blend(blend(seat(start),v(.012,.346,.249) if low else v(.006,.466,-.245),u),seat(end),vv)
    pos=p.at('chest')+p.R('chest')@heel
    R=rotmix(rotmix(start.R('hill'),goal,u),end.R('hill'),vv**(1.5 if low else 1.17))
    p.load(pos,rz(turn)@R@rx(bounce))
    for k,ratio in [('A',1),('B',.26),('C',0)]:
        def local(x):return x.R('hill').T@x.R('hill'+k)
        q=rotmix(rotmix(local(start),rx(-.45*ratio),u),local(end),vv)
        p.attach('hill'+k,p.R('hill')@rx(ratio*bounce*.16)@q)
def inertia(t,a,b):
    # counter-rotation, overrun, one arrest
    return ease(t,a+3.3,b+3.2)-ease(t,a,b)+.14*(ease(t,b-1,b+3)-ease(t,b+3,b+7))
@lru_cache(None)
def at(n,f):return src.poses(n,f)[0]

def join_roll(p,first,end,fade,attack,legs=False,right=False):
    # The source arm twists include axial roll. Transport that roll without
    # moving the IK pins, including on entry to the original contact.
    names=['armR'] if right else ['armL','armR']
    if legs:names+=['legL','legR','shinL','shinR']
    for j in names:
        d=restD(j)
        def roll(q):
            r=q.R(j)
            return swing(d,r@d).T@r
        r=p.R(j)
        p.d[j]=p.at(j),r@rotmix(rotmix(roll(first),I,fade),roll(end),attack)

def single(name,t,old):
    low=name.startswith('low');feint=name.endswith('spare')
    first=at(name,0);end=at(name,33);landing=at(name,35) if name=='press' else end
    p=Pose()
    creep=ease(t,14.4,28.2)
    hips=ease(t,.08,10.4);spine=ease(t,1.4,11.8);chest=ease(t,2.4,12.5)
    shoulder=ease(t,3.35,13.45);reach=ease(t,4.45,14.4)
    legout=ease(t,28.2,33);out=ease(t,28.35,33);whip=ease(t,28.8,33)
    if low:
        H=old.at('hips');hip=old.R('hips')
        spineR=basis(-14,10,67-1.5*creep);chestR=basis(-31-creep*2,9,69-1.3*creep)
        head=basis(-12,-4,5+creep*3)
    else:
        H=blend(blend(first.at('hips'),v(.085,-.034-.091*creep,1.454-.03*creep),hips),end.at('hips'),legout)
        hip=rotmix(rotmix(first.R('hips'),basis(-8,1,26),hips),end.R('hips'),legout)
        spineR=basis(-22,-4,53+creep*1.6);chestR=basis(-39-2*creep,-8,61+creep*1.7)
        head=basis(-17,-9,19+creep*2.4)
    def tr(j,g,f,z):return rotmix(rotmix(first.R(j),g,f),end.R(j),z)
    p.trunk(H,hip,tr('spine',spineR,spine,legout),tr('chest',chestR,chest,out),tr('head',head,ease(t,4.5,14.4),whip))
    for j in ('coatF','coatB','jaw'):
        p.attach(j,old.R(j) if low or j!='jaw' else p.R('head')@rotmix(first.R('head').T@first.R(j),end.R('head').T@end.R(j),out))
    for k,s in sides.items():
        # Maintain the timing and arc of both ankle controls from the source.
        if low:
            for j in ('leg','shin','foot'):p.d[j+k]=old.d[j+k]
        else:
            a=old.at('leg'+k);d=unit(old.at('foot'+k)-a);c=old.at('shin'+k)-a
            pole0=unit(c-d*(c@d))
            pol=blend(pole0,v(.59*s,-1,0),hips*(1-legout))
            p.leg(k,old.at('foot'+k),old.R('foot'+k),pol)
    # Loaded palm at the ground or draped round the outside of the bent knee.
    if low:
        sh=tr('shoulderL',basis(-24,3,0),shoulder,out)
        # The support palm stays fixed in game space through the entire stride.
        target=first.at('handL')+.5*Y*bind(t,24,33)
        target=blend(target,end.at('handL'),out)
        hand=handblend(handpose(first,'L'),handpose(end,'L'),out)
        pol=blend(blend(pole(first,'L'),v(1,.54,.04),shoulder),pole(end,'L'),out)
        arm(p,'L',sh,target,pol,hand,blend(twist(first,'L'),twist(end,'L'),out))
    else:
        sh=tr('shoulderL',basis(15,13,0),shoulder,out)
        target=p.at('shinL')+v(.173,-.407-.026*creep,.347)
        target[2]=1.192-.05*creep
        hand=[rz(-63)@rx(-12)@ry(28),ry(17),ry(37),rx(-8)]
        u=ease(t,3.6,14.4)
        w=blend(blend(first.at('handL'),target,u)+Z*.21*sin(pi*u),end.at('handL'),out)+v(.255,-.418,-.053)*sin(pi*out)
        pol=blend(blend(pole(first,'L'),v(1,.65,-.032),shoulder),pole(end,'L'),out)-.5*Z*sin(pi*out)
        hand=handblend(handblend(handpose(first,'L'),hand,u),handpose(end,'L'),out)
        arm(p,'L',sh,w,pol,hand,blend(blend(twist(first,'L'),-40,u),twist(end,'L'),out))
    # Throw the shoulder back first. The elbow and the palm float out after it.
    holdS=basis(-21,-9,0) if low else basis(-25,-21,0)
    sh=tr('shoulderR',holdS,shoulder,out)
    p.attach('shoulderR',holdS);a=p.attach('armR')
    goal=a+v(-2.043,.448,0);goal[2]=(1.312 if low else 1.532)-.041*creep
    swingT=bind(t,28.2,33)
    # accelerate into the last interval. Thrust forward before closing the arc.
    u=swingT**2.2
    w=blend(first.at('handR'),goal,reach)
    w+=v(-.32,-.25,.26 if low else .12)*sin(pi*reach)
    w=blend(w,landing.at('handR'),u)+sin(pi*u)*v(-.34,-1.55 if feint else -1.18,.33)
    pol=blend(pole(first,'R'),v(-.24,.45,-1.1) if low else v(-.24,.93,-.49),shoulder)
    if feint:
        pol=blend(pol,v(-.78,-.8,-1.13),ease(t,29.,31.42))
        pol=blend(pol,pole(landing,'R'),ease(t,31.12,33))
    else:pol=blend(pol,pole(landing,'R'),ease(t,29.25,33))
    hand=handblend(handpose(first,'R'),press_plane(low,creep),ease(t,5.1,14.4))
    hand=handblend(hand,handpose(landing,'R'),ease(t,29.3,33))
    roll=blend(blend(twist(first,'R'),-71,ease(t,6,13.25)),twist(landing,'R'),ease(t,29.3,32.94))
    arm(p,'R',sh,w,pol,hand,roll)
    goal=basis(-21,7,-31) if low else basis(-34,-5,-19)
    attach_load(p,first,end,goal,chest,out,(8 if low else 4)*inertia(t,2.4,12.5),(-20 if low else -31)*inertia(t,2.4,12.5),low)
    if not low:
        # Let the waist roll in under the load through the fast reversal.
        weight=.055 if feint else .03
        delta=-weight*(ease(t,29.0,31.7)-ease(t,31.7,33))
        for j in ['hill','hillA','hillB','hillC']:
            p.d[j]=p.at(j)+delta*p.R('chest')[:,1],p.R(j)
    join_roll(p,first,old if name=='press' else end,shoulder,out,not low)
    if name=='press':
        p.d['armR']=(p.at('armR'),swing(restD('armR'),p.at('foreR')-p.at('armR')))
        join_roll(p,first,landing,shoulder,out,right=True)
    return p

def first_contact(old,t):
    # Continue to carry the hand on the floor through the two frames of the old descent.
    p=Pose();p.d=old.d.copy();end=at('press',35)
    arm(p,'R',old.R('shoulderR'),end.at('handR'),pole(end,'R'),handpose(end,'R'),twist(end,'R'))
    join_roll(p,end,end,0,1,right=True)
    return p

def double(t,old,second=False):
    p=Pose();p.d=old.d.copy()
    a,b,h,d=(41.9,48,55.25,60) if second else (0,18.6,31.2,36)
    first=at('quake',a);end=at('quake',d)
    span=b-a
    u=ease(t,a+span*.073,b-1.7);lift=ease(t,a+span*.12,b-1)
    reach=ease(t,a+span*.218,b)
    creep=ease(t,b,h)
    out=ease(t,h,d);f=bind(t,h,d)
    def tr(j,g,q,z):return rotmix(rotmix(first.R(j),g,q),end.R(j),z)
    p.attach('spine',tr('spine',basis(-3 if second else 0,1,58 if second else 41+creep),u,out))
    p.attach('chest',tr('chest',basis(-4,3,64+creep*2) if second else basis(0,-1,44-2.4*creep),lift,out))
    p.attach('neck');p.attach('head',tr('head',basis(3,3,23+creep*3) if second else basis(0,-1,8-3*creep),reach,ease(t,h+.4,d)))
    p.attach('jaw',p.R('head')@(old.R('head').T@old.R('jaw')))
    for k,s in sides.items():
        sh=tr('shoulder'+k,basis(-s*29,s*8,0) if second else basis(s*31,s*16,0),lift,out)
        w=v(s*2.315-.029,-1.43,1.245-.05*creep) if second else v(s*2.313-.056,-.46+.11*creep,1.565-.028*creep)
        w=blend(first.at('hand'+k),w,reach)+v(.35*s,-.14,.11)*sin(pi*reach)
        r=f**2.18
        w=blend(w,end.at('hand'+k),r)+v(s*.05,-.35 if second else -.44,.04)*sin(pi*r)
        hand=handpose(end,k)
        hand[0]=rz(s*11)@rx(-57 if second else -80)@hand[0]
        hand[1]=hand[1]@ry(6*s)
        hand[2]=hand[2]@ry(16*s)
        hand[3]=hand[3]@rz(-26*s)@rx(18)
        hand=handblend(handblend(handpose(first,k),hand,reach),handpose(end,k),ease(t,h+.9,d))
        pol=blend(blend(pole(first,k),v(s,.94,-.71) if second else v(.56*s,.8,-.75),lift),pole(end,k),out)
        arm(p,k,sh,w,pol,hand,blend(blend(twist(first,k),s*(9 if second else 31),ease(t,a+span*.37,b)),twist(end,k),out))
    attach_load(p,first,end,basis(-3,2,-36) if second else basis(0,-1,-47),lift,out,
                (6 if second else -13)*inertia(t,a+span*.12,b-1),0,True)
    join_roll(p,first,end,lift,out)
    return p

def controls(name,t):
    old=src.poses(name,t)
    ps=[]
    for f,o in zip(t,old):
        if f<=0:p=o
        elif name=='quake':
            if f<36:p=double(f,o)
            elif 41.9<f<60:p=double(f,o,True)
            else:p=o
        elif f<33:
            if f<=28.2 and 'spare' in name:
                key=name.replace('spare','press')
                p=single(key,f,at(key,f))
            else:p=single(name,f,o)
        elif name=='press' and f<35:p=first_contact(o,f)
        else:p=o
        ps.append(p)
    return ps

def arrays(ps):return tuple(np.array([[p.d[n][i] for n in base.names] for p in ps]) for i in range(2))
def metrics(asset,V,H,k):
    s=sides[k]
    hand=asset.group('hand'+k,'thumb'+k,'fingers'+k,'fingers2'+k)
    fore=asset.group('fore'+k)
    core=asset.group('spine','chest','hips','neck','coatF','coatB','shoulderL','shoulderR')
    edge=np.maximum((H[:,:,0]*s).max(1),(V[:,core,0]*s).max(1))
    return np.column_stack([V[:,hand,2].max(1),V[:,fore,2].max(1),(V[:,hand,0]*s).min(1)-edge,V[:,hand,2].mean(1)])
if __name__=='__main__':
 for n in clips:
    t=np.arange(61 if n=='quake' else 36);ps=controls(n,t)
    pos,R=arrays(ps);V=base.skin('body',pos,R);H=base.skin('hill',pos,R)
    a=metrics(base,V,H,'R');l=metrics(base,V,H,'L')
    print(n,'max err',[(k,round(max(p.err.get(k,0) for p in ps),4)) for k in ['footR','footL','handR','handL']])
    for i,p in enumerate(ps):
        if ('spare' in n and i<29) or (i not in [0,3,5,7,9,11,13,15,20,28,32,33,34,35,36,43,45,48,55,57,58,59,60] and not 28<=i<=31):continue
        print(i,*[' '.join('%5.2f'%x for x in line) for line in [a[i],l[i,:2],p.at('armR'),p.at('foreR'),p.at('handR')]],'floor',round(V[i,:,2].min(),3),'err',round(p.err.get('handR',0),3))
