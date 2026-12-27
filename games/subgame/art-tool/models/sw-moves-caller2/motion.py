"""Analytic IK and keyed performance curves. Units match refs/controls.py (mm)."""
from math import sin, cos, pi, radians, sqrt
import numpy as np
import controls as C
from controls import Z,Y,X,I,rx,ry,rz,unit,origin,v,arc,solve,bones
from form import D,U,O
from publish import local,quat,Q

clips={'idle':120, 'turn':36}
seam=C.idle(0)
def smooth(t,a=0,b=1):
    t=min(1,max(0,(t-a)/(b-a)))
    return t*t*(3-2*t)
def env(t,T,rise,fall=None):
    return smooth(t,1,rise)*smooth(T-t,1,fall or rise)

def arc_curve(t,keys):
    # Nonuniform cubic Hermite spline. Split tangents where values turn back.
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    i=0
    while t>keys[i+1][0]: i+=1
    def slope(k):
        if k<=0 or k>=len(keys)-1: return 0.
        a,b,c=keys[k-1:k+2]
        l=(b[1]-a[1])/(b[0]-a[0]);r=(c[1]-b[1])/(c[0]-b[0])
        if l*r<=0:return 0.
        return 2*l*r/(l+r)
    a,b=keys[i:i+2]
    dt=b[0]-a[0];u=(t-a[0])/dt
    return a[1]+(b[1]-a[1])*smooth(u)+u*(1-u)*dt*((1-u)*slope(i)-u*slope(i+1))

def pin(f,n,R=I,scale=1,extra=None):
    _,ref,s=seam.parts[n]
    f.attach(n,R@ref,s*scale,extra)

def arm(f,k,goal,R,pole_shift=origin,turn=0):
    a,e,w=['arm'+k,'fore'+k,'hand'+k]
    A,E,W=[bones[n][1] for n in (a,e,w)]
    l,r,pole=arc(A,E,W)
    _,_,up,low=solve(A,W,pole,l,r)
    f.attach(a)
    start=f.parts[a][0]
    el,end,h,b=solve(start,goal,rz(turn)@pole+pole_shift,l,r)
    f.parts[a]=start,h@up.T,1.
    f.parts[e]=el,b@low.T,1.
    f.parts[w]=end,R@seam.parts[w][1],1.
    if k=='R':
        pin(f,'fingersR',R)

def leg(f,k,goal,R,flare):
    a,e,w=['leg'+k,'shin'+k,'foot'+k]
    A,E,W=[bones[n][1] for n in (a,e,w)]
    l,r,pole=arc(A,E,W)
    _,_,up,low=solve(A,W,pole,l,r)
    f.attach(a)
    start=f.parts[a][0]
    el,end,h,b=solve(start,goal,pole+X*flare,l,r)
    f.parts[a]=start,h@up.T,1.
    f.parts[e]=el,b@low.T,1.
    f.parts[w]=end,R,1.

def waiting(t):
    f=C.Pose()
    # A collected breath and a second slower one interrupted by the polish.
    def breath(d):
        return arc_curve(t-d,[(1,0),(9,.24),(22,1),(30,.89),(51,.018),(57,0),
                              (65,.30),(81,.996),(91,.77),(111,.048),(117,0)])
    def reed(d):
        return arc_curve(t-d,[(1,0),(17,-.66),(29,-.98),(44,-.64),(60,.20),
                              (73,1),(84,.83),(101,.21),(113,0)])
    def look(d):
        return arc_curve(t-d,[(1,0),(22,-1),(40,-.33),(55,.08),(70,1),
                              (78,.83),(96,-.17),(109,0)])
    def nod(d):
        return arc_curve(t-d,[(1,0),(16,-.23),(39,.24),(51,.15),(68,1),
                              (75,.95),(96,-.30),(109,0)])
    f.attach('hips')
    pin(f,'spine',rz(1.45*look(0))@ry(1.2*reed(0))@rx(-2.5*breath(0)),1+.045*breath(0))
    pin(f,'chest',rz(3.3*look(2))@ry(1.6*reed(1)*(1-.94*breath(2)**2))@rx(-4.0*breath(2)),1+.063*breath(2),Z*11.5*breath(2))
    # A delayed change in curvature. Keep a little counterbend in the last span.
    for j,n in enumerate(['neck1','neck2','neck3','head','horn','bell']):
        d=(1,3,5,7,9,11)[j]
        w=reed(d)
        q=w*(1 if w>0 else .690)
        r=(rz((4,6,7,7,6,5)[j]*look(d)) @
           ry((9.24,20.9,8.7,6,4,3)[j]*q) @
           rx((2,5.5,8,9,10,10.8)[j]*nod(d)-(4.8,5.7,5.,3.6,2.8,2.5)[j]*breath(d)))
        pin(f,n,r)
    pin(f,'coat',rx(1.1*breath(4))@ry(.8*reed(5)))
    for k,s in C.sides.items():
        for n in ['leg','shin','foot']: f.attach(n+k)
        palm=seam.parts['hand'+k][0]
        shift=palm+Z*1.6*breath(6)
        pole=X*(s*14*breath(4)+4*reed(3))
        R=rx(-1.0*breath(6))
        if k=='L' and 66<t<90:
            # Lift the cuff in a different arc than its return. Brush the outside
            # quadrant of the lip, with the long edge of the folded hand.
            def phrase(*keys): return arc_curve(t,keys)
            arrive=phrase((66,0),(69,.208),(72,.651),(76,1),(80,1),(84,.673),(87,.217),(90,0))
            curl=phrase((66,0),(70,.33),(74,.89),(76,1),(80,1),(85,.57),(90,0))
            across=smooth(t,74,82)
            b,br,sc=f.parts['bell']
            rim=br@rx(22)
            phi=26+34*across
            frame=rim@ry(phi)
            contact=b+rim@v(0,-136,0)+frame@X*(169.8+phrase((74,0),(75,-1.8),(76,-1.35),(77,0),(78.45,-1.6),(80,.28),(81,0)))
            hand=ry(-5+3*across)@rx(-90-5*across)
            target=contact-hand@v(-51,-146,-123)
            # Interpolate the rotation along independent pitch, roll and yaw curves.
            from asset import mat
            a,c=quat(R),quat(hand)
            if a@c<0:c=-c
            angle=np.arccos(np.clip(a@c,-1,1))
            R=mat(a*sin(angle*(1-curl))+c*sin(angle*curl))
            shift=(1-arrive)*shift+arrive*target
            shift+=v(47,-17,-17)*sin(pi*arrive)
            lead=phrase((65,0),(72,1),(80,.95),(85,.33),(90,0))
            pole+=v(70,-57,-22)*lead
        arm(f,k,shift,R,pole)
    return f,I

