"""30 Hz choreography on the original world IK rig. Distances in metres.
Controls use frame times, including half frames for editorial cut points."""
from asset import *
from functools import lru_cache
dur=dict(fly=48,swoop=66,drop=117,slap=31.5,slap2=30,slap3=69,billow=66,hurt=15,open=66,killed=48,rise=36,die=150)
hit=dict(swoop=(.85,1.15),drop=(1.75,1.88),slap=(.55,.70),slap2=(.50,.65),slap3=(.85,1),billow=(.90,1.15))
warn=dict(swoop=16,drop=36,slap=12,slap2=10,slap3=18,billow=22)
travel=dict(fly=(6.72,0,1.6),swoop=(8,.7,1.2),drop=(5,.5,1.45),slap2=(.8,.15,.45),slap3=(1.2,.5,.85))
def keys(n):
    # Exact section boundaries and subframe splice keys. The body and fingers
    # have two samples per frame on the fast arcs.
    extra={'slap':[21.6],'slap2':[20.1]}.get(n,[])
    if n in hit:
        a,b=hit[n]
        extra+=list(np.arange(int(a*30)-3,int(b*30)+3,.5))
        extra+=[a*30,b*30]
    return sorted({round(x,6) for x in [*np.arange(0,dur[n]),dur[n],*extra] if 0<=x<=dur[n]})

@lru_cache(None)
def curve(rows):
    a=np.array(rows,float)
    t=a[:,0];x=a[:,1:];h=np.diff(t)
    assert (h>0).all(),rows
    slope=np.diff(x,axis=0)/h[:,None]
    d=np.zeros_like(x)
    u,v=slope[:-1],slope[1:]
    d[1:-1]=np.where(u*v>0,2*u*v/np.where(u*v>0,u+v,1),0.)
    return t,x,d
def C(f,*rows):
    t,x,d=curve(rows)
    if f<=t[0]:return x[0]
    if f>=t[-1]:return x[-1]
    i=int(np.searchsorted(t,f)-1)
    h=t[i+1]-t[i];a=(f-t[i])/h;b=1-a
    return b*b*((1+2*a)*x[i]+h*a*d[i])+a*a*((1+2*b)*x[i+1]-h*b*d[i+1])
def K(f,*data):return C(f,*zip(data[::2],data[1::2]))[0]
def mixR(A,B,t):
    if t==0:return A
    if t==1:return B
    D=B@A.T
    theta=np.degrees(np.arccos(np.clip((D.trace()-1)*.5,-1,1)))
    if theta<1e-6:return A
    k=v(D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1])
    if np.linalg.norm(k)<1e-7:k=np.linalg.eigh((D+D.T)*.5)[1][:,-1]
    return rot(k,t*theta)@A
def blend(a,b,t):
    if t<=0:return a
    if t>=1:return b
    p=Pose()
    p.pos['hips']=lerp(a.pos['hips'],b.pos['hips'],t)
    for n,(par,_,_) in list(bones.items())[1:]:
        R=p.r[par]@mixR(a.r[par].T@a.r[n],b.r[par].T@b.r[n],t)
        if n=='hips':p.r[n]=R
        else:p.follow(n,R)
    return p
idle0=afloat(0)
def ends(p,t,a,b,last,start=idle0):
    if t<a:p=blend(start,p,ramp(0,a,t))
    if t>b:p=blend(p,idle0,ramp(b,last,t))
    return p
def spin(p,A):
    for n in list(bones)[1:]:
        p.r[n]=A@p.r[n]
        p.pos[n]=p.pos['hips']+A@(p.pos[n]-p.pos['hips'])
    return p
def body(x,y,z,tilt,lean,nod,turn=0,bank=0,look=0,tip=0,twist=0,jaw=0,drag=0,flit=0,swing=0,steady=False):
    hip=yaw(twist)@roll(0 if steady else .45*bank)@pitch(tilt)
    chest=yaw(turn)@roll(bank)@pitch(lean)
    hd=yaw(look)@roll(tip)@pitch(nod)
    p=Pose().body(v(x,y,z-1.69),hip,mixR(hip,chest,.55),chest,hd,mixR(chest,hd,.69),
                  jaw,pitch(swing)@roll(flit*.52))
    p.gut(pitch(drag*.51)@roll(flit*.6),pitch(drag*.28)@roll(flit*.4),roll(flit*.3),
        tails=(pitch(drag*.6)@roll(flit*.54),pitch(drag)@roll(flit)))
    return p
