"""Hung-out. Control tracks in frames, world space, metres and degrees.
The original rig is the solver. Z is up, the audience is in -Y.
"""
from player import rig
from rig import Pose,bones,rx,ry,rz,vec,line,unit,I,O,X,Y,Z,sm
import numpy as np
from math import atan2,cos,sin,radians,pi
lengths={'notice':27,'drop':81,'drop-hold':33,'slap':45,'hurt':13.5,'open':66,'killed':48,'rise':30,'die':120}
sides=[('L',1),('R',-1)]
def ramp(t,a,b):
    return sm((t-a)/(b-a))
def curve(x,*keys):
    # Broken, slope-limited Hermite controls. Zero tangent at a change of direction.
    if x<=keys[0][0]:return keys[0][1]
    if x>=keys[-1][0]:return keys[-1][1]
    def slope(i):
        return (keys[i+1][1]-keys[i][1])/(keys[i+1][0]-keys[i][0])
    def tangent(i):
        if i in (0,len(keys)-1):return 0
        a,b=slope(i-1),slope(i)
        return 0 if a*b<=0 else 2*a*b/(a+b)
    i=next(i for i in range(len(keys)-1) if x<=keys[i+1][0])
    a,v=keys[i];b,w=keys[i+1];u=(x-a)/(b-a)
    return v+(w-v)*sm(u)+(b-a)*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
def mix(A,B,t):
    # Spherical blend in SO(3)
    if t<=0:return A
    if t>=1:return B
    m=A.T@B
    v=vec(m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1])
    r=np.linalg.norm(v)
    if r<1.e-10:return A
    a=atan2(r,np.trace(m)-1)*t
    k=(m-m.T)/r
    return A@(I+sin(a)*k+(1-cos(a))*k@k)
def still():return rig.hangs(0)
def notice(t):
    p=Pose()
    def turn(d):return curve(t,(5+d,0),(16+d*.4,1),(18+d*.4,1),(26,0))
    a=turn(-1);b=turn(2);c=turn(4)
    p.sheet(bend=[rz(-4*a)@rx(1*a),rz(-2*b),rz(-.8*c),I],
        neck=rz(-14*b)@ry(-2*b),head=rz(-25*c)@ry(-4*c)@rx(-3*c))
    for k,s in sides:
        p.reach(k,rz(-4*b)@rx(1.4*c),.6*c,rz(-4*c))
        p.legs(k,rz(-.7*c),rz(-.45*c))
    return p

