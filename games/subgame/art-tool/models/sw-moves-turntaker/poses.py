"""Pose controls. Metres, degrees, frames, Z up, -Y downstage."""
import sys,os
sys.path.insert(0,os.path.abspath('refs'))
from motion import *
from forms import build
from math import acos,atan2,degrees
from functools import lru_cache
clips=dict(notice=27,notice2=27,bump=60,bump2=60,swing=78,swing2=78,kneel=108,sag2=84,
           hurt=15,hurt2=15,open=66,open2=66,killed=48,killed2=48,rise=33,rise2=33,die2=90,die=90)
hits=dict(bump=(24,28.5),bump2=(24,28.5),swing=(27,34.5),swing2=(27,34.5),sag2=(27,30.6))
idle={A:evaluate('carries',0),B:evaluate('carries2',0)}
mate={A:B,B:A}
def ramp(t,a,b):return smooth((t-a)/(b-a))
def key(t,*pairs):
    return float(curve(t,[(pairs[0]-10,pairs[1]),*zip(pairs[::2],pairs[1::2]),(pairs[-2]+10,pairs[-1])])[0])
def path(t,pts):
    return curve(t,[(pts[0][0]-10,*pts[0][1:]),*pts,(pts[-1][0]+10,*pts[-1][1:])])
def cross(a,b):
    x,y,z=a;u,v,w=b;return V(y*w-z*v,z*u-x*w,x*v-y*u)
def axisrot(v,a):
    x,y,z=v;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+sin(a)*K+(1-cos(a))*K@K
def rb(a,b,t):
    if t<=0:return a
    if t>=1:return b
    q=b@a.T
    st=V(q[2,1]-q[1,2],q[0,2]-q[2,0],q[1,0]-q[0,1])
    d=np.linalg.norm(st)
    if d<1.e-10:
        if q.trace()>0:return a
        return axisrot(np.linalg.eigh(q)[1][:,-1],t*pi)@a
    return axisrot(st/d,t*atan2(d,q.trace()-1))@a
def direction(z,x):
    z=unit(z);y=unit(cross(z,x));return np.stack((cross(y,z),y,z),axis=1)
def solve(f,c,k,arm,goal,pole,wrist,curl=0,frame=I):
    # Two link IK with the elbow plane steered independently of wrist flexion
    n=c.n;u,l,e=[n+i+k for i in (('arm','fore','hand') if arm else ('leg','shin','foot'))]
    f.joint(u,I);a=f.pt(u)
    v=goal-a;d=np.linalg.norm(v);axis=unit(v)
    h=unit(pole-axis*pole.dot(axis))
    L,M=(c.uu,c.ff) if arm else (c.th,c.ca)
    d=min(max(d,abs(L-M)+.024),L+M-.0003)
    b=a+d*axis
    x=(L**2-M**2+d*d)/(2*d)
    mid=a+axis*x+h*sqrt(max(0,L**2-x*x))
    side=unit(cross(axis,h))*(1 if arm else -1)
    rest=ry(-sides[k]*c.open) if arm else I
    if arm:side=unit(.91*frame[:,0]+.09*side)
    for name,p,q in [(u,a,mid),(l,mid,b)]:
        xdir=side
        if arm:
            z=unit(p-q);d=abs(z@side)
            # Transport the transverse axis across a sideways reach.
            if d>.57:
                ref=frame[:,2]
                base=frame[:,0]
                raised=base-(z@base)*(z+ref)/(1+z@ref)
                xdir=mix(side,raised,ramp(d,.57,.9))
        rot=direction(p-q,xdir)
        f[name]=p,rot@rest.T
    f[e]=b,wrist@rest.T
    f.error[e]=np.linalg.norm(b-goal)
    if arm:f.joint(n+'fingers'+k,wrist@rx(curl)@rest.T)
def hand(f,c,k,goal,pole,r,curl=16,frame=I):
    solve(f,c,k,True,goal,pole,r,curl,frame)
def shoe(f,c,k,x,y,up=0,pitch=0,yaw=None,pole=None,roll=0):
    s=sides[k];yaw=s*(13-4*s) if yaw==None else yaw
    pole=V(.33*s,-1,0) if pole is None else pole
    flat=rz(yaw);r=flat@rx(pitch)@ry(roll)
    pivot=V(0,-.245 if pitch>0 else .085,-.095)
    ankle=V(x,y,up+.095)+(flat-r)@pivot
    solve(f,c,k,False,ankle,pole,r)
def stand(f,c,k):
    s=sides[k];shoe(f,c,k,s*.192,.046-s*.135)
def knee(f,c,k,x=0,y=0,spread=.204):
    s=sides[k]
    solve(f,c,k,False,V(x+spread*s,y+c.ca-.074,.252),V(.11*s,-1,-.69),rz(8*s)@rx(66))
def attach(f,c,m):
    f.belt(c,m)
def transform(f,c,r,center=O,d=O):
    f.apply(c,r,center,d)
    f[c.n+'root']=f.pt(c.n+'hips')-c.h*Z,I
def combine(f,g,c,w,keepfeet=False):
    # Spherical FK blend, followed by an optional world space IK pin.
    if w<=0:return
    n=c.n
    if w>=1:
        for j in g:
            if j.startswith(n) and j not in handles:f[j]=g[j]
        return
    legs={}
    for k in sides:
        j=n+'foot'+k
        legs[k]=(mix(f.pt(j),g.pt(j),w),rb(f[j][1],g[j][1],w),mix(f.pt(n+'shin'+k),g.pt(n+'shin'+k),w))
    f[n+'root']=mix(f.pt(n+'root'),g.pt(n+'root'),w),I
    for j in parents:
        if j.startswith(n) and j not in handles and not j.endswith('root'):f.joint(j,rb(f[j][1],g[j][1],w))
    if keepfeet:
        for k,(p,r,h) in legs.items():
            solve(f,c,k,False,p,h-.5*(p+f.pt(n+'leg'+k)),r)
def beltblend(f,g,w):
    for n in handles:f[n]=mix(f.pt(n),g.pt(n),w),rb(f[n][1],g[n][1],w)
def body(f,c,h,b=0,y=0,l=0,p=0,py=0,nod=0,face=0,ear=0,sp=None):
    r=rz(y)@ry(l)
    f.torso(c,h,rz(py)@rx(p)@ry(-l*.5),rz(py*.4+y*.6)@ry(l*.5)@rx(.74*b if sp is None else sp),r@rx(b),
            r@rx(b+9),rz(y*.55+4+face)@ry(l-3+ear)@rx(19+nod))
