"""18-frame armed locomotion, in the control space of refs/rig.py. Units m, degrees, frames."""
from stage import *
from functools import lru_cache

speed=4.7/30
period=18.
strike=5.
def arc(t,stations):
    # Hermite stations with animator-specified handles in units per frame.
    for (a,x,r),(b,y,s) in zip(stations,stations[1:]):
        if t<=b+1e-9:
            q=(t-a)/(b-a)
            return mix(x,y,smooth(q))+(b-a)*q*(1-q)*((1-q)*r-q*s)
    return stations[-1][1]
def cycle(t,keys,period=18):
    return curve(t-keys[0][0],[(u-keys[0][0],*x) for u,*x in keys]+[(period,*keys[0][1:])],period)
def rhythm(t):
    return cycle(t,[(-1.85,1.),(1,.48),(3.55,-.28),(7.15,-1.),(10,-.48),(12.55,.28)])[0]
def load(t):
    return cycle(t,[(2.45,1.),(4.8,.16),(7.1,-1.),(8.5,-.52),(10.25,.68)],9)[0]
def anchor(tilt):
    # Bend the toe under the metatarsal so the ball supports the weight.
    return .027-(pitch(tilt)@v(0,.145,-.053))[2]+.0006
def ankle(f,k,D,u):
    side=D[0]
    back=side==0
    s=sides[k]
    # +1 for the outside leg, which runs behind the other in the front view.
    lane=side*s
    offset=.063*lane
    start=(.391 if back else .382+.008*lane)+offset
    end=start-speed*strike
    touch=16 if back else 10
    ground=anchor(touch)
    if u<=strike:
        p=start-speed*u
        h=ground
        a,b=touch,-touch
    else:
        # A short, straight tangent on both sides of contact keeps the ball locked
        # through the ground approach. Positive p is in the direction of travel.
        if back:
            p=arc(u,[(5,end,-speed),(5.55,end-speed*.55,-speed),(7.08,-.567,0),
                     (9.7,-.353,.135),(12.5,.034,.161),(14.8,.4,.149),
                     (16.2,start+.18,0),(17.4,start+.6*speed,-speed),(18,start,-speed)])
            h=arc(u,[(5,ground,0),(6,.18,.082),(8,.246,.005),(9.12,.249,0),
                     (11.5,.211,-.019),(13.2,.187,0),(15.9,.259,0),(17,.192,-.086),(18,ground,0)])
            a,b=cycle(u,[(0,touch,-touch),(5,touch,-touch),(6.25,9,-4),(8.45,-6,0),(10,-6,0),(13.4,22,-4),(15.25,35,-9),(16.3,32,-11),(17.6,touch,-touch)])
        else:
            p=arc(u,[(5,end,-speed),(5.6,end-.6*speed,-speed),(7.9,-.652+offset,0),
                     (9.4,-.541+offset,.166),(11.7,-.055+offset,.221),
                     (14.25,.388+offset,.125),(16.2,start+.177,0),
                     (17.4,start+.6*speed,-speed),(18,start,-speed)])
            h=arc(u,[(5,ground,0),(6,.20,.128),(7.6,.372,.082),(9.55,.45,0),
                     (11,.375,-.092),(13.25,.24,-.012),(15.6,.246,0),(17,.193,-.095),(18,ground,0)])
            a,b=cycle(u,[(0,touch,-touch),(5,touch,-touch),(5.27,touch,-touch),(6.4,31,-19),(8,63,-14),(9.6,73,-4),(12.25,39,0),(15.65,2,0),(16.2,2,0),(17.64,touch,-touch)])
    if back:
        lateral,yawFoot,knee=cycle(u,[(0,.108,9,11),(5,.108,9,12),(8.95,.126,11,14),(12.2,.127,13,14),(15.6,.113,10,12)])
        P=p*D+X*s*lateral+Z*h
        turn=yawFoot*s
        pole=yaw(knee*s)@Y
    else:
        lateral,twist,yawK=cycle(u,[(0,.127,0,0),(5,.127,0,-2),(8.6,.165,3,-5),(11.6,.163,1,1),(14.45,.14,-3,4)])
        if lane>0:
            spread,flare=cycle(u,[(0,.018,3),(5,.018,9),(8.5,.084,20),(10.2,.08,18),(12.8,.042,5),(15,.02,3)])
        else:
            spread,flare=cycle(u,[(0,.052,-12),(2.5,.052,-7),(5,.052,-2),(9.3,.024,-2),(12.8,.07,-8),(16.3,.091,-13)])
        P=p*D-Y*lane*(lateral+spread)+Z*h
        turn=side*(58+13*lane+twist)
        if lane<0:
            turn-=side*18*cycle(u,[(0,0),(5.4,0),(8.7,1),(10.6,.64),(14.4,0)])[0]
        pole=yaw(side*(54+13*lane+yawK+flare))@Y
    foot=yaw(turn)@pitch(a)
    f.leg(k,P,foot,pole,u<=strike)
    if lane:
        # Let the ankle unfold in the plane set by the knee during recovery.
        weight=cycle(u,[(0,0),(5.45,0),(8.95,.63),(11,.53),(13.25,.21),(16.15,0)])[0]
        relaxed=f.rot('shin'+k)@pitch(11 if lane<0 else 5)
        foot=orth(mix(foot,relaxed,weight))
        f.d['foot'+k]=(f.pos('foot'+k),foot)
    f.attached('toe'+k,foot@pitch(b))