def arm(p,k,e=46,a=0,b=.04,w=-15,d=0,r=0,lift=7,reach=0,curl=0,flap=0,wind=0,base=I,pole=0):
    # Wrist on a spherical arc. 'e' is elevation from the plumb line, 'a'
    # sweeps forward. Bend is shortening at the IK goal, in metres.
    s=sides[k]
    swing=base@yaw(-s*a)@roll(-s*(e-25))
    wave=roll(-s*(25+w))@pitch(d)@yaw(s*r)
    A='arm'+k
    p.follow('shoulder'+k,p.r['chest']@yaw(-s*reach)@roll(-s*lift))
    p.follow(A)
    ray=axis(A)+axis('fore'+k)
    elbow=unit(axis(A)-unit(ray)*(unit(ray)@axis(A)))
    target=p.pos[A]+swing@(ray-unit(ray)*b)
    p.arm(k,target,swing@rot(ray,pole*s)@elbow,swing@wave,lift,reach,
          roll(s*flap)@pitch(wind),(curl*.6,curl,curl*.65))
def leg(p,k,angle=0,out=.2,dist=1.42,toe=24,splay=.2,bank=6,base=I):
    s=sides[k]
    p.follow('leg'+k)
    R=base@pitch(angle)
    ankle=p.pos['leg'+k]+R@v(s*out,0,-sqrt(max(.001,dist**2-out**2)))
    p.leg(k,ankle,R@pitch(toe)@roll(s*bank),R@v(s*splay,-1,0))
def fan(p,k,angle):
    if abs(angle)<1.e-7:return
    joint=p.pos['leg'+k]
    foot=p.pos['foot'+k]
    pole=rot(foot-joint,angle*sides[k])@(p.pos['shin'+k]-joint)
    p.leg(k,foot,p.r['foot'+k],pole)
def fly(t):
    # A buoyant upstroke straddles the splice at float. Opposed sculling
    # legs and a second, shorter oscillation in the torn sleeve points.
    u=2*pi*t/48
    b=sin(u-.65)
    p=body(.14*sin(u),-.1-.12*b,2.04+.145*cos(2*u-.42),22+7*b,39+7*sin(u-1.1),
           4+5*sin(u-1.52),8*sin(u-.8),-7*sin(u),-4*cos(u),3*sin(u-.3),-9*sin(u),1,
           22+12*sin(2*u-1.6),15*sin(3*u-1.4),-8+4*sin(u))
    for k,s in sides.items():
        arm(p,k,57+s*9*cos(u-.8),-57+9*s*sin(u-1.3),.078+.05*s*sin(u-.37),
            -11+11*sin(2*u-.9+s),6+6*s*cos(2*u),-22,5,-13,4+6*s*cos(u),7+12*sin(3*u+s),16+12*sin(2*u+s))
        leg(p,k,23+32*s*sin(u-.6),.24+.1*s*cos(u),1.30+.16*s*cos(u-.25),
            35-17*s*sin(u-1.23),.38,12)
    p=blend(idle0,p,ramp(1,10,t))
    p=blend(p,idle0,ramp(37,47,t))
    return lift_by(p,.072*sin(u))