def carried(c,d=O,b=0,y=0,l=0,p=0,py=0,nod=0,face=0,ear=0,sp=None,
        lift=0,gap=0,drift=0,droop=0,tilt=0,sway=0,reach=0,fly=0,flare=0,wrist=0,flutter=0,wide=0):
    # Chest coordinates preserve the wrap. The rider can slip lengthwise, sway
    # around that contact, or unfurl about it, without moving the carrier.
    m=mate[c];ref=idle[c];u=m.n;n=c.n;f=Controls()
    h=ref.pt(n+'hips')+d
    bend=(61 if c.b else 54)+1.6*sin(-.204)+b
    turn=-2+2*sin(-.28)+y
    lean=1.7*sin(-.48)+1+l
    body(f,c,h,bend,turn,lean,17+p,-6+py,nod+2*sin(-.714),face,ear,sp)
    T=rz(turn)@ry(lean);S=rz(y)@ry(l)
    a,r=f[n+'chest'];a0,r0=ref[n+'chest'];D=r@r0.T
    U=T@ry(sway)@T.T@D
    v=a+D@(ref.pt(u+'chest')-a0)+r@V(drift,gap,lift)
    angles=[U@ref[u+j][1] for j in ['hips','spine','chest','neck','head']]
    if fly:
        for i,rr in enumerate((rx(90),rx(90),ry(-3 if c.b else 3)@rx(88),rx(83),ry(27 if c.b else -30)@rx(69))):
            angles[i]=rb(angles[i],T@rr,fly)
    angles[3]=T@ry(tilt*.44)@rx(droop*.45)@T.T@angles[3]
    angles[4]=T@ry(tilt)@rx(droop)@T.T@angles[4]
    mh=v-angles[0]@(.184*Z)-angles[1]@(.227*Z)
    f.torso(m,mh,*angles)
    for k,s in sides.items():
        stand(f,c,k)
        ar=n+'arm'+k;f.joint(ar,I)
        val=ref.pt(n+'hand'+k)-ref.pt(ar)
        hand(f,c,k,f.pt(ar)+S@(val+V(s*wide,0,abs(wide)*.36)),S@V(s*.33,1,.04),S@rz(s*46)@ry(-s*6)@rx(4+28*(.042*sin(.4*s)+s*.044)+2*sin(-.714)+wrist),20+5*sin(-.918)+flutter,S)
        # Each wrist hooks over its own shoulder. Fingers and head can trail.
        target=a+D@(ref.pt(u+'hand'+k)-a0)+r@V(s*reach,0,lift*.35)
        curl=14+(3*sin(-.918) if c.b else 0)+flutter*.7
        hand(f,m,k,target,T@V(.48*s,-1,1.45),T@rz((17+8*s)*s)@rx(8+2*sin(-.714)+3*s+droop*.46),curl,S)
        f.joint(u+'leg'+k,I)
        loc=ref.pt(u+'foot'+k)-ref.pt(n+'hips')
        goal=h+S@loc+r@V(0,gap,lift*.63)
        pole=T@V(.41*s,-1,-.19)
        R=T@rz(s*24)@rx(52+2*sin(-.714)+12*s+76*.018*sin(-.612)+tilt*.35)
        if fly or flare:
            leg=f.pt(u+'leg'+k)
            dest=leg+T@unit(V(.084*s,1,.008+.021*s))*(m.ca+m.th-.001)
            goal=mix(goal,dest,fly)+T@V(.42*s,.16,.18)*flare
            pole=T@V(.41*s+.28*s*flare, -1+fly,.85*fly-.19-.85*flare)
            R=rb(R,T@rz(6*s)@rx(151+3*s+tilt*.23),fly)
        solve(f,m,k,False,goal,pole,R)
    attach(f,c,m)
    return f
def grip(f,c,k,w,arc=0,back=0):
    if w<=0:return
    n=c.n;m=mate[c];s=sides[k]
    a,R=f[n+'chest'];T=direction(Z,R[:,0])
    q=f.pt(m.n+'shin'+k)
    goal=q+T@V(.159*s,-.082+back,.023)
    # Palm cups the knee with the finger pads turning in beneath it.
    w0=n+'hand'+k
    target=mix(f.pt(w0),goal,w)+T@V(.245*s,-.04,.17)*arc
    hand(f,c,k,target,T@V((.33+1.54*w)*s,1+.32*w,.04+.43*w),rb(f[w0][1]@ry(-s*c.open),T@rz(s*24)@ry(19*s)@rx(42),w),18+24*w,T)
def notice(c,t):
    lift=lambda i:key(t-i,0,0,2,-.19,8,1.08,12,1,17,1,23,-.04,25,0)
    handup=lambda i:key(t-i,1,0,10,1,13,.96,16,1,24,0)
    w=lift(0);v=lift(2);q=lift(3);j=handup(0)
    sign=1 if c.b else -1
    f=carried(c,V(.056*sign*w,.027*w,.044*w),-13*v,sign*14*v,sign*7*v,py=sign*6*w,
             nod=-29*q+7*handup(3),face=sign*26*handup(2),ear=sign*9*v,
             lift=.026*lift(3),droop=8*(q-w)+3*lift(4),tilt=-sign*4*lift(4),wide=.106*v,wrist=12*lift(4))
    k='L' if c.b else 'R';m=mate[c];n=c.n
    # Touch the outside upper arm, with a lifted elbow and two little squeezes.
    r=rz(sign*14*v)
    aim=f.pt(m.n+'arm'+k)+r@V(.25*sign,.093,-.16)
    arc=sin(pi*j)
    target=mix(f.pt(n+'hand'+k),aim,j)+r@V(.325*sign,-.24,.022)*arc
    hand(f,c,k,target,r@V(.33*sign+1.1*j,1-1.4*j,.04-.82*j),
         rb(f[n+'hand'+k][1]@ry(-sign*c.open),r@rz(18*sign)@ry(sign*26)@rx(-132),handup(1)),20+5*sin(-.918)+key(t,8,0,12,29,14,10,17,26,22,0),r)
    return f
def hurt(c,t):
    j=lambda i:key(t-i,0,0,3,.89,5,1,9,.5,12,0)
    s=-1 if c.b else 1
    a,b,h,lag=[j(i) for i in (0,.9,1.7,3)]
    f=carried(c,V(s*.136*a,.091*a,-.18*a),13*b,51*s*b,13*s*b,4*a,27*s*a,17*h,28*s*h,5*s*h,
        lift=-.072*lag,gap=.014*b,drift=-.028*s*lag,droop=14*lag-11*h,tilt=11*s*(lag-a),wide=.168*h,wrist=39*lag,flutter=28*lag)
    for k,y in sides.items():
        if y==s:
            n=c.n;T=rz(51*s*b)
            dst=f.pt(n+'arm'+k)+T@V(.24*s,-.618,-.04)
            hand(f,c,k,mix(f.pt(n+'hand'+k),dst,h),T@V(.33*s+.64*s*h,1-1.25*h,.04-.99*h),
                rb(f[n+'hand'+k][1]@ry(-s*c.open),T@ry(38*s)@rx(-114),lag),20+5*sin(-.918)+26*h,T)
        else:grip(f,c,k,h,.66*sin(h*pi))
    return f