def drop(t,hold=None):
    # A single funnel of air moving from the hem up to the collar.
    # The grip and the missed catch share a trajectory on either side of the branch.
    p=Pose()
    squeeze=0 if hold is None else ramp(hold,1,16.5)*(1-ramp(hold,16.5,32))
    close=0 if hold is None else ramp(hold,0,12)*(1-ramp(hold,20,33))
    def billow(d):
        return curve(t,(1+d,0),(12+.63*d,.97),(16.25,1),(24,1.013),(25+.07*d,.92),(26.9-.056*d+.25*(d==6),.60),(29-.13*d,0))
    def grab(d):
        return ramp(t,24.5+.095*d+.5*(d==0),28.37+.08*d+.3*(d==0))*(1-ramp(t,65+d*.4,77+d*.38))
    def miss(d):
        return ramp(t,31+d*.79,45+d*.59)*(1-ramp(t,66+d*.45,78+d*.32))*(1-close)
    def after(d):
        return ramp(t,30+.14*d,35+.29*d)*(1-ramp(t,35+.29*d,48+.32*d))*(1-close)
    def slack(d):
        return ramp(t,66+.38*d,73+.34*d)*(1-ramp(t,73+.34*d,80))
    def fold(i,d):
        u,v,m,q,r=billow(d),grab(6-d),miss(6-d),after(6-d),slack(6-d)
        x=(-25,-89,-124,-138)[i]*u+(10,-10,8,2)[i]*v+(6,-22,20,11)[i]*m+(4,16,24,35)[i]*q-10*r
        y=(1,-2,3,4)[i]*u+(-2,4,-4,2)[i]*v+(-3,11,-11,-9)[i]*m
        z=(0,1,0,1)[i]*u+(-5,8,14,5)[i]*v+(0,18,15,-9)[i]*m
        return rx(x)@ry(y)@rz(z)
    c=grab(3);m=miss(4);q=after(4)
    p.sheet(bend=[fold(i,6-i*1.65) for i in range(4)],
        neck=rx(-7*billow(5)+8*c+11*m+31*close)@ry(-5*c-5*m-9*squeeze),
        head=ry(-5*billow(5)-9*c-7*m-12*squeeze)@rx(-10*billow(5)+12*c+17*m+36*close)@rz(18*c+11*m+33*close))
    for k,s in sides:
        lag=(1-s)*.44
        v=ramp(t,26.04+.10*lag,28.73+.05*lag)*(1-ramp(t,67,77.5));m=miss(1+lag);q=after(2+lag);r=slack(3+lag)+.62*ramp(t,65,70)*(1-ramp(t,70,76))
        # Arm target lies in the outside half of the wrap until the wrist
        # crosses. Offset high and low cuffs form the two overlapping bands.
        a=curve(t,(4+lag,0),(14.9+lag,1),(24,1.015),(25.8,.97),(27,.74),(28.6,0))
        b=curve(t,(6+lag,0),(16,1),(24,1.02),(26,.95),(27.5,.65),(29,0))
        target=Pose()
        target.P['chest']=p.P['chest'];target.R['chest']=p.R['chest']
        w=vec(s*(.054-.076*close+.021*m),-.421-.018*s+.048*m-.055*close*s-.052*q+.038*squeeze,
                1.51+.093*s-.08*m+.043*q+.045*close)
        pole=vec(s*1.38,-1.46-.14*m,-.42-.08*s)
        target.arm(k,w,pole)
        B=target.R['arm'+k];D=B.T@target.R['fore'+k]
        f=s*np.degrees(atan2(D[0,2],D[0,0]))
        # Feathered edges follow after the full span is presented.
        A=rx(-22*a-21*r)@ry(-s*((77+s*4)*a+18*r))@rz(-s*6*a)
        H=rx(-27*b+7*r)@ry(-s*((30+6*s)*b+6*r))
        closed=rz(-s*(8-13*m+9*squeeze))@ry(s*(76-24*m+15*squeeze))@rx(-9*s+8*m)
        curl=ramp(t,26,28.8+.19*lag)*(1-ramp(t,65,77))
        p.reach(k,mix(A,B,v), (19*b+5*r)*(1-v)+f*v,mix(H,closed,curl))
        a=billow(lag);h=billow(0);c=grab(5+lag);q=after(5+lag);m=miss(5+lag);r=slack(5+lag)
        p.legs(k,rx((-128+3*s)*a+8*c+26*q+(8+s*11)*m-11*r)@ry(-s*(32*a+3*c+5*q)-8*m)@rz(s*(5*a+16*c+14*m)),
            rx((-83+6*s)*h+14*c+26*after(7)+16*m-7*r)@ry(-s*(44*h+5*c)+4*m)@rz(s*(4*h+27*c+19*m)))
    return p