def swoop(t):
    # Separate body roll-over from the reach. In flight the hands lead the
    # nose, after braking everything folds around the hips.
    y,z,hip,lean,head=C(t,(0,.08,2.1,0,-6,0),(6,.35,2.39,-14,-27,1),
        (10,.62,2.68,-18,-27,8),(19.5,.67,2.74,-21,-29,10),
        (24.25,.47,2.5,7,15,6),(27.3,-.04,1.58,61,69,16),(30.5,-.27,1.04,82,91,29),
        (35,-.33,1.00,84,92,31),(40,-.47,3.08,73,99,72),
        (45,-.42,2.43,23,57,75),(50,-.13,1.83,3,29,28),(56,.19,2.31,-20,-32,-18),
        (61,.11,2.22,-7,-9,2),(66,.076,2.112,-1,-7,0))
    bank=K(t,0,0,10,-6,20,-7,29,2,36,4,44,-16,55,12,64,0)
    p=body(.14*sin(t*.18),y,z,hip,lean,head,bank=bank,tip=bank*.42,look=-bank*.7,
           drag=K(t,0,0,9,-22,20,-13,27,-49,35,5,44,30,55,-28,65,0),
           flit=13*sin(t*.37),swing=K(t,0,0,11,8,21,7,27,-28,37,-11,46,19,58,-6,66,0))
    for k,s in sides.items():
        u=t+.28*s
        e,a,b,w,d,r,l,h=C(u,(0,42,0,.05,-25,0,0,7,0),
          (5,65,-15,.13,-36,8,-10,13,-5),(10,102,-16,.036,-11,7,-10,21,-7),
          (20,105,-18,.02,-6,8,-9,22,-8),(25.5,101,-11,.14,-15,10,-7,26,3),
          (27.5,94,17,.066,-8,4,-5,32,11),(30.15,84,88,.008,0,0,0,37,18),
          (35,84,89,.01,2,-3,0,37,19),(39,56,63,.53,-14,8,0,26,12),
          (45,36,48,.59,-24,7,15,8,16),(50,53,10,.24,-38,-3,6,9,0),
          (55,83,-26,.046,-21,4,-8,12,-7),(61,47,-11,.1,-32,4,-3,6,0),(66,40,0,.05,-23,0,0,6,0))
        arm(p,k,e+s*4*(1-ramp(20,26,t)),a,b,w,d,r,l,h,2+9*ramp(34,42,t),
            9*cos(.38*u),14*sin(u*.4+s))
        ankle,dist,toe=C(u,(0,2,1.4,20),(9,11,1.16,41),(20,14,1.2,45),(29,81,1.48,67),
           (36,92,1.47,62),(44,-26,.91,42),(49,-18,1.17,22),(56,13,1.35,34),(66,4,1.4,21))
        leg(p,k,ankle+s*(8+7*sin(t*.3)),.14+.22*ramp(37,44,t),dist,toe,.32,11)
    fan(p,"R",K(t,36,0,41,39,46,39,50,17,55,0))
    fan(p,"L",K(t,37,0,41,8,44,8,49,0))
    spin(p,pitch(K(t,35,0,39,25,45,181,52,338,56,360)))
    return ends(p,t,6,58,66)

def slap(t,second=False):
    # Play on opposite diagonals. The free arm opens opposite the striking
    # one so the player can see the next attack before the cut.
    j=1 if second else -1
    u=t+(1.5 if second else 0)
    shift,y,z,hip,lean,turn,bank=C(u,(0,0,.08,2.112,-1,-7,0,0),
        (6,.2,.25,2.28,-3,-12,31,9),(14.9,.25,.29,2.31,-5,-14,35,10),
        (17,.05,.02,1.59,23,36,11,1),(19,-.22,-.34,.89,39,59,-42,-15),
        (22,-.36,-.4,1.15,31,53,-67,-21),(26,-.18,-.14,1.82,9,27,-32,-4),(31.5,0,.08,2.11,-1,-7,0,0))
    p=body(j*shift,y,z,hip,lean,K(u,0,0,9,4,15,6,22,19,28,-5,32,0),turn*j,bank*j,
           look=j*turn*.3,tip=bank*j*.52,twist=j*turn*.42,
           drag=K(u,0,0,9,10,16,9,20,-13,25,24,31,0),flit=j*K(u,0,0,11,-10,16,-13,22,24,29,-12,32,0),
           swing=K(u,0,0,14,5,21,-23,28,10,32,0))
    for k,s in sides.items():
        if s==j:
            e,a,b,w,d,r,l,h=C(u,(0,41,0,.04,-23,0,0,7,0),(4,73,-20,.11,-42,-5,12,12,-4),
             (7,101,-32,.036,-14,12,45,19,-6),(15.5,104,-35,.02,-10,10,51,20,-7),
             (17.35,66,4,.066,-7,18,61,19,9),(18.35,54,46,.02,-4,12,73,14,24),(19.05,52,101,.008,-2,7,77,12,27),
             (20.5,61,140,.051,-8,-4,78,11,31),(22,69,148,.18,-15,-7,60,6,27),
             (25,48,118,.3,-30,-6,28,2,15),(29,40,10,.11,-32,4,2,6,0),(32,41,0,.04,-22,0,0,7,0))
            if second:e-=11*ramp(1,6,u)*(1-ramp(15.5,18.35,u))
            arm(p,k,e,a,b,w,d,r,l,h,K(u,0,0,7,-7,19,-9,24,16,32,0),9*sin(u*.41),K(u,0,0,8,-10,17,-12,20,28,27,-12,32,0))
        else:
            e,a,b,w=C(u,(0,41,0,.04,-23),(7,34,32,.33,-21),(16,32,37,.36,-18),
                 (21,74,-41,.08,-32),(24,83,-55,.06,-17),(28,55,-24,.09,-31),(32,42,0,.04,-22))
            arm(p,k,e,a,b,w,4,-12,5,4,7,10*sin(u*.32),13*cos(u*.34))
        leg(p,k,7+hip*.93+s*j*(12+6*sin(u*.33)),.21+.17*(s==j),1.29+s*j*.11,29-8*s*j,.42,8)
    return ends(p,t,5 if second else 6,24 if second else 26,dur['slap2' if second else 'slap'],cut1() if second else idle0)