def travel(t):return min(1.8,max(0,.2*(t-17.4)))
def runfeet(f,c,t,tremble):
    # Interpolate the flight in game world space. Contact patches have
    # constant world coordinates including the fractional take-off time.
    for k,s in sides.items():
        x=.192*s;y=.046-.135*s
        if k=='L':
            pts=[(0,x,y,0,0),(15,x,y,0,0),(17,x+.058,-.30,.14,-4),(19.3,x+.076,-1.18,.084,-9),
                 (20.3,x+.08,-1.33,0,0),(23.45,x+.08,-1.33,0,0),(25,x+.081,-1.63,.15,24),
                 (27,x+.055,-2.33,.09,-12),(28.4,x+.04,-2.48,0,0),(36,x+.04,-2.48,0,0),
                 (40,x,-2.21,.11,16),(44,x,y-1.8,0,0)]
        else:
            pts=[(0,x,y,0,0),(19.4,x,y,0,0),(21.2,x-.05,-.79,.158,26),(22.9,x-.077,-2.03,.102,-11),
                (23.8,x-.07,-2.25,0,0),(26.7,x-.07,-2.25,0,0),(30,x-.067,-1.83,.15,26),(34,x-.04,-1.6,0,0),
                (44,x-.04,-1.6,0,0),(49,x-.023,-1.64,.05,9),(52,x,y-1.8,0,0)]
        x,y,z,b=path(t,pts)
        shoe(f,c,k,x,y+travel(t),z,b,pole=V(s*(.33+tremble),-1,0))
def bump(c,t):
    inv=c.b
    jack=lambda i:key(t-i,0,0,2,-.39,6.3,1.03,8,1,15,.96,20,.23,23,.25,27,0)
    hit=lambda i:key(t-i,19,0,23,.14,24,.29,26,1,27,1.046,30,.84,36,.35,44,0)
    brake=lambda i:key(t-i,26,0,32,1,36,.9,44,.2,50,0)
    slip=lambda i:key(t-i,23,0,26,.22,30,-.18,36,1,45,.96,51,-.22,55,.07,57,0)
    w=jack(0);v=jack(.8);a=jack(1.45);r=hit(0);j=hit(.96)
    e=brake(0);l=slip(1)
    jitter=(sin(t*2.61)+.26*sin(t*5))*v if inv else 0
    dx,dy,dz=path(t,[(0,0,0,0),(2,-.034,.03,-.122),(7,.019,.006,.026 if inv else .096),
            (15,.031,.015,.014 if inv else .093),(17.4,-.058,-.164,-.136),(19.8,.018,-.163,-.27),(21,.081,-.106,-.216),
            (23,-.014,-.275,-.232),(24,-.044,-.326,-.225),(26,-.084,-.615 if inv else -.865,-.114),
            (27,-.05,-.681 if inv else -.851,-.164),(30,.111,-.526,-.28 if inv else -.359),(33,.125,-.32,-.285 if inv else -.366),(38,.067,-.218,-.285),(44,-.081,.03,-.128),
            (47,-.071,.085,-.173),(52,.048,-.043,.041),(56,.005,.012,-.017),(59,0,0,0)])
    f=carried(c,V(dx,dy,dz+.009*jitter),
        b=-(21 if inv else 27)*v+(22 if inv else 15)*r+16*e-6*max(-l,0),
        y=(22 if inv else -41)*v+(2 if inv else 53)*r+16*e-13*l,
        l=(13 if inv else -6)*v+(-7 if inv else 13)*j-11*l,
        p=-9*w+22*r+9*e,py=(-4 if inv else -21)*w+24*r,
        nod=(-17 if inv else -10)*a+(26 if inv else 21)*j+24*brake(2),
        face=(5 if inv else 14)*a-16*j,
        lift=(.264 if inv else .088)*a+.104*hit(2)-.139*l,
        gap=.024*v+.019*hit(1),drift=(.033 if inv else -.021)*v,
        droop=-12*jack(2)+16*hit(3)-13*brake(3)+9*slip(2),
        tilt=9*jack(2.3)-19*hit(3)+11*slip(2),
        wrist=27*brake(2),flutter=16*a+22*slip(2))
    runfeet(f,c,t,.126*jitter)
    for k,s in sides.items():
        w=key(t-(.6 if s==-1 else 0),0,0,6,1,15,1,23,.15,27,0,35,.17,45,1,53,1,59,0)
        grip(f,c,k,w,sin(pi*w)*.86)
        wind=hit(0 if s<0 else 1.7)
        if wind>0:
            n=c.n;T=rz((2 if inv else 53)*r+16*e-13*l)
            a=f.pt(n+'arm'+k)
            dest=a+T@(V(s*.23,.657,-.365) if s<0 or inv else V(.36,-.72,-.263))
            hand(f,c,k,mix(f.pt(n+'hand'+k),dest,wind),T@V(.45*s,.91,-.73*wind),
               rb(f[n+'hand'+k][1]@ry(-s*c.open),T@ry(-s*11)@rx(56 if s<0 or inv else -62),wind),12+22*wind,T)
    return f
def spin(t):
    return key(t,0,0,25,0,27,0,28,14,29,54,30,141,31,246,32,317,33,347,34.5,360,37,391,42,434,47,418,55,352,61,358,68,360)
