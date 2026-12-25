"""Frame-time controls for the two clips and the five range studies."""
from rig import *
lengths={'idle':90,'walk':45}
def track(t,keys):
    # nonuniform Hermite interpolation, zero velocity at extrema
    K=np.array(keys,float)
    t=np.clip(t,K[0,0],K[-1,0])
    i=max(0,K[:,0].searchsorted(t)-1)
    sec=np.diff(K[:,1:],axis=0)/np.diff(K[:,0,None],axis=0)
    def slope(j):
        if j==0 or j==len(sec):return np.zeros_like(sec[0])
        u,w=sec[j-1],sec[j]
        return np.where(u*w<=0,0,2*u*w/np.where(abs(u+w)>1.e-9,u+w,1))
    h=K[i+1,0]-K[i,0];a=(t-K[i,0])/h
    return mix(K[i,1:],K[i+1,1:],smooth(a))+h*a*(1-a)*((1-a)*slope(i)-a*slope(i+1))

def tread(f,k,t):
    """Every contact point translates 50 mm/frame for 22.5 frames.
    The swing has a short overshoot at each end to match that tangent."""
    s=sides[k];t%=45
    ankle=rest('foot'+k)
    pole=rz(18*s)@pole_of('leg'+k,'shin'+k)
    if t<=22.5:
        f.leg(k,ankle+Y*((t-11.25)*.05),pole=pole,plant=True)
        return
    dy,h,a,out=track(t,[(22.5,.5625,0,0,0),(24.5,.625,.113,13,.023),
        (28,.499,.185,24,.069),(32,.155,.169,16,.087),
        (36,-.232,.081,4,.083),(40,-.532,.064,-8,.041),
        (43,-.620,.046,-7,.012),(45,-.5625,0,0,0)])
    if t<24:dy=mix(.5625+.05*(t-22.5),dy,smooth((t-22.5)/1.5))
    if t>43.5:dy=mix(-.5625+.05*(t-45),dy,smooth((45-t)/1.5))
    f.leg(k,ankle+v(out*s,dy,h),rx(a),pole)

def walk(t):
    f=Pose()
    w=t*2*pi/45
    c=cos(w);s=sin(w)
    dip=sin(w*2+.18)
    # pelvis gets under the next supporting foot, shoulder girdle follows
    heave,tilt=track(t%22.5,[(0,-.061,1.4),(3.4,-.104,3.9),(8,-.059,2.2),
                             (14,-.013,-.9),(18,-.024,-.2),(22.5,-.061,1.4)])
    hip=rz(-16*c)@rx(1.4*dip)@ry(-4.5*s)
    spine=rz(-4*c+2*s)@rx(tilt*.82)@ry(-3*s)
    chest=rz(6*c+2.2*s)@rx(tilt)@ry(-4.6*sin(w-.24))
    head=rz(2*c)@rx(-1+2.7*sin(2*w-.34))@ry(-2*sin(w-.21))
    lag=rx(1.08*(sin(2*w-.43)-dip))@ry(2.2*(s-sin(w-.3)))@rz(1.24*s)
    f.torso(v(.101*sin(w-.18),.013*sin(2*w),heave),hip,spine,chest,
            rz(4*c)@rx(tilt*.5)@ry(-3*s),head,lag,rx(4*sin(2*w-.84))@ry(-3*c),rx(3*dip)@ry(4*s))
    for k,sign in sides.items():
        u=(t+(0 if sign==1 else 22.5))%45
        tread(f,k,u)
        dy,lift,tip,out=track(u,[(0,.196,.057,5,.015),(3.8,.174,.011,.7,.022),
            (9,.049,.003,0,.064),(12,-.080,0,0,.062),(16,-.221,.069,-6,.028),
            (20,-.284,.114,-10,.001),(24,-.217,.053,-4,.002),
            (30,-.077,.014,-1,.010),(34,.034,0,0,.027),(38,.153,.027,2,.053),
            (42.5,.206,.069,5,.027),(45,.196,.057,5,.015)])
        p=rest('hand'+k)+v(out*sign+.043*s,dy,lift)
        f.arm(k,p,rx(tip)@rz(-sign*tip*.4),shrug=rz(-sign*dy*7))
    return f