@lru_cache(None)
def cut1():return slap(21.6)
@lru_cache(None)
def cut2():return slap(20.1,True)
def slap3(t):
    y,z,hip,lean,nod=C(t,(0,-.39,1.65,28,46,19),(5,.05,2.08,4,-11,-4),
        (10,.27,2.55,-14,-23,2),(22.5,.3,2.64,-16,-26,6),(25,.16,2.5,-4,-7,4),
        (28.55,-.29,1.72,37,64,30),(31,-.38,1.55,52,97,67),(36,-.34,1.54,55,108,92),
        (43,-.26,1.51,48,92,88),(52,.02,1.67,28,49,50),(61,.16,2.21,-9,-18,-12),(69,.08,2.11,-1,-7,0))
    p=body(.08*sin(t*.14),y,z,hip,lean,nod,bank=4*cos(t*.18),tip=5*sin(t*.14),
        drag=K(t,0,18,9,-10,22,-8,30,-37,37,13,54,8,61,15,69,0),flit=9*cos(.26*t),
        swing=K(t,0,-21,12,9,23,7,31,-29,40,-8,60,12,69,0))
    for k,s in sides.items():
        u=t+.18*s
        e,a,b,w,d,l,h=C(u,(0,71,18,.2,-21,6,9,6),(5,109,6,.13,-34,3,28,0),
            (10,167,12,.044,12,-5,39,6),(22.5,169,15,.018,14,-7,41,8),
            (25,151,62,.075,18,-8,40,12),(27.7,106,93,.01,11,-4,31,21),
            (29.85,46,98,.052,4,1,13,21),(33,40,78,.35,8,8,8,17),
            (40,42,42,.34,-4,4,4,10),(52,38,12,.12,-27,2,4,5),
            (61,58,-19,.056,-32,9,8,-6),(69,41,0,.04,-22,0,6,0))
        arm(p,k,e,a,b,w,d,0,l,h,K(t,0,8,12,5,22,3,29,-7,39,16,58,4,69,0),8*sin(u*.25),11*sin(u*.31))
        leg(p,k,11+hip*1.12+s*7,.14+.15*(1-ramp(0,11,t)),1.33+s*.08,35+9*sin(u*.18),.39)
    return ends(p,t,7,60,69,cut2())

def wrapped(p,k,u):
    # One wrist tucked high, the other low, opposed elbow poles make the
    # black hands skirt the outside of the chest rather than cutting through.
    s=sides[k]
    local=p.r['chest']
    z=-.45 if s==1 else -1.04
    A=p.pos['chest']+local@v(-.16*s,-.965,.76+z)
    p.arm(k,A,local@v(s,.22,-.72),local@yaw(-s*192)@roll(-s*(87 if s==1 else 75))@yaw(-s*52),
          -3,26,pitch(11)@roll(-s*4),(7,12,11))