def swing(c,t):
    inv=c.b
    load=lambda j:key(t-j,0,0,4,-.28,11,1.015,14,1,24,1.04,27,1,34,1,40,.73,45,.87,50,.36,57,.76,65,.29,70,-.12,75,0)
    fly=lambda j:key(t-j,2,0,12,1,23,1,34,1,40,.83,46,.93,52,.63,57,.74,65,0)
    curl=lambda j:key(t-j,0,0,13,1,24,1.025,28,.83,35,.66,41,.55,48,-.38,53,.145,60,0)
    hop=key(t,23,0,26,.17,27,.64,29,1,33,1,34.5,.74,36,.1,37,0)
    dizzy=lambda j:key(t-j,34,0,40,1,47,-.84,53,.91,61,-.26,68,.3,76,0)
    a=load(0);b=load(1.3);v=fly(1.25);q=curl(0);z=dizzy(0)
    angle=spin(t)
    height=key(t,0,0,5,-.196,12,-.065 if not inv else -.212,24,-.079 if not inv else -.205,26,-.282,29,.022,32,.027,35,-.16,38,-.375,46,-.212,54,-.335,60,-.23,65,-.283,71,.044,75,0)
    pitch=(14 if inv else 26)*b
    f=carried(c,d=V((-.109 if inv else .106)*a+.153*z,.147*a+(.819 if inv else .84)*hop,height),
              b=pitch,y=-39*q,l=(-11 if inv else 3)*b+18*z,p=14*a,py=-13*q,
              nod=(44 if inv else 36)*load(2.4)+23*dizzy(2),face=-17*q+28*dizzy(1),
              lift=-.027*v,gap=.034*v,droop=9*dizzy(4),tilt=14*dizzy(4)+7*(fly(2)-v),
              fly=v,flare=sin(v*pi),flutter=14*z)
    for k,s in sides.items():
        n=c.n;T=rz(-39*q)
        g=key(t-(.4 if s<0 else 0),0,0,8,.89,14,1,24,1,28,1,35,.96,41,.57,50,.69,55,1,62,.93,67,.71,74,0)
        up=(s*(.74 if inv else -.42))*g+.14*dizzy(2)
        dir=unit(V(s*.97,-.42-.56*hop,up))
        rest=f.pt(n+'hand'+k);p=f.pt(n+'arm'+k)
        target=mix(rest,p+T@dir*(c.uu+c.ff-.034),g)
        R=T@rz(31*s)@ry(-s*(47+32*up))@rx(-6+12*z)
        hand(f,c,k,target,T@V(.33*s,1,.04-.81*g),rb(f[n+'hand'+k][1]@ry(-s*c.open),R,g),20+5*sin(-.918)+18*z,T@rz(s*34*g))
        grab=key(t-(.4 if s==1 else 0),49,0,54,.61,57,.29,64,1,69,1,76,0)
        grip(f,c,k,grab,.82*sin(pi*grab))
        # A tucked, airborne pivot. The feet have left the floor before yaw.
        flight=ramp(t,24.5,28)*ramp(t,38,34.5)
        if flight:
            shoe(f,c,k,s*(.192+.158*flight),.046-.135*s+flight*(1.04-.24*s),(.31+.132*s)*flight,(35-11*s)*flight)
    for actor in (A,B):transform(f,actor,rz(angle))
    # Decouple the landing from the follow-through of the shoulder girdle.
    # The legs untwist in flight and target the exact two home prints.
    if t>=34.5:
        w=ramp(t,34.5,38)
        for k,s in sides.items():
            n=c.n+'foot'+k
            pos=mix(f.pt(n),idle[c].pt(n),w)
            solve(f,c,k,False,pos,rz((angle-360)*(1-w))@V(s*.33,-1,0),rb(f[n][1],idle[c][n][1],w))
    return f
def exposure(c,t):
    # One knee, a clear sternum and both arms drawn around behind.
    m=mate[c];n=c.n
    drop=lambda j:key(t-j,0,0,7,-.064,14,.238,24,.84,29,1.0,36,.94,44,1,53,.981,62,1)
    d=drop(0);e=drop(2);w=drop(4)
    h=key(t,0,0,10,-.066,22,.083,30,-.018,38,.042,50,0,60,.006,64,0)
    f=carried(c,d=V(h,-.122*d,(.644-idle[c].pt(n+'hips')[2])*d),b=-(41 if c.b else 35)*e,
        y=6*e,l=-5*e,p=-13*d,py=9*d,nod=-43*w+key(t,0,0,22,27,30,16,39,-7,55,0),
        lift=.042*w,gap=.03*d,reach=.116*e,tilt=-6*w,droop=17*w,flutter=22*w)
    for k,s in sides.items():
        if s==1:
            x,y,z,a=path(t,[(0,.192,-.089,0,0),(6,.192,-.089,0,0),(11,.28,-.47,.153,-6),(16,.272,-.666,0,0)])
            shoe(f,c,k,x,y,z,a,pole=V(.33,-1,.58*ramp(t,10,24)))
        else:
            g=ramp(t,15,28)
            # Roll onto the toes, then set the knee.
            ankle=mix(V(-.192,.181,.095),V(-.218,c.ca-.104,.252),g)+Z*.092*sin(g*pi)
            solve(f,c,k,False,ankle,V(-.33+.24*g,-1,-.78*g),rz(-17+9*g)@rx(g*66))
        grip(f,c,k,ramp(t,3+s,19+s),sin(ramp(t,3+s,19+s)*pi),.19)
    return f
def wound(c,t):
    f=exposure(c,66);m=mate[c];n=c.n
    j=lambda i:key(t-i,0,0,9,-.075,16,0,18,1,20,.83,24,.89,31.5,.85,34,-.23,39,0)
    breath=key(t,0,0,16,0,22,.17,30,1,34,.95,44,0)
    sink=lambda i:key(t-i,31,0,38,1,41,.89,44,.94)
    v=j(0);d=sink(0);l=j(2)
    h=f.pt(n+'hips')
    r=rz(-6*v+9*d)@rx(-14*v+18*d)
    for a in (c,m):transform(f,a,r,h)
    delta=exposure_end(c).pt(n+'spine')-f.pt(n+'spine')
    lower(f,(c,m),delta)
    for b in ('root','hips'):f[n+b]=exposure_end(c)[n+b]
    for k in sides:
        for b in ('leg','shin','foot'):f[n+b+k]=exposure_end(c)[n+b+k]
    f.joint(n+'head',f[n+'head'][1]@ry(12*l-18*d)@rx(-12*l+46*sink(3)))
    # An expanding rib cage and head tipping away from the breastbone.
    h=f.pt(m.n+'chest');T=f[m.n+'chest'][1]
    transform(f,m,T@rx(-4*breath)@T.T,h,T@V(0,.012*breath,-.068*sink(2)+.022*breath))
    f.joint(m.n+'head',f[m.n+'head'][1]@rx(-14*breath+7*j(4)))
    attach(f,c,m)
    return f
@lru_cache(None)
def exposure_end(c):return exposure(c,66)
def rise(c,t):
    f=exposure(c,key(t,0,66,4,49,9,31,18,20,27,7,32,0))
    end=wound(c,48)
    for a in (c,mate[c]):combine(f,end,a,ramp(t,10+3*(a!=c),1),True)
    attach(f,c,mate[c])
    return f
def do(name,t):
    tag=name.rstrip('2');return globals()[dict(open='exposure',killed='wound').get(tag,tag)](B if name.endswith('2') else A,t)
@lru_cache(None)
def models():return build()
def mesh(f):return [(m.deform(f),m.F,m.UV) for m in models()]
def ground(f):
    return min(p[:,2].min() for p,_,_ in mesh(f))
def lower(f,actors,d):
    for a in actors:transform(f,a,I,d=d)
