"""Controls in actor space, millimetres, 30 fps. +D points out of the screen.
The two-link solvers, pole convention, bone names and grip offsets are from motion.py.
"""
from source import *
duration={'tremble':36,'heave':51,'pinned':93,'slab':90,'edge':48,'shell':27,'notice':27,'hurt':15,
          'hurt-lies':12,'open':66,'killed':48,'rise':33,'die':90}
B=body();S=stone()
def rot(y=0,p=0,r=0):return yaw(y)@pitch(p)@tilt(r)
def arc(a,b,t):return a@blend(a.T@b,t)
def sample(t,*keys):return curve(t,keys)
def val(t,*keys):return sample(t,*keys)[0]
def straight(p):
    stand(p);p.carry()
    return p
# Independent, world-facing spine and gaze. Delay the sternum and chin as the hips lead.
def trunk(t,base,bend,look=None,delays=(0,1.35,2.5),nod=0):
    x,y,h,a,b,c=curve(t,base)
    mats=[rot(*curve(t-d,bend)) for d in delays]
    if look:
        n=rot(*curve(t-.95,look))
        head=rot(*curve(t,look))
    else:n=head=mats[-1]
    return Pose(V(x,y,h),rot(a,b,c),arc(rot(a,b,c),mats[0],.58),mats[1],arc(mats[2],n,.54),head@pitch(nod))
def book(p,t,end,start=idle,stop=idle,w=3):
    if t<=0:return start
    if end!=None and t>=end:return stop
    if t<w:return tween(start,p,smooth(t,0,w))
    if end!=None and t>end-w:return tween(p,stop,smooth(t,end-w,end))
    return p
def pole(s):return knee(s)-mix(hip(s),ankle(s),.54)
def limb(f,k,s,target,orientation,pv,lift=0,reach=0):
    sh='shoulder'+k
    f.attach(sh,f.r['chest']@yaw(-s*reach)@tilt(-s*lift))
    h=f.point(sh,shoulder(s))
    m,e,a,b,error=ik(shoulder(s),elbow(s),wrist(s),h,target,pv)
    f.set('arm'+k,h,a);f.set('fore'+k,m,b);f.set('hand'+k,e,orientation)
    f.errors['arm'+k]=error
def swivel(p,k,deg):
    s=sides[k]
    n='shoulder'+k
    u=unit(shoulder(s)-rest(n))
    K=np.array([np.cross(e,u) for e in I])
    p.r[n]=p.r[n]@(I+sin(radians(deg))*K+(1-cos(radians(deg)))*(K@K))
def twist(p,k,deg):
    # Pronation about the radius does not disturb the hinge or its IK target.
    s=sides[k]
    u=unit(wrist(s)-elbow(s))
    K=np.array([np.cross(e,u) for e in I])
    p.r['fore'+k]=p.r['fore'+k]@(I+sin(radians(deg))*K+(1-cos(radians(deg)))*(K@K))
def fulcrum(f,k,s):
    return f.r['chest']@(elbow(s)-(shoulder(s)+wrist(s))*.5)
def plant(p,k,pos,angle=0,polevec=None,tip=0,hop=0):
    s=sides[k]
    T=yaw(angle);F=T@pitch(tip)
    sole=V(s*132,347.556,-124)
    # The ball of the foot becomes the effector when the heel comes up.
    p.leg(k,pos+(T-F)@sole+Z*(hop+max(0,15.985*sin(radians(tip))-18*cos(radians(tip)))),F,T@pole(s) if polevec is None else polevec)
def step(t):return 600*ramp(t,28.5,36)
def rung(t,start,stop,h):return h*sin(pi*ramp(t,start,stop))**2
def footmotion(p,t,k,keys,air,pv,ank=False):
    x,d,y,r=curve(t,keys)
    hop=sum(rung(t,*q) for q in air)
    if ank:
        h=max(124*cos(radians(r))+347.556*sin(radians(r)),106*cos(radians(r))+363.54*sin(radians(r)))
        p.leg(k,V(x,d,h+hop),yaw(y)@pitch(r),pv)
    else:plant(p,k,V(x,d,124),y,pv,r,hop)