def billow(t):
    # Wring the shoulders against the pelvis, release a little late at the hem.
    f=K(t,0,0,7,-10,14,-62,25.5,-67,28,24,31,211,34.5,304,39,349,46,379,56,351,66,360)
    torsion=K(t,0,0,13,-22,25,-24,29,15,34,22,44,-21,55,8,66,0)
    z,hip,lean,head,bank=C(t,(0,2.11,-1,-7,0,0),(8,1.95,0,13,21,-7),(13.5,2.48,-3,5,20,-2),
        (25.5,2.53,-6,1,17,-3),(29,.43,55,43,10,1),(33,.38,56,38,9,3),
        (38,1.39,15,33,21,13),(45,1.51,24,49,42,20),(53,1.84,5,14,26,-11),
        (61,2.21,-12,-17,-4,-6),(66,2.11,-1,-7,0,0))
    p=body(.09*sin(t*.17),-.07,z,hip,lean,head,torsion,bank,torsion*.12,bank*.4,-torsion*.8,
            drag=K(t,0,0,14,-8,25,-9,30,22,34,21,44,12,55,-13,66,0),flit=-torsion*.72,swing=-lean*.31)
    close=ramp(6,13.4,t)*(1-ramp(25.5,29,t))
    for k,s in sides.items():
        u=t+s*.12
        e,a,b,w,r,l=C(u,(0,40,0,.04,-23,0,7),(5,51,41,.17,-29,-19,9),
            (10,57,86,.41,9,-32,2),(14,59,97,.36,14,-38,4),(25.5,61,99,.31,8,-44,4),
            (29,72,9,.045,-10,-9,9),(32,76,-7,.005,5,-3,9),(36,84,-21,.02,4,0,14),
            (42,76,-29,.09,-32,-12,7),(49,31,15,.18,-27,-6,2),(57,58,24,.04,-18,-3,11),
            (66,41,0,.04,-21,0,7))
        arm(p,k,e,a,b,w,0,r,l,8,2,11*sin(u*.23),-torsion*.78,base=yaw(torsion*.66))
        fold=ramp(25.5,29,t)*(1-ramp(34,39,t))
        leg(p,k,6+s*7+63*fold,.17-.55*ramp(3,13,t)+.67*ramp(25,32,t),1.44-.18*ramp(28,36,t)-.28*fold,53-28*ramp(35,49,t),.23,5)
    if close:
        from copy import deepcopy
        q=deepcopy(p)
        for k in sides:wrapped(q,k,t)
        p=blend(p,q,close)
    spin(p,yaw(f))
    return ends(p,t,6,57,66)
def hurt(t):
    y,z,hip,lean,head=C(t,(0,.076,2.11,-1,-7,0),(3,.68,2.28,-14,-46,-30),
        (5,.77,2.37,-21,-42,-53),(10,-.16,1.87,14,29,17),(13,.01,2.07,6,8,14),(15,.08,2.11,-1,-7,0))
    p=body(.14*sin(t*.39),y,z,hip,lean,head,turn=lean*.29,bank=lean*.3,tip=lean*.44,
        jaw=K(t,0,0,5,9,13,0),drag=K(t,0,0,6,-29,12,23,15,0),flit=13*sin(t*.5),swing=lean*.42)
    for k,s in sides.items():
        arm(p,k,53+s*8+14*sin(t*.34),K(t,0,0,5,54,11,-35,15,0),.08,-28,14*s,-7,9,1,4,14*s,-lean*.48)
        leg(p,k,K(t,0,0,5,-21,12,29,15,3)+8*s,.33,1.33,25,.36)
    return ends(p,t,3,10,15)
# Ground support is taken from the lowest skinned vertex. All changes are
# pelvic offsets, never world root translation.
def lift_by(p,h):
    if p is idle0:p=afloat(0)
    for n in list(bones)[1:]:p.pos[n]=p.pos[n]+Z*h
    return p
def low(p,mask=None):
    z=p.matrices()[:,2,:]
    q=np.sum((W@z)*np.column_stack((P,np.ones(len(P)))),axis=1)
    return q.min() if mask is None else q[mask].min()
def ground(p,mix=1):
    return lift_by(p,(.002-low(p))*mix)
def prone(t):
    # Facial profile turned clear of the ground. Wrists continue sinking,
    # knees and heels bounce, then only the upper back breathes.
    bounce=K(t,52,.0,55,1,61,-.18,68,0,96,0)
    breath=sin((t-64)*.19)
    p=body(.05,-.18,.64,77+1*bounce,89+1*bounce+.42*breath,86,
           turn=0,bank=0,tip=-64,look=0,twist=0,jaw=2,
           drag=24+3*bounce,flit=-8,swing=-7)
    for k,s in sides.items():
        arm(p,k,86+12*s,5.58-.39*s-1*bounce,.042+.018*s,1,3,0,5,0,2,-5,3,base=pitch(90))
        leg(p,k,78+.5*s+8*bounce,.33,1.462,63+9*bounce,.36,2)
    return ground(p)
