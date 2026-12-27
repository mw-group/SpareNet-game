"""Sweeper controls. Blender space in metres. Absolute transforms for the FK and IK solvers."""
import numpy as np
from math import sin,cos,radians,sqrt,pi,atan2
def v(*p): return np.array(p,float)
X,Y,Z=np.eye(3)
I=np.eye(3)
O=Z*0
def length(p):return np.linalg.norm(p)
def unit(p):return p/max(length(p),1e-12)
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def turn(a,axis=0):
    c,s=cos(radians(a)),sin(radians(a))
    return np.roll(np.array([[1,0,0],[0,c,-s],[0,s,c]]),(axis,axis),(0,1))
def yaw(a):return turn(a,2)
def tilt(a):return turn(a,1)
def align(a,b):
    a,b=unit(a),unit(b)
    x,y,z=np.cross(a,b)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+k+k@k/(1+a@b)
def spline(t,keys,n):
    # Monotone cubic handles from unevenly spaced stations, including the loop boundary
    t=t%n
    a=np.array([(keys[-2][0]-n,*keys[-2][1:]),*keys,(n+keys[1][0],*keys[1][1:])],float)
    j=a[:,0].searchsorted(t,side='right')-1
    d=np.diff(a[:,1:],axis=0)/np.diff(a[:,0,None],axis=0)
    def vel(i):
        l,r=d[i-1:i+1]
        return np.where(l*r<=0,0,2*l*r/np.where(abs(l+r)<1.e-9,1,l+r))
    h=a[j+1,0]-a[j,0]; u=(t-a[j,0])/h
    return mix(a[j,1:],a[j+1,1:],smooth(u))+h*u*(1-u)*((1-u)*vel(j)-u*vel(j+1))
sides={'L':1,'R':-1}
bones={}
def add(name,parent,head,tail):
    bones[name]=(parent,head,tail)
by=-.75
grip=v(0,by,1.092)
heel=v(0,by,.387)
pivot=v(.005,-.15,2.561)
add('root',None,O,-Y*.21)
add('hips','root',Z*1.29,Z*1.46)
add('spine','hips',Z*1.46,v(0,-.04,1.786))
add('chest','spine',v(0,-.04,1.786),v(0,-.086,2.10))
add('collar','chest',v(0,-.086,2.1),pivot)
add('bell','collar',pivot,pivot-.211*Z)
add('clapper','bell',pivot-.211*Z,pivot-.33*Z)
for k,s in sides.items():
    a=v(.235*s,-.094,2.088-.025*s)
    e=v(.219*s,-.327,1.586-.022*s)
    add('shoulder'+k,'chest',v(s*.05,-.071,2.042),a)
    add('arm'+k,'shoulder'+k,a,e)
    add('fore'+k,'arm'+k,e,grip)
add('pole','root',grip,heel)
add('board','pole',heel,heel-.3*Z)
for k,r in zip('FBLR',[-Y,Y,X,-X]):
    add('gown'+k,'hips',.135*r+1.29*Z,.135*r+.07*Z)
for k,s in sides.items():
    add('foot'+k,'root',v(.18*s,-.17,.054),v(.18*s,-.485,.04))
clips={'waits':120,'sweeps':48}
def glide(u):
    u=u%48
    rate=1.6/30
    # Exactly 1.28 m of support. Quintic ease on the return blends into -1.6 m/s at touchdown.
    if u<=24:return rate*(u-12),0.
    x=min(1,max(0,(u-25)/22))
    return rate*(u-12)-2.56*x*x*x*(10+x*(-15+6*x)),.095*sin(pi*x)**2