def shaking(t):
    # pivot about the opposite arris, not about the centre of mass
    a,b=sample(t,(0,0,0),(1.8,4,0),(6,90,0),(8.5,79,0),(10.8,0,0),(11.65,7,0),
               (12.35,0,0),(13.5,0,13),(17.4,0,130),(19.3,0,117),(22.5,0,50),(24,0,56),(26,0,50),(36,0,50))
    return a,b
def prone(left,right,fore=0,shove=0,dx=0,dy=0,nod=0,tight=0):
    T=pitch(fore)@tilt(np.degrees(np.arcsin((right-left)/1240.)))
    c=flat.p['slab']+V(dx,dy,(left+right)*.5)
    # left is his left, positive x
    p=Pose(flat.p['hips']+V(0,0,shove*.47),flat.r['hips'],flat.r['spine']@pitch(shove*.003),
           flat.r['chest']@tilt((right-left)*.011)@pitch(-shove*.005),flat.r['neck'],flat.r['head']@pitch(nod*.25))
    for n in bones:
        if n.startswith(('leg','shin','foot')):p.set(n,flat.p[n]+Z*shove*.47,flat.r[n])
    p.carry(c,T,poles=lambda s:V(s*.95,-.16,-.7))
    if tight:
        for k,s in sides.items():
            new=p.r['slab']@slabR@tilt(-s*tight)@slabR.T
            a=block(s*607,grip(s),82)
            h=p.point('slab',a)-new@(a-wrist(s))
            limb(p,k,s,h,new,V(s*.95,-.16,-.7))
    return p
def tremble(t):
    l,r=shaking(t)
    return book(prone(l,r,shove=(l+r)*.22,tight=val(t,(0,0),(4,2.5),(9,1),(11,.3),(15,2.5),(22,2),(26,2.4),(36,2.4))),t,None,flat,w=1.5)
loose=tremble(36)
def bruise(t):
    z=val(t,(0,0),(1.8,10),(3.8,0),(5.4,3),(7.5,0),(12,0))
    return book(prone(z,z,shove=z*.4,tight=z*.15),t,12,flat,flat,1.1)
def escape(p,k,s,q,x,d,h,turn,palm,raiseArm=0,reach=0):
    # Cupped hand unhooks outwards first. Rotate so the heel of the palm finds the street.
    A=p.r['slab'];anchor=p.point('slab',wrist(s))
    C=rot(s*turn,0,s*palm)@slabR.T
    H=mix(anchor,V(s*x,d,h),q)+X*s*(100*sin(pi*q))
    pv=mix(V(s*.95,-.16,-.7),V(s,-.34,.08 if s==1 else .30) if palm>0 else V(s,-.3,-.43),q)
    if q>.55 and palm>0:
        # Select the bend plane by elbow height, leaving room for the chipped underside.
        shoulderName='shoulder'+k
        p.attach(shoulderName,p.r['chest']@tilt(-s*q*raiseArm))
        start=p.point(shoulderName,shoulder(s))
        axis=unit(H-start)
        M=ik(shoulder(s),elbow(s),wrist(s),start,H,Z)[0]
        center=start+axis*((M-start)@axis)
        u=M-center
        target=(-213 if s>0 else -154)-max(0,1130-x)*.45
        c=np.clip((target-center[2])/max(.1,u[2]),-.93,.93)
        pole=unit(u*c+s*np.cross(axis,u)*sqrt(1-c*c))
        pv=mix(unit(proj(axis,pv)),pole,smooth(q,.55,1))
    R=arc(A,C,q)
    if palm>0:R=R@slabR@yaw((147 if s==1 else -213)*smooth(q,.08,1))@slabR.T
    limb(p,k,s,H,R,pv,q*raiseArm,q*reach)