def sag(c,t):
    m=A
    warn=lambda j:key(t-j,0,0,2,-.09,8,1,18,1.04,20,.94,24,.1,26,0)
    flat=lambda j:key(t-j,19,0,23,.18,26,1,28,.96,30,1,38,.97,48,.72,61,0)
    back=key(t,19,0,22,-3,23,2,24,11,25,28,26,57,27,90,28.5,92,32,87,37,90,44,82,52,64,57,53,65,0)
    roll=key(t,28,0,36,-9,40,11,46,69,52,99,57,83,61,41,67,-6,74,2,80,0)
    brace=lambda j:key(t-j,38,0,45,.53,57,1,64,.94,71,.24,76,-.10,81,0)
    a=warn(0);b=warn(1);r=flat(0);u=brace(0);v=brace(2)
    d=V(.09*a,.174*a,-.176*a)
    f=carried(c,d,b=45*b-58*r+17*v,y=-10*b+3*r,l=8*b-9*u,p=39*a-17*r+17*u,
       nod=62*warn(1.5)-21*flat(.6)+18*v,py=5*r,
       fly=.52*warn(1.55),flare=.14*a,lift=.094*b+.038*r,gap=.033*r+.022*b,
       droop=22*warn(2)+55*flat(1.3)+11*brace(3),tilt=19*r-22*u,reach=.055*a,flutter=21*warn(3))
    hh=f.pt(c.n+'hips')
    for k,s in sides.items():
        n=c.n
        w=key(t,0,0,8,1,18,1,24,.74,27,.89,31,1,38,.87,48,1,58,.81,68,.5,78,0)
        splay=key(t,19,0,26,1,36,1,48,.2,60,0)
        dir=unit(V(s*(.19+.64*splay+.71*warn(1)),.64*warn(1)-.54*splay-.46*u,-.24-.55*u+.62*warn(1)))
        hand(f,c,k,mix(f.pt(n+'hand'+k),f.pt(n+'arm'+k)+dir*(c.uu+c.ff-.045),w),
             V(.33*s,1,.04-.68*w),rb(f[n+'hand'+k][1]@ry(-s*c.open),ry(-s*(15+32*splay+58*warn(1)))@rx(22*warn(1)-49*splay-18*u),w),20+5*sin(-.918)+17*u,rz(26*s*splay))
        throw=key(t,21,0,27,1,30,1.17,34,.88,38,1,47,.67,56,0)
        leg=hh+V(.19*s,-.88*throw,-.952+.63*throw+.16*throw*s+.45*u)
        if t>19:
            solve(f,c,k,False,leg,V(s*.45,-1,.33*throw),rz(12*s)@rx(11+28*throw+9*s*throw))
    R=rx(-back)@rz(roll)
    for actor in (c,m):transform(f,actor,R,hh)
    x,y,z=path(t,[(18,0,.094,1.062),(22,0,.081,.92),(24,0,.157,.998),(25,0,.277,1.01),
        (26,0,.486,.89),(27,0,.552,.47),(37,0,.552,.45),(46,.127,.424,.31),(54,.33,.19,.31),(61,.148,.08,.57),
        (65,.07,-.062,.68),(71,-.079,.088,.84),(76,.059,.091,1.107),(82,.015,.094,1.062)])
    h=mix(hh,V(x,y,z),ramp(t,19,23)*ramp(t,84,78))
    lower(f,(c,m),h-hh)
    if t<25:
        for k in sides:stand(f,c,k)
    elif t<27:
        for k in sides:
            src=idle[c];j=c.n+'foot'+k
            g=ramp(t,25,27)
            solve(f,c,k,False,mix(src.pt(j),f.pt(j),g),rx(-back*g)@V(.33*sides[k],-1,0),rb(src[j][1],f[j][1],g))
    def snug():
        attach(f,c,m)
        for j in handles[2:]:
            a,q=f[j]
            f[j]=a-q[:,1]*.032*ramp(t,24,27)*ramp(t,44,37),q
    if 22<t<66:
        snug()
        seat(f,c,ramp(t,22,26)*ramp(t,62,53))
        dz=-.004-ground(f)
        if 26<=t<=27:
            # Carry angular momentum right up to ground contact.
            backpt=f.pt('a-chest',V(0,.202,.09))
            dz=max(dz,.80*(1-(t-26)**1.32)-backpt[2])
        lower(f,(c,m),Z*max(dz,dz*ramp(t,26,27)*ramp(t,63,55)))
    if t>=53:
        for k,s in sides.items():
            j=c.n+'foot'+k
            v=ramp(t,53+s,62+s)
            y=.046-.135*s
            p=V(.192*s,y,.095)
            solve(f,c,k,False,mix(f.pt(j),p,v)+Z*.17*sin(pi*v),rb(R,I,v)@V(.33*s,-1,.24*u),rb(f[j][1],idle[c][j][1],v))
    snug()
    return f
def loop(f,c):
    # Undoubled strap on a single torso.
    for j,n in enumerate(handles):
        k=c.n+'chest'
        f[n]=f.pt(k,V((-.012,.012,.012,-.012)[j],.014 if j>1 else -.012,-.046)),f[k][1]
def low(c,t):
    # Both knees. Settle a little faster on the near side.
    a=key(t,0,0,4,.07,10,.51,15,1,18,.962,23,1)
    b=key(t,0,0,5,-.16,12,.88,17,1.075,24,1)
    v=key(t,0,0,7,-.21,15,1,19,.86,24,1)
    f=carried(c,d=V(-.012*a+.098*sin(pi*a),.049*a,(.653-idle[c].pt(c.n+'hips')[2])*a),b=-15*b,
          y=-7*b,l=4*b,p=-7*a,py=6*a,nod=23*v,
          lift=.067*v,gap=.021*b,droop=11*v,tilt=-7*v,wide=.153*b)
    for k,s in sides.items():
        w=ramp(t,5+s,14+s);n=c.n
        ankle=mix(idle[c].pt(n+'foot'+k),V(.222*s,.143+c.ca-.074,.252),w)+Z*.097*sin(pi*w)
        solve(f,c,k,False,ankle,V(s*(.33-.22*w),-1,-.69*w),rz(s*(13-4*s)*(1-w)+s*8*w)@rx(w*66))
        j=ramp(t,2+s,13+s)
        if j:
            p=f.pt(n+'arm'+k)
            target=p+V(.234*s,-.389,-.683 if c==A else -.571)
            hand(f,c,k,mix(f.pt(n+'hand'+k),target,j),V(.33*s,.92,.04-.57*j),rb(f[n+'hand'+k][1]@ry(-s*c.open),rz(s*21)@rx(-29),j),16)
    return f