def pose(name='',t=0):
    # global control frames indexed by export joints
    d={}
    def setj(n,p,r=I,scale=None):
        d[n]=(p,r if scale is None else r@np.diag(scale))
    def attach(n,r=None):
        parent,p,_=bones[n];a,b=d[parent]
        setj(n,a+b@(p-bones[parent][1]),b if r is None else r)
    setj('root',O)
    h=1.29*Z; hip=spine=chest=collar=I
    head=sway=clap=0; roll=0
    pin=heel; shaft=blade=I
    sit=False
    spread=reach=0
    if name=='waits':
        def bow(delay):return spline(t-delay,[(0,0),(21,1.4),(53,-1.5),(65,0),(84,12),(91,12.5),(110,-.65),(120,0)],120)[0]
        def look(delay):return spline(t-delay,[(0,0),(7,0),(26,53),(34,50),(57,-49),(65,-47),(86,2),(99,0),(120,0)],120)[0]
        head=look(5)
        sway=(look(1)-look(7))*.126
        clap=(look(4)-look(10))*.155
        h=h+v(.00034*look(0),.0055*bow(0),-.0025*bow(0))
        hip=turn(bow(0)*.23)@yaw(look(0)*.035)
        spine=turn(bow(2)*.69)@yaw(look(1)*.076)
        chest=turn(bow(4))@yaw(look(3)*.13)
        collar=turn(bow(6)*.68)@yaw(look(4)*.2)
        roll=(bow(2)-bow(8))*.79
        spread=bow(1)*.0075
    if name=='sweeps':
        def weight(lag):return spline(t-lag,[(0,-.38),(9,1),(17,.87),(24,.38),(33,-1),(41,-.87),(48,-.38)],48)[0]
        def press(lag):return spline(t-lag,[(0,0),(8,1),(14,.91),(21,-.16),(24,0)],24)[0]
        h=h+v(.041*weight(0),-.034-.029*press(0),-.043-.026*press(0))
        hip=yaw(-8*weight(0))@turn(5)@tilt(-2*weight(0))
        spine=yaw(-1*weight(2))@turn(10+3*press(1))
        chest=yaw(6*weight(3))@turn(17+4*press(3))@tilt(2*weight(2))
        collar=yaw(9*weight(5))@turn(11+3*press(5))@tilt(2*weight(4))
        pin=v(0,-1.2,.387)
        shaft=turn(-5-1*press(6))
        head=-14*weight(7)
        sway=3.2*weight(7);clap=4*weight(10);roll=3*press(7)
        reach=8+2*press(5)
    if name in ['draw','lean','push','bow','seat','lift']:
        a,dist,tiltPole,offset,drop={
            'draw':(-5,.59,0,.0,0),'lean':(-21,.59,8,.0,.045),
            'push':(60,3.4,56,.694,.23),'bow':(70,1.65,7,.08,.13),
            'lift':(8,1.79,63,.025,.035),'seat':(87,1.70,77,-.17,.87)
        }[name]
        sit=name=='seat'
        h=h+v(0,-offset,-drop)
        hip=turn(.52*a);spine=turn(.9*a);chest=turn(a)
        collar=turn(.57*a)
        pin=v(0,-dist,1.946 if name=='lift' else .387)
        blade=yaw(t) if name=='lift' else I
        shaft=turn(-tiltPole)
        spread=.45 if name in ['seat','lift','bow'] else .14
        reach=9 if name=='push' else 0
    if sit:
        hip=I;spine=turn(64);chest=turn(76);collar=turn(62)
    setj('hips',h,hip)

    for n,r in [('spine',spine),('chest',chest),('collar',collar),('bell',yaw(head)@tilt(sway)@turn(roll)),('clapper',yaw(head)@tilt(clap)@turn(roll*1.32))]:
        attach(n,r)
    target=pin+shaft@(grip-heel)
    setj('pole',target,shaft);setj('board',pin,blade)
    for k,s in sides.items():
        # Rotating clavicle and two-link analytic solver with a free elbow plane.
        upper,low='arm'+k,'fore'+k
        attach('shoulder'+k,chest@yaw(-s*reach))
        attach(upper)
        start=d[upper][0]
        a,b=bones[upper][1:]
        A=length(b-a);B=length(grip-b)
        u=unit(target-start);q=length(target-start)
        r=unit(grip-a)
        pole=unit(b-a-r*((b-a)@r))
        pole=align(r,u)@pole
        if name=='lift':pole=v(s*.61,.16,-1)
        elif name=='bow':pole=v(s,0,-.4)
        elif sit:pole=v(s*.55,-.50,-1)
        pole+=spread*X*s
        n=unit(pole-u*(pole@u))
        e=q/(A+B)*1.005-1; pad=.057
        scale=1+max(0.,e)+max(0.,pad-abs(e))**2/(4*pad)
        l=(q*q+(A*A-B*B)*scale**2)/(2*q)
        mid=start+u*l+n*sqrt(max(0,(A*scale)**2-l*l))
        setj(upper,start,align(b-a,mid-start))
        setj(low,mid,align(grip-b,target-mid))
        y,z=glide(t+(24 if s<0 else 0)) if name=='sweeps' else (0,0)
        foot='foot'+k
        extra=v(.155*s,.285,0) if name=='sweeps' else v(0,.288,0) if sit else O
        setj(foot,bones[foot][1]+v(0,y,z)+extra)
        n='gown'+k; origin=bones[n][1]
        if sit:
            setj(n,v(.1998*s,.17,.42),I,(1.48,1.85,.309))
        else:
            setj(n,origin+v(0,y,z*.45))
    for k,s in [('F',-1),('B',1)]:
        n='gown'+k;p=bones[n][1]
        if sit and k=='F':
            # The dropped waist pushes a knee-like ridge into the front of the tent.
            setj(n,v(0,-.70,1.63),I,(1.48,1.85,1.605/1.26))
        elif sit:setj(n,v(0,.25*s+.17,.42),I,(1.48,1.85,.309))
        else:setj(n,p+v(0,-.06 if name=='push' else 0,0))
    if sit:
        setj('hips',h,I,(.70,.70,.70))
    return d

def palette(d):
    return np.array([np.column_stack((r,p-r@bones[n][1])) for n in bones for p,r in [d[n]]])