@lru_cache(None)
def lower(d,t):
    D=dirs[d]
    f=Frame()
    # Impulse, absorption and flight are each timed separately. sway is toward
    # the current support, while the unsupported hip drops.
    sway,tw,roll=cycle(t,[(-1.3,-.18,.99,-.2),(.35,-.65,.78,.58),(2.8,-1,.27,1),
        (5.3,-.63,-.58,.52),(7.7,.18,-.99,.2),(9.35,.65,-.78,-.58),(11.8,1,-.27,-1),(14.3,.63,.58,-.52)])
    comp=load(t)
    if D[0]:
        s=D[0]
        h=v(.013*sway,.024*s*sway,.835-.029*comp-.002*roll)
        turn=s*42+7.6*tw
        hip=lean(4.0*s)@pitch(4.)@yaw(turn)@lean(3.6*roll)@pitch(1.6*load(t-.4))
    else:
        h=v(.029*sway,-.012,.837-.028*comp)
        turn=-10.8*tw
        hip=yaw(turn)@pitch(9+1.8*load(t-.6))@lean(3*roll)
    f.d['hips']=(h,hip)
    f.attached('belt')
    for k,s in sides.items():
        ankle(f,k,D,(t-(9 if s>0 else 0))%18)
    return f

def orth(r):return axes(r[:,0],r[:,1])
guards={w:hero.pose(w+'ready') for w in weapons}
def excursion(w):
    # Measure the stride-frequency part of the approved jog in pelvis space.
    # Use its amplitude, not the forward run's reversed blade position.
    samples=[hero.pose(w+'jog',i*20.4/48) for i in range(48)]
    xyz=np.array([[f.pos(n)-f.pos('hips') for n in ('gripR','gripL')] for f in samples])
    return abs(np.fft.rfft(xyz,axis=0)[1])/24
swing_size={w:excursion(w) for w in weapons}

def bank_about(axis,angle_):
    M=axes(axis,X)
    return M@pitch(angle_)@M.T

def arm(f,k,ref,grip,delta,clav,pole):
    # Solve from the fist centre. Preserve each weapon's own knuckle closure,
    # grip axes and wrist rake, including the separate socket on the greatsword.
    n,m,w='arm'+k,'fore'+k,'hand'+k
    f.attached('shoulder'+k,clav)
    f.attached(n)
    A=f.pos(n)
    wr=delta@orth(ref.rot(w))
    W=grip-wr@(rest['grip'+k][0]-rest[w][0])
    E,B,r1,r2=ik(A,W,pole,.315,.267)
    f.move(n,A,r1);f.move(m,E,r2)
    f.d[w]=(B,wr)
    for name in ('grip'+k,'fingers'+k):
        f.attached(name,delta@orth(ref.rot(name)))
    f.errors[n]=norm(W-B)