def slap(t):
    p=Pose()
    def twist(d):
        return curve(t,(1.05+d*.64,0),(9.4+d*.07,-40),(16.35+d*.09,-41.3),(21+d*.46,18),(25+d*.6,46),(29+d*.67,42),(42.85+.16*d,0))
    def air(d):return ramp(t,1.05+d*.65,9.4+d*.07)*(1-ramp(t,16.25+.28*d,23+.5*d))
    def follow(d):return ramp(t,18+.5*d,26+.56*d)*(1-ramp(t,28+.6*d,42.85+.16*d))
    def trunk(i):
        d=[0,1.2,3,4][i];a=air(d);b=follow(d)
        return ry([5,15,12,0][i]*a-[3,16,5,-6][i]*b)@rx([3,-5,-8,-14][i]*a+[5,-12,-24,-13][i]*b)@rz(twist(d)*[.75-.38*b,1,1,1][i])
    p.sheet(bend=[trunk(i) for i in range(4)],
        neck=rz(.39*twist(2))@ry(9*air(2)-9*follow(2)),
        head=rz(.60*twist(4))@ry(13*air(4)-16*follow(4))@rx(-10*follow(4)))
    a=air(2);b=follow(3)
    p.reach('L',rz(twist(2.4))@rx(-12*a+16*b)@ry(-31*a-19*b),13*a+18*b,
              rz(twist(5))@rx(-24*air(5)+33*follow(5))@ry(-5*air(5)-6*follow(5)))
    def lash(d):
        h=curve(t,(1.6+d,0),(9.45,-39),(16.24,-40),(18+d*.35,-25),(19+d*.34,0),(20+d*.32,32),(21+d*.26,77),(21.52+d*.25,108),(22+d*.23,129),(23+d*.42,135),(26+d*.63,110),(31+d*.58,69),(38+d*.42,19),(44,0))
        a=curve(t,(1.6+d,0),(9.42,109-d*3),(16.22,110-d*3),(19+d*.35,66),(20+d*.2,65),(21.6,68),(22.25+d*.2,68),(23.8+d*.4,56),(28+d*.58,22),(34+d*.67,6),(44,0))
        return rz(h)@ry(a)@rz(-.69*max(h,0))
    curl=curve(t,(3,0),(9.6,6),(16.2,6),(19.8,0),(22,0),(28,14),(35,4),(44,0))
    p.reach('R',lash(0),curl,lash(1.5))
    for k,s in sides:
        a=air(5);b=follow(6)
        p.legs(k,ry(-7*a+11*b)@rx((-9+s*2)*a+6*b)@rz(twist(6)),
             ry(-13*air(7)+15*follow(7))@rx(8*follow(7))@rz(twist(7)))
    return p

def hurt(t):
    p=Pose()
    def wave(d):
        return curve(t,(.82*d,0),(3.95+.74*d,1),(12.92,0))
    p.sheet(bend=[rx(21*wave(1.45))@rz(-10*wave(1.7)),rx(-29*wave(.4))@ry(8*wave(.4)),
           rx(-15*wave(1.8))@ry(-4*wave(2)),rx(8*wave(3.25))@ry(-6*wave(3.25))],
           neck=rx(11*wave(2.6)),head=rx(30*wave(4.15))@ry(-12*wave(4.3)))
    for k,s in sides:
        a=wave(2.4+.48*s);b=wave(3.8+.48*s)
        p.reach(k,rx(-20*a-6*wave(1.4))@ry(-s*(14+2*s)*a),7*b,rx(-35*wave(5.55+.51*s))@ry(-s*9*b))
        p.legs(k,rx(6*wave(3.7))@ry(-6*wave(3.7)),rx(3*wave(5.3))@ry(-10*wave(5.3)))
    return p

def action(n,t):
    if n=='drop-hold':return drop(30+21*ramp(t,16,32),max(0,min(33,(t-1)*33/31)))
    return opened(t) if n=='open' else globals()[n](t)