def pinned(t):
    high=val(t,(0,50),(3,63),(9,160),(14,156),(25,154),(47,120),(54,121),(67,140),(77,138),(83,132),(84,122),(90,0),(91.5,3),(93,0))
    grip=smooth(t,3,10)*(1-smooth(t,82,90))
    strain=grip*(3*sin(t*1.84)+1.5*sin(t*3.32))
    p=prone(0,high+strain,fore=grip*(.6+.18*sin(t*1.8)),shove=high*.5+grip*137*smooth(t,9,18)+strain,nod=grip*6)
    for k,s in sides.items():
        u=t-(3 if s>0 else 0)
        q=smooth(u,7,22)*(1-smooth(u,81 if s==1 else 82.5,90))
        x,d,h,r,a=sample(u,(5,943,404,131,17,88),(21,1110,366,135,13,84),(26,1190,248,109,7,92),
             (33,1130,63,109,-4,91),(39,1175,196,147,2,84),(43,1140,273,109,11,92),
             (48,1090,212,108,7,94),(54,1177,275,154,9,82),(59,1152,140,110,4,91),
             (66,1113,108,108,-2,92),(77,1130,105,109,-3,92),(83,1130,241,111,9,85),(89,950,471,141,19,75))
        if q>0:escape(p,k,s,q,x+(27 if s>0 else -71),d+46*s,h+18,r,a+8,21)
        swivel(p,k,22*smooth(q,.25,.87))
    return book(p,t,93,loose,flat,2)
def labor(t):
    # Compressed legs, chest emerges before the load, then two unequal breaths
    p=trunk(t,[(0,0,-118,765,0,12,0),(5,-24,-72,760,-3,11,-4),(8,6,-36,914,1,-6,2),
         (10,19,-58,931,2,-9,3),(15,26,-84,900,3,-5,3),(21,25,-109,913,2,-4,1),
         (27,-8,-104,884,0,-4,-2),(33,-24,-95,902,-2,-4,-2),(38,-21,-99,896,-2,-3,-1),
         (44,-5,-95,862,1,3,1),(48,0,-117,902,0,0,0)],
        [(1,0,20,0),(4,-2,18,-3),(7,0,-11,1),(8.6,3,-29,3),(13,2,-19,1),(18,1,-23,1),
         (23,0,-16,0),(29,-2,-21,-1),(34,-2,-16,-2),(36,-1,-17,-1),(43,0,5,1),(48,0,0,0)],
        [(1,0,34,0),(6,-2,15,0),(10,0,-30,1),(15,5,-10,0),(20,6,-16,2),(25,2,-4,0),(31,-6,-14,-2),(39,-7,-6,-3),(45,-3,12,1),(49,0,0,0)])
    return straight(p)
def heave(t):
    p=labor(t)
    if t<8:
        # Local FK blend inside the pit, then station each sole as it emerges.
        q=smooth(t,.4,8)
        p=tween(loose,p,q)
        for k,s in sides.items():
            d=p.p['foot'+k]
            if q>.58:
                r=smooth(q,.67,.98)
                p.leg(k,mix(d,ankle(s),r),arc(p.r['foot'+k],I,r),mix(V(s*.36,0,-1),unit(pole(s)),r))
    return book(p,t,51,loose,w=1.5)
def notice(t):
    p=trunk(t,[(0,0,-118,902,0,0,0),(3,1,-124,867,0,2,1),(8,24,-87,915,1,-3,2),(14,36,-91,913,1,-2,2),
        (20,18,-90,902,-1,-1,1),(24,0,-118,902,0,0,0)],
        [(0,0,0,0),(2,0,4,0),(7,6,-15,3),(12,6,-13,2),(17,-3,-12,-3),(22,0,0,0),(25,0,0,0)],
        [(0,0,0,0),(4,-4,6,1),(8,12,-15,5),(11,13,-11,5),(12.5,10,-4,2),(14,9,-13,2),(18,-9,-10,-4),(21,-9,0,-2),(25,0,0,0)])
    return book(straight(p),t,27)
def hurt(t):
    p=trunk(t,[(0,0,-118,902,0,0,0),(3,-85,-156,826,20,7,-8),(6,-93,-171,819,15,4,-9),(11,12,-101,868,-4,1,2),(14,0,-118,902,0,0,0)],
        [(0,0,0,0),(2.4,39,36,-14),(4.6,43,32,-13),(7,31,26,-10),(11,-3,-2,2),(13,0,0,0)],
        [(0,0,0,0),(1.6,12,27,0),(2.65,24,48,-9),(3.8,27,46,-11),(5,30,46,-10),(8,23,42,-8),(13,0,-2,1),(15,0,0,0)],delays=(0,.6,1.05))
    straight(p)
    p.leg('L',ankle(1),I,mix(unit(pole(1)),V(1,1,0),smooth(t,0,2.8)*(1-smooth(t,5,10))))
    return book(p,t,15,w=2)