def drop(t):
    if 52.5<=t<=96:return prone(t)
    if t>96:
        a=t-96
        p=body(-.16,.16,2.37,5,-18,-24,turn=6,bank=-11,tip=-6,drag=-20,flit=11,swing=12)
        for k,s in sides.items():
            arm(p,k,65+s*9,-19,.14,-45,8,4,12,2,11,-14,17)
            leg(p,k,27+9*s,.25,1.23,41,.29)
        p=blend(prone(96),p,ramp(0,15,a))
        p=blend(p,idle0,ramp(12,21,a))
        return lift_by(p,max(0,.002+.22*sin(pi*a/21)-low(p)))
    y,z,hip,lean,nod=C(t,(0,.08,2.11,-1,-7,0),(7,-.07,1.79,-6,43,46),
        (11,.16,1.91,-4,21,35),(15,.09,2.24,5,-11,22),
        (18,.08,2.18,-12,12,42),(48,.03,2.12,-16,18,51),(52.5,-.18,2.13,16,27,57))
    p=body(.045*sin(t*.12),y,z,hip,lean,nod,bank=3,look=5,tip=4,
        drag=K(t,0,0,7,-29,15,14,19,-8,47,-13,52,5),flit=6*sin(t*.19),swing=-lean*.38)
    for k,s in sides.items():
        e,a,b,w=C(t,(0,41,0,.04,-23),(7,50,61,.49,-12),(14,23,-27,.023,-13),
            (18,25,-12,.07,-13),(48,23,-9,.103,-15),(52,38,-6,.055,-9))
        arm(p,k,e+s*2,a,b,w,0,0,3,2,5,4,4)
        angle,dist,toe,out=C(t,(0,3,1.38,23,.2),(7,-39,.92,59,.33),(14,11,1.41,44,.18),
            (18,-40,.78,108,.28),(48,-44,.75,113,.3),(52,-14,.99,69,.32))
        leg(p,k,angle+s*5,out,dist,toe,1.16,7)
    fan(p,"R",K(t,0,0,5,-19,10,-19,14,0,18,-15,48,-16,52,0))
    p=ends(p,t,6,60,117)
    if t>48:
        f=ramp(48,52.5,t)
        p=blend(p,prone(52.5),f)
        # Last half frame is the arrest of the fall.
        return lift_by(p,1.12*f*(1-((t-48)/4.5)**4))
    return p

def loose(p,k,x,y,z,tilt=-40,twist=0,rollout=0,curl=5):
    s=sides[k]
    R=yaw(-s*twist)@pitch(tilt)@roll(-s*rollout)
    p.arm(k,v(x*s,y,z),v(.44*s,1,-.3),R,-4,5,pitch(11)@roll(-s*8),(5,curl,curl*.6))
def seat(sigh=0,jolt=0,chin=0,reach=0):
    p=body(.0,.03,.315,-45,25+5*sigh-28*jolt,-18+chin,turn=-6-3*sigh,bank=6+3*sigh-6*jolt,
           look=-3,tip=-7+3*jolt,twist=0,jaw=1.1+jolt*5,drag=-29,flit=3,swing=-6+11*jolt,steady=True)
    for k,s in sides.items():
        foot=v(.96*s,-1.23+.12*s,.309+.017*s)
        p.leg(k,foot,yaw(13*s)@pitch(-23-8*s)@roll(7*s),v(1.03*s,-.2,1))
        loose(p,k,1.73+.11*s,-.41+.12*s-.23*reach,.805-.015*s+.18*reach,-48+3*s,4,5,3)
    fan(p,"L",-28)
    return p