def kneel(c,t):
    f=low(A,min(t,24))
    if t<=14:return f
    # A yields. His shoulders turn to meet the hand coming around his left.
    w=ramp(t,14,24);tuck=key(t,16,0,25,1,34,.85,42,.77,54,1,63,.38,70,0)
    if t<72:
        g=Controls()
        y=key(t,18,0,35,13,41,16,52,-8,61,0)
        body(g,A,V(.004,.143,.653),b=27+18*tuck,y=y,l=5*tuck,p=12,py=0,nod=13+21*tuck,face=y-12)
        for k,s in sides.items():
            knee(g,A,k,0,.143,.222)
            a=g.pt('a-neck')+V(.51*s,-.29,-.65)
            if t>44:
                a+=V(.07*s,-.16,.238)*ramp(t,44,57)
            hand(g,A,k,a,V(s*.48,1,-.62),rz(s*23)@rx(-24-17*ramp(t,43,56)),19)
        combine(f,g,A,w,True)
    x,y,h,b,twist,roll=path(t,[(14,.063,.357,.93,33,0,5),(20,.174,.67,.997,34,-11,-6),
        (25,.25,.694,1.065,30,-10,-8),(30,.406,.596,1.182,26,-21,-11),
        (33,.578,.628,1.116,16,-29,-13),(38,.851,.29,1.161,21,-28,-12),
        (42,.889,-.092,1.09,25,-28,-21),(46,.723,-.516,1.116,16,-33,-9),
        (50,.49,-.724,.958,8,-23,-3),(54,.19,-.681,.756,15,-6,-7),
        (57,.054,-.557,.657,21,-3,1),(61,.031,-.404,.65,37,-1,0),(65,0,-.262,.65,46,0,0)])
    nod=key(t,14,29,22,6,27,14,30,1,32,11,34,0,45,12,55,1,64,14)
    g=Controls()
    body(g,B,V(x,y,h),b,twist,roll,12,twist*.72,nod,twist*.8)
    for k,s in sides.items():
        if s<0:
            pts=[(15,-.409,.376,.16,42,-18),(19,-.292,.748,.077,21,-18),(22,-.084,.833,0,-18,-18),(23,-.057,.866,0,0,-12),
                 (28,-.057,.866,0,0,-12),(32,.36,.452,.135,-3,-21),(35,.56,.192,0,0,-18),
                 (40,.56,.192,0,0,-18),(43,.53,-.361,.166,4,-20),(46,.338,-.736,0,0,-18),
                 (49,.338,-.736,0,0,-18),(53,-.119,-.51,.152,24,-9)]
        else:
            pts=[(15,.485,.395,.18,51,12),(20,.527,.821,.056,16,7),(23,.547,.94,0,0,7),
                 (31,.547,.94,0,0,7),(35,.881,.576,.143,-6,-6),(39,1.038,-.104,0,0,-9),
                 (43,1.038,-.104,0,0,-9),(47,.994,-.633,.146,6,-18),(50,.681,-.918,0,0,-10),
                 (52,.681,-.918,0,0,-10),(55,.45,-.463,.122,28,3)]
        a0,b0,u,p,q=path(t,pts)
        shoe(g,B,k,a0,b0,u,p,q,pole=rz(twist*.72)@V(.26*s,-1,0))
        wd=ramp(t,53+s,57+s)
        if wd:
            j='b-foot'+k
            pos=V(x+s*.24,y+B.ca-.074,.252)
            solve(g,B,k,False,mix(g.pt(j),pos,wd),V(s*.18,-1,-.69*wd),rb(g[j][1],rz(8*s)@rx(66),wd))
        if s<0:
            # R hand slides across the shoulder seam to the near shoulder,
            # stays there until B's back is under A's arms.
            q=ramp(t,18,28)
            seam=mix(f.pt('a-armR'),f.pt('a-armL'),q)
            if t>=72:seam=V(.294,-.08,1.28)
            lift=sin(q*pi)
            palm=seam+V(-.035+.091*q,.131+.164*lift,.118+.133*lift)
            palm-=f['a-chest'][1][:,1]*key(t,44,0,47.2,.092,48,.092,50,.074,53,.075,54,.057,56,.078,58,0)
            palm-=f['a-chest'][1][:,2]*key(t,53,0,55,.012,56,.022,57.5,0)
            r=rz(-11+56*lift-49*ramp(t,30,39)+154*ramp(t,42,53))@rx(-39-65*ramp(t,30,38))
            hand(g,B,k,palm,V(-.65,.21,-.97),r,27,rz(-21))
        else:
            target=g.pt('b-neck')+rz(twist)@V(.47+.195*sin(pi*ramp(t,25,51)),-.19,-.636)
            hand(g,B,k,target,rz(twist)@V(.48,1,-.1),rz(twist+32)@rx(-17),18,rz(twist))
    combine(f,g,B,ramp(t,14,23),True)
    if t<23:
        # Slip the right palm back over the seam before it travels across.
        w=ramp(t,14,18)
        a,r=f['a-chest']
        pos=mix(f.pt('b-handR'),palm,w)
        hand(f,B,'R',pos,mix(V(-.48,-1,1.45),V(-.65,.21,-.97),ramp(t,17,23)),
            rb(f['b-handR'][1]@ry(B.open),g['b-handR'][1]@ry(B.open),w),23,rz(-21*w))
    loop(g,B)
    a=Controls()
    a.update(f);loop(a,A)
    beltblend(f,a,ramp(t,14,24))
    beltblend(f,g,ramp(t,38,54))
    if t<56:return f
    # A's two hands go over the shoulders separately. Pause, then get up.
    dx,dy,z=path(t,[(56,.061,-.55,.651),(60,.029,-.431,.653),(65,0,-.262,.65),(70,-.044,-.206,.681),
        (73,.035,-.166,.639),(78,.123,-.11,.785),(84,.141,-.067,.893),(87,.069,.032,1.021),
        (91,-.142,.094,.985),(96,.068,.087,1.112),(101,-.022,.106,1.044),(107,.0152238,.094,1.062)])
    slow=lambda i:key(t-i,57,0,64,.87,71,1,75,.51,81,.86,90,-.22,96,.13,103,0)
    rock=lambda i:key(t-i,66,0,73,-.28,81,1,86,.54,91,-1.03,96,.56,100,-.12,104,0)
    a=slow(0);r=rock(1.2)
    ref=idle[B].pt('b-hips')
    h=mix(V(dx,dy,z),ref,ramp(t,100,107))
    g=carried(B,h-ref,b=-12*a+5*r,y=-7*r,l=9*r,p=-6*a,py=-12*r,nod=18*slow(1.5)-11*r,
       lift=.073*slow(3),gap=.019*a,tilt=12*rock(3.5),droop=13*slow(3)+6*rock(3.5),wide=.15*a)
    for k,s in sides.items():
        wk=ramp(t,69 if s>0 else 78,78 if s>0 else 87)
        pos=mix(V(dx+s*.24,dy+B.ca-.074,.252),idle[B].pt('b-foot'+k),wk)+V(.069*s,-.195,.161)*sin(pi*wk)
        solve(g,B,k,False,pos,V(s*(.11+.22*wk),-1,-.69*(1-wk)),rz(8*s+(5-4*s)*s*wk)@rx(66*(1-wk)))
        a=key(t-1.5*s,60,0,71,1,84,1,90,.78,101,0)
        grip(g,B,k,a,sin(pi*a)*.92)
    if t>=72:return g
    combine(f,g,B,ramp(t,56,66),True)
    if 56<t<66:
        # The elbow leads out of the rear clasp, around B's right side.
        w=sin(pi*ramp(t,56,66))**2
        a,r=f['b-chest']
        j='b-handR'
        target=mix(f.pt(j),a+r@V(-.63,.047,-.26),w)
        target+=f['a-chest'][1]@V(-.143,-.006,.212)*key(t,56,0,58.35,1,60.5,0)
        hint=mix(f.pt('b-foreR')-.5*(f.pt('b-armR')+f.pt(j)),r@V(-.42,.78,.02),w)
        hand(f,B,'R',target,hint,f[j][1]@ry(27),19,r)
    combine(f,g,A,ramp(t,58,72),True)
    beltblend(f,g,ramp(t,58,70))
    return f