# Short steps plant the wound stance before the hold. R comes through on the spin.
def edge(t):
    # Cross the player line at 23.4. Load the first half of the turn and break the
    # tangent on release, leaving the following stagger at its original pace.
    if 22.2<t<24.8:
        t+=val(t,(22.2,0),(23.08,-.115),(23.4,0),(23.85,.115),(24.8,0))
    p=trunk(t,[(0,0,-118,902,0,0,0),(3,111,-136,826,-14,4,6),(6,-28,-177,810,-33,4,-9),
        (9.3,-83,-117,773,-45,4,-13),(18,-87,-111,762,-47,6,-14),(20,-60,-53,810,-36,6,-12),
        (22,14,199,794,-19,13,-20),(23.4,149,526.5,757.3,24,15,-20),(25,34,523,732,44,12,0),
        (28,72,412,817,65,8,8),(32,111,378,798,57,13,9),(37,82,131,796,17,3,4),
        (42,-48,-84,862,-4,1,-5),(46,0,-118,902,0,0,0)],
        [(0,0,0,0),(3,-17,-3,-16),(6,-39,4,-31),(8.5,-46,11,-36),(17,-48,12,-38),
        (20,-39,14,-36),(21.6,-9,20,-30),(22.4,37,22,-25),(23.8,76,28,-9),(26,96,36,13),
        (30,87,31,15),(34,69,26,8),(39,22,7,-2),(43,-7,-4,-2),(46,0,0,0)],
        [(0,0,0,0),(4,-25,7,-13),(9,-21,16,-22),(18,-19,15,-24),(21,-11,19,-19),
         (24,45,35,-18),(28,72,41,6),(34,54,36,8),(40,9,13,-2),(46,0,0,0)],delays=(0,1,1.6))
    u=smooth(t,19.5,22)*(1-smooth(t,23,25))
    if u:
        p.r['spine']=arc(p.r['spine'],p.r['chest'],.76*u)
        for n in ('chest','neck','head'):p.attach(n,p.r[n])
    L=[(0,333,2,0,0),(4.5,333,2,0,0),(9.5,301,240,-45,0),(25,301,240,-45,0),
       (27,422,115,5,0),(30,414,-4,42,0),(34,414,-4,42,0),(40.5,333,2,0,0)]
    R=[(0,-333,-66,0,0),(5,-338,-301,-45,0),(18,-338,-301,-45,0),(21,-338,-301,-45,29),
       (23,-383,172,9,10),(26,-274,522,37,0),(36,-274,522,37,0),(45,-333,-66,0,0)]
    for k,s in sides.items():
        a=(L if s==1 else R)
        u,v=sample(t,(0,0,0),(8,-44,-44),(18,-45,-45),(22,-10,0),(26,44,36),(33,46,39),(40,3,16),(46,0,0))
        pv=yaw(u if s==1 else v)@unit(pole(s))
        if s<0:pv=mix(pv,p.r['hips']@V(-1,.28,-.25),smooth(t,35,39)*(1-smooth(t,41,45)))
        else:pv=mix(pv,p.r['hips']@V(1,.7,0),smooth(t,24,26)*(1-smooth(t,31,35)))
        footmotion(p,t,k,a,[(4.5,9.5,101),(25,30,33),(34,40.5,94)] if s>0 else [(0,5,98),(21,26,50),(36,45,103)],pv)
    p.carry()
    w=smooth(t,18,21)*(1-smooth(t,23.6,25))
    if w:
        limb(p,'R',-1,p.point('slab',wrist(-1)),p.r['slab'],mix(fulcrum(p,'R',-1),p.r['chest']@V(-490,0,-130),w),0,17*w)
    w=smooth(t,24,26)*(1-smooth(t,38,41))
    if w:limb(p,'L',1,p.point('slab',wrist(1)),p.r['slab'],mix(fulcrum(p,'L',1),p.r['chest']@V(420,0,-300),w),0,18*w)
    return book(p,t,48,w=1.6)

# Two-step drop to the right knee with the opposite leg opening sideways.
def kneel(p,t):
    q=smooth(t,9,27)
    L=[(0,333,2,0,0),(6,333,2,0,0),(14,482,307,4,-4),(20,556,575,0,0)]
    R=[(0,-333,-66,0,0),(15,-333,-66,0,0),(22,-347,-269,0,38),(28,-331,-374,0,79)]
    for k,s in sides.items():
        pv=mix(unit(pole(s)),V(1,.35,.13) if s==1 else V(-.31,1,-1),q)
        footmotion(p,t,k,L if s==1 else R,[(6,20,172)] if s>0 else [(15,28,62)],pv,True)
