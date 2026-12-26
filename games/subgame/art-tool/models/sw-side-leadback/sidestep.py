"""Sideways pursuit. Units are metres in the handedness of refs/rig.py.
Each cycle runs on a 45-frame clock. 0 = feet collected, 22.5 = split.
"""
from rig import *
from moves import track
from functools import lru_cache
FPS=30
T=45.
V=.85/FPS
STRIDE=T*V
CLIPS={'walk-left':1,'walk-right':-1}

@lru_cache(None)
def knots(rows):
    return [(t+dt,*q) for dt in (-T,0,T) for t,*q in rows]
@lru_cache(None)
def cycle(t,*rows):
    # Soften tight turns in the timing curves just upstream of the IK.
    # Never filter the foot locks or any joint after the solve.
    rows=knots(rows)
    return sum(track(t%T+i,rows)*w for i,w in zip(range(-3,4),(1,4,8,10,8,4,1)))/36

def swing(k,d):
    if d==sides[k]:return (.5,21.75) if k=='L' else (1.,21.5)
    return (23.75,43.5) if k=='L' else (23.25,43.75)

def foot(p,t,k,d):
    s=sides[k]
    lead=s==d
    a,b=swing(k,d)
    u=np.clip((t-a)/(b-a),0,1)
    # Contact marches exactly against engine travel. The free sole hangs back
    # at each end before moving into a shallow arc out of the sagittal plane.
    rise,rock,pitch,arc,swivel=track(u,[
        (0,0,0,0,0,0),(.101,.244,3,2.5,.223,-.5),
        (.29,.79,9,10,.81,-2),(.49,1,4,6,1.,1),
        (.71,.80,-5,-3,.71,3),(.915,.275,-4,-4,.09,1),
        (1.,0,0,0,0,0)])
    step=u - sin(2*pi*u)/(2*pi)
    x=s*.174+d*(STRIDE*step-t*V)
    lift=(.171 if lead else .136)*(1 if k=='L' else .82)
    y=.238-s*(.439 if k=='L' else .387)+(.186 if k=='L' else -.012)*arc
    ankle=v(x,y,.141+lift*rise)
    R=rz(s*(swivel+(6 if k=="L" else 3)))@ry(rock*d*.68)@rx(pitch*.64)
    l,r=cycle(t,(1.1,18,30),(6.65,26,27),(16.8,-6,12),(21,-10,10),
                (26.5,-12,11),(31,1,14),(40,29,28),(44,20,30))
    pole=rz(s*(l if k=='L' else r))@pole_of('leg'+k,'shin'+k)
    p.leg(k,ankle,R,pole,not a<t<b,toe=rx(-3*rise))

def body(t,d):
    # Pelvis continues under the rocking stack after it reverses.
    drift,z,roll,yaw=cycle(t,
        (0,-.019*d,.747,  .5,-12),
        (5,-.092,.759,-2.2,-10),
        (9,-.124,.782,-4,-8),
        (14,-.078,.75,-1,-7),
        (18,-.028,.697,3,-6),
        (23.4,.001,.60,1,-6),
        (26,.023,.623,-3.3,-7),
        (30,.084,.705,-4,-7),
        (34,.128,.777,-2,-8),
        (37.65,.081,.785,3,-9),
        (41.1,.044-.015*d,.756,2,-10))
    hips=rz(yaw)@rx(1.1*sin(4*pi*t/T))@ry(d*roll)
    # Crest first, decaying rebound through the shoulder belt.
    def tip(f):
        return d*cycle(f,(4.7,11.7),(8,8),(15,-5.0),(18.6,-2.3),
                         (25.1,13.6),(29.6,10.4),(38.6,-5.3),(41,-4.8))[0]
    def pitch(f):
        return cycle(f,(1.2,2.6),(9,-2.4),(17,-.3),(24,4.2),(27,3.2),(35,-2.6),(43,2.2))[0]
    spine=rz(-2.5)@rx(.52*pitch(t))@ry(.6*tip(t-2.4))
    chest=rz(3)@rx(pitch(t-1))@ry(tip(t-1))
    neck=rz(1)@rx(.84*pitch(t-2.2))@ry(.61*tip(t-2))
    head=rx(-1+.72*pitch(t-3.5))@ry(.34*tip(t-3.4))
    load=rx(.23*(pitch(t-2.6)-pitch(t-1)))@ry(.25*(tip(t)-tip(t-1)))
    hair=rx(1.02*pitch(t-5.5))@ry(.39*tip(t-5))
    rags=rx(-8+1.2*pitch(t-3))@ry(d*4*sin(2*pi*(t-7)/T))
    if d>0:
        shift=cycle(t,(2.8,-.055),(10,-.068),(19.6,-.121),(22.5,-.083),(27,.029),(31,.036),(39,-.011))[0]
    else:
        shift=cycle(t,(0,-.036),(8,-.006),(16.4,.037),(19,.026),(22.5,-.085),
                    (26.4,-.190),(32.3,-.076),(40.8,-.064))[0]
    p=Pose()
    p.torso(v(d*drift,shift,z-.812),hips,spine,chest,neck,head,load,hair,rags,rx(.38*pitch(t-4.2)))
    return p,tip,pitch

def fists(p,t,d,tip,pitch):
    for k,s in sides.items():
        lead=s==d
        # Hands are two independent weights. The L casting has to clear the
        # more advanced knee, the R casting swings forward below the face.
        sweep=cycle(t+(1.5 if lead else -1),(1,0),(9,.02),(15,.82),
                    (21.7,1),(26,.73),(32,.32),(38,0),(42,-.02))[0]
        # A higher, delayed pendulum on the free side.
        wide,fan=cycle(t if lead else 45-t, (1,.01,.0),(7,.08,.025),
            (13.8,.76,.79),(17.2,1,1),(21,.99,.76),(26,.83,.42),(34,.25,.12),(41,.02,0.))
        x=s*(.933+wide*(.335 if k=='L' else .292))+.003*tip(t-5)
        y=(-.371-.215*sweep) if k=='L' else (-.803+.068*sweep)
        q=tip(t-4.5)*s
        z=.358+(.071 if k=='L' else .086)+(.251 if k=='L' else .194)*fan-.0028*q
        r=rx((5 if k=='L' else -6)+.65*pitch(t-4))@ry(.49*tip(t-6)-s*fan*8)
        shrug=rz(-1.6-s*1.2*sweep)@ry(.14*(tip(t-2.5)-tip(t-1)))
        pole=rz(-.48*tip(t-3.2))@pole_of('arm'+k,'fore'+k)
        p.arm(k,v(x,y,z),r,pole,shrug)

def pose(d,frame):
    t=frame%T
    p,tip,pitch=body(t,d)
    for k in sides:foot(p,t,k,d)
    fists(p,t,d,tip,pitch)
    return p