def restpose(c,sg,t):
    # Seated to supine. Shoulders meet first. Last thing to land is the hand.
    f=Controls()
    lean=key(t,18,0,28,.07,34,.39,44,.92,51,1,56,.975,60,1)
    recline=key(t,18,0,29,.11,40,.57,51,1,55,.98,59,1)
    arm=ramp(t,28,53)
    face=key(t,24,0,32,1,46,.76,56,.49,60,.34)
    x=sg*key(t,16,.26,29,.502,39,.478,53,.422)
    y=key(t,17,.36,29,.146,36,.065,56,0)
    z=key(t,16,.698,28,.672,35,.562,44,.281,54,.247)
    h=V(x,y,z)
    p=mix(3,-104,ramp(t,22,41));base=mix(17,-87,recline)
    sleep=ramp(t,49,60)
    f.torso(c,h,rx(p),rx(mix(5,-86,lean)),ry(-11*sg*(1-recline))@rx(base),
      rx(base+6-9*sleep),rx(mix(32,-91,recline)+12*sin(pi*recline))@rz(-sg*(16+19*face))@ry(14*sg*(1-recline)))
    n=c.n
    for k,s in sides.items():
        f.joint(n+'leg'+k,I);a=f.pt(n+'leg'+k)
        w=ramp(t,24+s*sg,56+s*sg)
        v=ramp(t,17,33)
        # Let the heels fall outward and slide as the last knee straightens.
        y0=mix(.523,-.42,v)
        ankle=V(x+s*(.232-.028*w),mix(y0,y-(c.th+c.ca-.016),w),mix(.255,.095,v)+.107*sin(v*pi))
        pole=V(.26*s,-1+v,-.74+1.74*v)
        R=rz(s*(12-6*v))@rx(mix(67,-78,v))@ry(-21*s*w)
        solve(f,c,k,False,ankle,pole,R)
        f.joint(n+'arm'+k,I)
        a=f.pt(n+'arm'+k)
        if s==-sg:
            r=rz(-sg)@rx(-90)@rz(-sg*90)
            reach=V(sg*(.038 if (c==B and sg<0) else .039),-.201 if c==A else -.039,.22)
        else:
            r=rx(-101)@rz(23*s)
            reach=V(sg*(.992 if c==A else .922),-.11 if c==A else .02,.117)
        goal=mix(a+V(.171*s,-.226,-.611),reach,arm)+V(s*.113,-.14,.275)*sin(pi*arm)
        inner=s==-sg
        pole=V(.37*s*(1-1.63*arm if inner else 1),1-arm,-.6+1.7*arm)
        hand(f,c,k,goal,pole,rb(rz(s*38)@rx(-21),r,arm),11-28*arm*inner,rx(-88*arm))
    return f
def die(c,t):
    m=mate[c];f=low(c,min(24,t))
    if t<=16:return f
    # Unload toward the carrier's left. Keep a supporting palm behind the head.
    s=ramp(t,16,34)
    r=ramp(t,31,46)
    w=key(t,16,0,24,.79,32,1,42,.87,51,0)
    h=f.pt(c.n+'hips')
    transform(f,c,rz(21*w)@ry(7*w)@rx(-13*w),h,V(-.392*s,-.156*s,.021*s))
    for k,i in sides.items():knee(f,c,k,-.392*s,.143-.156*s,.222)
    dest=restpose(m,1,t)
    combine(f,dest,m,ramp(t,16,31),True)
    transform(f,m,I,d=V(.109,.212,.04)*ramp(t,16,23)*ramp(t,37,26))
    if 16<t<35:
        # Unhook the inside arm first and draw it around the near shoulder.
        a,r=f[c.n+'chest']
        w=ramp(t,16,22)*ramp(t,35,30)
        point=path(t,[(16,-.32,-.40,.43),(19,-.5,-.04,.42),
            (22,-.48,.39,.11),(26,-.035,.581,-.159),(30,.43,.341,-.235),(35,.57,-.066,-.29)])
        j=m.n+'handR'
        hand(f,m,'R',mix(f.pt(j),a+r@point,w),
             mix(V(-.48,-1,1.45),r@V(-.67,.82,-.23),ramp(t,16,22)),
             rb(f[j][1]@ry(m.open),r@rz(-36)@rx(-16),w),15)
    n=c.n
    for k,i in sides.items():
        u=(ramp(t,16,28)*ramp(t,56,41)) if i>0 else (ramp(t,18,33)*ramp(t,55,37))
        a=f.pt(n+'hand'+k)
        target=f.pt(m.n+'neck')+V(-.322,.139,-.07) if i>0 else f.pt(n+'armR')+V(-.16,-.401,-.58)
        carry=mix(a,target,u)
        pole=V(.35*i,.98-u,-.77-.42*u)
        if i>0:
            origin,T=f[n+'chest']
            w=ramp(t,16,21)*ramp(t,36,30)
            dst=path(t,[(16,.62,-.51,.02),(21,.72,-.21,.032),(25,.603,-.173,.142),(30,.627,.146,.287),(36,.54,.29,.085)])
            carry=mix(carry,origin+T@dst,w)
            pole=mix(pole,T@V(-.38,-.31,-1),w)
        hand(f,c,k,carry,pole,rb(f[n+'hand'+k][1]@ry(-i*c.open),rz(i*32)@rx(-87),u),14)
    g=restpose(c,-1,t-22)
    combine(f,g,c,ramp(t,31,49),True)
    j=ramp(t,67,85)
    if t>52:
        q=key(t,52,0,65,1,72,.96,84,0)
        f.joint(c.n+'head',f[c.n+'head'][1]@rx(16*q)@rz(21*q))
    g.update(f);loop(g,c)
    beltblend(f,g,ramp(t,16,31))
    return f