def behind(p,h):
    T=p.r['chest']
    for k,s in sides.items():
        under=fulcrum(p,k,s)
        pv=mix(under,T@V(530*s,-164,-125),h)
        r=p.r['slab'];G=r@slabR
        limb(p,k,s,p.point('slab',wrist(s))-G@D*(153+22*s)*h,r,pv,(-5 if s==1 else -2)*h,0)
def openpose(t):
    p=trunk(t,[(0,0,-118,902,0,0,0),(6,-97,-121,846,-6,3,-4),(13,-74,-47,866,-3,7,-4),
        (20,41,69,736,4,-2,3),(26,-23,57,643,0,-7,-1),(29,-25,53,633,0,-8,0),(33,-25,53,636,0,-8,0),
        (39,-25,53,633.65,0,-8,0),(66,-25,53,633.65,0,-8,0)],
        [(0,0,0,0),(7,6,9,-5),(13,-5,3,-9),(21,-9,8,-6),(27,-5,15,-5),(31,-2,12,-2),
         (41,6,-17,5),(47,8,-27,6),(53,6,-22,4),(61,4,-24,3),(66,4,-24,3)],
        [(0,0,0,0),(8,8,14,-6),(16,-6,9,-4),(24,-15,16,-4),(31,-8,25,-5),(38,1,13,3),
        (49,4,-11,4),(56,-5,3,-1),(63,-5,0,-3),(66,-5,0,-3)])
    kneel(p,t);p.carry();behind(p,val(t,(0,0),(24,0),(34,.24),(46,.94),(54,.92),(62,1),(66,1)))
    return book(p,t,None)
exposed=openpose(66)
def killed(t):
    base=[(0,-25,53,633.65,0,-8,0),(48,-25,53,633.65,0,-8,0)]
    p=trunk(t,base,[(0,4,-24,3),(12,3,-22,4),(16.7,3,-23,3),(19,-6,-33,-3),
        (22,-5,-29,-3),(30,-3,-27,-4),(33,0,-23,-4),(38,6,-9,-7),(43,6,-11,-8),(47,5,-10,-8)],
        [(0,-5,0,-3),(10,-3,2,1),(17,-3,6,0),(20,-9,-27,-1),(23,-9,-13,-2),(29,-4,5,-3),
         (32,-4,7,-3),(38,4,22,-7),(43,6,25,-8),(46,7,26,-7)])
    kneel(p,40);p.carry();behind(p,1)
    # Release the left hand, then turn the cupped fingers across the blade line.
    q=smooth(t,17.3,28)
    start=p.p['handL'];sr=p.r['handL']
    if q:
        x,y,h=sample(t,(17,788,205,1487),(20,833,360,1388),(23,663,689,1271),
                   (26,407,804,1146),(28,253,779,1046),(31.5,239,773,1041),
                   (35,254,923,1020),(38,278,957,960),(42,302,827,862),(47,337,794,841))
        target=mix(start,V(x,y,h),smooth(t,17.3,21))
        R=rot(0,0,-93)@slabR.T
        limb(p,'L',1,target,arc(sr,R,q),mix(p.r['chest']@V(530,-164,-125),V(1,.1,-.36)*420,q),-5+5*q,4*q)
    return book(p,t,None,exposed,w=3)
wounded=killed(48)
def pushup(t):
    # Re-hook before starting the push through the planted sole
    p=openpose(val(t,(9,54),(13,31),(17,23),(24,12),(29,4),(32,0)))
    return book(p,t,33,wounded,w=2)