def upper(f,w,d,t):
    ref=guards[w]
    hip=f.rot('hips')
    side=dirs[d][0]
    back=not side
    # The reference guard sets the silhouette. Orient it at the ribcage, and
    # keep the chin almost level. Divide the opposing twist over three joints.
    a,e,b=angles(ref.rot('chest'))
    swing=1 if back else -1
    effort={'':1,'great-':.5,'maul-':.64,'axe-':.87,'pole-':.8}[w]
    lead=swing*rhythm(t-.95)
    cc=load(t-.85)
    da=-(.49*a if side<0 else 3 if back else .14*a)+lead*5*effort
    ang=a+da
    ch=lean(3.35*side)@yaw(ang)@pitch(e+(7 if back else 2.8)+1.45*cc)@lean(b+2*rhythm(t-2))
    look=yaw(1.45*side+1.1*rhythm(t-1.8))@pitch(1.85+.7*load(t-1.8))@lean(-1.15+.55*lead)
    spine=orth(mix(hip,ch,.51))
    neck=orth(mix(ch,look,.65))
    for name,r in [('spine',spine),('chest',ch),('neck',neck),('head',look),('back',None)]:f.attached(name,r)
    # delayed hand sweep in the plane of the guard, with a separate weapon beat
    dr=ch@orth(ref.rot('chest')).T
    c0=ref.pos('chest');c=f.pos('chest')
    u=-swing*rhythm(t-1.55)
    right,left=swing_size[w]
    buoy=load(t-1.8)
    bladeBeat=effort*rhythm(t-2.35)
    two=w=='great-'
    gr=ref.pos('gripR')
    delta=yaw(.44*da+3*bladeBeat)@pitch(2.6*load(t-2.35))@lean(1.5*bladeBeat)
    target=c+dr@(gr-c0)+v(.01*side+.012*bladeBeat,(.007+.23*right[1])*u,-.009*buoy+(.004+.2*right[2])*u)
    if two:
        delta=dr@yaw(2.8*bladeBeat)@pitch(2*load(t-2.1))
        target+=v(-.053,.235,.063)+ch@v(.03,.019,0)
    if w=='maul-':
        target+=v(.074,.031,.061)
        delta=yaw(-4+2*bladeBeat)@pitch(6+1.6*load(t-2.35))@lean(1.3*bladeBeat)@bank_about(unit(ref.tip()-gr),-24)
    if w=='':
        delta=yaw(8.2+2.9*bladeBeat-.8*side)@pitch(4.5+2.5*load(t-2.35))@lean(1.5*bladeBeat)
        target+=v(.018,0,.015)
    if w=='pole-':
        delta=yaw(2+1.7*bladeBeat)@pitch(3.8+2.3*load(t-2.35))@lean(1.5*bladeBeat)
        target+=v(.037,0,.01)
    if w=='axe-':target+=v(.015,.049,-.042)
    for k,s in sides.items():
        shoulder='shoulder'+k
        if k=='R':
            g=target
            r=delta
        elif two:
            g=target+delta@(ref.pos('gripL')-gr)*(.133/.24)
            r=delta
        else:
            r=dr@pitch(6*u)@lean(3*bladeBeat)
            g=c+dr@(ref.pos('gripL')-c0)+v(-.012*bladeBeat,-.234*left[1]*u,-.198*left[2]*u-.01*load(t-1.45))
        A,E,W=[ref.pos(n+k) for n in ('arm','fore','hand')]
        line=unit(W-A)
        pole=dr@unit(E-A-line*((E-A)@line))
        clav=dr@orth(ref.rot(shoulder))@yaw(-1.8*lead)@lean(.65*s*cc)
        if two and k=='L':
            pole=ch@v(-.63,.99,-.54)
            clav=ch@yaw(43+lead)@lean(-3)
        if two and k=='R':
            pole=ch@v(.95,-1.08,-.43)
        if w=='maul-' and k=='R':
            pole=ch@v(1,.04,-.82)
        arm(f,k,ref,g,r,clav,pole)

def cloth(f,d,t):
    side=dirs[d][0]
    back=not side
    # pendulum follow-through. Inertia acts in world space, including on the
    # second link. Keep a stand-off from the moving sacrum and the raised knee.
    for i,n in enumerate(('cape1','cape2')):
        lag=2.05+i*1.62
        trail=side*(13+i*8+2*load(t-lag))
        fall=(22 if not back else 17)+i*3+3.1*load(t-lag)
        f.attached(n,lean(trail+3*rhythm(t-lag))@pitch(fall)@yaw(angles(f.rot('chest'))[0]*.57))
    for n,s in [('skirtF',1),('skirtB',-1)]:
        lag=2.3 if s==1 else 3.1
        fan=(38 if s==1 else 31)+(7*s if back else 6)
        if side and s==1:
            rise=cycle(t-(9 if side>0 else 0),[(0,34),(2.6,21),(5,38),(7.2,49),(10,26),(14,23)])[0]
            f.attached(n,yaw((56+3*rhythm(t-lag))*side)@pitch(-rise))
        else:
            f.attached(n,yaw(angles(f.rot('hips'))[0]*.86)@lean(6*side+2.2*rhythm(t-lag))@pitch(-s*(fan+4.6*load(t-lag))))
def pose(w,d,t):
    t=round(float(t)%18,7)
    if t==18:t=0.
    src=lower(d,t)
    f=Frame()
    f.d.update(src.d);f.errors.update(src.errors);f.plant.update(src.plant)
    upper(f,w,d,t)
    cloth(f,d,t)
    return f