def released(t=66,kill=0,lift=0):
    # The wooden jaw and its corner are weighted together. Flick that corner
    # off the line, leaving the other peg fixed as the pendulum pivot.
    p=Pose()
    def loose(lag):
        return curve(t,(2+lag,0),(14+lag,1.14),(31+lag, .90),(57+lag*.63,1))*(1-ramp(lift,1+lag*.62,23+lag*.39))
    def drift(lag):
        return curve(t,(4+lag,0),(18+lag,1),(37+lag,-.47),(60+lag*.38,0))
    def spear(lag):
        # The stroke reaches the panel at frame 18. Each successive
        # part takes longer to reach full deflection.
        return curve(kill,(16.4+.60*lag,0),(19.9+1.03*lag,1),(30+lag*.15,.985),
                     (31.5+lag*.29,.985),(38+lag*.50,-.19),(46+lag*.075,0))
    def rend(lag):
        return ramp(kill,31.5+lag*.37,45+lag*.18)*(1-ramp(lift,1.+lag*.41,19+lag*.61))
    def up(lag):
        return curve(lift,(1.+lag*.57,0),(11+lag*.86,1),(27.6+lag*.09,0))
    a=loose(0);flutter=curve(t,(2,0),(6,1),(16,0))
    g=ry(-56*a+22*flutter)@rz(-7*a-12*drift(1)+3*up(1))
    hinge=bones['pegL'][1]
    def body(i):
        d=[1.6,3.8,6.,8][i]
        return ry([-44,-13,6,11][i]*loose(d)-[7,16,24,19][i]*drift(d)+[6,12,13,9][i]*up(d)+[0,-9,5,4][i]*rend(d))@rx(
            [3,-4,-3,3][i]*loose(d)+[28,-27,-7,4][i]*spear([0,0,2,4][i])+[8,-24,17,9][i]*rend(d)-[9,20,28,21][i]*up(d))@rz(
            [-6,3,8,11][i]*loose(d)+[-6,12,9,10][i]*drift(d)+[5,58,25,6][i]*rend(d)+[-9,-41,-34,-18][i]*spear(d*.66))
    def crown(d):
        return ry(-(57+d)*loose(d)+4*drift(d)-d*2.3*rend(d))@rx(-6*loose(d)+19*spear(d*.74)-19*rend(d)-10*up(d))@rz(-9*loose(d)-5*rend(d))
    p.sheet(g,hinge,bend=[g.T@body(i) for i in range(4)],
            neck=g.T@crown(2),head=g.T@crown(4),pegs=(I,ry(-14*flutter)@rx(25*flutter)))
    for k,s in sides:
        d=2.5-s*1.1
        def sleeve(lag):
            return ry((-30-s*18+lag*1.5)*loose(d+lag)-(24+3*s)*drift(d+lag)-16*up(d+lag)+(-1-9*s)*spear(d+lag)+(-8-8*s)*rend(lag+1))@rx(
                -s*14*loose(d+lag)-16*drift(d+lag)-21*spear(d+lag)-s*24*rend(d+lag)+15*up(d+lag))@rz(-9*loose(d+lag)+11*rend(lag))
        p.reach(k,sleeve(0), (14+5*s)*loose(d+2),sleeve(4)@ry(11*s*loose(d+3)))
        def lower(lag):
            return ry((14-s*2+lag)*loose(lag+9)-22*drift(lag+9)-18*up(lag+9))@rx(
                (6+s*4)*loose(lag+9)-14*drift(lag+9)+2*spear(lag*.25+4)-8*up(lag+9))@rz((9-5*s)*loose(lag+9))
        foot=lower(3)
        p.legs(k,lower(0),foot)
    # Fix the actual low point of the flat sock to the floor. Spread the
    # correction over the lengths of the middle and lower panels.
    plant=ramp(t,26,51)*(1-ramp(lift,3,10))
    toe=vec(.194,0,.106)
    stick=ramp(t,26,45)*(1-ramp(lift,4.5,11.5))
    diff=(vec(.225,.015,.005)-p.P['footL']-p.R['footL']@(toe-bones['footL'][1]))*vec(stick,stick,plant)
    for n,w in [('belly',.10),('thigh',.38),('low',.72),('legR',.72),('legL',.72),('footR',1),('footL',1)]:
        p.P[n]=p.P[n]+diff*w
    return p
def opened(t):return released(t)
def killed(t):return released(kill=t)
def rise(t):return released(kill=48,lift=t)