def turning(t):
    # Constant world yaw +2 degrees/frame. The last plant of the left shoe
    # lines up exactly with the first plant of the right at the loop splice.
    f=C.Pose()
    def rock(d):
        return arc_curve(t-d,[(1,0),(8,-1),(17,0),(19,0),(26,1),(35-d,0)])
    def heave(d):
        return arc_curve(t-d,[(1,0),(8,1),(17,0),(25,.93),(35-d,0)])
    roll=ry(2*rock(0))
    f.parts['hips']=roll@bones['hips'][1],roll,1.
    pin(f,'coat',ry(1.5*rock(2)))
    pin(f,'spine',rz(5.7*env(t,36,6,7))@ry(2.6*rock(1))@rx(1.9*heave(1)))
    pin(f,'chest',rz(10*env(t,36,7,7))@ry(2.9*rock(2))@rx(3.0*heave(2)),1+.027*heave(2),Z*6*heave(2))
    for j,n in enumerate(('neck1','neck2','neck3','head','horn','bell')):
        d=(0,1,2,2,3,4)[j]
        yaw=(15,21,25,25,25,25)[j]*env(t,36,6.5+d*.43,8.6-d*.36)
        lag=rock(d)
        pin(f,n,rz(yaw)@ry((3.3,3.9,2.7,1,0,0)[j]*lag)@rx((3,2,1.5,1,2,4.5)[j]*heave(d)))
    for k,s in C.sides.items():
        u=t if k=='L' else 36-t
        # Local arc on the pivot circle; the support shoe cancels engine yaw.
        rise=(smooth(u,1,9) if u<9 else smooth(u,18,9))
        if u<18:
            a=max(0.,(u-1)/17.)
            ang=71*smooth(a)-2*max(0.,u-.25)
        else: ang=2*max(0.,35.75-u)
        ang*=s
        ro=rz(ang)
        goal=ro@(bones['foot'+k][1]-Y*33*rise)+Z*60*rise
        leg(f,k,goal,ro,s*(6*rise+abs(ang)*.115))
        knee=f.parts['shin'+k][0]
        R=rz(ang*.91)
        hand=knee+R@(seam.parts['hand'+k][0]-bones['shin'+k][1])
        arm(f,k,hand+Z*10*rise,R,X*s*(abs(ang)*2.1+20*rise),ang*.4)
    return f,roll

def pose(name,t):
    if t in (0,clips[name]): return seam,I
    return (waiting if name=='idle' else turning)(t)

def tracks(name):
    T=clips[name]
    frames=[]
    for t in range(T+1):
        p,tilt=pose(name,t)
        # One common carrier above the original root joint. Cancel
        # its roll in the body controls before writing parent-local keys.
        if name=='turn':
            q=C.Pose()
            for n,(pos,r,s) in p.parts.items():
                if n!='root':q.parts[n]=tilt.T@pos,tilt.T@r,s
            p=q
        row={n:local(n,p) for n in bones}
        row['sw-caller']=(origin,quat(Q@tilt@Q.T),np.ones(3))
        frames.append(row)
    out={}
    for n in frames[0]:
        for j,path in enumerate(('translation','rotation','scale')):
            if n=='sw-caller' and (path!='rotation' or name=='idle'): continue
            a=np.array([r[n][j] for r in frames])
            if j==1:
                for k in range(1,T+1):
                    if np.dot(a[k],a[k-1])<0:a[k]*=-1
            out[n,path]=a
    return out