def opening(t):
    if t>=36:
        return seat(*C(t,(36,1.8,0,48,0),(40,1.4,0,55,.06),(49,.35,0,17,.03),
              (58,-.3,0,-3,0),(66,0,0,0,0)))
    y,z,hip,lean,nod=C(t,(0,.076,2.112,-1,-7,0),(10,.21,2.14,-13,-11,14),
        (20,.22,1.68,-25,11,32),(29,.09,1.01,-31,26,44),(36,.03,.46,-36,28,33))
    p=body(.09*sin(t*.16),y,z,hip,lean,nod,turn=-11,bank=8,look=-8,tip=-7,drag=-.85*abs(hip),flit=9,swing=-9)
    for k,s in sides.items():
        arm(p,k,49+s*5,-12,.22,-33,7,0,5,-3,6,8,11)
        leg(p,k,hip*1.42+s*7,.27,1.32,28-4*s,.31,7)
    p=blend(idle0,p,ramp(0,12,t))
    p=blend(p,seat(1.8,0,48),ramp(13,36,t))
    return lift_by(p,max(0,.155*ramp(16,23,t)*(1-ramp(27,36,t))-low(p))*(1-ramp(34,36,t)))
def killed(t):
    a,j,n,h=C(t,(0,0,0,0,0),(13,-.12,0,-3,0),(17,.05,0,-1,0),
        (20,-.25,1,-19,.56),(23,-.24,.64,-25,1),(27,.02,.59,-9,.32),(31.5,.11,.58,-6,.25),
        (35,1.75,-.18,42,-.12),(39,1.45,0,51,0),(45,.29,0,7,.05),(48,0,0,0,0))
    return seat(a,j,n,h)
def rise(t):
    p=body(-.11,.23,2.39,-18,-27,-21,turn=9,bank=-8,tip=-4,drag=-7,flit=-17,swing=9)
    for k,s in sides.items():
        leg(p,k,12+9*s,.23,1.38,42,.38)
        arm(p,k,61+s*8,-21,.07,-48,-6,0,13,-7,8,14,12)
    q=blend(seat(),seat(2,0,51),ramp(0,7,t))
    q=blend(q,p,ramp(6,26,t))
    q=blend(q,idle0,ramp(23,36,t))
    return lift_by(q,max(0,.16*ramp(6,12,t)*(1-ramp(19,26,t))-low(q))*ramp(6,7,t))
def kneel(back=1,bow=0,pat=0,look=0,droop=0):
    alpha=radians(6+36*back)
    z=.113+.772*cos(alpha)
    p=body(0,-.50+.772*sin(alpha),z,-12-13*back,12+19*bow+15*pat,look,
        turn=6-19*pat,bank=-6*pat+3*bow,tip=-8*pat+4*bow,look=-10*pat,jaw=2,drag=6*back-50,
        flit=-6,swing=-5-8*bow,steady=True)
    for k,s in sides.items():
        
        p.leg(k,v(.935*s,.194,.161),pitch(156)@roll(s*6),v(.37*s,-.84,-1))
        loose(p,k,1.72+.08*s,-.85-.3*bow,1.0+.43*(1-back)-.14*droop,-39-11*droop,7,4)
    if pat:
        from copy import deepcopy
        q=deepcopy(p)
        q.arm('R',v(-.47,-1.98,1.092),v(-1,.26,-.65),yaw(82)@roll(83)@yaw(2),1,25,
            pitch(9)@roll(4),(-3,-4,-2))
        p=blend(p,q,pat)
    return p

def folded(t):
    # In the last beat the upper knee and the free arm close around the
    # negative space between stomach and face. Right forearm is the pillow.
    r=ramp(115,148,t)
    p=body(-.49,.26,.86,-23-22*r,19+9*r,25+8*r,bank=-4,turn=5,
           look=14,tip=-17,drag=-28+7*r,flit=4,swing=-12)
    p.arm('R',v(-.89,-1.29,3.05),v(.11,-.4,-1),yaw(94)@roll(126),-5,39,pitch(8)@roll(-4),(4,5,3))
    p.arm('L',v(.02,-1.32,1.38),v(1,.42,-.12),yaw(-154)@roll(-74)@yaw(-28),-8,18,pitch(-12),(4,9,5))
    for k,s in sides.items():
        leg(p,k,-14-48*r-5*s,-.20,.95-.09*r,99-23*r,.17,3)
    fan(p,"L",-43)
    spin(p,roll(-94))
    return ground(p)