def die(t):
    # Released overhead, edge of the wash leads each long traverse. Travel
    # in depth is from the turning sheet, the root never moves.
    def sway(d):
        return curve(t,(1+d,0),(26+d,1),(62+.73*d,-1),(89+.22*d,0))
    def sweep(d):
        return curve(t,(1+d,0),(29+d*.67,-.56),(68+.45*d,.39),(91+.2*d,.42))
    def flat(d):return ramp(t,6+d*.58,91+.18*d)
    def turn(i):
        return curve(t,(2+i*1.1,0),(30, [13,24,38,58,76,92][i]),(60,[39,52,69,86,99,109][i]),
                    (79,[62,76,87,92,95,97][i]),(96-i*1.4,90))
    def bend(i):
        return rx(turn(i))@ry([18,9,-6,-12][i]*sway(i*3)+[6,-8,-10,-14][i]*flat(i))@rz(-9*sway(3*i))
    p=Pose()
    g=rx(turn(0))@ry(24*sway(0)+6*flat(1))@rz(-9*sway(1))
    target=vec(sweep(0),curve(t,(2,0),(35,-.35),(67,-.74),(92,-1.01)),0)
    def crown(d):return rx(turn(0)-13*sway(d))@ry(24*sway(d)+13*flat(d))@rz(-13*sway(d))
    p.sheet(g,line,target-line,bend=[g.T@bend(i) for i in range(4)],neck=g.T@crown(3),head=g.T@crown(6))
    for k,s in sides:
        def sleeve(d):
            wave=sway(3+d-1.5*s)
            reach=curve(t,(5+d,0),(33+d,39-22*s),(68+d*.6,58+25*s),(94,68+13*s))
            return rx(turn(1)-8*wave)@ry(21*wave-s*reach)@rz(9*wave)
        finger=ramp(t,102,110)*(1-ramp(t,110,119)) if k=='L' else 0
        angle=curve(t,(7,0),(45+7*s,20),(80,27),(94,21+s*8))
        p.reach(k,sleeve(0),angle,sleeve(6)@ry(1.42*s*angle)@rx(94*finger),
                (1-.33*finger,1,1-.13*finger))
        f=ramp(t,53,89);b=ramp(t,60,91)
        if k=='R':
            leg=rx(turn(4)-13*f)@ry(-18*sway(11)+19*flat(6)-79*f)@rz(-16*sway(10))
            toe=rx(turn(5)+11*b)@ry(-14*sway(14)+24*flat(7)-144*b)@rz(-15*sway(14))
        else:
            leg=rx(turn(4)+6*f)@ry(-18*sway(11)-31*flat(6))@rz(-16*sway(10))
            toe=rx(turn(5)-10*b)@ry(-14*sway(14)-22*flat(7))@rz(-15*sway(14))
        p.legs(k,leg,toe)
    # Offset the two hems where one doubles under the other.
    hem=ramp(t,56,89)
    p.P['legR']+=hem*vec(-.042,0,-.026)
    p.P['footR']-=hem*.042*X
    p.P['legL']+=hem*vec(.012,0,.012)
    # The board-thin sleeves finish flush. Roll the shin up just enough
    # to put one layer over the other without lifting the whole wash.
    landing=ramp(t,80,97)
    for n,lift in dict(belly=-.027,thigh=-.025,low=.018,legR=.035,legL=.015,
                      footR=.060,footL=-.021,neck=-.014,head=-.025,
                      armL=-.022,armR=-.022,foreR=-.027,foreL=-.027,
                      handL=-.036,handR=-.036).items():
        p.P[n]=p.P[n]+landing*lift*Z
    tuck=ramp(t,72,89)
    p.P['legR']-=tuck*.028*X
    p.P['legL']+=tuck*(.023*Z+.012*X)
    p.R['legR']=rx(4*tuck)@p.R['legR']
    p.R['legL']=rx(-5*tuck)@p.R['legL']
    p.P['footR']-=tuck*.028*X
    # Use the exact contact envelope of the accepted pattern during landing.
    global floorMesh
    if 'floorMesh' not in globals():
        from player import File
        floorMesh=File()
    h=-floorMesh.solved([p])[0,:,2].min()
    z=h+curve(t,(1,.106),(19,.084),(46,.057),(81,.046),(102,.001))
    for n in bones:
        if n!='root':p.P[n]=p.P[n]+z*Z
    return p
