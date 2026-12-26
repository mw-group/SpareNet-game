"""Metre-space control rig. The leading neighbour is to the right, clockwise
seen from above. +X is the wearer's left. All targets are relative to root."""
import numpy as np
from math import sin, cos, pi, sqrt, radians as rad
from rig import curve, smooth
V=lambda *args: np.array(args,dtype=float)
X,Y,Z=I=np.eye(3)
O=Z*0
unit=lambda a:a/np.linalg.norm(a)
def rot(n,a):
    x,y,z=unit(n)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+sin(a)*k+(1-cos(a))*k@k
def swing(a,b):
    a,b=unit(a),unit(b)
    c=np.cross(a,b)
    return I if np.linalg.norm(c)<1e-7 else rot(c,np.arccos(np.clip(a@b,-1,1)))
def orient(yaw=0,nod=0,tilt=0):
    return rot(Z,rad(yaw))@rot(X,rad(nod))@rot(Y,rad(tilt))
sides={'L':1,'R':-1}
def tangent(s,a=pi/6):
    return V(s*cos(a),sin(a),0)
def radial(s,a=pi/6):
    return V(-s*sin(a),cos(a),0)
def bind(s):
    a=V(s*.169,0,1.413)
    k=tangent(s)*.75+Z
    q=V(-.22*s,.67,-1)
    e=a+.488*(k-a)+.081*unit(q-unit(k-a)@q*unit(k-a))
    return a,e,k
bones={'root':(None,O,-.15*Y)}
for n,p,h,t in [('hips','root',.938,1.084),('spine','hips',1.084,1.255),('chest','spine',1.255,1.474),('neck','chest',1.474,1.549),('head','neck',1.549,1.747)]:
    bones[n]=(p,h*Z,t*Z)
bones['skirt']=('hips',.94*Z,.54*Z)
for k,s in sides.items():
    a,e,g=bind(s)
    h=V(s*.093,0,.938);j=V(s*.11,-.022,.505);f=V(s*.12,0,.078)
    bones['arm'+k]=('chest',a,e)
    bones['fore'+k]=('arm'+k,e,g)
    bones['knot'+k]=('fore'+k,g,g+tangent(s)*.09)
    bones['leg'+k]=('hips',h,j)
    bones['shin'+k]=('leg'+k,j,f)
    bones['foot'+k]=('shin'+k,f,f+V(s*.021,-.159,-.046))
rest={n:(a,I) for n,(p,a,b) in bones.items()}
def attach(f,n,r=None):
    p,a,b=bones[n]
    P,R=f[p]
    f[n]=(P+R@(a-bones[p][1]),R if r is None else r)
def solve(f,chain,k,target,pole,r):
    # two-link IK with a soft reach limit for the tensile hands
    u,v,w=[n+k for n in chain]
    attach(f,u)
    h=f[u][0]
    A,B=bones[u][1:]; C=bones[v][2]
    a,b=np.linalg.norm(B-A),np.linalg.norm(C-B)
    d=np.linalg.norm(target-h)
    line=unit(target-h)
    t=np.clip(d/(a+b),.05,1.1)
    # smooth transition from fixed length to stretch
    stretch=1+.5*(t-1+sqrt((t-1)**2+.00014))
    a*=stretch;b*=stretch
    x=(d*d+a*a-b*b)/(2*d)
    j=h+line*x+sqrt(max(.000036,a*a-x*x))*unit(pole-line*(line@pole))
    f[u]=(h,swing(B-A,j-h))
    f[v]=(j,swing(C-B,target-j))
    f[w]=(target,r)
def leg(f,k,p,r):
    solve(f,['leg','shin','foot'],k,p,unit(V(.16*sides[k],-1,0)+.65*r@-Y),r)
def arm(f,k,p,r,pole):
    solve(f,['arm','fore','knot'],k,p,pole,r)
def shuffle(t,s,a):
    # Two unequal chasses per loop. During stance, transform the fixed
    # world-space footprint back through the moving actor's circular path.
    u=(t-(0 if s==1 else 6))%12
    radius=.75/sin(a)
    g=curve(u,[(0,0,0,0),(4.6,0,0,0),(5.7,.037,.026,9),
               (7.4,.147,.060,22),(9.3,.105,.047,14),(11,.022,.011,-3),(12,0,0,0)])
    stride=.348*s+.09*(2.3-u+12*smooth((u-4.6)/7.4))
    theta=stride/radius
    footrot=rot(Z,theta+s*.115)@orient(0,-g[2]*.65,g[2]*s*.24)
    ankle=radius*Y+rot(Z,theta)@(-(radius+g[1])*Y)+(.078+g[0])*Z
    return ankle,footrot