# Load switch. During the slam the hands follow the chipped side edges and slide
# towards the lower corners. The elbows lead the turn past the face.
def hoist(p,t):
    x,d,z,y,a,r=sample(t,(3,-2,51,1800,-3,-2,1),(6,-19,91,1800,-2,-1,-1),
             (9,-32,31,1990,2,8,-4),(12,-21,-51,2430,3,36,-4),(15,-3,-73,2917,1,72,-1),
             (16.5,0,-83,3000,0,83,0),(18.6,0,-94,2986,0,84,.7),(22,-2,-85,2992,-.5,84,-.3),
             (27,1,-79,2985,0,85,0),(28.5,2,-74,2984,0,85,0),(31,13,69,2940,1,89,2),
             (32,21,232,2836,2,93,3),(33,20,645,2679,2,101,3),
             (34,11,1299,2221,1,121,2),(35,6,1908,1330,0,150,.6),
             (36,0,1900,75,0,180,0),(72,0,1900,75,0,180,0),
             (74,-1,1893,117,-.5,178,.3),(76,-9,1842,448,-2,158,1.3),
             (78,-24,1820,1062,-3,134,2),(80,-38,1430,1636,-4,100,3),
             (82,-31,702,2080,-5,68,4),(84,-25,247,2120,-4,30,3),(86,2,132,1883,-2,7,2),
             (88,0,51,1807,-3,-2,1.1),(90,0,51,1807,-3,-2,1.1))
    if 35<t<36:
        u=t-35
        z=1330-1060*u-195*u*u
    jitter=smooth(t,16,18)*(1-smooth(t,28,31))
    q=smooth(t,5,9)*(1-smooth(t,85,88.6))
    center=mix(p.point('chest',slabC),V(x,d,z+jitter*(2*sin(t*2)+1.7*sin(t*1.45))),q)
    M=arc(p.r['chest']@slabR,rot(y,a,r+jitter*.14*sin(t*2.7)),q)
    p.set('slab',center,M@slabR.T)
    up=smooth(t,7,15)*(1-smooth(t,32,35))
    swing=smooth(t,31,35)*(1-smooth(t,79,86))
    down=smooth(t,33.6,35.45)*(1-smooth(t,76,79))
    for k,s in sides.items():
        h=V(s*(591+74*smooth(t,32.75,33.55)*(1-smooth(t,79,80))+6*up),grip(s)+(525-grip(s))*swing-(12 if s==1 else 0)*up,-170-53*down+14*up)
        H=center+M@h
        sh='shoulder'+k
        A=p.point('chest',rest(sh))
        back=fulcrum(p,k,s)
        pole=mix(back,V(s*356,-132,-147+jitter*32*sin(2.2*t+s)),smooth(t,6,14)*(1-smooth(t,83,88)))
        bend=100-120*smooth(t,75,77.75)*(1-smooth(t,79,81)) if s<0 else 100
        pole=mix(pole,V(s*403,38,bend),swing)
        # Reserve a little flexion, especially in the lower of the two shoulders.
        reach=up*1.5+14*swing+11*down
        T=p.r['chest']@yaw(-s*reach)
        length=norm(shoulder(s)-elbow(s))+norm(elbow(s)-wrist(s))
        goal=length-3-up*6
        def excess(lift):return norm(H-A-T@tilt(-s*lift)@(shoulder(s)-rest(sh)))-goal
        lift=(27-24*down)*swing+up*7
        if excess(lift)>0 and excess(56)<excess(lift):
            lo,hi=lift,68
            for i in range(10):
                mid=.5*(lo+hi)
                if excess(mid)>0:lo=mid
                else:hi=mid
            lift=hi
        limb(p,k,s,H,M@pitch(-8*up)@slabR.T,pole,lift,reach)
        twist(p,k,s*up*(39 if s==1 else 28))
        # Distribute the long-axis roll through the clavicle as the deltoid turns over.
        u,v=sample(t,(8,0,0),(12,24,23),(14,57,52),(15,71,78),(15.6,78,42),(16.5,82,23),
                   (20,81,19),(25,74,21),(29,62,19),(30.2,56,17),(31,51,26),(32,46,63),
                   (33,38,41),(34,24,20),(35,3,0),(36,0,0))
        if t<36:swivel(p,k,u if s==1 else -v)
        if s==1 and 31<t<36:twist(p,k,val(t,(31,0),(32,12),(33,26),(34,26),(35.25,0)))
        if 75<t<84:
            swivel(p,k,val(t,(75,0),(77.5,-26),(79,-13),(81,0)) if s==1 else val(t,(77,-3),(78.5,18),(79.5,18),(81,13),(84,0)))