def finalpose(name,t):
    N=clips[name]
    f=do(name,t)
    c=B if name.endswith('2') else A
    if name.startswith(('killed','rise')):origin=None
    else:origin=idle[c]
    end=None if name.startswith(('open','killed','die')) else idle[B if name=='kneel' else c]
    for ref,frac in ((origin,ramp(t,1.25,.125)),(end,ramp(t,N-1.75,N-.125))):
        if ref and frac>0:
            for a in (A,B):combine(f,ref,a,frac,True)
            beltblend(f,ref,frac)
    start=ramp(t,.125,5.5)
    stop=ramp(t,N-.125,N-5.5)
    if name.startswith('killed'):start=stop=1
    elif name.startswith('open'):stop=1
    elif name.startswith('rise'):start=1
    if name=='kneel':
        seat(f,A,start*ramp(t,17,13))
        seat(f,B,stop*ramp(t,65,74))
    elif name=='sag2':
        k=ramp(t,22,26)*ramp(t,62,53)
        seat(f,c,start*stop*(1-k))
    elif name.startswith('die'):
        seat(f,c,start*ramp(t,19,14))
    else:
        pressure=.006*key(t,23,0,29,1,37,0) if name.startswith('bump') else 0
        seat(f,c,start*stop,pressure)
    if name.startswith('die'):
        for a,m in zip((A,B),models()):
            dz=max(0,-.011-m.deform(f)[:,2].min())
            if dz:transform(f,a,I,d=dz*Z)
    return f
def timeline(name):
    N=clips[name]
    t=np.arange(0,N+.01,.5)
    if name in hits:t=np.r_[t,np.arange(hits[name][0]-5,hits[name][1]+2,.25)]
    if name=='sag2':t=np.r_[t,26.9,26.98,27.05]
    if name.startswith('bump'):t=np.r_[t,17.4,19.4,20.3,23.45,23.8,26.4,26.7,28.4]
    return np.unique(np.round(np.r_[t,.125,N-.125],4))
def bake(name):
    times=timeline(name)
    frames=[finalpose(name,t) for t in times]
    # Soften peaks of axial roll at the near-straight elbow singularity.
    # Work in torso space to preserve the angular velocity of a full spin.
    for c in (A,B):
        n=c.n
        for k in sides:
            for joint in ('arm','fore'):
                j=n+joint+k
                a=[f[n+'chest'][1].T@f[j][1] for f in frames]
                for _ in range(12):
                    jumps=np.array([np.trace(b.T@d) for b,d in zip(a,a[1:])])
                    bad=np.flatnonzero(jumps<2.84)
                    if not len(bad):break
                    out=a.copy()
                    for i in set(bad)|set(bad+1):
                        if i<2 or i>=len(a)-2:continue
                        t=(times[i]-times[i-1])/(times[i+1]-times[i-1])
                        out[i]=rb(a[i],rb(a[i-1],a[i+1],t),.44)
                    a=out
                for i,f in enumerate(frames):f.joint(j,f[n+'chest'][1]@a[i])
            for f in frames:
                for b in ('hand','fingers'):f.joint(n+b+k,f[n+b+k][1])
    return times,frames
@lru_cache(None)
def rib_mask(c,rear):
    m=models()[int(c.b)]
    x,y,z=m.P.T
    keep=(abs(x)<.24)&(z-c.h>.07)&(z-c.h<c.neck+.04)&(y*(1 if rear else -1)>.045)
    return m.F[keep[m.F].all(axis=1)]
grid=np.mgrid[-.08:.0801:.04,-.12:.251:.02].reshape(2,-1)
def fit(f,c,pressure=0):
    # Probe skinned triangles along the back normal. Preserve exact compressed
    # source endpoints, then return the two coat fronts to near-tangency.
    m=mate[c];org,basis=f[c.n+'chest']
    levels=[]
    for a in [c,m]:
        cloud=(models()[int(a.b)].deform(f)-org)@basis
        q=cloud[rib_mask(a,a==c)]
        v=q[:,0];e=q[:,1]-v;d=q[:,2]-v
        det=e[:,0]*d[:,2]-e[:,2]*d[:,0]
        det[np.abs(det)<1.e-10]=1.e-10
        i=grid[0]-v[:,0,None];j=grid[1]-v[:,2,None]
        r=(i*d[:,2,None]-j*d[:,0,None])/det[:,None]
        s=(-i*e[:,2,None]+j*e[:,0,None])/det[:,None]
        dep=v[:,1,None]+r*e[:,1,None]+s*d[:,1,None]
        valid=(r>=0)&(s>=0)&(r+s<=1)
        levels.append(np.where(valid,dep,-np.inf).max(0) if a==c else np.where(valid,dep,np.inf).min(0))
    clearance=(levels[1]-levels[0]).min()
    return float(np.clip(.002-pressure-clearance,-.018,.11))
def seat(f,c,envelope,pressure=0):
    if envelope<=0:return
    m=mate[c]
    dist=envelope*fit(f,c,pressure)
    axis=f[c.n+'chest'][1][:,1]
    # Preserve the contact between a limb and the supporting shoulder.
    d=axis*dist
    transform(f,m,I,d=d)
    for j in handles[2:]:f[j]=f.pt(j)+d,f[j][1]
    for k in sides:
        n=m.n
        p,r=f[n+'hand'+k]
        elbow=f.pt(n+'fore'+k)
        a=f.pt(n+'arm'+k)
        goal=p-d*.84
        pole=elbow-(a+p)*.5
        end=f[n+'fingers'+k][1]
        if np.linalg.norm(goal-a)<m.uu+m.ff-.001:
            # Re-use the shoulder's own transverse frame, including spin.
            z=unit(a-goal);u=unit(pole-z*(pole@z))
            L=np.linalg.norm(a-goal)
            x=(m.uu**2-m.ff**2+L*L)/(2*L)
            e=a-z*x+u*sqrt(max(0,m.uu**2-x*x))
            for b,v,w in [('arm',a,e),('fore',e,goal)]:
                q=f[n+b+k][1]@ry(-sides[k]*m.open)
                f[n+b+k]=v,direction(v-w,q[:,0])@ry(sides[k]*m.open)
            f[n+'hand'+k]=goal,r
            f.joint(n+'fingers'+k,end)