def idlewave(t):
    return curve(t,[(0,0),(12,.74),(18,1),(23,.92),(37,-.05),(50,-.91),(55,-1),(63,-.71),(72,0)],72)[0]
def beat(t):
    return curve(t,[(0,.6),(2,-.8),(3.5,-1),(6,.27),(8.6,.83),(10.3,.69),(12,.6)],12)[0]
def pose(n,mode,t):
    a=pi/n
    f={'root':(O,I)}
    walk=mode=='walk'
    if walk:
        pulse=lambda t: sin(pi*t/12)
        z=beat(t)
        lean=lambda t:curve(t,[(0,-1),(3,-.6),(8,.97),(11,1),(15,.24),(20,-.98),(22,-1.04),(24,-1)],24)[0]
        f['hips']=(V(.026*pulse(t+2),.029,.841+.028*z-.03*cos(pi*t/6)+.009*pulse(t)),orient(6*lean(t),4,3*pulse(t)))
        attach(f,'spine',orient(1-3*lean(t-1),7+2*beat(t-1),5+3*pulse(t-1)))
        attach(f,'chest',orient(-7*lean(t-2),6+3*beat(t-2),7+4*pulse(t-2)))
        attach(f,'neck',orient(4-5*lean(t-3),4,5+4*pulse(t-3)))
        attach(f,'head',orient(12+7*pulse(t-5),2-3*beat(t-4),2+4*pulse(t-4)))
        attach(f,'skirt',orient(3*lean(t-2),0,-2+3*pulse(t-3)))
    else:
        w=idlewave
        f['hips']=(V(.032*w(t),.024+.012*w(t-12),.913+.012*w(t+8)),orient(3*w(t-5),1,2*w(t)))
        attach(f,'spine',orient(4*w(t-7),4-3*w(t+6),3*w(t-2)))
        attach(f,'chest',orient(5*w(t-9),6-4*w(t+3),4*w(t-4)))
        attach(f,'neck',orient(7*w(t-12),5-4*w(t+1),4*w(t-6)))
        attach(f,'head',orient(15*w(t-14),4-6*w(t-1),6*w(t-9)))
        attach(f,'skirt',orient(2*w(t-8),0,w(t-4)))
    for k,s in sides.items():
        leg(f,k,* (shuffle(t,s,a) if walk else (bones['foot'+k][1],I)))
        # The two owners evaluate one common frame at the phase midpoint.
        if walk:
            v=t
            h=1.046+.073*beat(v-3)+.064*pulse(v-4)
            y=.042*pulse(v-2)
            twist=.26*pulse(v-5)
            pole=V(-s*.28,.95,-.72+.29*pulse(v-2))
        else:
            v=t-36*s/n
            h=1+.089*w(v-8)
            y=.035*w(v+6)
            twist=.19*w(v-11)
            pole=V(-s*.27,.95,-.88+.23*w(t-5))
        p=.75*tangent(s,a)+radial(s,a)*y+h*Z
        r=rot(tangent(1,s*a),twist)@rot(Z,s*(a-pi/6))
        arm(f,k,p,r,pole)
    return f
def stress(i):
    f=dict(rest)
    if i==3:
        f['hips']=(V(0,-.145,.805),orient(0,5))
    if i==4:
        f['hips']=(V(0,-.055,.4655),orient(0,15))
    for name in ('spine','chest','neck','head','skirt'):
        attach(f,name,orient(0,0 if name=='skirt' else 14 if i==3 and name=='head' else 23 if i==4 and name=='head' else 0 if i==4 and name=='neck' else 10 if i==4 else 40 if i==3 else 0))
    for k,s in sides.items():
        if i==3:leg(f,k,V(s*.12,-.31,.078),I)
        if i==4:leg(f,k,V(s*.145,.463,.201),orient(0,86))
        p=bind(s)[2]
        if i==0:p=V(s*.889,0,1.413)
        if i==1:p=V(s*.36,-.055,2.106)
        if i==2 and s<0:p=V(-.25,-.715,1.438)
        if i==3:p=V(s*.7,.37,1.48)
        if i==4:p=V(s*.638,.297,.67)
        arm(f,k,p,I,V(s*.4,.7,-.8))
        f['knot'+k]=(p,swing(tangent(s),f['fore'+k][1]@unit(bind(s)[2]-bind(s)[1])))
    return f