def slab(t):
    p=trunk(t,[(0,0,-118,902,0,0,0),(5,-26,-121,763,-3,7,-3),(7,-28,-109,741,-2,7,-4),
        (12,1,-54,895,0,-5,1),(16,12,-41,934,0,-7,1),(19,8,-45,923,0,-6,1),
        (28,-26,-54,914,0,-5,-2),(30,-47,-41,876,-1,-4,-3),(32,-22,14,845,-3,3,-3),
        (34,14,154,784,-3,8,-2),(36,0,304,697,0,8,0),(38,24,337,655,-2,12,3),
        (42,45,320,672,-3,9,4),(48,62,323,661,-3,10,4),(54,-7,296,683,1,10,-1),
        (58,-32,329,656,2,11,-2),(63,-18,339,665,1,10,-2),(70,21,310,672,-2,9,2),
        (72,27,317,665,-1,11,3),(76,2,292,696,1,11,0),(79,-25,175,703,2,15,-2),
        (82,8,89,774,2,9,2),(85,31,-54,817,1,4,3),(88,4,-115,912,0,-1,1),(90,0,-118,902,0,0,0)],
        [(0,0,0,0),(5,1,6,-2),(8,2,4,-1),(12,3,-16,3),(15,0,-21,1),(18,0,-18,0),
         (27,0,-20,-1),(30.6,1,-19,-2),(32,1,-9,-1),(33,1,9,1),(34,0,36,1),
         (35,0,57,0),(37,-3,66,2),(41,-3,62,3),(46,-5,66,4),(52,-1,57,0),
         (57,3,68,-4),(64,3,66,-4),(70,-3,60,1),(73,-1,64,3),(76,0,53,2),(79,3,40,0),
         (82,4,20,-3),(85,2,6,1),(87,1,-1,1),(89,0,0,0)],
        [(0,0,0,0),(6,-6,13,-2),(9,-2,5,0),(15,0,-24,1),(20,4,-5,1),(28,4,-6,0),
         (32,3,3,1),(35,0,37,1),(37,-3,63,2),(40,-2,73,4),(45,-6,69,5),(52,-13,40,1),
         (57,1,69,-2),(62,4,73,-4),(69,3,62,-2),(73,-1,58,2),(77,-3,54,2),
         (81,-6,33,-4),(85,-5,12,-3),(89,0,-1,1)],delays=(.2,1,1.5))
    # Toe pivot remains still in world space from 0.95 through 1.20.
    for k,s in sides.items():
        if s>0:
            u=smooth(t,28.5,35.5)*(1-smooth(t,81,87.5))
            dest=V(696,475+600,124)
            pos=mix(ankle(s),dest,u)-D*step(t)*(1-smooth(t,81,87.5))
            pv=mix(unit(pole(s)),V(.72,1,0),smooth(t,29,36)*(1-smooth(t,81,88)))
            plant(p,k,pos,0,pv,0,rung(t,28.5,35.5,194)+rung(t,81,87.5,49))
        else:
            u=smooth(t,74,81)
            pos=ankle(s)-step(t)*(1-u)*D
            tip=val(t,(0,0),(30,0),(32,18),(34,43),(36,68),(39,74),(52,70),(58,75),(69,71),(74,68),(78,27),(81,0))
            pv=mix(unit(pole(s)),V(-.83,1,-.78),smooth(t,30,36)*(1-u))
            plant(p,k,pos,0,pv,tip,rung(t,74,81,70))
    hoist(p,t)
    return book(p,t,90,w=2)
# Knees go first. The pit takes the body while the slab rocks to its own stop.
def fold(t,look):
    p=trunk(t,[(0,0,-118,902,0,0,0),(4,21,-157,851,-9,3,2),(7,0,-88,706,-5,3,0),
         (9.6,-12,26,637,1,-3,-1),(11,0,11,630,0,1,0),(14,0,-105,512,0,29,0)],
         [(0,0,0,0),(3,-21*look,4,-8),(6,-16*look,9,-5),(8,1,12,-1),
          (10,3,10,1),(12,0,20,-1),(14,0,33,0)],
         [(0,0,0,0),(3.5,-54*look,11,-7),(5,-58*look,14,-8),(8,-12*look,13,-3),
          (11,0,23,0),(14,1,46,0)])
    for k,s in sides.items():
        u=t-(.65 if s==1 else 0)
        q=smooth(u,4,10)
        pv=mix(unit(pole(s)),V(s*.31,1,-1),q)
        footmotion(p,u,k,[(0,*ankle(s)[:2],0,0),(4,*ankle(s)[:2],0,0),(6,358*s,-237,0,8),(7.45,360*s,-399,0,30),(8.55,347*s,-418,0,57),(10,331*s,-390,0,79)],[(4,10,38 if s>0 else 56)],pv,True)
    p.carry()
    return p