def die(t):
    if t<26:
        p=body(.06,.11,1.83,-7,14,29,turn=-4,bank=5,look=-6,tip=6,drag=-18,flit=11,swing=-14)
        for k,s in sides.items():
            arm(p,k,42+s*7,-12,.13,-37,5,-6,3,-4,7,9,11)
            leg(p,k,29+4*s,.16,1.09,67,.35)
        p=blend(idle0,p,ramp(0,16,t))
        p=blend(p,kneel(0,.45,0,34),ramp(7,26,t))
        return lift_by(p,max(0,.115*(1-ramp(19,26,t))-low(p)))
    b,bow,pat,nod,droop=C(t,(26,0,.45,0,34,0),(30,.05,.71,0,39,.08),
        (46,1,.38,0,15,.57),(54,1,.04,.02,-7,.68),
        (62,1,-.06,.27,-10,.59),(76,1,.08,1,5,.75),
        (83,1,.11,1,8,.78),(91,1,.39,.82,19,.9),
        (104,1,1.05,.04,57,1),(110,1,1.13,0,64,1.1))
    p=kneel(b,bow,pat,nod,droop)
    if t<=107:return p
    q=folded(t)
    a=ramp(107,140,t)
    if a>=1:return q
    spin(q,roll(94))
    p=blend(p,q,a)
    # Roll the foot sideways with the pelvis, away from the ground.
    spin(p,roll(-94*a))
    # When the foot unweights, turn the instep out before the knee folds.
    n='footR'
    d=p.r[n]@unit(axis(n))
    axis_to_sky=np.cross(d,Z)
    R=rot(axis_to_sky,49*sin(a*pi)**1.4)@p.r[n]
    p.leg('R',p.pos[n]+Z*(.30*sin(pi*a)**1.6)+X*(.61*sin(pi*a)**1.75)+Y*(.23*sin(pi*a)**1.8),R,p.pos['shinR']-p.pos['legR'])
    flap='flapR'
    d=p.r[flap]@unit(axis(flap))
    p.r[flap]=rot(np.cross(d,Z),48*sin(pi*a)**1.45)@p.r[flap]
    return ground(p)
@lru_cache(maxsize=450)
def keypose(n,t):
    return {'fly':fly,'swoop':swoop,'drop':drop,'slap':slap,'slap2':lambda t:slap(t,True),
        'slap3':slap3,'billow':billow,'hurt':hurt,'open':opening,'killed':killed,'rise':rise,'die':die}[n](t)

# Ease into a nearly motionless read without moving the attack boundary.
# The small residual is intentional. It holds tension through the fingers.
holds=dict(swoop=(10.5,19.5),drop=(18,48),slap=(7,15),slap2=(5.5,13.5),
           slap3=(10.5,22.5),billow=(13.5,25.5))
@lru_cache(maxsize=450)
def held(n,t):
    p=keypose(n,t)
    if n in holds:
        a,b=holds[n]
        grip=.74*ramp(a-2.8,a,t)*(1-ramp(b,b+1.35,t))
        if grip:
            return blend(p,keypose(n,(a+b)*.5),grip)
    return p

def sample_motion(n,t):
    # Drape and finger controls trail the keyed wrist arcs. Only rotate
    # secondary branches, preserving the solved wrist and ankle positions.
    from copy import deepcopy
    p=deepcopy(held(n,t))
    if n=='die':
        # The upper sleeve folds in towards the tucked knee.
        a=ramp(119,145,t)
        p.r['flapL']=rot(Y,23*a)@rot(X,-13*a)@p.r['flapL']
    if n in ('open','killed','rise','die'):return p
    fade=ramp(1,4,t)*(1-ramp(dur[n]-6,dur[n]-1,t))
    if n in ('slap','slap2'):
        cut=21.6 if n=='slap' else 20.1
        fade*=ramp(0,2.5,abs(t-cut))
    if n=='drop':fade*=1-ramp(48,52.5,t)+ramp(97,108,t)
    if not fade:return p
    def local(q,n):
        return q.r[bones[n][0]].T@q.r[n]
    # Independent drag times for the proximal and distal controls.
    for group,delay,weight in (
        (['flapL','flapR','apron'],1.4,.42),
        (['fingers1L','fingers1R','thumbL','thumbR'],1.7,.51),
        (['fingers2L','fingers2R','tail2'],2.9,.46)):
        prev=held(n,max(0,round(t-delay,6)))
        for part in group:
            parent=bones[part][0]
            p.follow(part,p.r[parent]@mixR(local(held(n,t),part),local(prev,part),fade*weight))
    return p