def idle(t):
    # Same braced stance as double support on frame zero of the walk.
    if t<=0 or t>=90:return walk(0)
    f=Pose()
    b=walk(0)
    x,y,h,tuck,roll=track(t,[(0,0,0,0,0,0),(13,-.021,.033,-.029,2.7,-1.0),
        (24,-.009,.024,-.018,2.1,-.1),(43,.034,-.027,.038,-2.2,1.75),
        (57,.051,-.043,.021,-.5,2.6),(72,.009,-.026,-.024,2,.78),(90,0,0,0,0,0)])
    def sway(n,a):return b.rot(n)@rx(tuck*a)@ry(roll*a)
    breath=sin(2*pi*t/90)
    f.torso(b.pos('hips')-rest('hips')+v(x,y,h),sway('hips',.28),sway('spine',.58),
            sway('chest',1),sway('neck',1.31),sway('head',1.53)@rz(3*breath),
            b.rot('chest').T@b.rot('lead')@rx(.44*breath),
            b.rot('head').T@b.rot('hair1')@rx(-3*breath),
            b.rot('hips').T@b.rot('rags')@ry(1.2*breath),rx(.9*breath))
    tread(f,'L',0);tread(f,'R',22.5)
    for k in sides:
        if k=='L':
            dy,lift,tip=track(t,[(0,.196,.057,5),(13,.187,0,0),(30,.141,0,0),
                (47,.072,0,0),(54,.072,.006,0),(70,.166,.014,1),(90,.196,.057,5)])
            dx=.015+x*.2
        else:
            d=b.pos('handR')-rest('handR')
            start=np.degrees(np.arcsin(-b.rot('handR')[1,2]))
            dy,lift,tip=track(t,[(0,d[1],d[2],start),(19,-.269,.01,0),
                  (45,-.218,.095,-8),(67,-.205,.026,-1.3),(90,d[1],d[2],start)])
            dx=d[0]+x*.52
        sign=sides[k]
        r=rx(tip)@rz(-sign*tip*.4)
        f.arm(k,rest('hand'+k)+v(dx,dy,lift),r,shrug=rz(-sign*dy*7))
    return f

def study(name):
    f=Pose()
    if name=='raise':
        f.torso(v(0,.035,.038),rx(-8),rx(-20),rx(-28),rx(-31),rx(-26),hair=rx(18))
        for k,s in sides.items():
            f.leg(k,rest('foot'+k),plant=True)
            f.arm(k,v(s*1.245,-.422,2.138),I,v(s*.98,-1,-.91),ry(9*s)@rz(-15*s)@rx(-26))
            f.attach('hand'+k)
    if name=='bow':
        f.torso(v(0,.036,-.119),rx(3),rx(8),rx(11),rx(11),rx(4),hair=rx(-9))
        for k,s in sides.items():
            f.leg(k,rest('foot'+k),plant=True)
            f.arm(k,v(s*.962,-.946,.358),pole=v(s*.88,1,.23))
    if name=='knee':
        f.torso(v(0,.025,-.197),rx(-6),rx(-8),rx(-7),rx(-6),rx(4))
        f.leg('L',v(.428,.643,.446),rx(69.64),v(.23,-1,-1))
        f.leg('R',v(-.529,-.232,.141),I,v(-.641,-1,.28))
        for k,s in sides.items():
            f.arm(k,v(s*.973,-.854,.358))
    if name in ('belly','back'):
        face=name=='belly'
        r=rx(0 if face else 180)
        f.torso(O,r@rx(32),r@rx(18),r@rx(11),r@rx(-8),r@rx(-44),cloth=rx(0))
        # The apron turns at its waist seam as the cloth hits the ground.
        f.attach('rags',r@rx(-77 if face else -20))
        for k,s in sides.items():
            f.leg(k,rest('hips')+r@v(s*.412,.854,.053 if face else -.084),r@rx(56 if face else 78),r@v(s*.8,0,-.29))
            f.arm(k,rest('hips')+r@v(s*1.395,-1.03,.053 if face else .169),
                   I,r@v(s*.3,1,.03),rz(-9*s))
            f.attach('hand'+k)
        if face:f.offset(Z*-.427)
        else:
            # Rest on the three high points of the new bound stack. Change
            # only the world orientation of this study, never a clip target.
            normal=v(-.19789612,-.28381543,1.)
            tilt=frame(-Z,X)@frame(f.rot('lead')@normal,X).T
            for n,(p,Q) in f.world.items():
                if n!='root':f.world[n]=(tilt@p,tilt@Q)
            contact=f.point('lead',v(0,0,2.072756))
            f.offset(-contact[2]*Z)
            # Let the legs settle over the overhang. Keep each joint on
            # its parent as the lower spine flexes around the stack.
            for n,child,angle in [('spine','chest',6),('hips','spine',18)]:
                Q=rx(angle)@f.rot(n)
                f.world[n]=(f.pos(child)+Q@(rest(n)-rest(child)),Q)
            f.attach('rags',rx(10)@f.rot('rags'))
            for k in sides:
                for n in ('leg','shin','foot','toe'):
                    f.attach(n+k,rx(41)@f.rot(n+k))
    return f