def bury(t,look,end):
    p=fold(t,look)
    if t>10:p=tween(p,end,smooth(t,10,18))
    return p
def shell(t):
    if t<18:return book(bury(t,1,flat),t,None,w=1.65)
    d=val(t,(18,0),(20,30),(22.6,-30),(24.8,4),(26,0),(27,0))
    return book(prone(0,0,dy=d),t,27,stop=flat,w=1.35)
def die(t):
    u=val(t,(0,0),(6,2),(14,6),(24,9.8),(29,10.45),(36,12),(45,16.8),(50,18))
    if t<50:return book(bury(u,-.16,prone(83,0)),t,None,w=4)
    l=val(t,(50,83),(54,56),(57,63),(61,60),(69,60),(71,0),(72.4,9),(74,0),(90,0))
    p=prone(l,0,shove=val(t,(50,0),(61,39),(69,70),(75,50),(84,0)))
    q=smooth(t,54,64)*(1-smooth(t,76,85))
    if q>0:
        x,d,h,a=sample(t,(54,805,470,16,0),(59,945,410,206,-26),(63,883,347,281,-68),(66,843,311,296,-84),
                       (69,824,284,195,-86),(71,819,288,123,-87),(73,829,297,178,-84),
                       (75,854,295,232,-83),(79,928,385,156,-49),(85,813,432,-22,0))
        escape(p,'L',1,q,x,d,h,0,a,22)
        swivel(p,'L',(54+18*rung(t,66,76,1))*smooth(q,.48,1))
    return book(p,t,90,stop=flat,w=3)
clips={n:globals()[n] for n in duration if n not in ('open','hurt-lies','rise')}
clips.update({'open':openpose,'hurt-lies':bruise})
def frames(n):
    T=duration[n]
    extra={'tremble':[10.8,17.4,22.5],'slab':[16.5,28.5,35.5],'pinned':[],
           'edge':[4.5,9.5,9.6,23.4,40.5],'heave':[4.2],'killed':[31.5],
           'hurt-lies':[1.8,3.8,5.4,7.5],'shell':[4.65],'die':[70.5]}
    fine={'heave':(1,9),'slab':(29,39),'edge':(19,27),'shell':(8,18),'hurt':(0,7)}
    f=list(range(T+1))+[.12,T-.12]+extra.get(n,[])
    if n in fine:f+=list(np.arange(*fine[n],.25))
    if n=='slab':f+=list(np.r_[np.arange(10,17,.25),np.arange(74,88,.25),87.5])
    if n=='pinned':f+=list(np.r_[np.arange(9.5,26,.5),np.arange(80,92,.5)])
    return np.unique(f)
def take(n,t):
    if t<=.121:t=0
    if duration[n]-t<.121:t=duration[n]
    return clips[n](t)

def rise(t):
    if t>=13:return pushup(t)
    # Roll the wrist outside the cheek, regrip, then rock forward over the lead foot.
    p=trunk(t,[(0,-25,53,633.65,0,-8,0),(13,-25,53,635,0,-8,0)],
        [(0,5,-10,-8),(3,2,-9,-7),(8,-7,-14,-2),(12,-2,12,-2)],
        [(0,7,26,-7),(4,9,12,-3),(8,-5,1,2),(13,-8,25,-5)])
    kneel(p,40);p.carry();behind(p,1-.76*smooth(t,9,13))
    q=smooth(t,0,10.5)
    H=sample(t,(0,*wounded.p['handL']),(3,572,873,959),(6,853,611,1235),(8,815,446,1438),(11,790,406,1513))
    w=smooth(t,7,10.5)
    pv=mix(V(1,.1,-.36)*420,p.r['chest']@V(530,-164,-125),q)
    limb(p,'L',1,mix(H,p.p['handL'],w),arc(wounded.r['handL'],p.r['handL'],q),pv,-5*q,4*(1-q))
    if t>10:p=tween(p,pushup(13),smooth(t,10,13))
    return book(p,t,None,wounded,w=2)
clips['rise']=rise
